"""Compare Wakebend deck approaches and occupied A6 room shots on two publications."""
import argparse
from collections import Counter
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

QA = Path(__file__).resolve().parent
sys.path.insert(0,str(QA))
import claylight_control as control

ARCHIVE = QA.parent / 'verification/arda-worlds'
EVIDENCE = ARCHIVE / 'wakebend/control'
read, digest, check = control.read, control.digest, control.check


def contacts(sector):
    return {(leg['cyanMark'], c, a): hit
            for leg in sector['legs']
            for c,row in enumerate(leg['contactTicksByStartingSeat'],1)
            for a,hit in enumerate(row,1)}


def quick(pub, folder):
    raw = control.capture(pub, folder)
    baseline = read(control.CANONICAL)['candidate']['sectors']
    for sector, signed in zip(raw['sectors'], baseline, strict=True):
        actual = sector['reference']
        measured = contacts(actual)
        delta = [(k,v,measured[k]) for k,v in contacts(signed).items() if v!=measured[k]]
        if sector['name']!='Breakwater':
            print(sector['name'],'changed contacts',len(delta))
            continue
        print('Breakwater changed contacts',delta)
        result = control.measure(sector,actual)
        print('First entries',result['firstEntries'],'presence',result['ticks'],
              'overlap',result['projectedOverlapTicks'],'late seats',result['lateSeatsInFiveSecondSoloLeads'])
        for key,values in raw['dock'].items():
            at = [next(row['tick'] for row in values if row['metres']>=d) for d in (4,8)]
            rise = next(row['tick'] for row in values if row['y']>0)
            last = values[-1]
            print(key,'4 to 8 m',at[1]-at[0],'rise',rise,'entry',last['tick'],'metres',
                  round(last['metres'],3),'wall events',last['wallContactSequence'])
    return raw


def shot_driver(pub,folder):
    src=folder/'shot-src'
    src.mkdir()
    project=src/'Shots.csproj'
    shutil.copyfile(QA/'RosevaultStep/Step.csproj',project)
    shutil.copyfile(QA/'wakebend_control.cs',src/'ShotReplay.cs')
    for file in ('OpeningRaces.cs','RoomDamageReplay.cs'):
        shutil.copyfile(QA/'BotNavigationChecks'/file,src/file)
    subprocess.run(['dotnet','build',project,'-c','Release','--artifacts-path',folder/'shot-obj',
                    '-o',folder/'shot-bin',f'-p:GameDir={pub}','-v:q'],check=True)
    subprocess.run(['dotnet',folder/'shot-bin/BotNavigationChecks.dll',pub,folder/'tape.json'],check=True)


def fire(root,editions,engine,tape):
    program=root/engine/'shot-bin/BotNavigationChecks.dll'
    output=root/(engine+'-on-'+tape+'.json')
    subprocess.run(['dotnet',program,editions[engine],output,root/tape/'tape.json'],check=True)
    print('Replayed',engine,'on',tape,flush=True)


def stage_pair(raw):
    dock = raw['sectors'][1]['reference']
    check(dock['name']=='Breakwater','Incorrect world')
    return control.seat_six(raw['dock'],dock)['tracks']


def sector_pair(left,right):
    name=left['name']
    check(name==right['name'],'Sector order changed')
    arrivals=[]
    for s,t in zip(left['reference']['sides'],right['reference']['sides'],strict=True):
        check(s['team']==t['team'],'Team order')
        for p,q in zip(s['seats'],t['seats'],strict=True):
            check(p['slot']==q['slot'] and p['opponentsWithSight']==q['opponentsWithSight'],'Seat changed')
            for mark in 'AB':
                label=s['team'][0]+str(p['slot'])+'-'+mark
                def endpoint(seat):
                    return [seat['mark'+mark+'DeckTicks'],seat['mark'+mark+'DeckMetres']]
                a,b=endpoint(p),endpoint(q)
                if a!=b:
                    arrivals.append([label,a,b])
    reports = [control.measure(x,x['reference']) for x in (left,right)]
    fields=('revision','firstEntries','ticks','longestRunTicks','racesWithBoth',
            'racesWithProjectedOverlap','projectedOverlapTicks','projectedOverlapTicksWithBoth',
            'lateSeatsInFiveSecondSoloLeads','racesDifferingFromContinuousOccupancy','traceSha256')
    result=dict(name=name,arrivals=arrivals,before={k:reports[0][k] for k in fields},
                after={k:reports[1][k] for k in fields},changedRaces=[])
    for a,b in zip(left['races'],right['races'],strict=True):
        key=(a['mark'],a['cyanSeat'],a['amberSeat'])
        check(key==(b['mark'],b['cyanSeat'],b['amberSeat']),'Mismatched race')
        if a!=b:
            def state(row):
                return [row['contact'],row['trace'].count('X'),row['overlaps'],row['bothOverlaps']]
            result['changedRaces'].append([*key,state(a),state(b)])
    if name!='Breakwater':
        check(not arrivals and not result['changedRaces'],f'{name} motion changed')
    return result


def bodies(tape,key,tick):
    mark,fixture,enemy=key.split('/')
    mobile={'a6':tape['tracks']['a6-'+mark][tick]}
    if fixture=='running':
        mobile[enemy]=tape['tracks'][enemy+'-'+('B' if mark=='A' else 'A')][tick]
    actors={**tape['starts'],**mobile}
    return [(i,j) for i,u in mobile.items() for j,v in actors.items()
            if i!=j and (j not in mobile or i<j)
            and (u['x']-v['x'])**2+(u['z']-v['z'])**2<.9**2]


def coverage(raw,tape):
    check(tape['hash']==raw['server'],'Wrong native publication')
    for k,entry in tape['entry'].items():
        seat,mark=k.split('-')
        reference=raw['sectors'][1]['reference']['sides'][int(seat[0]=='a')]['seats'][int(seat[1])-1]
        check(entry==reference['mark'+mark+'DeckTicks'],k)
    for key in ('a6-A','a6-B'):
        motion=raw['dock'][key]
        check(all(row[k]==p[k] for row,p in zip(motion,tape['tracks'][key]) for k in ('x','y','z'))
              and len(motion)==tape['entry'][key]+1,'A6 and racer differ')


def overlap_grid(tape,keys):
    grid={}
    for key in keys:
        grid[key]=[bodies(tape,key,t) for t in range(781)]
    return grid


def stages(rows):
    ramp=next(r['tick'] for r in rows if r['y']>0)
    four,eight=[next(r['tick'] for r in rows if r['metres']>=d) for d in (4,8)]
    return ['start' if t<four else 'leg' if t<eight else 'approach' if t<ramp
            else 'ramp' if t<len(rows)-1 else 'deck' for t in range(781)]


def shots(root,raw,tag):
    labels=('before',tag)
    logs={(engine,tape):read(root/(engine+'-on-'+tape+'.json'))
          for engine in labels for tape in labels}
    tapes=[read(root/stage/'tape.json') for stage in labels]
    check(tapes[0]['starts']==tapes[1]['starts'],'Spawn positions changed')
    for stage,tape,activity in zip(labels,tapes,raw,strict=True):
        coverage(activity,tape)
        original=logs['before',stage]
        updated=logs[tag,stage]
        check(original['cases']==updated['cases'],'An identical physical sample changed recipient')
        for engine,record in enumerate((original,updated)):
            check(record['hash']==tape['hash'] and record['server']==tapes[engine]['hash'],'Mixed assemblies')
            check(record['mapRevision']==tapes[engine]['revision'] and record['revision']==tape['revision'],'Mixed maps')
            check(record['last']==780 and record['offsets']==[0,-.054,.054,-.44999,.44999],'Aim changed')
    before,after=[logs[stage,stage]['cases'] for stage in labels]
    check(len(before)==32 and before.keys()==after.keys(),'Missing shots')
    overlaps=[overlap_grid(tape,before.keys()) for tape in tapes]
    stage_by_mark=[{m:stages(run['dock']['a6-'+m]) for m in 'AB'} for run in raw]
    rows={}
    initial=[]
    recipients=Counter()
    transfer=Counter()
    overlaps_by_actor=[]
    for grid in overlaps:
        counts=Counter('-'.join(pair) for lines in grid.values() for frame in lines for pair in frame)
        overlaps_by_actor.append(dict(counts))
    for key,series in before.items():
        mark,fixture,enemy=key.split('/')
        check(len(series)==10,'Wrong heading count')
        for idx, (prior,trial) in enumerate(zip(series,after[key],strict=True)):
            direction='incoming' if idx<5 else 'outgoing'
            direct=idx%5==0
            name='/'.join((fixture,direction,'centre' if direct else 'offset'))
            expected='a6' if direction=='incoming' else enemy
            def victim(character):
                if character=='.':
                    return 'miss'
                identifier=expected[0]+character
                return 'target' if identifier==expected else identifier
            check(len(prior)==781,'Incomplete trace')
            if idx==0:
                first=next((t for t,v in enumerate(prior) if v!='.'),None)
                last=next((t for t,v in enumerate(trial) if v!='.'),None)
                if first!=last:
                    initial.append([key,first,last])
            row=rows.setdefault(name,dict(before=Counter(),after=Counter(),changes=Counter(),
                                           clearChanges=Counter(),clearSamples=0,byStage=Counter(),candidateStages=Counter(),bystanderChanges=Counter()))
            for tick,(a,b) in enumerate(zip(prior,trial,strict=True)):
                x,y=victim(a),victim(b)
                row['before'][x]+=1
                row['after'][y]+=1
                clear=not any(grid[key][tick] for grid in overlaps)
                row['clearSamples']+=clear
                if x==y:
                    continue
                kind='new' if x=='miss' else 'lost' if y=='miss' else 'transfer'
                row['changes'][kind]+=1
                if clear:
                    row['clearChanges'][kind]+=1
                row['byStage'][stage_by_mark[0][mark][tick]]+=1
                row['candidateStages'][stage_by_mark[1][mark][tick]]+=1
                if y not in ('target','miss'):
                    recipients[y]+=1
                    row['bystanderChanges'][kind+'>'+y]+=1
                if kind=='transfer':
                    transfer[x+'>'+y]+=1
    per_pair=sum(sum(r['before'].values()) for r in rows.values())
    check(per_pair==249920,'Missing samples')
    return dict(shotsPerReplay=per_pair,exactComparisons=2*per_pair,exactRecipientChanges=0,
                aligned=alignment(before, after, tapes),firstIncomingCentre=initial,
                caseSha256=[digest(before),digest(after)],allNewBystanders=dict(recipients),
                transfers=dict(transfer),overlapFramesByPair=overlaps_by_actor,timed=rows)


def alignment(prior,trial,tapes):
    result={}
    for mark in ('A','B'):
        key='a6-'+mark
        shift=tapes[0]['entry'][key]-tapes[1]['entry'][key]
        offsets=range(max(0,-shift),min(781,781-shift))
        old,new=[t['tracks'][key] for t in tapes]
        separation={i:math.dist(tuple(old[i+shift].values()),tuple(new[i].values())) for i in offsets}
        last=max((i for i,d in separation.items() if d>=.001),default=offsets.start-1)
        changed={'parked':0,'running':0}
        for k,series in prior.items():
            m,f,_=k.split('/')
            if m!=mark:
                continue
            for u,v in zip(series,trial[k],strict=True):
                changed[f]+=sum(u[i+shift]!=v[i] for i in offsets)
        result[mark]=dict(earlierTicks=shift,fromTickWithinMillimetre=last+1 if last+1 in offsets else None,
                          comparisonsPerFixture=len(offsets)*80,differentRecipients=changed)
    return result


def pair(root,tag):
    raw=[read(root/stage/'traces.json') for stage in ('before',tag)]
    signed=read(ARCHIVE/'claylight/control/presence.json')
    baseline=control.summarise(raw[0])
    check(all(baseline[k]==v for k,v in signed.items() if k!='serverSha256'),'Wrong baseline')
    if tag=='after':
        check(all(raw[0][k]==raw[1][k] for k in ('sectors','dock','clock')),'Production runs changed')
        a,b=[read(root/k/'tape.json') for k in ('before',tag)]
        check(a['tracks']==b['tracks'],'Production poses changed')
    check(raw[0]['clock']==raw[1]['clock'],'Zone clock changed')
    sector_reports=[sector_pair(a,b) for a,b in zip(raw[0]['sectors'],raw[1]['sectors'],strict=True)]
    return dict(serverHashes=[r['server'] for r in raw],occupancy=sector_reports,
                seatSix=[stage_pair(r) for r in raw],damage=shots(root,raw,tag))


def change_counts(report, direct=False, clear=False):
    field='clearChanges' if clear else 'changes'
    return sum((Counter(values[field]) for key,values in report['damage']['timed'].items()
                if not direct or key.endswith('/centre')),Counter())


def verify(report,trial):
    signed=read(ARCHIVE/'claylight/control/presence.json')
    for sector,old in zip(report['occupancy'],signed['sectors'],strict=True):
        check(all(value==old[key] for key,value in sector['before'].items()),'Archive mismatch')
        check(sum(sector['after']['ticks'].values())==38400,'Missing intervals')
        if trial and sector['name']=='Breakwater':
            check(len(sector['changedRaces'])==16 and
                  all(row[2]==6 for row in sector['changedRaces']),'Unexpected private race')
            check({r[0] for r in sector['arrivals']}=={'a6-A','a6-B'},'Unexpected affected seat')
        else:
            check(sector['before']==sector['after'] and not sector['arrivals'] and
                  not sector['changedRaces'],'Published movement changed')
    grid=report['damage']
    check(grid['exactComparisons']==499840 and grid['exactRecipientChanges']==0,'Physical outcome changed')
    for key,row in grid['timed'].items():
        size=12496 if key.endswith('/centre') else 49984
        before,after=row['before'],row['after']
        check(sum(before.values())==sum(after.values())==size,'Incomplete room coverage')
        check(before.get('miss',0)-after.get('miss',0)==row['changes'].get('new',0)-row['changes'].get('lost',0),
              'Damage totals disagree')
        check(all(not outcomes.get(k) for outcomes in (before,after) for k in ('a3','a8')),
              'Unexpected bystander')
    if trial:
        check(change_counts(report,True)==dict(new=3208,lost=540,transfer=476),'Private centre outcomes changed')
        check(change_counts(report)==dict(new=16491,lost=2460,transfer=2305),'Private angles changed')
    else:
        check(grid['caseSha256'][0]==grid['caseSha256'][1] and not change_counts(report),
              'Unexpected release damage change')


def compare(root,tag):
    report=pair(root,tag)
    verify(report,tag=='alpha')
    name='trial.json' if tag=='alpha' else 'release.json'
    (root/name).write_bytes((json.dumps(report,indent=2)+'\n').encode())
    expected=read(EVIDENCE/name)
    # Rebuilding the unpublished crossing in a new directory changes DLL metadata.
    # Each recorded input and actual execution is bound to its selected DLL above.
    check(all(report[k]==v for k,v in expected.items() if k!='serverHashes'),
          f'Measurements changed. Inspect {root/name}')
    print(name,'all 384 races and 499,840 physical comparisons passed.')


def collect(root,editions,tag):
    pub=editions[tag]
    quick(pub,root/tag)
    shot_driver(pub,root/tag)
    fire(root,editions,tag,tag)
    if tag!='before':
        fire(root,editions,'before',tag)
        fire(root,editions,tag,'before')
        compare(root,tag)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('verify','quick','compare'))
    parser.add_argument('publication',type=Path,nargs='?')
    parser.add_argument('candidate',type=Path,nargs='?')
    parser.add_argument('--scratch',type=Path)
    parser.add_argument('--diagonal',action='store_true',help='Also build the rejected diagonal in scratch')
    args=parser.parse_args()
    if args.action=='verify':
        verify(read(EVIDENCE/'release.json'),False)
        verify(read(EVIDENCE/'trial.json'),True)
        print('Archived release and private trace totals agree.')
        return
    if not args.publication or (args.action=='compare' and not args.candidate):
        parser.error('Provide the requested publication folders.')
    with TemporaryDirectory() as tmp:
        root=args.scratch.resolve() if args.scratch else Path(tmp)/'capture'
        editions={'before':args.publication.resolve()}
        if args.candidate:
            editions['after']=args.candidate.resolve()
        check(not root.exists() and not any(root.is_relative_to(p) for p in editions.values()),
              'Select a new scratch directory outside the published builds.')
        if args.action=='quick':
            quick(editions['before'],root)
            return
        for tag in ('before','after'):
            collect(root,editions,tag)
        if args.diagonal:
            from wakebend_control_trial import build
            editions['alpha']=build(root,editions['before'])
            collect(root,editions,'alpha')


if __name__=='__main__':
    main()
