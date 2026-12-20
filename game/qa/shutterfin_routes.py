"""Coil Market. Re-run the original route and probe legal room openings."""
import gzip
import hashlib
import json
import math
from pathlib import Path
import sys
import goldfold_routes as old
from goldspoke_nav import read,save,require,run,QA

WORK=old.ROOT/'.local-check/shutterfin-nav'
ARCHIVE=old.ROOT/'game/verification/arda-worlds'
old.WORK=WORK

def pairs():
    return read(ARCHIVE/'goldfold/checks/regression.json')['coil']['shots']['spawn']['recipientsByPair']

BOOTH=[[48.75,-1.52],[48.75,-5.05],[47.95,-5.05],[47.95,-5.6],[50.65,-5.6],
       [50.65,-3.66],[53.075,-3.66],[53.075,-11.36],[48.75,-11.36],[44.71,-11.36]]

def booth(phase,game):
    d=WORK/phase
    save(d/'booth-points.json',dict(path=BOOTH))
    run('dotnet',d/'bin/BotNavigationChecks.dll',game,d/'booth.json',d/'booth-points.json',d/'targets.json')

def native(phase,game):
    d=WORK/phase
    d.mkdir(parents=True,exist_ok=True)
    save(d/'pairs.json',pairs())
    spec=(QA/'goldfold_checks.csproj').read_text().replace('goldfold_checks.cs','shutterfin_routes.cs')
    spec=spec.replace('<Compile Include="','<Compile Include="'+QA.as_posix()+'/')
    (d/'angles.csproj').write_text(spec)
    run('dotnet','build',d/'angles.csproj','-c','Release','--artifacts-path',d/'angles-obj',
        '-o',d/'angles','-p:Publication='+str(game),'-v:q')
    run('dotnet',d/'angles/BotNavigationChecks.dll',game,d/'pairs.json',d/'rooms.json')

def guide(phase,url):
    run(sys.executable,'-B',QA/'station_walk_check.py',url,'--channel','chrome','--world','tokyo',
        '--evidence',WORK/phase/'guide')

def openings(data):
    reference=pairs()
    rows=data['staticRows']
    require(len(rows)==120 and all(len(v)==109 and v[8]=='.'for v in rows.values()),'static angles')
    require(set(data['tests'])==set(reference) and sum(reference.values())==2157,'pairs')
    controls={}
    delays={k:[] for k in ['edge','both','target','left','right','mouse']}
    for pair,n in reference.items():
        a,b=pair.split('/')
        static=sum(rows[f'{pair}/{m}/{s}'].count('*')for m in ['wayfinder','fitter','signal']
                   for s in ['SS','SC','CS','CC'])
        require(static==n,'static history')
        attempts=data['tests'][pair]
        require(len(attempts)==76+int(b in ['c7','c8']),'room count')
        for key in ('centre/0','untouched/0'):
            require(attempts[key]['recipient'] is None,'initial shot')
        begin=attempts['edge/0']
        require(begin['recipient']==b and begin['result']['hp']==100 and begin['result']['armor']==0,
                'first damage')
        cadence=begin['cadence']
        require([c['ms']for c in cadence]==[1,299,300,599,600,899,900] and
                [c['ms']for c in cadence if c['accepted']]==[300,600,900] and
                [(c['target']['hp'],c['target']['armor'],c['loaded'])for c in cadence if c['accepted']]==
                [(50,0,10),(100,50,9),(100,0,8)],'cadence')
        expected=begin['target']['spawnSequence']+1
        require(cadence[4]['target']['spawnSequence']==expected,'return')
        if b in ['c7','c8']:
            returned=attempts['handoff/0']['returned']
            require(returned['ms']==600 and returned['source']!=a and returned['target']['armor']==0 and
                    returned['target']['spawnSequence']==expected,'handoff')
        mouse=attempts['mouse/0']
        require((mouse['recipient']==b)==bool(mouse['mouse']),'mouse heading')
        controls[pair]=dict(static=static,firstYaw=begin['yaw'],mouseDeltas=mouse['mouse'],delays={})
        for mode,group in delays.items():
            captures=[attempts[f'{mode}/{k}']for k in range(1,13)]
            require(all(c['recipient']in [b,None] and
                c['movingS']==(mode in ['both','left','right','mouse']) for c in captures),'drift')
            for i,c in enumerate(captures,1):
                goal=c['target']
                if mode!='edge' and b=='c8':
                    require(goal['wallContactSequence']==int(i>=8) and
                            (i<8 or abs(goal['z']+22.275)<1e-6),'C8 cabinet')
                require(c['movingT']==(mode!='edge' and (b!='c8' or i<9)),'target movement')
                require((c['recipient']==b)==bool(c['mouse'] if mode=='mouse' else c['aimable']),'award')
                require(c['result']['hp']==100 and c['result']['armor']==(0 if c['recipient']==b else 50),
                        'first shot strength')
            group.extend(captures)
            controls[pair]['delays'][mode]=''.join('*' if c['recipient']==b else '.' for c in captures)
    counts={k:sum(c['recipient'] is not None for c in group)for k,group in delays.items()}
    require([k for k,v in controls.items()if not v['mouseDeltas']]==['a8/c8'],'mouse controls')
    require(counts==dict(edge=120,both=100,target=102,left=86,right=62,mouse=94),'timings')
    return dict(controls=controls,damage=counts,rooms=sum(len(q)for q in data['tests'].values()),
                restoredHandoffs=sum('handoff/0'in q for q in data['tests'].values()))


def physical(data,booth):
    require([[v['x'],v['z']]for v in booth['path']]==BOOTH,'detour')
    legs=[l for a in booth['bots'] for l in a['legs']]
    people=[l for p in booth['human']for l in p['legs']]
    require(len(legs)==320 and all(l['plans']==1 and not l['contacts'] and
        math.dist([l['feet'][k]for k in 'xz'],[l['goal'][k]for k in 'xz'])<.5 for l in legs),'booth bot')
    require(len(people)==8 and min(l['min']for l in people)>.339 and
            sum(l['t']for l in people)==9052,'booth player')
    require(len(data['press'])==16 and data['cross'][3]==0,'counter')
    for case in data['press']:
        require(abs(case['end']['z']-(-7.96 if case['south'] else -6.04))<1e-8 and
                abs(case['hit']-(.58 if case['south'] else 1.44))<1e-8 and
                abs(case['high']-(.375 if case['jump'] else 0))<1e-8,'counter movement')
    plans=data['plans']
    require([(l['team'],l['slot'],l['z'])for l in plans]==
            [(t,i,z)for t in ('cyan','amber')for i in range(1,9)for z in (-5.05,-8.09)],'both sides')
    require(len(plans)==32 and all(l['arrived'] and not l['contacts'] and l['attempts']==1 and
        (2.14<l['error']<2.15 if l['z']==-8.09 else l['error']<.15)for l in plans),'proxy')
    return dict(boothSteps=sum(l['t']for l in people),boothGapMm=round(1000*min(l['min']for l in people),4),
                boothLegs=len(legs),boothTicks=sum(l['ticks']for l in legs),
                northReached=sum(l['z']==-5.05 and l['error']<.5 for l in plans),
                southReached=sum(l['z']==-8.09 and l['error']<.5 for l in plans),
                legalCentres=data['cross'],fixtureChecks=len(data['press']))


def restored(raw,edition):
    original=json.loads(raw)
    for k in ('mapRevision','server'):
        raw=raw.replace(original[k].encode(),edition[k].encode(),1)
    return raw


def detail(folder,report):
    payload={name:gzip.decompress((folder/(name+'.json.gz')).read_bytes())
             for name in ['rooms','booth','guide']}
    for name in ('rooms','booth'):
        for phase,edition in report['packages'].items():
            digest=hashlib.sha256(restored(payload[name],edition)).hexdigest()
            require(digest==edition[name+'Sha256'],name+' stamp')
        require(restored(payload[name],report['packages']['after'])==payload[name],'candidate')
    guides=json.loads(payload['guide'])
    for phase in old.PHASES:
        for mode in ('keyboard','touch'):
            q=guides[phase][mode]
            require(q['input']==mode and not q['browserErrors'] and q['world']=='tokyo' and
                    q['stops']==['Fish counter','Indigo curtains','Soba kitchen'] and
                    all(q[k]for k in ['hiddenAndReopened','resumedFromFirstStop','reloadedCompleted',
                                      'replayed','restoredLegacyYerevanCheckpoint']),'guide')
            for (x,y,z),(tx,tz,r)in zip(q['feet'],[(37.85,-4.4,.64),(48.75,-1.52,.52),(48.75,-5.05,.56)],strict=True):
                require(y==0 and math.hypot(x-tx,z-tz)<r+.001,'walk stop')
    trials=json.loads(payload['rooms'])
    return dict(spawn=openings(trials),counter=physical(trials,json.loads(payload['booth'])),
                guidesSha256=hashlib.sha256(payload['guide']).hexdigest())


def seal(dest):
    cache=WORK/'checked'
    old.seal(cache)
    report=read(cache/'comparison.json')
    dest.mkdir(parents=True,exist_ok=True)
    guides={}
    for phase in old.PHASES:
        d=WORK/phase
        meta=report['packages'][phase]
        guides[phase]={mode:read(d/'guide'/suffix/'walk.json')
                       for mode,suffix in [('keyboard',''),('touch','portrait')]}
        for name in ('rooms','booth'):
            raw=(d/(name+'.json')).read_bytes()
            require(restored(raw,meta)==raw,'unexpected server or map')
            meta[name+'Sha256']=hashlib.sha256(raw).hexdigest()
            if phase=='after':
                (dest/(name+'.json.gz')).write_bytes(gzip.compress(raw,mtime=0))
    (dest/'guide.json.gz').write_bytes(gzip.compress(json.dumps(guides,separators=(',',':')).encode(),mtime=0))
    report['checks']=detail(dest,report)
    save(dest/'comparison.json',report)
    verify(dest)


def verify(dest):
    report=read(dest/'comparison.json')
    original=ARCHIVE/'goldfold/routes'
    payload={name:gzip.decompress((original/(name+'.json.gz')).read_bytes())
             for name in ('market','camera','courier')}
    payload['market']=restored(payload['market'],report['packages']['after'])
    require(old.analyze(payload,report['packages'])==report['matched'],'reference replay')
    require(detail(dest,report)==report['checks'],'new samples')
    print('PASS',report['checks']['counter'],report['checks']['spawn']['damage'])


if __name__=='__main__':
    op=sys.argv[1]
    if op in old.PHASES:
        pub=Path(sys.argv[2]).resolve()
        old.capture(op,pub,sys.argv[3])
        guide(op,sys.argv[3])
        booth(op,pub)
        native(op,pub)
    elif op=='spawn':
        native(sys.argv[2],Path(sys.argv[3]).resolve())
    elif op=='booth':
        booth(sys.argv[2],Path(sys.argv[3]).resolve())
    elif op=='seal':
        seal(Path(sys.argv[2]))
    elif op=='verify':
        verify(Path(sys.argv[2]))
    else:
        raise ValueError(op)
