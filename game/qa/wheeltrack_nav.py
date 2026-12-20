"""Live east-deck replay. All builds and temporary publications remain under .local-check."""
from collections import Counter
import gzip
import json
import os
from pathlib import Path
import shutil
from statistics import median
import sys

import ferrule_nav as ferrule
import punchmark_nav as replay
from goldspoke_nav import fingerprint, read, require, save

QA=ferrule.QA
WORK=ferrule.ROOT/'.local-check/wheeltrack-nav'
ferrule.WORK=WORK
PRIOR=ferrule.ARCHIVE/'ferrule/routes/east'
ORDER=('before','after','after','before')
LEGS=('approach','departure','aisleOut','aisleBack')
run=ferrule.run


def runner(name,source,pub):
    folder=WORK/name
    folder.mkdir(parents=True,exist_ok=True)
    project=(QA/'spokeguard_axis.csproj').read_text().replace('spokeguard_axis.cs',source.name)
    (folder/(name+'.csproj')).write_text(project)
    shutil.copy2(source,folder)
    ferrule.compile_runner(folder/(name+'.csproj'),name,pub)


def measure(name,pub,file):
    folder=WORK/name/'bin'
    shutil.copyfile(pub/'PrismYard.Server.dll',folder/'PrismYard.Server.dll')
    run('dotnet',folder/'BotNavigationChecks.dll',pub,file)


def bench(before,after,core=None):
    runner('bench',QA/'ferrule_nav.cs',before)
    os.environ['DOTNET_TieredCompilation']='0'
    prefix=''
    if core is not None:
        import psutil
        process=psutil.Process()
        process.cpu_affinity([core])
        require(process.cpu_affinity()==[core],'Processor affinity')
        os.environ['DOTNET_PROCESSOR_COUNT']='1'
        prefix='pinned-'
        save(WORK/'bench/core.json',dict(logicalProcessor=core))
    for i,label in enumerate(ORDER):
        measure('bench',before if label=='before' else after,WORK/'bench'/(prefix+str(i)+'.json'))


def capture(phase,pub):
    ferrule.probe(phase,pub)
    runner('extra',QA/'wheeltrack_nav.cs',pub)
    measure('extra',pub,WORK/(phase+'-extra.json'))
    run(sys.executable,'-B',QA/'imprint_nav.py',phase,pub,WORK/'coal')


def prior(file):
    data=json.loads(gzip.decompress((PRIOR/(file+'.json.gz')).read_bytes()))
    require(fingerprint(data)==read(PRIOR/'results.json')['evidence'][file],file+' reference')
    return data


def orientation(before,after):
    def key(r):
        return tuple(r[n] for n in ('axis','hz','drift','mm','look'))
    require(len(before)==len(after)==len({key(r) for r in before})==7152,'Incomplete departures')
    report={}
    for face in ('travel','fixed','back','swing'):
        counts=Counter()
        for a,b in zip(before,after):
            if a['look']!=face:
                continue
            require(key(a)==key(b) and a['cells']==b['cells'],'Different plan')
            require(b['arrived'] and not b['contacts'] and b['wall']==-1 and b['cursor']==15,'Blocked lane')
            require(0<b['turn']<b['tick'] and b['distance']<.075 and b['maxSpeed']<=6.000001,'Invalid step')
            require(not a['arrived'] or b['tick']<=a['tick'],'Late turn')
            counts['plans']+=1
            counts['beforeContacts']+=a['contacts']
            counts['afterContacts']+=b['contacts']
            counts['rescued' if not a['arrived'] else 'earlier' if a['tick']>b['tick'] else 'sameTick']+=1
        require(counts['plans']==1788,'Missing yaw')
        report[face]=dict(counts)
    return dict(yaw=report,turns={str(hz):sorted([list(p) for p in set(
        (b['turn'],b['tick']) for b in after if b['hz']==hz)]) for hz in (20,60)},
        scratchDifferences=sum(a!=b for a,b in zip(prior('experimental-facing'),after)))


def disturbances(before,after):
    def keys(a):
        return tuple(a[k] for k in ('axis','mm','hz','impulse','mode'))
    def split(items):
        return ([r for r in items if r['mode'] not in ('hold','lateral')],
                [r for r in items if r['mode'] in ('hold','lateral')])
    before,controls=split(before)
    after,proposals=split(after)
    require(len(before)==len(after)==len(set(map(keys,before)))==288,'Incomplete perturbations')
    changes=Counter()
    for a,b in zip(before,after):
        require(keys(a)==keys(b) and a['plan']==b['plan'] and a['start']==b['start'],'Different control')
        require(not a['arrived'] or b['arrived'],'New failure')
        require(b['worst']<=6.000001,'Excess speed')
        if b['mode'] not in ('retarget','fresh'):
            require(b['arrived'] and not b['contacts'],'Interrupted run')
        else:
            for r in (a,b):
                attempts=r['attempts']
                require(len(attempts)==1+r['retries'] and attempts[0]['feet']==r['correction']
                        and attempts[0]['tick']==r['hz']//2 and attempts[0]['count']==len(r['second']),
                        'Bad retarget receipt')
                require(all(later['tick']-earlier['tick']>=.4*r['hz']
                            for earlier,later in zip(attempts,attempts[1:])), 'Early retry')
            if not b['arrived']:
                require(b['impulse']==1 and b['mm'] in (63,74) and b['retries']==4 and
                        all(not p['count'] and not p['reached'] and not p['forward'] and p['reverse']
                            for p in b['attempts']), 'Unexpected replan failure')
        if b['mode']=='twoTurns':
            require(0<b['first']<b['t'] and len(b['second'])>1,'Missed second goal')
        distance={'outward':.035,'backward':.2}.get(b['mode'],0)
        require(abs(b['displaced']-distance)<1e-10,'Missed device movement')
        changes['recovered' if not a['arrived'] and b['arrived'] else 'retained' if b['arrived'] else 'remaining']+=1
    result={'change':dict(changes)}
    for phase,trials in [('before',before),('after',after)]:
        retarget=[r for r in trials if r['mode']=='retarget']
        fresh=[r for r in trials if r['mode']=='fresh']
        require([dict(r,mode='fresh') for r in retarget]==fresh,'Stale steering after replan')
        perMode={}
        for mode in sorted({r['mode'] for r in trials}):
            group=[r for r in trials if r['mode']==mode]
            require(len(group)==48,'Missing control')
            perMode[mode]=dict(cases=len(group),finished=sum(r['arrived'] for r in group),
                contacts=sum(r['contacts'] for r in group),retryExhausted=sum(r['retries']==4 for r in group))
        result[phase]=perMode
    result['unresolvedRetargets']=[dict(axis=r['axis'],hz=r['hz'],mm=r['mm'],
        first=r['attempts'][0],last=r['attempts'][-1])
        for r in after if r['mode']=='retarget' and not r['arrived']]
    require(len(controls)==len(proposals)==16 and list(map(keys,controls))==list(map(keys,proposals)),
            'Missing follow-up comparison')
    follow={}
    for name,rows in [('before',controls),('after',proposals)]:
        follow[name]={}
        for kind in ('hold','lateral'):
            matched=[r for r in rows if r['mode']==kind]
            require(len(matched)==8,'Missing retarget experiment')
            for r in matched:
                attempts=r['attempts']
                require([p['tick'] for p in attempts]==list(range(r['hz']//2,r['hz']//2+len(attempts))),
                        'Skipped trial handover')
                if name=='after':
                    require(r['arrived'] and r['second'] and attempts[-1]['count']==len(r['second']),
                            'Failed trial handover')
                    if kind=='lateral':
                        require(not r['contacts'] and attempts[-1]['lateral'] and
                                attempts[-1]['tick']=={20:16,60:47}[r['hz']], 'Trial clearance')
                    else:
                        require(r['contacts']==int(r['axis']=='x' and r['hz']==60),'Probe comparison')
            follow[name][kind]=dict(arrived=sum(r['arrived'] for r in matched),
                contacts=sum(r['contacts'] for r in matched),
                samples=[{k:r[k] for k in ('axis','mm','hz','t','arrived','contacts')} |
                         {'decisionTick':r['attempts'][-1]['tick'] if r['second'] else None} for r in matched])
    result['separateProbeOnly']=follow
    return result


def summary(data):
    baseline=prior('original-facing')
    require(data['before-facing-sha']==fingerprint(baseline),'Baseline axis')
    axis=orientation(baseline,data['after-facing'])
    old,current=data['before-seats'],data['after-seats']
    require(old==prior('live-seats') and old['server']!=current['server'],'Wrong baseline')
    require(len(old['trials'])==len(current['trials'])==16,'Missing seats')
    for a,b in zip(old['trials'],current['trials']):
        require(dict(a,trace=b['trace'],contacts=b['contacts'],at=b['at'])==b,'Changed approach')
        require(not b['contacts'] and b['at']<=a['at'],'Exit hit or slowdown')
    effects=disturbances(data['before-extra']['trials'],data['after-extra']['trials'])
    publications={}
    reference=replay.replay_inputs()
    for phase,s in [('before',old),('after',current)]:
        identity=data[phase+'-coal']['identity']
        require(s['server']==identity['serverSha256']==data[phase+'-extra']['server'],'Wrong controls')
        expected=replay.expected_for(identity,reference)
        require(len(expected)==11 and data[phase+'-coal']['sha256']=={k:replay.digest(v) for k,v in expected.items()},
                'Coalclay regression')
        publications[phase]=dict(assembly=s['server'],revision=s['mapRevision'],
            contacts=sum(row['contacts'] for row in s['trials']),exitTicks=[r['at'] for r in s['trials']])
    timing={}
    fixed={}
    for index,phase in enumerate(ORDER*2):
        i=index%4
        capture=data['bench' if index<4 else 'pinned'][i]
        trials=capture['trials']
        require(len(trials)==11 and capture['server']==publications[phase]['assembly'],'Clock mismatch')
        for row in trials:
            for field in ('samples','contacts','corners'):
                require(row[field]==trials[0][field],'Unstable benchmark')
            require(row['contacts']==[15,publications[phase]['contacts'],0,0],'Unexpected contacts')
            require(row['samples']==[8966,sum(publications[phase]['exitTicks'])+16,1744,1536],'Unexpected timing path')
        series=timing if index<4 else fixed
        series[phase+str(i)]={name:round(median(t['elapsed'][j]/t['samples'][j] for t in trials)
                                       *1e9/capture['frequency'],1) for j,name in enumerate(LEGS)}
    return dict(publications=publications,departures=axis,extra=effects,coalclayLedgersMatched=len(reference),
                medianNs=timing,pinnedMedianNs=fixed,affinity=data['affinity'],
                evidence={k:fingerprint(v) for k,v in data.items()})


def seal(dest):
    data={'bench':[read(WORK/'bench'/(str(i)+'.json')) for i in range(4)]}
    data['affinity']=read(WORK/'bench/core.json')
    data['pinned']=[read(WORK/'bench'/('pinned-'+str(i)+'.json')) for i in range(4)]
    for label in ('before','after'):
        for name in ('seats','facing','extra'):
            key=label+'-'+name
            data[key]=read(WORK/(key+'.json'))
        coal=WORK/'coal'/label
        ident=read(coal/'identity.json')
        expected=replay.expected_for(ident,replay.replay_inputs())
        require(all((coal/(k+'.json')).read_bytes()==v for k,v in expected.items()),'Coalclay replay '+label)
        data[label+'-coal']=dict(identity=ident,sha256={k:replay.digest(v) for k,v in expected.items()})
    data['before-facing-sha']=fingerprint(data.pop('before-facing'))
    report=summary(data)
    dest.mkdir(parents=True,exist_ok=True)
    for key in ('before-seats','after-seats','before-extra','after-extra','after-facing'):
        body=(WORK/(key+'.json')).read_bytes()
        require(json.loads(body)==data.pop(key),'Raw capture changed')
        (dest/(key+'.json.gz')).write_bytes(gzip.compress(body,mtime=0,compresslevel=6))
    save(dest/'controls.json',data)
    save(dest/'results.json',report)


def verify(dest):
    result=read(dest/'results.json')
    data=read(dest/'controls.json')
    for key in set(result['evidence'])-set(data):
        data[key]=json.loads(gzip.decompress((dest/(key+'.json.gz')).read_bytes()))
    require(summary(data)==result,'Invalid evidence')
    print(result['departures'],result['extra']['change'],result['medianNs'],result['pinnedMedianNs'])


if __name__=='__main__':
    mode=sys.argv[1]
    paths=[Path(v).resolve() for v in sys.argv[2:]]
    if mode=='bench':
        bench(*paths)
    elif mode=='pinned':
        bench(*paths[:2],core=int(sys.argv[4]))
    elif mode in ('before','after'):
        capture(mode,*paths)
    elif mode=='seal':
        seal(*paths)
        verify(*paths)
    elif mode=='verify':
        verify(*paths)
    else:
        raise ValueError('before, after, bench, pinned, seal or verify')
