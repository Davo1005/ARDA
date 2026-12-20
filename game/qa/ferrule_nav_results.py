"""Summarize the isolated east-lane proof, performance and the production controls."""
from collections import Counter
import gzip
import hashlib
import json
import os
from pathlib import Path
from statistics import median
import sys

import punchmark_nav as replay
from ferrule_nav import ARCHIVE, QA, ROOT, SOURCE, WORK, compile_runner, run, shutil, variant
from goldspoke_nav import fingerprint, read, require, save

PREVIOUS=ARCHIVE/'spokeguard/east'
ORDER=('live','experimental','experimental','live')
TURNS=('approach','departure','aisleOut','aisleBack')


def bench(candidate):
    # Use a single driver. Only the referenced game DLL varies.
    folder=WORK/'bench'
    folder.mkdir(exist_ok=True,parents=True)
    spec=(QA/'spokeguard_axis.csproj').read_text().replace('spokeguard_axis.cs','ferrule_nav.cs')
    (folder/'bench.csproj').write_text(spec)
    shutil.copy2(QA/'ferrule_nav.cs',folder)
    compile_runner(folder/'bench.csproj','bench',candidate)
    os.environ['DOTNET_TieredCompilation']='0'
    for i,name in enumerate(ORDER):
        pub=candidate if name=='live' else WORK/'variant'
        shutil.copy2(pub/'PrismYard.Server.dll',folder/'bin')
        run('dotnet',folder/'bin/BotNavigationChecks.dll',pub,folder/(name+str(i)+'.json'))


def summary(data):
    old,new=data['original-facing'],data['experimental-facing']
    expected=json.loads(gzip.decompress((PREVIOUS/'original.json.gz').read_bytes()))
    require([{k:row[k] for k in expected[0]} for row in old if row['look']=='travel']==expected,
            'Unmodified Spokeguard replay')
    def identity(r):
        return tuple(r[k] for k in ('look','axis','hz','drift','mm'))
    cases={identity(row) for row in old}
    require(len(cases)==len(old)==len(new)==7152,'Departure count')
    require(data['live-facing-sha']==fingerprint(old),'Production trajectories')
    for a,b in zip(old,new):
        require(identity(a)==identity(b) and a['cells']==b['cells'] and len(b['cells'])==17,'Different plan')
        require(b['arrived'] and b['contacts']==0 and b['wall']==-1 and b['cursor']==15,'Blocked lane')
        require(0<b['turn']<b['tick'] and b['distance']<.075 and b['maxSpeed']<6.000001,'Invalid step')
        require((b['turn'],b['tick'])=={20:(24,29),60:(78,95)}[b['hz']],'Staggered handoff')
        require(not a['arrived'] or b['tick']<=a['tick'],'Late arrival')
    variants={}
    for face in ('travel','fixed','back','swing'):
        pairs=[(a,b) for a,b in zip(old,new) if a['look']==face]
        delta=Counter('rescued' if not a['arrived'] else 'earlier' if a['tick']>b['tick'] else 'unchanged'
                      for a,b in pairs)
        require(len(pairs)==1788,'Missing orientation')
        variants[face]=dict(plans=len(pairs),liveContacts=sum(a['contacts'] for a,b in pairs),
                            trialContacts=sum(b['contacts'] for a,b in pairs),**delta)
    original,live,trial=[data[k+'-seats'] for k in ('original','live','experimental')]
    require(original['trials']==live['trials'],'Changed live starts')
    require(len(trial['trials'])==len(live['trials'])==16,'Incomplete roster')
    for a,b in zip(live['trials'],trial['trials']):
        require(dict(a,trace=b['trace'],at=b['at'],contacts=b['contacts'])==b,'Approach changed')
        require(b['contacts']==0 and b['at']<=a['at'],'Late exit')
    require(data['coal']['identity']['serverSha256']==trial['server'],'Wrong trial')
    coal=replay.expected_for(data['coal']['identity'],replay.replay_inputs())
    require(len(coal)==11 and data['coal']['hashes']=={k:replay.digest(v) for k,v in coal.items()},
            'Changed Coalclay controls')
    timing={}
    for i,key in enumerate(ORDER):
        label=key+str(i)
        capture=data[label]
        require(capture['server']==data[key+'-seats']['server'],'Timing package')
        trials=capture['trials']
        require(len(trials)==11,'Timed batches')
        for row in trials:
            for field in ('samples','contacts','corners'):
                require(row[field]==trials[0][field],'Unstable sequence')
            require(row['contacts']==[15,15 if key=='live' else 0,0,0],'Unexpected contacts')
            require(row['samples']==[8966,1709 if key=='live' else 1528,1744,1536],'Untimed turns')
        timing[label]={leg:round(median(t['elapsed'][j]/t['samples'][j] for t in trials)
                                  *1e9/capture['frequency'],1) for j,leg in enumerate(TURNS)}
    return dict(orientation=variants,turns={'20Hz':[24,29],'60Hz':[78,95]},
                maxOffsetMm=round(1000*max(r['maxOffset'] for r in new),4),
                maxSpeedMps=round(max(r['maxSpeed'] for r in new),8),
                actualExits={k:dict(contacts=sum(t['contacts'] for t in data[k+'-seats']['trials']),
                                    finalTick=[t['at'] for t in data[k+'-seats']['trials']])
                             for k in ('original','live','experimental')},
                steerNanoseconds=timing,coalclayMatches=len(coal),source=data['source'],
                evidence={k:fingerprint(v) for k,v in data.items()})


def seal(dest):
    code=(SOURCE/'BotRoute.cs').read_text(encoding='utf-8-sig')
    transformed=(WORK/'src/BotRoute.cs').read_text(encoding='utf-8-sig')
    require(variant(code)==transformed,'Wrong trial source')
    def digest(s):
        return hashlib.sha256(s.encode()).hexdigest()
    data={'source':{'beforeLf':digest(code),'trialLf':digest(transformed)}}
    for name in ('original','experimental','live'):
        for section in ('facing','seats'):
            key=name+'-'+section
            data[key]=read(WORK/(key+'.json'))
    require(data['live-facing']==data['original-facing'],'Live changed')
    data['live-facing-sha']=fingerprint(data.pop('live-facing'))
    for i,label in enumerate(ORDER):
        name=label+str(i)
        data[name]=read(WORK/'bench'/(name+'.json'))
    coal=WORK/'coal/after'
    ident=read(coal/'identity.json')
    expected=replay.expected_for(ident,replay.replay_inputs())
    require(all((coal/(n+'.json')).read_bytes()==b for n,b in expected.items()),'Coalclay mismatch')
    data['coal']=dict(identity=ident,hashes={n:replay.digest(b) for n,b in expected.items()})
    result=summary(data)
    dest.mkdir(parents=True,exist_ok=True)
    for k in ('original-facing','experimental-facing','live-seats','experimental-seats'):
        raw=json.dumps(data.pop(k),separators=(',',':')).encode()
        (dest/(k+'.json.gz')).write_bytes(gzip.compress(raw,mtime=0,compresslevel=6))
    # The real starts are identical in both publications, including every trace frame.
    data['original-seats'].pop('trials')
    save(dest/'controls.json',data)
    save(dest/'results.json',result)


def verify(dest):
    result=read(dest/'results.json')
    data=read(dest/'controls.json')
    for key in set(result['evidence'])-set(data):
        data[key]=json.loads(gzip.decompress((dest/(key+'.json.gz')).read_bytes()))
    data['original-seats']['trials']=data['live-seats']['trials']
    require(summary(data)==result,'East results')
    print(result['orientation'],result['steerNanoseconds'])


if __name__=='__main__':
    mode,path=sys.argv[1:]
    path=Path(path).resolve()
    if mode=='bench':
        bench(path)
    elif mode=='seal':
        seal(path)
        verify(path)
    elif mode=='verify':
        verify(path)
    else:
        raise ValueError('bench, seal or verify')
