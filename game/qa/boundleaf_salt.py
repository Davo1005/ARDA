"""Private A6 replay with two consecutive long updates at the shared corner."""
import hashlib
import json
import os
from argparse import ArgumentParser
from pathlib import Path
import airwave_salt as a

d,q,bench,QA=a.d,a.q,a.bench,a.QA
HERE=bench.ARCHIVE/'boundleaf/salt'
RULES=('turn','immediate','coast','reserve')
TAGS=(*a.TAGS,'jitter','marker')


def build(pub,work,initial=True):
    pub,work=pub.resolve(),work.resolve()
    if initial:
        a.build(pub,work)
    s=(work/'Boundary.cs').read_text()
    def swap(old,new):
        nonlocal s
        s=bench.replace(s,old,new)
    swap('AIRWAVE_MODE','BOUNDLEAF_MODE')
    swap(json.dumps(a.RULES),json.dumps(RULES))
    swap('bool stress=grid || mode=="stress";','''bool jitter=mode=="jitter", marker=mode=="marker";
            bool stress=grid || mode=="stress" || jitter || marker;''')
    swap('int key=stress ?', 'int key=(jitter || marker)?(o.StartMs is 1628 or 1629?0:-1):stress ?')
    swap('1628 or 1629 or 1700 when', '1629 or 1700 when')
    swap('o.StartMs<1700?[[0,0]]:', 'o.StartMs==1629?[[95,95],[95,100]]:')
    swap('o.StartMs<1700?0:o.StartMs==1700?', 'o.StartMs==1629?327:o.StartMs==1700?')
    swap('int[][] templates=grid?', 'int[][] templates=marker?'+json.dumps([[50+i,50-i] for i in range(-3,4)])+
         ':jitter?'+json.dumps(a.PAIRS)+':grid?')
    swap('grid?328:stress?330:', 'marker?110:jitter?326:grid?328:stress?330:')
    swap('grid?339:stress?366:', 'marker?112:jitter?335:grid?339:stress?366:')
    swap('dt=change*3;', 'dt=marker?change:change*3;')
    swap('dt=second*3;', 'dt=marker?second:second*3;')
    swap('if (!focus || timing) return;', 'if (marker ? step<109 || step>114 && (step<316 || step>320) : !focus || timing) return;')
    swap('new {world.MapRevision,rows=all,mask,frequency=Stopwatch.Frequency}',
         'new {world.MapRevision,rows=all,mask,frequency=Stopwatch.Frequency,origin=mesh.Point(55165),BotRoute.ArrivalRadius}')
    (work/'Long.cs').write_bytes(s.encode())
    src=bench.replace((work/'TestEntry.cs').read_text(),'Approach.Warn(','SlowTurn.Warn(')
    (work/'Corner.cs').write_bytes(src.encode())
    exe=bench.original.tw.build(work,pub,[work/'TrialRoute.cs',work/'Replay.cs',QA/'undertow_forecast.cs',
        work/'Schedules.cs',work/'Separation.cs',work/'Gap.cs',QA/'goldtrace_salt.cs',QA/'sealwake_salt.cs',
        work/'Long.cs',QA/'loomshade_salt.cs',work/'Half.cs',work/'Corner.cs',QA/'quilltip_salt.cs',
        QA/'quilltip_salt_start.cs',QA/'nightpost_salt.cs',QA/'airwave_salt.cs',QA/'boundleaf_salt.cs'])
    (work/'boundleaf.txt').write_text(str(exe))


def capture(pub,work,modes):
    pub,work=pub.resolve(),work.resolve()
    assert (work/'server.sha256').read_text()==hashlib.sha256((pub/'PrismYard.Server.dll').read_bytes()).hexdigest()
    for mode in modes:
        os.environ['BOUNDLEAF_MODE']=mode
        bench.original.run('dotnet',(work/'boundleaf.txt').read_text(),pub,work/(mode+'.json'),'wide')

CLOCKS=(85,90,94,95,96,99,100)
PAIRS=[(x,y) for x in CLOCKS for y in CLOCKS if (x,y) not in map(tuple,a.PAIRS)]


def dense(pub,work):
    """Vary both updates near 95 ms, excluding the previous paired cases."""
    pub,work=pub.resolve(),work.resolve()
    sub=work/'dense'
    sub.mkdir(exist_ok=True)
    source=bench.replace((work/'Long.cs').read_text(),json.dumps(a.PAIRS),json.dumps(PAIRS))
    source=bench.replace(source,'jitter?326:', 'jitter?325:')
    source=bench.replace(source,'jitter?335:', 'jitter?328:')
    (sub/'Grid.cs').write_bytes(source.encode())
    exe=bench.original.tw.build(sub,pub,[work/'TrialRoute.cs',work/'Replay.cs',QA/'undertow_forecast.cs',
        work/'Schedules.cs',work/'Separation.cs',work/'Gap.cs',QA/'goldtrace_salt.cs',QA/'sealwake_salt.cs',
        sub/'Grid.cs',QA/'loomshade_salt.cs',work/'Half.cs',work/'Corner.cs',QA/'quilltip_salt.cs',
        QA/'quilltip_salt_start.cs',QA/'nightpost_salt.cs',QA/'airwave_salt.cs',QA/'boundleaf_salt.cs'])
    os.environ['BOUNDLEAF_MODE']='jitter'
    bench.original.run('dotnet',exe,pub,work/'dense.json','wide')


def residual(pub,work):
    """Trace partial intervals even without a stop on the 1,400 ms control."""
    pub,work=pub.resolve(),work.resolve()
    sub=work/'residual'
    sub.mkdir(exist_ok=True)
    source=bench.replace((work/'Long.cs').read_text(),'bool focus=mode=="focus" || mode=="preview"',
                         'bool focus=mode=="all"')
    source=bench.replace(source,'bool extra=mode=="all"', '''if (o.StartMs!=1400 || o.Slot!=0 || o.AllySlot!=5 ||
                o.BurstMs.Length!=0 || o.Group!="traffic" || o.Team!="amber") continue;
            bool extra=mode=="all"''')
    source=bench.replace(source,'i>=322 && i<=346','i>=310 && i<=372')
    (sub/'Residual.cs').write_bytes(source.encode())
    exe=bench.original.tw.build(sub,pub,[work/'TrialRoute.cs',work/'Replay.cs',QA/'undertow_forecast.cs',
        work/'Schedules.cs',work/'Separation.cs',work/'Gap.cs',QA/'goldtrace_salt.cs',QA/'sealwake_salt.cs',
        sub/'Residual.cs',QA/'loomshade_salt.cs',work/'Half.cs',work/'Corner.cs',QA/'quilltip_salt.cs',
        QA/'quilltip_salt_start.cs',QA/'airwave_salt.cs',QA/'nightpost_salt.cs',QA/'boundleaf_salt.cs'])
    os.environ['BOUNDLEAF_MODE']='all'
    bench.original.run('dotnet',exe,pub,work/'residual.json','wide')


def prep(raw,tag):
    if tag=='marker':
        for row in raw['rows']:
            for r in row['results']:
                r.update(d.near(r))
                del r['samples']
        return raw
    return d.pack(raw,'stress' if tag=='dense' else tag)


def source(records,tag):
    if tag in ('marker','jitter'):
        baseline=a.read(a.HERE,tag)['rows']
    else:
        prior=a.read(d.HERE,tag)
        baseline=a.recover(records['sweeps'][tag],prior)
    for r in baseline:
        ref=next(x for x in r['results'] if x['rule']=='turn')
        ref.pop('log',None)
        r['results']=[dict(ref,rule=name) for name in RULES]
    return baseline


def compact(current,baseline):
    edits=[]
    for i,(r,s) in enumerate(zip(current,baseline,strict=True)):
        assert d.key(r)==d.key(s)
        for j,(left,right) in enumerate(zip(r['results'],s['results'],strict=True)):
            assert not left.pop('log',None)
            assert left.keys()==right.keys() and left['rule']==right['rule']
            if j==0:
                assert left==right,(i,[k for k in left if left[k]!=right[k]])
            else:
                changed={k:v for k,v in left.items() if right[k]!=v}
                if changed:
                    edits.append([i,j,changed])
    return dict(count=len(current),sha256=a.digest(current),edits=edits)


def reconstruct(packet,baseline):
    assert len(baseline)==packet['count']
    for i,j,fields in packet['edits']:
        assert 1<=j<len(RULES) and 'rule' not in fields
        baseline[i]['results'][j].update(fields)
    assert a.digest(baseline)==packet['sha256']
    return baseline


def summary(rows):
    info=d.stats(rows)
    for j,key in enumerate(RULES):
        pairs=[(r['results'][0],r['results'][j]) for r in rows]
        info[key]['laterLeader']=sum(b['thirds']>a['thirds'] for a,b in pairs)
        info[key]['duringPause']=sum(392<=b['follower']['brake']<=414 and bool(b['held']) for a,b in pairs)
        info[key]['endChanges']=sum(b['end']!=a['end'] for a,b in pairs)
    return info


def decision(obs):
    p=obs['projected']
    assert p
    cur=dict(zip(a.COLUMNS,obs['current'],strict=True))
    proj=dict(zip(a.COLUMNS,p,strict=True))
    dx,dz=p[0]-p[2],p[1]-p[3]
    stop=p[9]/120
    return dict(step=obs['step'],elapsedMs=obs['elapsed']/3,current=cur,projected=proj,
                underInput=d.hypot(dx,dz),afterCoast=d.hypot(dx-stop*p[6],dz-stop*p[7]))


def focus_data(focus):
    result={}
    for ms in (95,100):
        p,r=[row for row in focus['rows'] if row['order']['startMs']==1629 and row['second']==ms]
        assert p['results']==r['results'] and p['target']==327 and p['change']==95
        ref=p['results'][0]
        assert ref['bookings'][-1]['shared']==[46838]
        trace=[decision(z) for z in ref['log'] if 325<=z['step']<=328]
        assert trace[1]['underInput']>.9>trace[1]['afterCoast'] and trace[2]['underInput']<.9
        measures=q.profile(p)
        assert [measures[k]['command'][0] for k in RULES]==[328,327,326,325]
        near=measures['turn']
        assert near['step']==328 and abs(near['minimum']-.7134317705832417)<1e-9
        assert all(measures[k]['minimum']>.9 for k in RULES[1:])
        result[str(ms)]=dict(readings=trace,outcomes=measures)
    return result


def failed(rows,index):
    result=[]
    for r in rows:
        z=r['results'][index]
        if not z['follower']['brake'] or z['gap']>=.9:
            continue
        result.append(dict(start=r['order']['startMs'],burst=r['order']['burstMs'],step=r['target'],
                           first=r['change'],second=r['second'],brake=z['follower']['brake'],
                           closest=z['closest'],gap=z['gap'],ms=z['withinMs']))
    return sorted(result,key=lambda x:x['gap'])[:5]


def evaluate(rows,tag,report):
    if tag=='dense':
        assert [(r['order']['startMs'],r['target'],r['change'],r['second'],r['allyFirst']) for r in rows]==[
            (depart,step,x,y,o) for depart in (1628,1629) for step in range(325,329)
            for x,y in PAIRS for o in (False,True)]
    for i,name in enumerate(q.ORDERS):
        visits=rows[i::2]
        assert all(r['allyFirst']==bool(i) for r in visits)
        if tag!='marker':
            for r in visits:
                for t in r['results']:
                    assert t['gap']==min(t['minGap'],t['sample'][3] if t['sample'] else float('inf'))
                    assert t['withinMs']==sum(y-x for x,y in t['spans'])
        aggregate=summary(visits)
        reserve=aggregate['reserve']
        assert not any(reserve[k] for k in ('plans','reservations','walls','laterLeader','duringPause','overlapsAdded'))
        if tag in ('stress','grid','jitter','marker','dense'):
            assert reserve['misses']==reserve['noBrakeClose']==0
        for index,k in enumerate(RULES):
            if aggregate[k]['misses']:
                aggregate[k]['examples']=failed(visits,index)
        if tag=='jitter':
            for ms in (95,100):
                row=next(r for r in visits if r['order']['startMs']==1629 and
                         (r['target'],r['change'],r['second'])==(327,95,ms))
                for r in row['results']:
                    ref=report['focus'][str(ms)]['outcomes'][r['rule']]
                    assert ref['minimum']==r['gap'] and ref['arrivalMs']==r['thirds']/3 and ref['allyArrivalMs']==r['finish']/3
        if tag=='pairs':
            for ms in (2640,2750):
                report[name][str(ms)]=summary([r for r in visits if r['order']['startMs']==ms])
        if tag=='marker':
            for r in visits:
                assert all(z['tape']==r['results'][0]['tape'] for z in r['results'][1:])
        if tag=='idle':
            assert all(t['still']>=17 for r in visits for t in r['results'])
        report[name][tag]=aggregate


def analyze(packed,focus,dense,residual,work=None):
    base=a.read(a.HERE,'replay')
    assert packed['mapRevision']==focus['mapRevision']==dense['mapRevision']==base['mapRevision']
    report=dict(server=packed['server'],mapRevision=focus['mapRevision'],focus=focus_data(focus),
                **{k:{} for k in q.ORDERS})
    left,right=residual['rows']
    assert residual['mapRevision']==packed['mapRevision'] and left['results']==right['results']
    report['residual']=q.profile(left)
    assert report['residual']['reserve']['step']==368
    assert len(report['residual']['reserve']['spans'])==2
    for tag in TAGS:
        batch=source(base,tag)
        if work is not None:
            raw=prep(bench.load(work/(tag+'.json')),tag)
            assert raw['mapRevision']==focus['mapRevision']
            rows=raw['rows']
            packed['sweeps'][tag]=compact(rows,batch)
        else:
            rows=reconstruct(packed['sweeps'][tag],batch)
        evaluate(rows,tag,report)
        if tag=='all':
            for row in (left,right):
                old=next(x for x in rows if d.key(x)==d.key(row))
                for before,after in zip(old['results'],row['results'],strict=True):
                    assert all(before[k]==after[k] for k in d.STABLE if k!='follower')
    evaluate(dense['rows'],'dense',report)
    return report


def seal(work,out):
    work=work.resolve()
    out.mkdir(parents=True,exist_ok=True)
    focus=bench.load(work/'focus.json')
    for row in focus['rows']:
        if row['order']['startMs']!=1629:
            for r in row['results']:
                del r['tape'],r['log'],r['samples']
    dense=prep(bench.load(work/'dense.json'),'dense')
    packets=dict(server=(work/'server.sha256').read_text(),mapRevision=focus['mapRevision'],sweeps={})
    residual=bench.load(work/'residual.json')
    report=analyze(packets,focus,dense,residual,work)
    for k,z in zip(('replay','focus','dense','residual'),(packets,focus,dense,residual)):
        q.zipped(out/(k+'.json.gz'),z)
    a.write(out/'comparison.json',report)


def rotation(out):
    labels=dict(zip(RULES,d.RULES))
    def prep_timing(data):
        return dict(data,rows=[dict(r,results=[dict(z,rule=labels[z['rule']]) for z in r['results']])
                    for r in data['rows']])
    inputs=[a.read(out,k) for k in ('timing','profile','focus')]
    report=d.rotation(*(prep_timing(data) for data in inputs))
    for k in ('all','case1700'):
        report[k]={name:report[k][labels[name]] for name in RULES}
    from statistics import median
    for ms in (95,100):
        times={k:[[],[]] for k in RULES}
        for phase,group in enumerate(inputs[:2]):
            rows=[r for r in group['rows'] if r['order']['startMs']==1629 and r['second']==ms]
            assert len(rows)==48
            for row in rows[8:]:
                for z in row['results']:
                    times[z['rule']][phase].append(z['ticks']*1e6/group['frequency'] if phase else z['span']/10)
        report['second'+str(ms)]={k:dict(tripMedianUs=median(trips),checksMedianUs=median(checks),count=len(trips))
                                   for k,(trips,checks) in times.items()}
    return report


def timing(pub,work,out):
    assert (work/'server.sha256').read_text()==bench.load(out/'comparison.json')['server']
    capture(pub,work,['timing','profile'])
    for mode in ('timing','profile'):
        q.zipped(out/(mode+'.json.gz'),bench.load(work/(mode+'.json')))
    measured=rotation(out)
    a.write(out/'cost.json',measured)
    assert measured==bench.load(out/'cost.json')
    print(measured['all'])


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('capture','seal','timing','verify'))
    parser.add_argument('paths',type=Path,nargs='*')
    parser.add_argument('--out',type=Path,default=HERE)
    args=parser.parse_args()
    if not __debug__:
        parser.error('Enable assertions.')
    if args.action=='capture':
        build(*args.paths)
        capture(*args.paths,['focus',*TAGS])
        dense(*args.paths)
        residual(*args.paths)
    elif args.action=='seal':
        seal(*args.paths,args.out)
    elif args.action=='timing':
        timing(*args.paths,args.out)
    else:
        assert analyze(*(a.read(args.out,k) for k in ('replay','focus','dense','residual')))==bench.load(args.out/'comparison.json')
        assert rotation(args.out)==bench.load(args.out/'cost.json')
        print('Verified both planning orders, all Airwave controls, extra 95 ms grid and matched timing.')
