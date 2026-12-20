"""Publish paired route receipts for the east deck and the original Coalclay controls."""
import argparse
import gzip
import json
from pathlib import Path
import shutil
import sys
from statistics import median
from collections import Counter

import wheeltrack_nav as wheel
from goldspoke_nav import fingerprint, read, require, save

QA=wheel.QA
WORK=wheel.ferrule.ROOT/'.local-check/rimshift-nav'
PRIOR=wheel.ferrule.ARCHIVE/'wheeltrack/routes'
wheel.WORK=wheel.ferrule.WORK=WORK
run=wheel.run


def perturb(phase,pub):
    # Reuse the prior driver, removing the two non-production alternatives.
    # Keep the behavior and original additional cases, extending just the receipt.
    def replace(old,new):
        nonlocal source
        source=wheel.ferrule.replace(source,old,new)
    source=(QA/'wheeltrack_nav.cs').read_text()
    replace('"twoTurns","hold","lateral"','"twoTurns"')
    replace("var trials=new List<object>();","""var trials=new List<object>();
var frames=new List<object>();
var json=new JsonSerializerOptions(JsonSerializerDefaults.Web);""")
    replace("var bot=new Player", """bool hero=!swap&&hz==60&&mm==74&&impulse==1&&mode=="retarget";
        var bot=new Player""")
    replace("writer.Write(bot.X);","""if(hero)frames.Add(new {tick=t,bot.X,bot.Y,bot.Z,bot.Yaw,
                route.Cursor,contacts=bot.WallContactSequence-contact,route.Arrived,
                planLength=route.Cells.Count,isReplayHold=false});
            writer.Write(bot.X);""")
    replace("trials.Add(new{axis=", """var final=BotPoint.At(bot);
        var finalGoal=route.Cells.Count>0?(BotPoint?)mesh.Point(route.Cells[^1]):null;
        if(hero){
            for(int f=t+1;f<=180;f++)
                frames.Add(new {tick=f,bot.X,bot.Y,bot.Z,bot.Yaw,route.Cursor,
                    contacts=bot.WallContactSequence-contact,route.Arrived,planLength=route.Cells.Count,isReplayHold=true});
            File.WriteAllText(Path.ChangeExtension(file,"trace"),JsonSerializer.Serialize(
                new {server,axis="z",hz,mm,impulse,mode,start,goal=target,finalGoal,finalTick=t,trace=frames},json));
        }
        trials.Add(new{final,finalGoal,requested=target,goalDistance=final.Distance(target),
            finalDistance=finalGoal?.Distance(final),axis=""")
    folder=WORK/'driver'
    folder.mkdir(exist_ok=True,parents=True)
    path=folder/'extended.cs'
    path.write_text(source)
    wheel.runner('perturb',path,pub)
    output=WORK/(phase+'-extra.json')
    wheel.measure('perturb',pub,output)
    output.with_suffix('.trace').replace(WORK/(phase+'-trace.json'))


def stress(phase,pub):
    wheel.runner('stress',QA/'rimshift_nav.cs',pub)
    wheel.measure('stress',pub,WORK/(phase+'-stress.json'))


def capture(phase,pub):
    perturb(phase,pub)
    wheel.ferrule.probe(phase,pub)
    stress(phase,pub)
    run(sys.executable,'-B',QA/'imprint_nav.py',phase,pub,WORK/'coal')


def load_prior(key):
    source=PRIOR/(key+'.json.gz')
    data=json.loads(gzip.decompress(source.read_bytes()))
    require(fingerprint(data)==read(PRIOR/'results.json')['evidence'][key], 'Wheeltrack '+key)
    return data


def history(data):
    before,after=(data[phase+'-extra']['trials'] for phase in ('before','after'))
    prior=[r for r in load_prior('after-extra')['trials'] if r['mode'] not in ('hold','lateral')]
    require(len(before)==len(after)==len(prior)==288,'Old control count')
    require(all({k:a[k] for k in p}==p for a,p in zip(before,prior)),'Retained trial changed')
    counts=Counter()
    bounds=[]
    for a,b in zip(before,after):
        require(all(a[k]==b[k] for k in ('axis','hz','mm','impulse','mode','start','plan','correction')),
                'Changed initial approach')
        require(b['arrived'] and b['contacts']==0 and b['worst']<=6.000001,'First passage')
        require(b['finalDistance']<.075,'Terminal cell')
        if a['arrived']:
            require(a==b,'Changed original successful trial')
            counts['unchanged']+=1
        else:
            counts['newlyArrived']+=1
        if b['mode'] in ('retarget','fresh'):
            require(b['goalDistance']<.075 and b['finalGoal'] and len(b['attempts'])==1,'Wrong destination')
            require(b['second'] and b['second'][-1]!=b['plan'][-1],'Old target')
            counts['replacementArrivals']+=1
            bounds.append(b['goalDistance'])
    require([dict(r,mode='fresh') for r in after if r['mode']=='retarget']==
            [r for r in after if r['mode']=='fresh'],'Stale state')
    for phase,rows in [('before',before),('after',after)]:
        source=next(r for r in rows if r['mode']=='retarget' and r['axis']=='z'
                    and r['mm']==74 and r['impulse']==1 and r['hz']==60)
        record=data[phase+'-trace']
        frames=record['trace']
        require(record['finalTick']==source['t'] and len(frames)==max(source['t']+1,181),'Hero timeline')
        require(all(p['tick']==i and p['isReplayHold']==(i>source['t']) for i,p in enumerate(frames)),'Hold marker')
        require(frames[-1]['arrived']==source['arrived'] and frames[-1]['x']==source['final']['X']
                and frames[-1]['z']==source['final']['Z'],'Wrong last pose')
    return dict(counts,largestReplacementErrorMm=round(1000*max(bounds),3))


def dynamic(data):
    a,b=[data[p+'-stress']['trials'] for p in ('before','after')]
    def id_of(r):
        return tuple(r[k] for k in ('mode','axis','hz','mm'))
    def distance(p,q):
        return ((p['x']-q['x'])**2+(p['z']-q['z'])**2)**.5
    require(len(a)==len(b)==len(set(map(id_of,b)))==144,'Missing dynamic requests')
    reaches={'forward':1,'moving':3,'pivot':2,'otherSide':1,'south':1,'reverse':1,
             'released':2,'southRelease':2,'busyRoot':2}
    denied={'busyFirst','busyMid','busyEnd','busyBoth','busyTurn','southTurn','southHeld','pillar','short'}
    totals={}
    for old,new in zip(a,b):
        m=new['mode']
        require(id_of(old)==id_of(new) and old['start']==new['start'] and old['goal']==new['goal'],'Dynamic start')
        require(m in reaches or m in denied,'Unclassified test')
        require(not old['arrived'] and len(old['calls'])==5,'Unexpected baseline')
        for row in (old,new):
            calls=row['calls']
            require(row['onTime'] and not row['early'] and row['worst']<=6.000001 and
                    not row['contacts'] and calls[0]['tick']==row['hz']//2,'Movement')
            require(all(right['tick']-left['tick']>=.4*row['hz']
                        for left,right in zip(calls,calls[1:])),'Backoff')
            require(all(not c['busyInPlan'] for c in calls),'Occupied route')
            require(row['goalLegal']==(m!='pillar'),'Target validity')
        item=totals.setdefault(m,dict(cases=0,beforeArrivals=0,afterArrivals=0,plans=[],maxGoalErrorMm=None))
        calls=new['calls']
        item['cases']+=1
        if m in denied:
            require(len(calls)==5 and not new['arrived'] and not new['atRequested']
                    and not any(c['count'] for c in calls),'Unsafe detour '+m)
        else:
            require(len(calls)==reaches[m] and new['arrived'] and new['atRequested']
                    and new['distance']<.075 and new['anchorDistance']<.075
                    and distance(new['anchor'],new['goal'])<1e-8 and calls[-1]['wish']==new['goal'],'Wrong target '+m)
            require(distance(new['oldGoal'],new['final'])>1,'Stale mark')
            if m in ('busyRoot','released','southRelease'):
                require(calls[0]['count']==0 and bool(calls[1]['busy'])==(m=='busyRoot'),'Reservation retry')
            else:
                require(all(c['count'] for c in calls),'Unnecessary plan failure')
            item['afterArrivals']+=1
            item['maxGoalErrorMm']=max(item['maxGoalErrorMm'] or 0,round(1000*new['distance'],3))
        schedule=[c['tick']/new['hz'] for c in calls]
        if schedule not in item['plans']:
            item['plans'].append(schedule)
    require(len(totals)==18 and all(s['cases']==8 for s in totals.values()),'Scenario matrix')
    return totals


def timing(data):
    scores=[]
    for index,phase in enumerate(wheel.ORDER):
        t=data['pinned'][index]
        require(t['server']==data[phase+'-seats']['server'],'Clock identity')
        require(len(t['trials'])==11,'Timed batches')
        for row in t['trials']:
            require(row['samples']==[8966,1528,1744,1536] and row['contacts']==[15,0,0,0],
                    'Timed control movement changed')
        scores.append(dict(phase=phase,medianNs={k:round(1e9*median(
            r['elapsed'][j]/r['samples'][j] for r in t['trials'])/t['frequency'],1)
            for j,k in enumerate(wheel.LEGS)}))
    return dict(affinity=data['affinity'],runs=scores)


def summary(data):
    prior=load_prior('after-seats')
    require(data['before-seats']==prior and data['after-seats']['trials']==prior['trials'],
            'Changed real visits')
    expected=fingerprint(load_prior('after-facing'))
    versions={}
    reference=wheel.replay.replay_inputs()
    for phase in ('before','after'):
        seats=data[phase+'-seats']
        require(data[phase+'-signature']==expected,'Changed standard 7152')
        check=data[phase+'-coal']
        require(seats['server']==check['identity']['serverSha256'] and all(
            data[phase+'-'+key]['server']==seats['server'] for key in ('extra','stress','trace')),
            'Wrong server')
        controls=wheel.replay.expected_for(check['identity'],reference)
        require(len(controls)==11 and check['sha256']=={k:wheel.replay.digest(v) for k,v in controls.items()},
                'Coalclay regression')
        versions[phase]=dict(server=seats['server'],revision=seats['mapRevision'])
    require(versions['before']['server']!=versions['after']['server'],'Build did not change')
    return dict(publications=versions,oldRuns=len(prior['trials']),axisCases=7152,coalclayLedgers=11,
                original=history(data),scenarios=dynamic(data),timing=timing(data),
                evidence={k:fingerprint(v) for k,v in data.items()})


def seal(dest):
    data={'affinity':read(WORK/'bench/core.json'),
          'pinned':[read(WORK/'bench'/('pinned-'+str(i)+'.json')) for i in range(4)]}
    compressed=[]
    for phase in ('before','after'):
        for name in ('seats','extra','trace','stress'):
            key=phase+'-'+name
            data[key]=read(WORK/(key+'.json'))
            compressed.append(key)
        data[phase+'-signature']=fingerprint(read(WORK/(phase+'-facing.json')))
        coal=WORK/'coal'/phase
        identity=read(coal/'identity.json')
        controls=wheel.replay.expected_for(identity,wheel.replay.replay_inputs())
        require(all((coal/(k+'.json')).read_bytes()==v for k,v in controls.items()),'Different ledger')
        data[phase+'-coal']=dict(identity=identity,sha256={k:wheel.replay.digest(v) for k,v in controls.items()})
    report=summary(data)
    dest.mkdir(parents=True,exist_ok=True)
    for key in compressed:
        body=(WORK/(key+'.json')).read_bytes()
        require(json.loads(body)==data.pop(key),'Source changed')
        (dest/(key+'.json.gz')).write_bytes(gzip.compress(body,mtime=0))
    save(dest/'controls.json',data)
    save(dest/'results.json',report)


def verify(dest):
    report=read(dest/'results.json')
    data=read(dest/'controls.json')
    for k in set(report['evidence'])-set(data):
        data[k]=json.loads(gzip.decompress((dest/(k+'.json.gz')).read_bytes()))
    require(summary(data)==report,'Archive mismatch')
    print(report['original'],report['timing'])


if __name__=='__main__':
    command=sys.argv[1]
    paths=[Path(k).resolve() for k in sys.argv[2:]]
    if command in ('before','after'):
        capture(command,*paths)
    elif command=='pinned':
        wheel.bench(*paths[:2],core=int(sys.argv[4]))
    elif command=='seal':
        seal(*paths)
        verify(*paths)
    elif command=='verify':
        verify(*paths)
    else:
        raise ValueError(command)
