"""Nightferry. Verify Salt against the established controls and isolate A1 exit state offline."""
from pathlib import Path
import sys
import wickflash_routes as wf
from wickflash_routes import QA, ROOT, ARCHIVE, digest, compact, read, save, require, run, unpack
import threadwell_routes as tw
import springseal_routes as ss

WORK=ROOT/'.local-check/nightferry-nav'
LEDGER=ss.LEDGER=tw.LEDGER=WORK/'sealed'
ss.WORK=tw.WORK=WORK
PREV=ARCHIVE/'wickflash/routes'
SALT=ARCHIVE/'threadwell/routes'

def native(phase,pub):
    LEDGER.mkdir(parents=True,exist_ok=True)
    ss.boundaries(pub)
    label='Wickflash' if phase=='before' else 'Nightferry'
    run(sys.executable,'-B',QA/'ParallaxArrivals/run.py',phase,pub,WORK,label,'--world','salt')
    for profile in ('shelf','wellmark_arrivals','drawell_rooms','single','early','approach'):
        ss.driver(profile,phase,pub)
    tw.impact(phase,pub)
    print('Native controls complete',phase)

def trial(pub):
    tmp=WORK/'exchange'
    tmp.mkdir(parents=True,exist_ok=True)
    wf.WORK=tmp/'held'
    route=tmp/'TrialRoute.cs'
    source=wf.steering().replace('class BotRoute','class TrialRoute')
    require('active=destination==null || destination==goal;' in source,'held variant not available')
    route.write_text(source,encoding='utf8')
    exe=tw.build(tmp,pub,[route,QA/'nightferry_routes.cs'])
    run('dotnet',exe,pub,tmp/'exits.json')
    save(tmp/'binding.json',dict(serverSha256=tw.digest(pub/'PrismYard.Server.dll'),trialSha256=digest(source.encode())))

MASKS=('control','feet','vz','feetVz','vx','feetVx','vxVz','all','feetNoLatch')
REFERENCE=('shelf','reopening','salt-returns','salt-openings','single','poses','exclusions','early','approach','impact')

def payload(data):
    # The race carries a second copy of the map revision.
    keys={'release','revision','mapRevision','serverSha256'}
    result={k:v for k,v in data.items() if k not in keys}
    if 'race' in result:
        result['race']={k:v for k,v in data['race'].items() if k not in keys}
    return digest(compact(result))

def bindings():
    pubs=read(LEDGER/'comparison.json')['publications']
    hashes={}
    for name in REFERENCE:
        controls=[]
        for phase,pub in zip(('before','after'),pubs,strict=True):
            d=read(LEDGER/f'{phase}-{name}.json')
            require(d['serverSha256']==pub['serverSha256'] and
                    d.get('mapRevision',d.get('revision'))==pub['mapRevision'],'build '+name)
            if name=='salt-openings':
                require(d['release']==pub['release'] and d['race']['mapRevision']==pub['mapRevision'],'nested race')
            controls.append(payload(d))
        hashes[name]=controls
    return hashes

def verify_routes(report):
    refs=read(SALT/'comparison.json')
    routes=report['routes']
    require(routes['fingerprints']==refs['fingerprints'],'movement across publications')
    for name in REFERENCE:
        old=SALT/(name+'.json')
        reference=payload(unpack(old if old.is_file() else old.with_suffix('.json.gz')))
        require(report['paired'][name]==[reference,reference],'legacy movement or shot '+name)
    require(ss.analytics(SALT)==report['access'],'walk or shelf')
    require(report['trial']['serverSha256']==routes['publications'][0]['serverSha256'],'pilot assembly')
    print('PASS both publications, Salt Archive routes, 256 shelf legs, 98 patrol legs, 48 rays and room receipts.')

def exchange(r,flip):
    # Omit the old plan history. In the 1,900 ms control the new request
    # may still be waiting for the controller's existing cooldown.
    return (r['ticks'],r['feet'],r['recovery'],[v for v in r['hits'] if v>flip],
            [v for v in r['plans'] if v>=flip])

def analyze(samples):
    prior=unpack(PREV/'late.json.gz')
    controls={(r['hz'],r['gaze'],r['lifetime'],r['gap'],r['enabled']):r for r in prior}
    rows=samples['data']
    require(len(rows)==640 and len(controls)==1280,'schedule count')
    cases=set()
    changes=[]
    deadlines=[]
    for case in rows:
        key=case['hz'],case['gaze'],case['ms'],case['gap']
        require(key not in cases and len(case['roster'])==18,'duplicate or missing schedule')
        cases.add(key)
        if case['ms']==1900:
            a,b=case['roster'][:2]
            c,d=case['expired']
            f=case['ms']*case['hz']//1000
            require(c['departure']==a['departure'] and d['departure']==b['departure'] and
                f in c['plans'] and f in d['plans'],'expiry control')
            deadlines.append((a,b,c,d,f))
        else:
            require(case['expired'] is None,'extra expiry')
        for side in (0,1):
            old=controls[key+(bool(side),)]
            runs=case['roster'][side::2]
            host=runs[0]
            donor=case['roster'][1-side]
            require(all(host[k]==old[k] for k in ('ticks','hits','adjusted','plans','feet')),'original departure replay')
            flip=old['requested'][1]
            require((flip not in old['plans'])==(not side and key[2]==1900),'changed cooldown window')
            for mask,r in enumerate(runs):
                require(r['mask']==mask and r['held']==bool(side),'crossover order')
                for prop,bit in [('x',1),('z',1),('vx',4),('vz',2),('touch',1)]:
                    move=(mask&bit)!=0 or (mask==8 and prop in ('x','z'))
                    require(r['departure'][prop]==(donor if move else host)['departure'][prop],'swap isolation')
                require((r['feet']['x']-30.5)**2+(r['feet']['z']+2.85)**2<.25,'missed target')
            changes.append((runs,donor,flip))
    counts={}
    for side in (0,1):
        records=changes[side::2]
        trials=[(r,b) for r,b,f in records]
        timing=[(runs,b) for runs,b in trials if runs[0]['ticks']!=b['ticks']]
        label='heldIntoReleased' if not side else 'releasedIntoHeld'
        counts[label]=dict(comparisons=len(trials),originalTickDifferences=len(timing),masks={})
        for i,name in enumerate(MASKS):
            counts[label]['masks'][name]=dict(
                donorMatch=sum(exchange(r[i],f)==exchange(b,f) for r,b,f in records),
                donorMatchOnTime=sum(exchange(r[i],f)==exchange(b,f) for r,b,f in records
                    if f in r[0]['plans'] and f in b['plans']),
                donorTicks=sum(r[i]['ticks']==b['ticks'] for r,b in timing),
                retainedTicks=sum(r[i]['ticks']==r[0]['ticks'] for r,b in timing),
                changedPlans=sum(r[i]['plans']!=r[0]['plans'] for r,b in trials),
                changedHits=sum(r[i]['hits']!=r[0]['hits'] for r,b in trials))
    focus=[]
    for row in rows:
        if row['gaze']!='east' or (row['ms'],row['gap']) not in ((1300,50),(1250,600)):
            continue
        runs=row['roster']
        focus.append(dict(hz=row['hz'],lifetime=row['ms'],gap=row['gap'],
           released=runs[0]['departure'],held=runs[1]['departure'],
           plans=[runs[0]['plans'],runs[1]['plans']],
           ticks={name:[runs[2*i]['ticks'],runs[2*i+1]['ticks']] for i,name in enumerate(MASKS)}))
    require(len(focus)==4 and len(samples['detail'])==72,'focus trace count')
    for label,row in counts.items():
        require(row['masks']['all']['donorMatchOnTime']==576 and
                row['masks']['all']['donorMatch']==576,'full departure exchange '+label)
    require(len(samples['probes'])==21,'anchor samples')
    for probe in samples['probes']:
        x,z=probe['p']['x'],probe['p']['z']
        allowed=x==21.175 or z>4.8
        require(probe['legal']==allowed and probe['canReachEast']==(z>4.8),'anchor sweep')
        require(probe['cell']==(None if not allowed else 47721 if z>4.8 else 47720),'first anchor')
    for record in focus:
        linked=[d for d in samples['detail'] if d['hz']==record['hz'] and
                d['ms']==record['lifetime'] and d['gap']==record['gap'] and d['mask']==0]
        require(len(linked)==2 and [d['held'] for d in linked]==[False,True],'witness pairing')
        summaries=[[dict(tick=e['at'],first=e['cells'][0],length=len(e['cells']))
                    for e in d['events'] if e['action']=='plan'] for d in linked]
        require([[p['tick'] for p in row] for row in summaries]==record['plans'],'plan order')
        if record['hz']==60:
            require([s[1]['first'] for s in summaries]==[47720,47721],'cell change')
            require(record['ticks']['control']==([442,576] if record['gap']==50 else [537,699]),
                    'paired arrival times')
        record['paths']=summaries
    require(len(deadlines)==64,'deadline controls')
    timing=dict(pairs=len(deadlines),differentArrival=sum(a['ticks']!=c['ticks'] for a,b,c,d,f in deadlines),
                heldStateMatch=sum(exchange(b,f)==exchange(d,f) for a,b,c,d,f in deadlines),
                heldFeetTimeMatch=sum(b['ticks']==d['ticks'] for a,b,c,d,f in deadlines))
    require(timing['heldStateMatch']==64,'expiry plus transfer did not reproduce donor')
    return dict(schedules=len(rows),runs=len(rows)*18,counts=counts,examples=focus,expiry=timing,
                cornerProbes=samples['probes'])

def seal(dest):
    dest.mkdir(parents=True,exist_ok=True)
    ss.seal(WORK/'full-comparison')
    samples=read(WORK/'exchange/exits.json')
    binding=read(WORK/'exchange/binding.json')
    routes=read(LEDGER/'comparison.json')
    require(samples['mapRevision']==routes['publications'][0]['mapRevision'],'pilot revision')
    wf.lk.packed(dest/'exits.json.gz',samples)
    report=dict(trial=binding,routes=routes,paired=bindings(),access=ss.analytics(WORK/'full-comparison'),
               exchange=analyze(samples),traceSha256=tw.digest(dest/'exits.json.gz'))
    save(dest/'comparison.json',report)
    verify(dest)

def verify(dest):
    report=read(dest/'comparison.json')
    verify_routes(report)
    require(tw.digest(dest/'exits.json.gz')==report['traceSha256'],'exit trace')
    require(analyze(unpack(dest/'exits.json.gz'))==report['exchange'],'matched states')
    print('PASS 640 delayed cases, 11,520 departures, 128 deadline controls and 21 anchor probes.')

if __name__=='__main__':
    op=sys.argv[1]
    arg=Path(sys.argv[2]).resolve()
    if op in ('before','after'):
        native(op,arg)
    elif op=='trial':
        trial(arg)
    elif op=='seal':
        seal(arg)
    elif op=='verify':
        verify(arg)
    else:
        raise ValueError(op)
