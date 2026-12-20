"""Reedwax private replay of unequal consecutive Salt Archive step lengths."""
from argparse import ArgumentParser
from pathlib import Path
from statistics import median
from math import ceil
import json
import os
import hashlib

import loomshade_brake as brake
from loomshade_brake import QA,ORDERS,bench,zipped,prior,spans,RULES

HERE=bench.ARCHIVE/'reedwax/salt'
BURSTS={2628:3,2640:54,2734:1,2750:1,2800:0}
STEPS=[(1,100),(100,1),(33,75),(75,33),(75,100),(100,75)]
FILES=('pairs','focus','timing','profile','miss','half','changes','confirmed')


def build(pub,work):
    # First compile the exact private Loomshade branches. Only the replay
    # clock, recorder, and profiling scaffolding below are different.
    brake.build(pub,work,stress=True)
    source=(work/'BrakeDriver.cs').read_text()
    def swap(a,b):
        nonlocal source
        source=bench.replace(source,a,b)
    swap('Environment.GetEnvironmentVariable("LOOMSHADE_MODE")',
         'Environment.GetEnvironmentVariable("REEDWAX_MODE")')
    swap('bool timing=mode=="time";','bool profile=mode=="profile"; bool timing=profile || mode=="timing";')
    start=source.index('            bool focus=')
    end=source.index('            foreach (bool allyFirst',start)
    cases=', '.join(f'{d}=>{t}' for d,t in BURSTS.items())
    steps=','.join(f'({a},{b})' for a,b in STEPS)
    source=source[:start]+f'''
            if ((o.StartMs switch {{ {cases}, _=>-1 }})!=o.BurstMs.FirstOrDefault()) continue;
            bool focus=mode=="focus";
            for(int target=timing || focus?403:398;target<=(timing || focus?403:409);++target)
            foreach(var (change,second) in new[]{{{steps}}})
            for(int repetition=0;repetition<(timing?24:1);++repetition)
            if ((!timing && !focus) || ((change==75 && second==100) || (change==100 && second==75)))
'''+source[end:]
    swap('if (i==target) dt=change*3;','if (i==target) dt=change*3; else if (i==target+1) dt=second*3;')
    swap('target,change,results','target,change,second,results')
    swap('bool early=false;', 'bool early=false; long ticks=0,allocated=0; int attempts=0;')
    swap('forecast=Brake.Check(phase,a,b,world,points,rule=="urgent",ref scans);',
        '''long at=0,used=0;
                                if (profile) { used=GC.GetAllocatedBytesForCurrentThread(); at=Stopwatch.GetTimestamp(); }
                                forecast=Brake.Check(phase,a,b,world,points,rule=="urgent",ref scans);
                                if (profile)
                                {
                                    ticks+=Stopwatch.GetTimestamp()-at;
                                    allocated+=GC.GetAllocatedBytesForCurrentThread()-used;
                                    ++attempts;
                                }''')
    swap('bytes,brake,calls,phase.Probes,resume','bytes,brake,calls,phase.Probes,resume,scans,early,attempts,ticks,allocated')
    swap('rows=all,mask','rows=all,mask,frequency=Stopwatch.Frequency')
    # A1 arrival is the common cutoff for every case. The baseline has a
    # separate completion tail for some focus cases only.
    swap('if (focus && finish==0)','if (mode=="tail" && finish==0)')
    (work/'PairDriver.cs').write_bytes(source.encode())
    _compile(pub,work)


def _compile(pub,work):
    executable=bench.original.tw.build(work,pub,[work/'TrialRoute.cs',work/'Replay.cs',QA/'undertow_forecast.cs',
        work/'Schedules.cs',work/'Separation.cs',work/'Gap.cs',QA/'goldtrace_salt.cs',QA/'sealwake_salt.cs',
        work/'PairDriver.cs',QA/'loomshade_salt.cs',QA/'loomshade_brake.cs'])
    (work/'exe.txt').write_text(str(executable))


def capture(pub,work,mode):
    pub,work=pub.resolve(),work.resolve()
    if mode in ('all','edge','stress','extended'):
        return brake.capture(pub,work,mode)
    work=work/'paired'
    if mode=='pairs':
        build(pub,work)
    os.environ['REEDWAX_MODE']=mode
    assert hashlib.sha256((pub/'PrismYard.Server.dll').read_bytes()).hexdigest()==(work/'server.sha256').read_text()
    bench.original.run('dotnet',(work/'exe.txt').read_text(),pub,work/(mode+'.json'),'wide')


def wider_controls(pub,root):
    pub=pub.resolve()
    for name,modes in [('',('all','edge')),('stress',('stress',)),('extended',('extended',))]:
        work=root.resolve()/name
        source=(QA/'loomshade_brake.cs').read_text()
        (work/'Half.cs').write_bytes(bench.replace(source,'if (gap>Arena.PlayerRadius)','if (gap>.500)').encode())
        exe=bench.original.tw.build(work,pub,[work/'TrialRoute.cs',work/'Replay.cs',QA/'undertow_forecast.cs',
            work/'Schedules.cs',work/'Separation.cs',work/'Gap.cs',QA/'goldtrace_salt.cs',QA/'sealwake_salt.cs',
            work/'BrakeDriver.cs',QA/'loomshade_salt.cs',work/'Half.cs'])
        for mode in modes:
            os.environ['LOOMSHADE_MODE']='focus' if name else mode
            bench.original.run('dotnet',exe,pub,work/('wide-'+mode+'.json'),'wide')


def pilot(pub,work):
    # Change only the projected gap threshold on the copied early-warning
    # code. Current velocity, cell, angle and release tests stay identical.
    pub,work=pub.resolve(),work.resolve()/'paired'
    src=(QA/'loomshade_brake.cs').read_text()
    (work/'Half.cs').write_bytes(bench.replace(src,'if (gap>Arena.PlayerRadius)','if (gap>.500)').encode())
    exe=bench.original.tw.build(work,pub,[work/'TrialRoute.cs',work/'Replay.cs',QA/'undertow_forecast.cs',
        work/'Schedules.cs',work/'Separation.cs',work/'Gap.cs',QA/'goldtrace_salt.cs',QA/'sealwake_salt.cs',
        work/'PairDriver.cs',QA/'loomshade_salt.cs',work/'Half.cs'])
    os.environ['REEDWAX_MODE']='pilot'
    bench.original.run('dotnet',exe,pub,work/'half.json','wide')
    _compile(pub,work)


def diagnose(pub,work):
    pub,work=pub.resolve(),work.resolve()/'paired'
    source=(work/'PairDriver.cs').read_text()
    replace=bench.replace
    block=source.index('            bool focus=mode')
    end=source.index('            foreach (bool allyFirst',block)
    source=source[:block]+'''
            if(o.StartMs!=2750 && o.StartMs!=2640) continue;
            bool focus=false;
            int target=o.StartMs==2750?405:398;
            int change=o.StartMs==2750?75:100;
            int second=175-change;
            int repetition=0;
'''+source[end:]
    source=replace(source,'var phase=new Phase();','var phase=new Phase(); var miss=new Miss();')
    source=replace(source,'early=forecast!=null;',
                   '''if (rule=="ahead") miss.Read(i,elapsed,a,b,world,points,forecast);
                                early=forecast!=null;''')
    source=replace(source,'phase.Decisions,phase.Probes,','phase.Decisions,phase.Probes,miss.Journal,')
    (work/'MissDriver.cs').write_bytes(source.encode())
    exe=bench.original.tw.build(work,pub,[work/'TrialRoute.cs',work/'Replay.cs',QA/'undertow_forecast.cs',
        work/'Schedules.cs',work/'Separation.cs',work/'Gap.cs',QA/'goldtrace_salt.cs',QA/'sealwake_salt.cs',
        work/'MissDriver.cs',QA/'loomshade_salt.cs',QA/'loomshade_brake.cs',QA/'reedwax_salt.cs'])
    os.environ['REEDWAX_MODE']='diagnose'
    bench.original.run('dotnet',exe,pub,work/'miss.json','wide')
    # The diagnostic uses its own driver. Restore the timed driver here.
    _compile(pub,work)


def control_receipt(server,work=None):
    # A compact receipt avoids duplicating thousands of identical trajectories.
    # Rerunning capture and seal replays each visit before recording any digest.
    receipt=dict(server=server)
    for name,path in zip(brake.FILES,('all.json','edge.json','stress/stress.json','extended/extended.json')):
        source=bench.load(brake.HERE/(name+'.json.gz'))
        source.pop('server',None)
        if work:
            assert (work/path).with_name('server.sha256').read_text()==server
            replay=brake.pack(bench.load(work/path))
            assert replay==source,name
            source=replay
        encoded=json.dumps(source,separators=(',',':')).encode()
        receipt[name]=dict(mapRevision=source['mapRevision'],visits=len(source['rows']),
                           digest=hashlib.sha256(encoded).hexdigest())
    return receipt


def groups(rows):
    report=prior.totals(rows,RULES)
    for name in RULES[1:]:
        pairs=[(row['radius'],row[name]) for row in rows]
        stats=report[name]
        stats.update(early=sum(b['early'] for a,b in pairs),
            warningScans=sum(b['scans'] for a,b in pairs),
            additional=sum(bool(b['brake']) and not a['brake'] for a,b in pairs),
            skipped=sum(bool(a['brake']) and not b['brake'] for a,b in pairs),
            newOverlapVsRadius=sum(b['postMs']>0==a['postMs'] for a,b in pairs),
            longerVsRadius=sum(b['postMs']>a['postMs']+1e-7 for a,b in pairs),
            closerNearVsRadius=sum(b['minimum']<min(a['minimum']-1e-7,.9) for a,b in pairs),
            contactsChanged=sum(b['changedHits'] for a,b in pairs),
            plansChanged=sum(b['newPlans'] for a,b in pairs),
            earlierVsRadius=sum(b['arrival']<a['arrival'] for a,b in pairs),
            laterVsRadius=sum(b['arrival']>a['arrival'] for a,b in pairs),
            maxDelayVsRadiusMs=max(b['arrival']-a['arrival'] for a,b in pairs),
            totalDelayVsRadiusMs=sum(b['arrival']-a['arrival'] for a,b in pairs))
    return report


def paired(row,limit=.45):
    out=brake.evaluate(row,None,None)
    out['second']=row['second']
    for state in row['results']:
        rule=state['rule']
        z=out[rule]
        if state['brake']:
            assert state['checks']==state['steps']-state['brake']+1
            assert 0<=state['forecast']<=limit
        z['allyArrivalMs']=state['allyDone']/3 or None
        z['contacts']=state.get('hits',row['results'][0]['hits'])
        z['allyContacts']=state.get('allyHits',row['results'][0]['allyHits'])
    return out


def key(row):
    return row['order']['startMs'],row['target'],row['change'],row['second'],row['allyFirst']


def focus_report(focus,index):
    result=[]
    assert len(focus['rows'])==20
    assert len(set(map(key,focus['rows'])))==20
    for visit in focus['rows']:
        ref=index[key(visit)]
        summary=paired(ref)
        record=dict(order=ORDERS[int(visit['allyFirst'])],departure=summary['departure'],
                    step=summary['target'],first=summary['change'],second=summary['second'])
        for name,r,control in zip(RULES,visit['results'],ref['results'],strict=True):
            assert name==r['rule']
            for field in ('steps','thirds','minGap','brake','resume','forecast','early','probes','scans','end'):
                assert r[field]==control[field]
            tape=r['tape']
            assert len(tape)==r['samples']['endChecks']+1==r['steps']+1
            for j,interval in enumerate((visit['change'],visit['second'])):
                tick=visit['target']+j
                assert abs(tape[tick][1]-tape[tick-1][1]-interval)<1e-9
            windows=[q for q in r['samples']['windows'] if q['elapsed']>=8400]
            assert spans(windows)==summary[name]['spans']
            nearest=min(windows,key=lambda q:q['min'],default=None)
            d=summary[name]
            if nearest:
                assert nearest['min']==d['minimum']
                d.update(nearestStep=nearest['step'],nearestMs=nearest['elapsed']/3+nearest['atMs'])
            if r['brake']:
                seq=r['decisions']
                assert seq[0][0]==r['brake'] and seq[-1][0]==r['resume']
                d.update(brakeMs=tape[r['brake']-1][1],releaseMs=tape[r['resume']-1][1])
            record[name]=d
        result.append(record)
    return result


def score(items,field):
    values=sorted(x[field] for x in items)
    return dict(count=len(items),median=median(values),p95=values[ceil(.95*len(items))-1])


def timing_report(timing,profile,index):
    assert timing['mask']==profile['mask'] and timing['mask'] and not timing['mask']&(timing['mask']-1)
    out=dict(mask=timing['mask'])
    trips={k:[] for k in RULES}
    checks={k:[] for k in RULES[2:]}
    for trace,measured in [(timing,False),(profile,True)]:
        assert len(trace['rows'])==480
        counts={}
        for row in trace['rows']:
            ident=key(row)
            rep=counts.get(ident,0)
            counts[ident]=rep+1
            valid=index[ident]['results']
            offset=rep%len(RULES)
            for r,name in zip(row['results'],RULES[offset:]+RULES[:offset],strict=True):
                target=valid[RULES.index(name)]
                assert all(r[k]==target[k] for k in ('rule','steps','brake','resume','scans','early','calls','probes'))
                if rep<4:
                    continue
                if not measured:
                    assert r['attempts']==r['ticks']==r['allocated']==0
                    trips[name].append(dict(timeUs=r['span']/10,allocated=r['bytes'],id=ident))
                elif r['attempts']:
                    assert name in RULES[2:] and 0<=r['scans']<=r['attempts']
                    checks[name].append(dict(timeUs=r['ticks']*1e6/trace['frequency'],allocated=r['allocated'],
                                             scans=r['scans'],attempts=r['attempts'],id=ident))
        assert len(counts)==20 and set(counts.values())=={24}
    def series(rows):
        return dict(timeUs=score(rows,'timeUs'),bytes=score(rows,'allocated'))
    for name,rows in trips.items():
        assert len(rows)==400
        summary=series(rows)
        if name in checks:
            selected=checks[name]
            scans=sum(r['scans'] for r in selected)
            summary['warningOnly']=dict(**series(selected),attempts=sum(r['attempts'] for r in selected),
                scans=scans,bytesPerScan=sum(r['allocated'] for r in selected)/scans)
            for group in ('activated','quiet'):
                subset=[r for r in selected if bool(index[r['id']]['results'][RULES.index(name)]['brake'])
                        ==(group=='activated')]
                if subset:
                    summary[group]=series(subset)
            assert all(r['id']==p['id'] for r,p in zip(rows,trips['radius'],strict=True))
            delta=[dict(us=a['timeUs']-b['timeUs']) for a,b in zip(rows,trips['radius'])]
            summary['deltaUsVsRadius']=score(delta,'us')
        out[name]=summary
    return out


def diagnose_report(misses,index):
    import collections
    complete=[]
    for row in misses['rows']:
        same=index[key(row)]
        summary=paired(same)
        scans=None
        for branch,ref in zip(row['results'],same['results'],strict=True):
            log=branch.pop('journal')
            assert branch==ref
            branch['journal']=log
            if branch['rule']=='ahead':
                scans=log
                assert len(scans)==branch['scans']
        assert scans
        for d in scans:
            reason=('speed' if min(d['va'],d['vb'],d['now'])<2 else
                    'angle' if d['dot']>.4*d['va']*d['vb'] else
                    'time' if not 0<d['t']<=.42 else
                    'gap' if d['gap']>.45 else
                    'cell' if d['reach']>.4 else 'accepted')
            assert d['reason']==reason
            assert (reason=='accepted')==(summary['ahead']['brake']==d['step'])
        tick=400 if summary['departure']==2640 else (403 if row['allyFirst'] else 405)
        observed,=(s for s in scans if s['step']==tick)
        complete.append(dict(order=ORDERS[int(row['allyFirst'])],departure=summary['departure'],
                             first=summary['change'],second=summary['second'],step=summary['target'],
                             counts=dict(collections.Counter(q['reason'] for q in scans)),observed=observed,
                             shared=same['results'][0]['bookings'][-1]['shared'],result=summary['ahead']))
    assert len(complete)==4
    return complete


def pilot_report(baseline,pilot,example=True):
    differences={}
    for name in RULES[2:]:
        pairs=[(a[name],b[name]) for a,b in zip(baseline,pilot,strict=True)]
        delta=[p['arrival']-a['arrival'] for a,p in pairs]
        differences[name]=dict(added=sum(bool(p['brake']) and not a['brake'] for a,p in pairs),
             lost=sum(bool(a['brake']) and not p['brake'] for a,p in pairs),
             earlier=sum(d<0 for d in delta),later=sum(d>0 for d in delta),slowestMs=max(delta),
             longer=sum(p['postMs']>a['postMs']+1e-7 for a,p in pairs),
             closerNear=sum(p['minimum']<min(.9,a['minimum']-1e-8) for a,p in pairs))
    return dict(counts=groups(pilot),vsOriginalWarning=differences,
                corrected=next(r for r in pilot if r['departure']==2640 and r['target']==398
                               and r['change']==100 and r['second']==75) if example else None)


def wide_changes(work):
    changes={}
    for k,file in zip(brake.FILES,('wide-all.json','wide-edge.json','stress/wide-stress.json','extended/wide-extended.json')):
        before=bench.load(brake.HERE/(k+'.json.gz'))
        after=brake.pack(bench.load(work/file))
        assert before['mapRevision']==after['mapRevision']
        edits=[]
        for i,(a,b) in enumerate(zip(before['rows'],after['rows'],strict=True)):
            assert a['results'][:2]==b['results'][:2]
            assert all(b[field]==value for field,value in a.items() if field!='results')
            if a!=b:
                edits.append([i,b['results'][2:]])
        changes[k]=edits
    return changes


def wider_report(changes):
    report={}
    bases=prior.previous.archive()
    for k in brake.FILES:
        original=bench.load(brake.HERE/(k+'.json.gz'))
        replacements=dict(changes[k])
        assert len(replacements)==len(changes[k])
        report[k]={}
        for i,order in enumerate(ORDERS):
            refs=prior.previous.references(bases,order) if k=='schedules' else None
            first=[]
            second=[]
            for n in range(i,len(original['rows']),2):
                row=original['rows'][n]
                base=refs[n//2][0] if refs else None
                v=brake.evaluate(row,None,base)
                first.append(v)
                if n in replacements:
                    altered=dict(row,results=row['results'][:2]+replacements.pop(n))
                    second.append(brake.evaluate(altered,None,base))
                else:
                    second.append(v)
            report[k][order]=pilot_report(first,second,False)
        assert not replacements
    return report


def analyze(pairs,focus,timing,profile,miss,half,changes,confirmed):
    assert confirmed==control_receipt(confirmed['server'])
    rev=pairs['mapRevision']
    assert rev==miss['mapRevision']==half['mapRevision']
    assert rev==focus['mapRevision']==timing['mapRevision']==profile['mapRevision']
    assert all(confirmed[k]['mapRevision']==rev for k in brake.FILES)
    old=bench.load(brake.HERE/'comparison.json')
    assert old['mapRevision']==rev
    previous=bench.load(brake.HERE/'stress.json.gz')
    table={key(r):r for r in pairs['rows']}
    assert len(table)==len(pairs['rows'])==720
    assert set(table)=={(d,t,a,b,who) for d in BURSTS for t in range(398,410)
                        for a,b in STEPS for who in (False,True)}
    out=dict(server=confirmed['server'],mapRevision=rev,
             timing=timing_report(timing,profile,table),focus=focus_report(focus,table))
    out['pilotControls']=wider_report(changes)
    out['causes']=diagnose_report(miss,table)
    assert len(half['rows'])==len(table)
    for trial,current in zip(half['rows'],pairs['rows'],strict=True):
        assert key(trial)==key(current) and trial['results'][:2]==current['results'][:2]
    for i,name in enumerate(ORDERS):
        single,=(row for row in previous['rows'][i::2] if row['order']['startMs']==2628
                 and row['target']==409 and row['change']==100)
        reference=brake.evaluate(single,None,None)
        assert reference==old[name]['focus']
        rows=[paired(v) for k,v in table.items() if k[-1]==bool(i)]
        for row in rows:
            assert (row['burst'] or [0])[0]==BURSTS[row['departure']]
        summary=groups(rows)
        pilot=[paired(v,.5) for v in half['rows'][i::2]]
        by_departure={str(d):groups([r for r in rows if r['departure']==d]) for d in BURSTS}
        active=[r for r in rows if r['ahead']['brake']]
        out[name]=dict(counts=summary,alternate=pilot_report(rows,pilot),byDeparture=by_departure,
                       repeated={k:old[name][k]['count'] for k in ('controls','extra','stress','extended')},
                       reference409=reference,weakestActive=min(active,key=lambda z:z['ahead']['minimum']),
                       weakestSkipped=min((z for z in rows if not z['ahead']['brake']),
                                          key=lambda z:z['ahead']['minimum']),
                       largestDelay=max(rows,key=lambda z:z['ahead']['arrival']-z['radius']['arrival']))
    return out


def seal(work,out):
    out.mkdir(exist_ok=True,parents=True)
    server=(work/'server.sha256').read_text()
    assert server==(work/'paired/server.sha256').read_text()
    confirmed=control_receipt(server,work)
    inputs=[bench.load(work/'paired'/(name+'.json')) for name in FILES[:-2]]
    for j in (0,4,5):
        brake.pack(inputs[j])
    inputs.extend([wide_changes(work),confirmed])
    report=analyze(*inputs)
    for name,obj in zip(FILES,inputs,strict=True):
        zipped(out/(name+'.json.gz'),obj)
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
        for mode in ('all','edge','stress','extended','pairs','focus'):
            capture(*args.paths,mode)
        diagnose(*args.paths)
        pilot(*args.paths)
        wider_controls(*args.paths)
    elif args.action=='timing':
        for mode in ('timing','profile'):
            capture(*args.paths,mode)
    elif args.action=='seal':
        seal(*args.paths,args.out)
    else:
        report=analyze(*(bench.load(args.out/(name+'.json.gz')) for name in FILES))
        assert report==bench.load(args.out/'comparison.json')
        print('Verified 360 pairs and 4,576 earlier visits per planning order, plus both timing passes.')
