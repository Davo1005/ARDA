"""Leafpress. Paired native visits and Salt Archive's private return-cell experiment."""
from pathlib import Path
import sys
import nightferry_routes as nf
import larkstamp_routes as lk
from nightferry_routes import QA,ROOT,ARCHIVE,unpack,read,save,digest,compact,require,run,wf,tw,ss

WORK=ROOT/'.local-check/leafpress-nav'
LEDGER=WORK/'sealed'
nf.WORK=ss.WORK=tw.WORK=WORK
nf.LEDGER=ss.LEDGER=tw.LEDGER=LEDGER
lk.WORK=WORK/'rose'
BASE=ARCHIVE/'nightferry/routes'
ROSE=ARCHIVE/'larkstamp/routes'

def rose(phase,pub):
    lk.capture(pub,phase,None)
    meta,data=lk.extract(lk.WORK/phase)
    require(meta['server']==tw.digest(pub/'PrismYard.Server.dll'),'Rosevault binding')
    require(data==unpack(ROSE/'rose.json.gz'),'station geometry or movement changed')
    lk.inspect(data)
    print('PASS both Rosevault gates and 120 corner controls',phase,meta)

def salt(phase,pub):
    LEDGER.mkdir(parents=True,exist_ok=True)
    ss.boundaries(pub)
    label='Nightferry' if phase=='before' else 'Leafpress'
    run(sys.executable,'-B',QA/'ParallaxArrivals/run.py',phase,pub,WORK,label,'--world','salt')
    for profile in ('shelf','wellmark_arrivals','drawell_rooms','single','early','approach'):
        ss.driver(profile,phase,pub)
    tw.impact(phase,pub)
    print('Salt remaining controls complete',phase)

def trial(pub):
    tmp=WORK/'trial'
    tmp.mkdir(parents=True,exist_ok=True)
    wf.WORK=WORK/'held'
    text=wf.steering().replace('class BotRoute','class TrialRoute')
    require('active=destination==null || destination==goal;' in text,'wrong held controller')
    insert='        entryCorner = null;\n        if (Cells.Count == 0 &&'
    require(text.count(insert)==1,'return hook')
    source=text.replace(insert,'        Probe.Return(mesh,position,Cells,busy,avoid);\n'+insert)
    heading='        var movementYaw = Math.Atan2(waypoint.X - bot.X, waypoint.Z - bot.Z);'
    require(source.count(heading)==1,'heading capture')
    source=source.replace(heading,'        Probe.Waypoint=waypoint;\n'+heading)
    file=tmp/'TrialRoute.cs'
    file.write_text(source,encoding='utf8')
    exe=tw.build(tmp,pub,[file,QA/'leafpress_routes.cs'])
    run('dotnet',exe,pub,tmp/'returns.json')
    save(tmp/'binding.json',dict(serverSha256=tw.digest(pub/'PrismYard.Server.dll'),
                                originalSha256=digest(text.encode()),instrumentedSha256=digest(source.encode())))

RULES=['original','adjacent','corridor']
CHECKS={
    'releasedAdjacent':(0,1),'releasedCorridor':(0,2),'previousPilot':(0,3),
    'heldAdjacent':(3,4),'heldCorridor':(3,5),
    'heldAdjacentVsReleased':(0,4),'heldCorridorVsReleased':(0,5),
    'deadlineOnly':(0,6),'afterExpiryAdjacent':(6,7),'afterExpiryCorridor':(6,8)
}

def moved(run):
    return any(q['probe']['applied'] for q in run['records'])

def stats(rows,indices):
    a,b=indices
    relevant=[q for q in rows if len(q['runs'])>b]
    pairs=[(q['runs'][a],q['runs'][b]) for q in relevant]
    def count(test):
        return sum(test(x,y) for x,y in pairs)
    return dict(pairs=len(pairs),applied=count(lambda x,y:moved(y)),
        slower=count(lambda x,y:x['ticks']<y['ticks']),
        faster=count(lambda x,y:x['ticks']>y['ticks']),
        moreHits=count(lambda x,y:len(x['hits'])<len(y['hits'])),
        fewerHits=count(lambda x,y:len(x['hits'])>len(y['hits'])),
        differentContacts=count(lambda x,y:x['hits']!=y['hits']),
        extraPlans=count(lambda x,y:len(x['plans'])<len(y['plans'])),
        differentPlans=count(lambda x,y:x['planHash']!=y['planHash']),
        differentTraces=count(lambda x,y:x['routeHash']!=y['routeHash']),
        worstLoss=max(y['ticks']-x['ticks'] for x,y in pairs),
        bestGain=max(x['ticks']-y['ticks'] for x,y in pairs))

def analyze(data):
    old=unpack(BASE/'exits.json.gz')
    require(data['west']['x']==20.8 and len(data['cases'])==len(old['data'])==640,'case coverage')
    fields=('ticks','plans','hits','adjusted','feet','departure')
    total=0
    for r,ref in zip(data['cases'],old['data'],strict=True):
        require(all(r[k]==ref[k] for k in ('hz','gaze','ms','gap')),'schedule mismatch')
        runs=r['runs']
        required=[(0,ref['roster'][0]),(3,ref['roster'][1])]
        if r['ms']==1900:
            required.append((6,ref['expired'][0]))
        require(len(runs)==3*len(required),'policies')
        for index,control in required:
            original=runs[index]
            require(all(original[k]==control[k] for k in fields),'Nightferry baseline mismatch')
            for mode,run_ in enumerate(runs[index:index+3]):
                total+=1
                require(run_['held']==(index==3) and run_['expire']==(index==6)
                        and run_['rule']==RULES[mode],'policy order')
                require(run_['arrived'] and (run_['feet']['x']-30.5)**2+(run_['feet']['z']+2.85)**2<.25,
                        'replacement goal')
                require(run_['departure']==control['departure'],'change before order')
                for attempt in run_['records']:
                    p=attempt['probe']
                    require(r['ms']*r['hz']//1000<=attempt['at']<(r['ms']+r['gap'])*r['hz']//1000,
                            'return order not active')
                    eligible=p['clear'] and p['sameRun'] and (mode==2 or mode==1 and p['n']==1)
                    require(p['applied']==eligible and p['selected']==(47720 if eligible else p['original']),
                            'unverified first cell')
                if not moved(run_):
                    require(all(run_[k]==original[k] for k in (*fields,'planHash','routeHash')),
                            'changed route without intervention')
    require(total==4032,'total returns')
    guards=data['guards']
    require(len(guards)==21 and sum(r['clear'] for r in guards)==15 and
            all(r['empty']==r['clear'] and not r['busy'] and not r['avoided'] for r in guards),'sweep guards')
    summary={k:stats(data['cases'],v) for k,v in CHECKS.items()}
    rates={str(hz):{k:stats([q for q in data['cases'] if q['hz']==hz],v) for k,v in CHECKS.items()}
           for hz in (20,60)}
    focus=[]
    for q in data['cases']:
        if q['hz']!=60 or q['gaze']!='east' or (q['ms'],q['gap']) not in (
                (1250,600),(1300,50),(1900,50),(1900,600)):
            continue
        samples=[]
        for i in ([0,1,3,4,5,6] if q['ms']==1900 else [0,3,4]):
            r=q['runs'][i]
            trace=next(t for t in data['traces'] if t['hz']==60 and t['ms']==q['ms']
                and t['gap']==q['gap'] and all(r[k]==t[k] for k in ('held','rule','expire')))
            require([c[0] for c in trace['cellsUsed']]==r['firstCells'],'wrong witness')
            restored=next((t for t in r['plans'] if t>=(q['ms']+q['gap'])*60//1000),None)
            frame=next((t for t in trace['frames'] if t['step']==restored),None)
            onReturn=next((t for t in trace['frames'] if t['step']==q['ms']*60//1000+1),None)
            steered=next((t for t in trace['frames'] if restored is not None and t['step']==restored+1),None)
            after=next((t for t in trace['frames'] if restored is not None and t['step']>restored
                        and t['wallContactSequence']>frame['wallContactSequence']),None) if frame else None
            blocked=next((t for t in trace['frames'] if restored is not None and
                          t['step']>restored and t['clear'] is False),None)
            if q['ms']==1300 and i==4:
                require(steered['clear'] and blocked['step']==109 and after['step']==114 and
                        blocked['aim']==steered['aim'] and r['plans']==[0,78,102,174],
                        'restored motion drift')
            samples.append(dict(index=i,ticks=r['ticks'],plans=r['plans'],hits=r['hits'],
                       firstCells=r['firstCells'],returnStep=onReturn,restoreFeet=frame,
                       firstStepTowardsShelf=steered,firstBlockedStep=blocked,firstSubsequentContact=after))
        focus.append(dict(ms=q['ms'],gap=q['gap'],outcomes=samples))
    require(len(focus)==4 and len(data['traces'])==60,'witness count')
    cooldown=[q for q in data['cases'] if q['ms']==1900]
    return dict(schedules=len(data['cases']),runs=total,guardChecks=len(guards),
                overview=summary,byRate=rates,cooldown={k:stats(cooldown,v) for k,v in CHECKS.items()},
                focus=focus)

def roseproof():
    pubs=[]
    hashes=[]
    for phase in ('before','after'):
        meta,body=lk.extract(lk.WORK/phase)
        pubs.append(meta)
        hashes.append(digest(compact(body)))
    return dict(publications=pubs,hashes=hashes,summary=lk.inspect(body))

def seal(dest):
    dest.mkdir(exist_ok=True,parents=True)
    results=read(WORK/'trial/returns.json')
    lk.packed(dest/'anchor.json.gz',results)
    binding=read(WORK/'trial/binding.json')
    report=dict(rose=roseproof(),binding=binding,summary=analyze(results),
                anchorSha256=tw.digest(dest/'anchor.json.gz'))
    ss.seal(WORK/'salt-proof')
    compare=read(LEDGER/'comparison.json')
    report['salt']=dict(publications=compare['publications'],fingerprints=compare['fingerprints'],
                        comparisons=nf.bindings(),samples=compare['samples'])
    save(dest/'comparison.json',report)
    verify(dest)

def verify(dest):
    report=read(dest/'comparison.json')
    require(tw.digest(dest/'anchor.json.gz')==report['anchorSha256'],'isolated QA archive')
    anchor=unpack(dest/'anchor.json.gz')
    prior=read(BASE/'comparison.json')
    require(report['binding']['originalSha256']==prior['trial']['trialSha256'] and
            anchor['mapRevision']==prior['routes']['publications'][1]['mapRevision'],'wrong previous controller')
    require(report['summary']==analyze(anchor),'anchor summary differs')
    original=unpack(ROSE/'rose.json.gz')
    rose=report['rose']
    require(rose['hashes']==[digest(compact(original))]*2 and rose['summary']==lk.inspect(original),
            'station approach or corner replay')
    require(rose['publications'][0]['server']==report['binding']['serverSha256'],'trial publication')
    salt=report['salt']
    require([p['serverSha256'] for p in salt['publications']]==[p['server'] for p in rose['publications']],
            'wrong paired builds')
    require(salt['comparisons']==prior['paired'] and salt['fingerprints']==prior['routes']['fingerprints']
            and salt['samples']==prior['routes']['samples'],'Salt controls')
    print('PASS Salt controls against all ten previous receipts.')
    print('PASS paired Rosevault results. All schedules replayed. Reject western entry on regressions.')

if __name__=='__main__':
    op=sys.argv[1]
    arg=Path(sys.argv[2]).resolve()
    if op in ('before','after'):
        salt(op,arg)
        rose(op,arg)
    elif op in ('salt','rose'):
        (salt if op=='salt' else rose)(sys.argv[3],arg)
    elif op=='trial':
        trial(arg)
    elif op=='seal':
        seal(arg)
    elif op=='verify':
        verify(arg)
    else:
        raise ValueError(op)
