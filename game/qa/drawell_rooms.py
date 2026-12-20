"""Replay Salt deck entries, view poses and actual room damage against an isolated publication."""
import argparse
import gzip
import hashlib
import json
import math
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WELLMARK = HERE.parent / 'verification' / 'arda-worlds' / 'wellmark' / 'native'
POLICIES = ('contact', 'parked', 'release')
EXPECTED = {'contact': 268, 'parked': 314, 'release': 313}
FOCUS = (5, 2, 'BA')


def read(path):
    data = path.read_bytes()
    return json.loads(gzip.decompress(data) if path.suffix == '.gz' else data)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check(condition, message):
    if not condition:
        raise ValueError(message)


def native(phase, pub, work):
    check((pub/'PrismYard.Server.dll').is_file(), 'Expected a self-contained publication folder')
    label = 'Frond' if phase == 'before' else 'Drawell'
    subprocess.run([sys.executable, '-B', str(HERE/'ParallaxArrivals'/'run.py'), phase,
                    str(pub), str(work), label, '--world', 'salt'], check=True)
    for i, project in enumerate(('wellmark_arrivals','drawell_rooms')):
        binary = work/f'bin{i}-{phase}'
        subprocess.run(['dotnet','build',str(HERE/f'{project}.csproj'),'-c','Release',
                        '--artifacts-path',str(work/f'obj{i}-{phase}'),'-o',str(binary),
                        f'-p:GameDir={pub}','-v:q'],check=True)
        subprocess.run(['dotnet',str(binary/'BotNavigationChecks.dll'),str(pub),
                        str(work/'sealed'),phase],check=True)
    check(read(work/'sealed'/f'{phase}-reopening.json')['samples'] ==
          read(WELLMARK/'after-reopening.json')['samples'], 'The previous shot record changed')


def inspect(poses, exclusions, replay):
    policies=poses['policies']
    check(set(policies)==set(POLICIES) and poses['tickRate']==60,'Unexpected policy set or clock')
    shots=replay['samples']
    check(len(shots)==236 and replay['acceptedShots']==4*len(shots),'Incomplete 236-snapshot replay')
    check(shots==read(WELLMARK/'after-reopening.json')['samples'],'A Wellmark result changed')
    check(sum(r['duel']!=r['occupied'] for r in shots)==15,'New roster dependence')
    sequence = {k:v['samples'] for k,v in policies.items()}
    check(sequence['release'][:240]==sequence['parked'][:240]==sequence['contact'][:240],
          'Approach was different before braking')
    ids={team+str(i) for team in 'ca' for i in range(1,9)}
    summary={}
    for policy,frames in sequence.items():
        signed={r['tick']:r for r in shots if (r['cyan'],r['amber'],r['marks'])==FOCUS and r['policy']==policy}
        check(len(signed)==64 and len(frames)==321,'Missing focus samples')
        start=frames[0]['players']
        for t,row in enumerate(frames):
            people=row['players']
            check(row['tick']==t and set(people)==ids,'Missing seat or tick')
            for name,player in people.items():
                check(player['id']==name and player['team'][0]==name[0] and player['seat']==int(name[1]) and
                      player['grounded'] and not player['crouching'] and player['modelId']=='fitter' and
                      player['activeSlot']==19 and player['deviceKey']=='m4a4','Unexpected stance, identity or equipment')
                if name not in ('c5','a2'):
                    check(player==start[name],'Bystander moved')
            for name in ('a2','c5','c7'):
                p=people[name]
                q=people['c5' if name=='a2' else 'a2']
                check(abs(row['aim'][name]-math.atan2(q['x']-p['x'],q['z']-p['z']))<1e-10,'Mismatched aim')
            if t>239:
                cmd=row['commands']['a2']
                if policy=='parked':
                    check(cmd is None and people['a2']['frozen'],'A2 freeze command changed')
                elif policy=='release':
                    check(cmd['forward']==cmd['strafe']==0 and people['a2']['isMoving']==(t<246),
                          'A2 brake interval changed')
            for field in ('duel','occupied','eastMarginMm'):
                check(row[field]==signed.get(t,{}).get(field),'Shot linked to wrong actor frame')
        arrival,stop=[frames[t]['players']['a2'] for t in (239,246)]
        coast=math.hypot(stop['x']-arrival['x'],stop['z']-arrival['z'])
        if policy!='contact':
            check(abs(coast-(.3 if policy=='release' else 0))<1e-10,'Unexpected drift')
        for tick in range(262,321):
            test=signed[tick]
            open_line=tick>=EXPECTED[policy]
            check((test['eastMarginMm']>0)==open_line and
                  (test['occupied']['amberRecipient']=='c5')==open_line and
                  (test['occupied']['cyanRecipient']=='a2')==open_line,'Reopening changed')
        on=EXPECTED[policy]
        summary[policy]=dict(displacement239To246Metres=round(coast,8),reopened=on,
                             previousMarginMm=signed[on-1]['eastMarginMm'],openingMarginMm=signed[on]['eastMarginMm'],
                             fartherC7=[t for t in range(262,321) if signed[t]['occupied']['amberRecipient']=='c7'])
    probes=exclusions['controls']
    check({(r['policy'],r['tick']) for r in probes}=={(k,t) for k in POLICIES for t in range(304,321)}
          and len(probes)==51 and exclusions['shots']==204,'Incomplete exclusion tests')
    shelfH=exclusions['shelf']['h']
    for trial in probes:
        frame=sequence[trial['policy']][trial['tick']]
        check(trial['full']==frame['occupied']['amberRecipient'] and trial['yaw']==frame['aim']['a2'],
              'Independent A2 shot did not match')
        eligible=sorted((trial[key]['along'],key) for key in ('c5','c6','c7') if trial[key]['reaches'])
        check(trial['ordered']==[key for _,key in eligible],'Unexpected recipient order')
        for k,omitted in (('full',()),('withoutC5',('c5',)),('withoutC7',('c7',)),('neither',('c5','c7'))):
            check(trial[k]==next((i for i in trial['ordered'] if i not in omitted),None),'Wrong recipient after omission')
        if trial['full']=='c7':
            near,far=trial['c5'],trial['c7']
            check(near['along']<far['along'] and near['inRadius'] and far['inRadius'] and
                  near['entryHeight']<shelfH<far['exitHeight'] and
                  abs(near['obstructionDistance']-near['shelfEnter'])<1e-9 and trial['withoutC7'] is None,
                  'Shelf or C7 geometry differs')
    return summary


def seal(work, out):
    ledger=work/'sealed'
    out.mkdir(parents=True,exist_ok=True)
    navigation=read(ledger/'comparison.json')
    check(navigation['fingerprints']==read(WELLMARK/'comparison.json')['fingerprints'],
          'Historical arrival or patrol results changed')
    packets={}
    files={}
    for name,key in (('poses','policies'),('reopening','samples'),('exclusions','controls')):
        prior=read(ledger/f'before-{name}.json')
        final=read(ledger/f'after-{name}.json')
        check(prior[key]==final[key],f'Different {name}')
        for edition,pub in zip((prior,final),navigation['publications'],strict=True):
            check(all(edition[field]==pub[field] for field in ('mapRevision','serverSha256')),
                  f'Wrong {name} publication')
        packets[name]=final
        dest=out/(name+'.json.gz' if name=='poses' else name+'.json')
        data=(ledger/f'after-{name}.json').read_bytes()
        dest.write_bytes(gzip.compress(data,mtime=0) if name=='poses' else data)
        files[dest.name]=digest(dest)
    summary=inspect(packets['poses'],packets['exclusions'],packets['reopening'])
    report=dict(publications=navigation['publications'],tickRate=60,profiles=summary,
                rosterFrames=3*321,actorObservations=3*321*16,priorSnapshots=236,
                priorShots=944,additionalShots=204,rosterDisagreements=15,
                paths=navigation['paths'],arrivalSamples=navigation['samples'],
                openingPairs=navigation['arrivalFirsts']['races'],patrolLegs=navigation['patrolLegs'],
                fingerprints=navigation['fingerprints'],sha256=files)
    (out/'comparison.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
    verify(out)


def verify(out):
    report=read(out/'comparison.json')
    for name,h in report['sha256'].items():
        check(digest(out/name)==h,f'Mismatch in {name}')
    profiles=inspect(read(out/'poses.json.gz'),read(out/'exclusions.json'),read(out/'reopening.json'))
    check(profiles==report['profiles'],'Wrong report')
    print('Verified 236 Wellmark snapshots, 944 accepted shots, 204 additional roster tests and 15,408 actor poses.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode',choices=('before','after','seal','verify'))
    parser.add_argument('source',type=Path)
    parser.add_argument('output',type=Path,nargs='?')
    args=parser.parse_args()
    if args.mode=='verify':
        verify(args.source)
    elif args.output is None:
        parser.error('Expected publication and scratch directory, or scratch and release directory for seal')
    elif args.mode=='seal':
        seal(args.source,args.output)
    else:
        native(args.mode,args.source.resolve(),args.output.resolve())
