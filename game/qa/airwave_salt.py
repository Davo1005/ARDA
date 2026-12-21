"""Private one-millisecond boundary replay at Salt Archive."""
import json
import os
import hashlib
from pathlib import Path
from argparse import ArgumentParser
import nightpost_salt as d

q,bench,QA=d.q,d.bench,d.QA
HERE=bench.ARCHIVE/'airwave/salt'
RULES=('along','radial','turn','project')
COLUMNS=('ax','az','bx','bz','vx','vz','wx','wz','speedA','speedB','cosine',
         'lead','side','stopped','sharedX','sharedZ','toCellA','toCellB')


def build(pub,work,initial=True):
    pub,work=pub.resolve(),work.resolve()
    if initial:
        d.build(pub,work)
    s=(work/'Cases.cs').read_text()
    def swap(a,b):
        nonlocal s
        s=bench.replace(s,a,b)
    swap('NIGHTPOST_MODE','AIRWAVE_MODE')
    swap(json.dumps(d.RULES),json.dumps(RULES))
    swap('mode=="edge"?2500:1700','mode=="edge"?2500:1600')
    swap('mode=="edge"?301:1101','mode=="edge"?301:1201')
    swap('bool focus=mode=="focus"', 'bool focus=mode=="focus" || mode=="preview"')
    swap('bool stress=mode=="stress";','bool grid=mode=="grid"; bool stress=grid || mode=="stress";')
    swap('1700 when focus || timing=>0,2628=>3,2640=>54',
         '1628 or 1629 or 1700 when focus || timing=>0,2628 when !focus && !timing=>3,2640=>54')
    swap('if (!extra && key!=o.BurstMs.FirstOrDefault()) continue;', '''if (!extra && key!=o.BurstMs.FirstOrDefault()) continue;
            if (mode=="preview" && o.StartMs>1629) continue;''')
    swap('int[][] templates=stress?', 'int[][] templates=grid?'+json.dumps([[a,b] for a in d.CLOCKS for b in d.CLOCKS])+':stress?')
    swap('o.StartMs==1700?[[100,75]]','o.StartMs<1700?[[0,0]]:o.StartMs==1700?[[100,75]]')
    swap('o.StartMs==1700?336:', 'o.StartMs<1700?0:o.StartMs==1700?336:')
    swap('stress?330:', 'grid?328:stress?330:')
    swap('stress?366:', 'grid?339:stress?366:')
    swap('var samples=new Separation();','var samples=new Separation(); List<object>? log=focus?[]:null;')
    swap('follower.Update(rule,', '''if (focus && o.StartMs<1700 && i>=322 && i<=346)
                                log!.Add(Approach.Read(a,b,points,world,i,elapsed));
                            follower.Update(rule,''')
    swap('bookings,tape,samples,follower,','bookings,tape,log,samples,follower,')
    (work/'Boundary.cs').write_bytes(s.encode())
    x=bench.replace((work/'Entry.cs').read_text(),'Entry.Warn(','Approach.Warn(')
    (work/'TestEntry.cs').write_bytes(x.encode())
    exe=bench.original.tw.build(work,pub,[work/'TrialRoute.cs',work/'Replay.cs',QA/'undertow_forecast.cs',
        work/'Schedules.cs',work/'Separation.cs',work/'Gap.cs',QA/'goldtrace_salt.cs',QA/'sealwake_salt.cs',
        work/'Boundary.cs',QA/'loomshade_salt.cs',work/'Half.cs',work/'TestEntry.cs',
        QA/'quilltip_salt.cs',QA/'quilltip_salt_start.cs',QA/'nightpost_salt.cs',QA/'airwave_salt.cs'])
    (work/'airwave.txt').write_text(str(exe))


def capture(pub,work,modes):
    pub,work=pub.resolve(),work.resolve()
    assert (work/'server.sha256').read_text()==hashlib.sha256((pub/'PrismYard.Server.dll').read_bytes()).hexdigest()
    for mode in modes:
        os.environ['AIRWAVE_MODE']=mode
        bench.original.run('dotnet',(work/'airwave.txt').read_text(),pub,work/(mode+'.json'),'wide')

PAIRS=(*q.reed.STEPS,(95,95),(95,100),(100,95))


def jitter(pub,work):
    """Vary the updates on either side of the two narrow departure times."""
    pub,work=pub.resolve(),work.resolve()
    sub=work/'jitter'
    sub.mkdir(exist_ok=True)
    s=(work/'Boundary.cs').read_text()
    def swap(a,b):
        nonlocal s
        s=bench.replace(s,a,b)
    swap('o.StartMs==1700?0:-1','o.StartMs is 1628 or 1629?0:-1')
    swap('stress?330:', 'stress?326:')
    swap('stress?366:', 'stress?335:')
    swap('stress?[[1,100],[100,1],[33,75],[75,33],[75,100],[100,75]]', 'stress?'+json.dumps(PAIRS))
    swap('new {world.MapRevision,rows=all,mask,frequency=Stopwatch.Frequency}',
         'new {world.MapRevision,rows=all,mask,frequency=Stopwatch.Frequency,origin=mesh.Point(55165),BotRoute.ArrivalRadius}')
    (sub/'Jitter.cs').write_bytes(s.encode())
    exe=bench.original.tw.build(sub,pub,[work/'TrialRoute.cs',work/'Replay.cs',QA/'undertow_forecast.cs',
        work/'Schedules.cs',work/'Separation.cs',work/'Gap.cs',QA/'goldtrace_salt.cs',QA/'sealwake_salt.cs',
        sub/'Jitter.cs',QA/'loomshade_salt.cs',work/'Half.cs',work/'TestEntry.cs',
        QA/'quilltip_salt.cs',QA/'quilltip_salt_start.cs',QA/'nightpost_salt.cs',QA/'airwave_salt.cs'])
    os.environ['AIRWAVE_MODE']='stress'
    bench.original.run('dotnet',exe,pub,work/'jitter.json','wide')


def marker(pub,work):
    """Transfer part of an update to its neighbor, preserving total elapsed time."""
    pub,work=pub.resolve(),work.resolve()
    sub=work/'marker'
    sub.mkdir(exist_ok=True)
    s=(work/'jitter/Jitter.cs').read_text()
    def swap(a,b):
        nonlocal s
        s=bench.replace(s,a,b)
    swap(json.dumps(RULES),json.dumps(['along','turn']))
    swap('stress?326:', 'stress?110:')
    swap('stress?335:', 'stress?112:')
    swap('stress?'+json.dumps(PAIRS),'stress?'+json.dumps([[50+i,50-i] for i in range(-3,4)]))
    swap('dt=change*3;', 'dt=change;')
    swap('dt=second*3;', 'dt=second;')
    swap('if (!focus || timing) return;', 'if (step<109 || step>114 && (step<316 || step>320)) return;')
    (sub/'Check.cs').write_bytes(s.encode())
    exe=bench.original.tw.build(sub,pub,[work/'TrialRoute.cs',work/'Replay.cs',QA/'undertow_forecast.cs',
        work/'Schedules.cs',work/'Separation.cs',work/'Gap.cs',QA/'goldtrace_salt.cs',QA/'sealwake_salt.cs',
        sub/'Check.cs',QA/'loomshade_salt.cs',work/'Half.cs',work/'TestEntry.cs',
        QA/'quilltip_salt.cs',QA/'quilltip_salt_start.cs',QA/'nightpost_salt.cs',QA/'airwave_salt.cs'])
    os.environ['AIRWAVE_MODE']='stress'
    bench.original.run('dotnet',exe,pub,work/'marker.json','wide')


TAGS=(*d.SETS,'grid')


def digest(rows):
    return hashlib.sha256(json.dumps(rows,separators=(',',':'),sort_keys=True).encode()).hexdigest()


def compress(raw,prior):
    # Every trip is rerun. Only retain fields that differ from Nightpost,
    # with a digest over the complete set of measured compact outcomes.
    edits=[]
    assert raw['mapRevision']==prior['mapRevision']
    for i,(row,hist) in enumerate(zip(raw['rows'],prior['rows'],strict=True)):
        assert d.key(row)==d.key(hist)
        base=hist['results'][-1]
        for j,r in enumerate(row['results']):
            assert r.pop('log') is None and r.keys()==base.keys()
            if j==0:
                assert r==base
            else:
                delta={k:v for k,v in r.items() if k!='rule' and v!=base[k]}
                if delta:
                    edits.append([i,j,delta])
    return dict(count=len(raw['rows']),edits=edits,sha256=digest(raw['rows']))


def recover(packed,prior):
    rows=prior['rows']
    assert len(rows)==packed['count']
    for row in rows:
        baseline=row['results'][-1]
        assert baseline['rule']==RULES[0]
        row['results']=[dict(baseline,rule=name) for name in RULES]
    for i,j,change in packed['edits']:
        assert j in range(1,len(RULES)) and 'rule' not in change
        rows[i]['results'][j].update(change)
    assert digest(rows)==packed['sha256']
    return rows


def stats(rows):
    summary=d.stats(rows)
    for j,n in enumerate(RULES):
        pairs=[(r['results'][0],r['results'][j]) for r in rows]
        summary[n]['brakedWhilePaused']=sum(392<=b['follower']['brake']<=414 and bool(b['held']) for a,b in pairs)
        summary[n]['newDelays']=sum(b['thirds']>a['thirds'] for a,b in pairs)
        if n in ('along','turn','project'):
            assert summary[n]['brakedWhilePaused']==0
    return summary


def detail(focus,jitter):
    rows=focus['rows']
    cell=jitter['origin']
    radius=jitter['arrivalRadius']
    assert radius==.075 and cell=={'x':28.8,'z':14.8}
    detail={}
    for depart in (1628,1629):
        left,right=[r for r in rows if r['order']['startMs']==depart]
        assert left['results']==right['results']
        info=q.profile(left)
        baseline=left['results'][0]
        t=baseline['tape']
        assert t[111][15]==55165 and t[111][13]==0
        distance=d.hypot(t[111][4]-cell['x'],t[111][5]-cell['z'])
        assert (distance<radius)==(depart==1628)
        assert baseline['bookings'][-1]['shared']==[46838] and baseline['bookings'][-1]['step']==231
        trace=[]
        for event in baseline['log']:
            step=event['step']
            if not 328<=step<=332:
                continue
            current=dict(zip(COLUMNS,event['current'],strict=True))
            predicted=dict(zip(COLUMNS,event['projected'],strict=True))
            assert list(current.values())[:8]==t[step-1][2:10]
            assert d.hypot(current['sharedX']-24.4,current['sharedZ']-3.6)<1e-9
            for s in (current,predicted):
                s['gap']=d.hypot(s['ax']-s['bx'],s['az']-s['bz'])
            trace.append(dict(step=step,ms=event['elapsed']/3,current=current,projected=predicted))
        assert len(trace)==5
        end=trace[-1]['current']
        assert trace[-2]['current']['cosine']<.95<=end['cosine']
        assert (end['lead']<.9)==(depart==1628) and end['gap']>.9
        assert info['project']['command'][0]==330 and info['project']['minimum']>=.9
        detail[str(depart)]=dict(firstPoint=cell,arrivalRadius=radius,step111Distance=distance,
            firstCursorStep=next(r[0] for r in t if r[13]>0),southRunStep=next(r[0] for r in t if r[13]==45),
            beforeMove=trace,outcomes=info)
    return detail


def audit(data,focus,jitter):
    assert data['mapRevision']==focus['mapRevision']==jitter['mapRevision']
    assert [(r['order']['startMs'],r['target'],r['change'],r['second'],r['allyFirst']) for r in jitter['rows']]==[
        (depart,s,a,b,o) for depart in (1628,1629) for s in range(326,336)
        for a,b in PAIRS for o in (False,True)]
    out=dict(server=data['server'],mapRevision=data['mapRevision'],focus=detail(focus,jitter))
    for name in q.ORDERS:
        out[name]={}
    for tag in (*TAGS,'jitter'):
        if tag=='jitter':
            rows=jitter['rows']
        else:
            prior=bench.load(d.HERE/(tag+'.json.gz'))
            assert prior['mapRevision']==data['mapRevision']
            rows=recover(data['sweeps'][tag],prior)
        for i,name in enumerate(q.ORDERS):
            visits=rows[i::2]
            for row in visits:
                assert row['allyFirst']==bool(i)
                assert [r['rule'] for r in row['results']]==list(RULES)
                for r in row['results']:
                    assert r['gap']==min(r['minGap'],r['sample'][3] if r['sample'] else float('inf'))
                    assert sum(b-a for a,b in r['spans'])==r['withinMs']
                    if tag in ('early','jitter','stress','grid'):
                        assert bool(r['spans'])==(r['gap']<.9)
                    if tag=='idle':
                        assert r['still']>=17
            summary=stats(visits)
            out[name][tag]=summary
            if tag=='pairs':
                for depart in (2640,2750):
                    out[name][str(depart)]=stats([r for r in visits if r['order']['startMs']==depart])
            if tag in ('stress','grid'):
                assert all(summary[k]['misses']==summary[k]['noBrakeClose']==0 for k in RULES)
            if tag in ('early','jitter'):
                for depart in (1628,1629):
                    near=[r for r in visits if r['order']['startMs']==depart]
                    out[name][tag+str(depart)]=stats(near)
                    if tag=='early':
                        chosen=next(r for r in near if not r['order']['burstMs'])
                        reference=out['focus'][str(depart)]['outcomes']
                        for r in chosen['results']:
                            z=reference[r['rule']]
                            assert z['minimum']==r['gap'] and z['arrivalMs']==r['thirds']/3 and z['allyArrivalMs']==r['finish']/3
                    else:
                        out[name]['double'+str(depart)]=[
                            dict(step=r['target'],first=r['change'],second=r['second'],
                                 outcomes={z['rule']:dict(brake=z['follower']['brake'],resume=z['follower']['resume'],
                                   gap=z['gap'],sample=z['sample'],spans=z['spans'],leader=z['thirds']/3,
                                   follower=z['finish']/3) for z in r['results']})
                            for r in near if r['target']==327 and r['change']==95]
    return out


def read(out,k):
    return bench.load(out/(k+'.json.gz'))


def write(file,data):
    file.write_bytes((json.dumps(data,indent=2)+'\n').encode())



def marker_summary(sample):
    """Step 111 duration varies in thirds of a millisecond with a matched neighbor."""
    expected=[(start,target,50+shift,50-shift,order) for start in (1628,1629)
              for target in (110,111,112) for shift in range(-3,4) for order in (False,True)]
    rows=sample['rows']
    assert [(r['order']['startMs'],r['target'],r['change'],r['second'],r['allyFirst'])
            for r in rows]==expected
    by_order={}
    for i,order in enumerate(q.ORDERS):
        checks=[]
        for r in rows[i::2]:
            a,t=r['results']
            assert a['rule']=='along' and t['rule']=='turn'
            assert all(a[k]==t[k] for k in ('bookings','plans','allyPlans','hits','allyHits','thirds','tape'))
            tape={v[0]:v for v in a['tape']}
            target=r['target']
            assert abs(tape[target+1][1]-tape[target-1][1]-100/3)<1e-8
            p=sample['origin']
            gap=d.hypot(tape[111][4]-p['x'],tape[111][5]-p['z'])
            at=next(step for step,v in tape.items() if v[13]>0)
            south=next(step for step,v in tape.items() if v[13]==45)
            early=gap<sample['arrivalRadius']
            assert (at,south)==((112,318) if early else (113,319))
            assert (a['gap']<.9)==early and t['gap']>=.9
            checks.append(dict(depart=r['order']['startMs'],target=target,changeThirds=r['change']-50,
                        step111Distance=gap,firstCursor=at,southRun=south,prior=a['gap'],turn=t['gap']))
        by_order[order]=checks
    assert by_order[q.ORDERS[0]]==by_order[q.ORDERS[1]]
    return by_order[q.ORDERS[0]]


def store_marker(work,out):
    raw=bench.load(work/'marker.json')
    for row in raw['rows']:
        for item in row['results']:
            item.update(d.near(item))
            del item['samples']
    evidence=marker_summary(raw)
    q.zipped(out/'marker.json.gz',raw)
    write(out/'marker.json',evidence)


def seal(work,out):
    out.mkdir(exist_ok=True,parents=True)
    focus=bench.load(work/'focus.json')
    for row in focus['rows']:
        if row['order']['startMs']>1629:
            for r in row['results']:
                del r['tape'],r['samples'],r['log']
    jitter=d.pack(bench.load(work/'jitter.json'),'stress')
    data=dict(server=(work/'server.sha256').read_text(),mapRevision=focus['mapRevision'],sweeps={})
    for k in TAGS:
        raw=d.pack(bench.load(work/(k+'.json')),k)
        assert raw['mapRevision']==data['mapRevision']
        data['sweeps'][k]=compress(raw,bench.load(d.HERE/(k+'.json.gz')))
    outdata=audit(data,focus,jitter)
    for name,group in zip(('replay','focus','jitter'),(data,focus,jitter)):
        q.zipped(out/(name+'.json.gz'),group)
    write(out/'comparison.json',outdata)
    store_marker(work,out)


def rotation(out):
    # Reuse the 22-trip Nightpost balanced rotation. Relabel only its local
    # timing view. Keep the original keys in both archived passes.
    labels=dict(zip(RULES,d.RULES))
    def view(data):
        return dict(data,rows=[dict(row,results=[dict(r,rule=labels[r['rule']]) for r in row['results']])
                               for row in data['rows']])
    groups=[read(out,k) for k in ('timing','profile','focus')]
    report=d.rotation(*(view(data) for data in groups))
    for k in ('all','case1700'):
        report[k]={key:report[k][labels[key]] for key in RULES}
    from statistics import median
    for ms in (1628,1629):
        measures={k:[[],[]] for k in RULES}
        for phase,group in enumerate(groups[:2]):
            cases=[r for r in group['rows'] if r['order']['startMs']==ms]
            assert len(cases)==48
            for row in cases[8:]:
                for r in row['results']:
                    time=r['ticks']*1e6/group['frequency'] if phase else r['span']/10
                    measures[r['rule']][phase].append(time)
        report['case'+str(ms)]={k:dict(count=len(t),tripMedianUs=median(t),checksMedianUs=median(c))
                                for k,(t,c) in measures.items()}
    return report


def timing(pub,work,out):
    assert (work/'server.sha256').read_text()==bench.load(out/'comparison.json')['server']
    capture(pub,work,['timing','profile'])
    for n in ('timing','profile'):
        q.zipped(out/(n+'.json.gz'),bench.load(work/(n+'.json')))
    measured=rotation(out)
    write(out/'cost.json',measured)
    assert measured==bench.load(out/'cost.json')
    print(measured['all'])


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('capture','seal','timing','verify'))
    parser.add_argument('paths',type=Path,nargs='*')
    parser.add_argument('--out',type=Path,default=HERE)
    args=parser.parse_args()
    if not __debug__:
        parser.error('Enable Python assertions.')
    if args.action=='capture':
        build(*args.paths)
        capture(*args.paths,['focus',*TAGS])
        jitter(*args.paths)
        marker(*args.paths)
    elif args.action=='seal':
        seal(*args.paths,args.out)
    elif args.action=='timing':
        timing(*args.paths,args.out)
    else:
        assert audit(*(read(args.out,n) for n in ('replay','focus','jitter')))==bench.load(args.out/'comparison.json')
        assert marker_summary(read(args.out,'marker'))==bench.load(args.out/'marker.json')
        assert rotation(args.out)==bench.load(args.out/'cost.json')
        print('Verified both orders, 6,601 controls, 180 nearby perturbations and 42 early marker checks per order and pinned cost.')
