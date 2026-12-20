"""Private A6 timing study. Retain the Sealcut catch-up trigger and compare release conditions."""
from argparse import ArgumentParser
from pathlib import Path
from math import ceil
from statistics import median
import hashlib
import json
import os

import sealcut_salt as previous
from sealcut_salt import QA,ORDERS,bench,brake,prior,reed,spans,zipped

HERE=bench.ARCHIVE/'quilltip/salt'
RULES=('ratio','bounded','clear','room')
PRIOR=('pairs','all','edge','single','idle')
NEW=('early','stress')


def build(pub,work):
    previous.build(pub,work)
    source=(QA/'sealcut_salt.cs').read_text()
    source=bench.replace(source,'va>2 || vb<4','2*va>vb || vb<4')
    source=source[:source.index('        bool hold=rule switch')]+'''
        double along=(a.X-b.X)*ux+(a.Z-b.Z)*uz;
        bool hold=ExitTest.Hold(rule,elapsed-Start,offset,along);
'''+source[source.index('        if (trace)'):]
    source=bench.replace(source,'offset,hold?1:0','offset,hold?1:0,along')
    (work/'Exit.cs').write_bytes(source.encode())
    s=(work/'Follow.cs').read_text()
    def swap(a,b):
        nonlocal s
        s=bench.replace(s,a,b)
    swap('SEALCUT_MODE','QUILLTIP_MODE')
    swap(json.dumps(previous.RULES),json.dumps(RULES))
    swap('Enumerable.Range(2500,301)','Enumerable.Range(mode=="early"?1600:mode=="edge"?2500:1700,mode=="early"?201:mode=="edge"?301:1101)')
    s=s[:s.index('            bool extra=')]+'''
            bool extra=mode=="all" || mode=="edge" || mode=="early";
            bool focus=mode=="focus", idle=mode=="idle", single=mode=="single";
            bool stress=mode=="stress";
            int key=stress ? (o.StartMs==1700?0:-1)
                : (single || idle) ? (o.StartMs switch {2628=>3,2734=>1,2750=>1,_=>-1})
                : (o.StartMs switch {1700 when focus || timing=>0,2628=>3,2640=>54,2734=>1,2750=>1,2800=>0,_=>-1});
            if (!extra && key!=o.BurstMs.FirstOrDefault()) continue;
            int[][] templates=stress?[[1,100],[100,1],[33,75],[75,33],[75,100],[100,75]]
                :single?[[1,0],[33,0],[75,0],[100,0]]
                :idle?[[75,100]]
                :extra?[[1,100]]
                :(focus || timing)?(o.StartMs==1700?[[0,0]]:[[75,100],[100,75]])
                :[[1,100],[100,1],[33,75],[75,33],[75,100],[100,75]];
            int first=extra?0:stress?330:idle?405:single?398:(focus || timing)?(o.StartMs==1700?0:o.StartMs==2640?398:405):398;
            int last=extra?0:stress?366:single?425:(focus || timing || idle)?first:409;
            for(int target=first;target<=last;++target)
            foreach(var pair in templates)
            for(int holder=idle?1:0;holder<=(idle?2:0);++holder)
            for(int repetition=0;repetition<(timing?24:1);++repetition)
'''+s[s.index('            foreach (bool allyFirst'):]
    swap('var results=new List<object>();','int change=pair[0],second=pair[1]; var results=new List<object>();')
    swap('if (!extra) { if (i==target) dt=change*3; else if (i==target+1) dt=second*3; }',
         'if (target>0) { if (i==target) dt=change*3; else if (second>0 && i==target+1) dt=second*3; }')
    swap('var follower=new CatchUp();','int held=0,still=0; var follower=new CatchUp();')
    swap('if (watch && rule!="native" && brake==0','''if (idle && i>=392 && i<415)
                        {
                            Player stopped=holder==1?a:b;
                            stopped.SetInput(0,0,stopped.Yaw);
                            held++;
                            if (stopped.WalkVelocity==(0d,0d)) still++;
                        }
                        if (watch && rule!="native" && brake==0''')
    swap('(!extra && rule=="half" && elapsed>=start)','((mode=="early" || stress) && rule=="ratio" && elapsed>=start)')
    swap('rule,allyDone,finish','rule,held,still,allyDone,finish')
    swap('order=o,allyFirst,target','order=o,holder,allyFirst,target')
    swap('o.AllySlot==5 && o.StartMs>=2500 && finish==0',
         'o.AllySlot==5 && (o.StartMs>=2500 || follower.Brake!=0) && finish==0')
    (work/'Test.cs').write_bytes(s.encode())
    exe=bench.original.tw.build(work,pub,[work/'TrialRoute.cs',work/'Replay.cs',QA/'undertow_forecast.cs',
        work/'Schedules.cs',work/'Separation.cs',work/'Gap.cs',QA/'goldtrace_salt.cs',QA/'sealwake_salt.cs',
        work/'Test.cs',QA/'loomshade_salt.cs',work/'Half.cs',work/'Exit.cs',QA/'quilltip_salt.cs'])
    (work/'exe.txt').write_text(str(exe))


def capture(pub,work,mode):
    pub,work=pub.resolve(),work.resolve()
    if mode=='focus':
        build(pub,work)
    assert (work/'server.sha256').read_text()==hashlib.sha256((pub/'PrismYard.Server.dll').read_bytes()).hexdigest()
    os.environ['QUILLTIP_MODE']=mode
    bench.original.run('dotnet',(work/'exe.txt').read_text(),pub,work/(mode+'.json'),'wide')


def crossing_only(pub,work):
    # Match each new departure and clock against the earlier crossing rule
    # without the follower brake. No replay input enters the decision.
    pub,work=pub.resolve(),work.resolve()
    folder=work/'base'
    folder.mkdir(exist_ok=True)
    s=bench.replace((work/'Test.cs').read_text(),json.dumps(RULES),'["half"]')
    s=bench.replace(s,'&& rule=="ratio" &&','&& rule=="half" &&')
    (folder/'Cross.cs').write_bytes(s.encode())
    exe=bench.original.tw.build(folder,pub,[work/'TrialRoute.cs',work/'Replay.cs',QA/'undertow_forecast.cs',
        work/'Schedules.cs',work/'Separation.cs',work/'Gap.cs',QA/'goldtrace_salt.cs',QA/'sealwake_salt.cs',
        folder/'Cross.cs',QA/'loomshade_salt.cs',work/'Half.cs',work/'Exit.cs',QA/'quilltip_salt.cs'])
    for mode in NEW:
        os.environ['QUILLTIP_MODE']=mode
        bench.original.run('dotnet',exe,pub,folder/(mode+'.json'),'wide')


def restore(mode):
    if mode=='pairs':
        return bench.load(reed.HERE/'half.json.gz')['rows']
    if mode=='idle':
        return [None]*12
    def earlier(k):
        data=bench.load(brake.HERE/(k+'.json.gz'))['rows']
        for idx,changes in bench.load(reed.HERE/'changes.json.gz')[k]:
            data[idx]['results'][2:]=changes
        return data
    if mode!='single':
        return earlier('schedules' if mode=='all' else 'extra')
    rows=earlier('stress')+earlier('extended')
    return sorted(rows,key=lambda r:(r['order']['startMs'],r['target'],r['change'],r['allyFirst']))


def compare(row,prior_visit=None,old=None,base=None,plain=None):
    o=row['order']
    current=row['results']
    reference=current[0]
    assert [r['rule'] for r in current]==list(RULES)
    if prior_visit:
        assert prior_visit['order']==o and row['allyFirst']==prior_visit['allyFirst']
        assert prior_visit['target']==row['target'] and prior_visit['change']==row['change']
        prior_trigger=prior_visit.get('ratio',prior_visit['results'][1])
        for key in ('minGap','calls','scans','brake','resume','finish','allyDone','follower'):
            assert reference[key]==prior_trigger[key],(o,key)
        for key in ('bookings','hits','allyHits','plans','allyPlans','steps','end','thirds'):
            assert reference[key]==prior_visit['results'][0][key]
        prev=previous.record(prior_visit,old,base)
        half=prev['half']
        if base:
            prefix=base['probes'][0]['windows']
        elif old:
            prefix=brake.readings(old['results'][0]['windows'])
        else:
            prefix=brake.readings(prior_visit['results'][0]['windows'])
    else:
        assert plain['order']==o and plain['allyFirst']==row['allyFirst']
        assert plain['target']==row['target'] and plain['change']==row['change'] and plain['second']==row['second']
        old_run=plain['results'][0]
        for field in ('bookings','plans','allyPlans','hits','allyHits'):
            assert old_run[field]==reference[field]
        prefix=brake.readings(old_run['windows'])
        intervals=spans(prefix)
        half=dict(a1=old_run['thirds']/3,crossing=old_run['brake'],ms=sum(b-a for a,b in intervals),minimum=min([old_run['minGap']]+[q['min'] for q in prefix]),
                  ally=old_run['finish']/3 or None)
    active=reference['follower']['brake']
    result=dict(start=o['startMs'],burst=o['burstMs'],target=row['target'],first=row['change'],second=row['second'],
                half=half,brake=active,a1ArrivalMs=reference['thirds']/3,
                hits=reference['hits'],allyHits=reference['allyHits'])
    for r in current:
        f=r['follower']
        name=r['rule']
        assert f['brake']==active and f['start']==reference['follower']['start']
        assert r['calls']==reference['calls'] and r['scans']==reference['scans']
        if not active:
            assert r['minGap']==reference['minGap']
            result[name]=dict(ally=r['finish']/3 or None,wait=0,ms=half['ms'],minimum=half['minimum'],resume=0)
            continue
        assert r['finish'] and half['ally'] and r['brake']==0
        wins=brake.readings(r['windows'])
        if r is reference and plain:
            windows=wins
        else:
            assert r['checks']==reference['steps']-active+1
            windows=[q for q in prefix if q['step']<active]+wins
        after=[q for q in windows if q['elapsed']>=8400]
        periods=spans(after)
        nearest=min(after,key=lambda x:x['min'],default=None)
        minima=min([r['minGap']]+[q['min'] for q in after])
        assert bool(periods)==(minima<.9)
        # The input is chosen at step start, before the duration of that
        # step affects the player. Reconstruct exact elapsed thirds of ms.
        wait=(f['resume']-active)*50
        for step,dt in ((row['target'],row['change']),(row['target']+1,row['second'])):
            if active<=step<f['resume'] and dt:
                wait+=3*dt-50
        result[name]=dict(ally=r['finish']/3,wait=wait/3,ms=sum(b-a for a,b in periods),spans=periods,
                    minimum=minima,resume=f['resume'],atMs=(nearest['elapsed']/3+nearest['atMs']) if nearest else None,
                    resumeMs=(f['start']+wait)/3)
        assert 250<=wait/3<=(700 if name=='clear' else 500 if name!='ratio' else 350)
    if prior_visit and active:
        assert abs(result['ratio']['ms']-prev['ratio']['ms'])<1e-7
    return result


def totals(rows):
    active=[r for r in rows if r['brake']]
    out=dict(count=len(rows),braked=len(active),falseStops=sum(z['half']['ms']==0 for z in active),
             earlierA1VsCrossing=sum(r['a1ArrivalMs']<r['half'].get('a1',r['a1ArrivalMs']) for r in rows),
             laterA1VsCrossing=sum(r['a1ArrivalMs']>r['half'].get('a1',r['a1ArrivalMs']) for r in rows),
             hits=sum(len(z['hits']) for z in rows),allyHits=sum(len(z['allyHits']) for z in rows))
    for key in RULES:
        delayed=[r[key]['ally']-r['ratio']['ally'] for r in active]
        waits=[r[key]['wait'] for r in active]
        out[key]=dict(close=sum(r[key]['ms']>0 for r in rows),totalMs=sum(r[key]['ms'] for r in rows),
             activeMisses=sum(r[key]['ms']>0 for r in active),minGap=min(r[key]['minimum'] for r in rows),
             minActive=min((r[key]['minimum'] for r in active),default=None),
             cleared=sum(bool(r['ratio']['ms']) and not r[key]['ms'] for r in active),
             newOverlap=sum(not r['ratio']['ms'] and bool(r[key]['ms']) for r in active),
             longer=sum(r[key]['ms']>r['ratio']['ms']+1e-7 for r in active),
             waitMedian=median(waits) if active else None,maxWait=max(waits,default=0),
             later=sum(v>0 for v in delayed),earlier=sum(v<0 for v in delayed),
             maxDelay=max(delayed,default=0),extraMs=sum(delayed))
    return out

def anticipate(pub,work):
    pub,work=pub.resolve(),work.resolve()
    directory=work/'ahead'
    directory.mkdir(exist_ok=True)
    src=bench.replace((work/'Exit.cs').read_text(),'if (Brake==0 && Closing(a,b,shared))',
        'if (Brake==0 && (Closing(a,b,shared) || Soon.Closing(a,b,shared,world,ref ux,ref uz)))')
    (directory/'Start.cs').write_bytes(src.encode())
    s=bench.replace((work/'Test.cs').read_text(),json.dumps(RULES),'["clear"]')
    s=bench.replace(s,'var results=new List<object>();',
        'focus=stress && target==333 && change==100 && second==1; var results=new List<object>();')
    (directory/'Look.cs').write_bytes(s.encode())
    exe=bench.original.tw.build(directory,pub,[work/'TrialRoute.cs',work/'Replay.cs',QA/'undertow_forecast.cs',
        work/'Schedules.cs',work/'Separation.cs',work/'Gap.cs',QA/'goldtrace_salt.cs',QA/'sealwake_salt.cs',
        directory/'Look.cs',QA/'loomshade_salt.cs',work/'Half.cs',directory/'Start.cs',
        QA/'quilltip_salt.cs',QA/'quilltip_salt_start.cs'])
    for mode in ('stress','pairs','idle','single','early','all','edge'):
        os.environ['QUILLTIP_MODE']=mode
        bench.original.run('dotnet',exe,pub,directory/(mode+'.json'),'wide')


def collect(work):
    result={}
    for mode in PRIOR+NEW:
        current=previous.pack(bench.load(work/(mode+'.json')))
        if mode in NEW:
            current['crossing']=previous.pack(bench.load(work/'base'/(mode+'.json')))['rows']
        result[mode]=current
    return result


def ident(r):
    return r['order']['startMs'],tuple(r['order']['burstMs']),r['target'],r['change'],r['second'],r['allyFirst']


def timing(cost,profile,focus):
    assert cost['mask']==profile['mask'] and cost['mask'] and not cost['mask']&(cost['mask']-1)
    report=dict(affinity=cost['mask'])
    source={ident(row):row for row in focus['rows']}
    assert len(source)==22
    for label in ('all','case1700'):
        whole={n:[] for n in RULES}
        release={n:[] for n in RULES}
        for experiment,measure in ((cost,False),(profile,True)):
            seen={}
            for row in experiment['rows']:
                k=ident(row)
                n=seen.get(k,0)
                seen[k]=n+1
                for i,r in enumerate(row['results']):
                    index=(n+i)%4
                    old=source[k]['results'][index]
                    assert all(old[key]==r[key] for key in ('steps','rule','brake','resume','calls','probes','scans'))
                    assert all(r['follower'][key]==v for key,v in old['follower'].items() if key!='journal')
                    if n<4 or (label=='case1700' and k[0]!=1700):
                        continue
                    if measure:
                        release[r['rule']].append((r['ticks']*1e6/experiment['frequency'],r['allocated']))
                    else:
                        whole[r['rule']].append((r['span']/10,r['bytes']))
            assert len(seen)==22 and set(seen.values())=={24}
        def metrics(values):
            assert len(values)==(440 if label=='all' else 40)
            return dict(count=len(values),medianUs=median(t for t,b in values),
                        p95Us=sorted(t for t,b in values)[ceil(.95*len(values))-1],
                        medianBytes=median(b for t,b in values))
        report[label]={name:dict(trip=metrics(whole[name]),checks=metrics(release[name]),
                       deltaUs=median(a[0]-b[0] for a,b in zip(whole[name],whole['ratio']))) for name in RULES}
    return report


def profile(row):
    summary={}
    for r in row['results']:
        assert r['steps']==r['samples']['endChecks']==len(r['tape'])-1
        windows=r['samples']['windows']
        nearest=min(windows,key=lambda q:q['min'],default=None)
        journal=r['follower']['journal']
        if journal:
            assert journal[0][0]==r['follower']['brake'] and journal[-1][0]==r['follower']['resume']
        summary[r['rule']]=dict(allyArrivalMs=r['finish']/3,arrivalMs=r['thirds']/3,spans=spans(windows),
               minimum=min([r['minGap']]+[q['min'] for q in windows]),step=nearest['step'] if nearest else None,
               atMs=nearest['elapsed']/3+nearest['atMs'] if nearest else None,
               command=journal[0] if journal else None,release=journal[-1] if journal else None)
    return summary


def analyze(groups,focus,cost,profiled):
    rev=focus['mapRevision']
    assert all(d['mapRevision']==rev for d in [*groups.values(),cost,profiled])
    case=[r for r in focus['rows'] if r['order']['startMs']==1700]
    assert len(case)==2 and case[0]['results']==case[1]['results']
    detail=profile(case[0])
    old=bench.load(previous.HERE/'residual.json.gz')['rows'][0]['results'][1]
    assert case[0]['results'][0]['tape']==old['tape']
    assert detail['ratio']['step']==366 and detail['ratio']['release'][0]==353
    assert detail['room']['release'][0]==362 and detail['clear']['release'][0]==374
    out=dict(server=groups['all']['server'],mapRevision=rev,focus=detail,
             timing=timing(cost,profiled,focus))
    for order in ORDERS:
        out[order]={}
    past=prior.previous.archive()
    for tag in PRIOR+NEW:
        total=dict(all=2735,edge=1505,pairs=360,single=336,idle=6,early=1005,stress=222)[tag]
        current=groups[tag]['rows']
        assert len(current)==total*2
        if tag in PRIOR:
            history=bench.load(previous.HERE/(tag+'.json.gz'))['rows']
            original=restore(tag)
            assert len(history)==len(original)==len(current)
        else:
            base=groups[tag]['crossing']
            assert len(base)==len(current)
        for i,name in enumerate(ORDERS):
            rows=[]
            refs=prior.previous.references(past,name) if tag=='all' else None
            for j in range(i,len(current),2):
                data=current[j]
                assert data['allyFirst']==bool(i)
                if tag in PRIOR:
                    v=compare(data,history[j],original[j],refs[j//2][0] if refs else None)
                else:
                    v=compare(data,plain=base[j])
                if tag=='idle':
                    assert data['results'][0]['still']>=17
                    assert not v['brake'] or v['brake']>414
                rows.append(v)
            summary=totals(rows)
            out[name][tag]=summary
            if tag=='stress':
                assert [(r['target'],r['first'],r['second']) for r in rows]==[
                    (s,a,b) for s in range(330,367) for a,b in reed.STEPS]
                for policy in RULES:
                    failures=[r for r in rows if r['brake'] and r[policy]['ms']]
                    summary[policy]['duringHold']=sum(r[policy]['atMs']<r[policy]['resumeMs'] for r in failures)
                out[name]['remaining']=min((r for r in rows if r['brake']),key=lambda r:r['clear']['minimum'])
                out[name]['turn']=min((r for r in rows if r['brake'] and not r['clear']['ms']),
                                     key=lambda r:r['bounded']['minimum'])
            if tag=='early':
                assert [r['start'] for r in rows]==[x for x in range(1600,1801) for _ in range(5)]
            if tag=='all':
                out[name]['simultaneous']=totals([r for r in rows if r['start']==2800])
            if tag=='pairs':
                out[name]['crossing']=totals([r for r in rows if r['start'] in (2640,2750)])
    return out

EXTRAS=('focus','timing','profile')


def seal(work,out):
    out.mkdir(exist_ok=True,parents=True)
    groups=collect(work)
    groups['all']['server']=(work/'server.sha256').read_text()
    extra=[bench.load(work/(n+'.json')) for n in EXTRAS]
    report=analyze(groups,*extra)
    for k,data in [*groups.items(),*zip(EXTRAS,extra)]:
        zipped(out/(k+'.json.gz'),data)
    (out/'comparison.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('action',choices=('capture','timing','seal','verify'))
    p.add_argument('paths',type=Path,nargs='*')
    p.add_argument('--out',type=Path,default=HERE)
    args=p.parse_args()
    if not __debug__:
        p.error('Enable assertions')
    if args.action=='capture':
        for mode in ('focus',*PRIOR,*NEW):
            capture(*args.paths,mode)
        crossing_only(*args.paths)
        anticipate(*args.paths)
    elif args.action=='timing':
        for mode in ('timing','profile'):
            capture(*args.paths,mode)
    elif args.action=='seal':
        seal(*args.paths,args.out)
    else:
        def read(k):
            return bench.load(args.out/(k+'.json.gz'))
        report=analyze({k:read(k) for k in PRIOR+NEW},*(read(k) for k in EXTRAS))
        assert report==bench.load(args.out/'comparison.json')
        print('Verified both orders of all prior releases, 1,005 early departures and 222 release perturbations.')
