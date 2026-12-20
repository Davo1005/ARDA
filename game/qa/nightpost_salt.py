"""Private Salt Archive test of an earlier braking decision. No game changes."""
import hashlib
import json
import os
from math import hypot
from pathlib import Path
from argparse import ArgumentParser
import quilltip_salt as q

QA,bench=q.QA,q.bench
HERE=bench.ARCHIVE/'nightpost/salt'
RULES=('soon','stop','lean','along')
SETS=('stress','pairs','idle','single','early','edge','all')
CLOCKS=(2,16,40,67,95,100)
CHECKS=('focus','timing','profile')
GRID=('soon','stop','along')


def build(pub,work,prepare=True):
    pub,work=pub.resolve(),work.resolve()
    if prepare:
        q.build(pub,work)
    s=bench.replace((work/'Test.cs').read_text(),json.dumps(q.RULES),json.dumps(RULES))
    def swap(a,b):
        nonlocal s
        s=bench.replace(s,a,b)
    swap('QUILLTIP_MODE','NIGHTPOST_MODE')
    swap('o.StartMs==1700?[[0,0]]','o.StartMs==1700?[[100,75]]')
    swap('o.StartMs==1700?0:o.StartMs==2640','o.StartMs==1700?336:o.StartMs==2640')
    swap('((mode=="early" || stress) && rule=="ratio" && elapsed>=start)',
         '((mode=="early" || stress) && elapsed>=start)')
    (work/'Cases.cs').write_bytes(s.encode())
    x=bench.replace((work/'Exit.cs').read_text(),'if (Brake==0 && Closing(a,b,shared))',
        'if (Brake==0 && (Closing(a,b,shared) || Entry.Warn(rule,a,b,shared,world,ref ux,ref uz)))')
    x=bench.replace(x,'ExitTest.Hold(rule,','ExitTest.Hold("clear",')
    (work/'Entry.cs').write_bytes(x.encode())
    exe=bench.original.tw.build(work,pub,[work/'TrialRoute.cs',work/'Replay.cs',QA/'undertow_forecast.cs',
        work/'Schedules.cs',work/'Separation.cs',work/'Gap.cs',QA/'goldtrace_salt.cs',QA/'sealwake_salt.cs',
        work/'Cases.cs',QA/'loomshade_salt.cs',work/'Half.cs',work/'Entry.cs',
        QA/'quilltip_salt.cs',QA/'quilltip_salt_start.cs',QA/'nightpost_salt.cs'])
    (work/'nightpost.txt').write_text(str(exe))


def capture(pub,work,modes):
    pub,work=pub.resolve(),work.resolve()
    assert (work/'server.sha256').read_text()==hashlib.sha256((pub/'PrismYard.Server.dll').read_bytes()).hexdigest()
    for mode in modes:
        os.environ['NIGHTPOST_MODE']=mode
        bench.original.run('dotnet',(work/'nightpost.txt').read_text(),pub,work/(mode+'.json'),'wide')


def dense(pub,work):
    """Three-rule controls with a separate timing grid straddling the brake decision."""
    pub,work=pub.resolve(),work.resolve()
    sub=work/'grid'
    sub.mkdir(exist_ok=True)
    source=(work/'Cases.cs').read_text()
    source=bench.replace(source,json.dumps(RULES),json.dumps(GRID))
    source=bench.replace(source,'stress?330:', 'stress?328:')
    source=bench.replace(source,'stress?366:', 'stress?339:')
    source=bench.replace(source,'stress?[[1,100],[100,1],[33,75],[75,33],[75,100],[100,75]]',
                        'stress?'+json.dumps([[a,b] for a in CLOCKS for b in CLOCKS]))
    (sub/'Grid.cs').write_bytes(source.encode())
    exe=bench.original.tw.build(sub,pub,[work/'TrialRoute.cs',work/'Replay.cs',QA/'undertow_forecast.cs',
        work/'Schedules.cs',work/'Separation.cs',work/'Gap.cs',QA/'goldtrace_salt.cs',QA/'sealwake_salt.cs',
        sub/'Grid.cs',QA/'loomshade_salt.cs',work/'Half.cs',work/'Entry.cs',
        QA/'quilltip_salt.cs',QA/'quilltip_salt_start.cs',QA/'nightpost_salt.cs'])
    os.environ['NIGHTPOST_MODE']='stress'
    bench.original.run('dotnet',exe,pub,work/'grid.json','wide')


def key(r):
    return r['order'],r['target'],r['change'],r['second'],r['holder'],r['allyFirst']


def near(r):
    windows=r['samples']['windows']
    z=min(windows,key=lambda x:x['min'],default=None)
    minimum=min([r['minGap']]+[v['min'] for v in windows])
    spans=q.spans(windows)
    return dict(gap=minimum,withinMs=sum(b-a for a,b in spans),closest=z['step'] if z and z['min']==minimum else None)


def pack(raw,tag):
    # Full movement tapes are in the focus replay. Keep a compact timeline
    # of all sampled sub-diameter intervals and the closest point elsewhere.
    for row in raw['rows']:
        for r in row['results']:
            assert not r.pop('tape') and not r['follower']['journal']
            r['checks']=r['samples']['endChecks']
            r['spans']=q.spans(r['samples']['windows'])
            r.update(near(r))
            z=min(r.pop('samples')['windows'],key=lambda v:v['min'],default=None)
            r['sample']=[z[k] for k in ('step','elapsed','atMs','min')] if z else None
            if tag in ('early','stress','grid'):
                assert (r['gap']<.9)==bool(r['spans'])
    return raw


STABLE=('steps','thirds','finish','end','plans','allyPlans','bookings','hits','allyHits',
        'restore','minGap','brake','resume','follower','allyDone')


def compare(raw,tag,prior=None):
    dense=tag=='grid'
    expected=dict(stress=222,pairs=360,idle=6,single=336,early=1005,edge=1505,all=2735,grid=432)
    assert len(raw['rows'])==2*expected[tag]
    if dense:
        assert [(r['target'],r['change'],r['second'],r['allyFirst']) for r in raw['rows']]==[
            (step,a,b,order) for step in range(328,340) for a in CLOCKS for b in CLOCKS for order in (False,True)]
    else:
        assert prior['mapRevision']==raw['mapRevision']
        for row,p in zip(raw['rows'],prior['rows'],strict=True):
            assert key(row)==key(p)
            before=p['results'][0]
            actual=row['results'][0]
            for field in STABLE:
                if field=='follower':
                    assert all(before[field][k]==v for k,v in actual[field].items() if k!='journal')
                else:
                    assert actual[field]==before[field],(tag,key(row),field)
    for row in raw['rows']:
        results=row['results']
        assert [r['rule'] for r in results]==list(GRID if dense else RULES)
        for r in results:
            assert r['gap']==min(r['minGap'],r['sample'][3] if r['sample'] else float('inf'))
            assert r['withinMs']==sum(b-a for a,b in r['spans'])
            if tag=='idle':
                assert r['still']>=17 and (not r['follower']['brake'] or r['follower']['brake']>414)
            if r['follower']['brake']:
                assert r['checks']>=r['steps']-r['follower']['brake']+1 and r['finish']


def stats(rows):
    summary={'count':len(rows)}
    for j,name in enumerate(r['rule'] for r in rows[0]['results']):
        tests=[(r,r['results'][0],r['results'][j]) for r in rows]
        active=[t for t in tests if t[2]['follower']['brake']]
        both=[(v['finish']-b['finish'])/3 for r,b,v in tests if b['finish'] and v['finish']]
        lead=[(v['thirds']-b['thirds'])/3 for r,b,v in tests]
        worst=min(active,key=lambda t:t[2]['gap'],default=None)
        def changed(*keys):
            return sum(any(v[k]!=b[k] for k in keys) for r,b,v in tests)
        summary[name]=dict(active=len(active),misses=sum(v['gap']<.9 for r,b,v in active),
            noBrakeClose=sum(not v['follower']['brake'] and v['gap']<.9 for r,b,v in tests),
            newBrakes=sum(not b['follower']['brake'] for r,b,v in active),
            advanced=sum(v['follower']['brake']<b['follower']['brake'] for r,b,v in active),
            extraBrakeClear=sum(not b['follower']['brake'] and b['gap']>=.9 for r,b,v in active),
            skipped=sum(bool(b['follower']['brake']) and not v['follower']['brake'] for r,b,v in tests),
            overlapsCleared=sum(b['gap']<.9<=v['gap'] for r,b,v in tests),
            overlapsAdded=sum(v['gap']<.9<=b['gap'] for r,b,v in tests),
            totalMs=sum(v['withinMs'] for r,b,v in active),
            plans=changed('plans','allyPlans'),reservations=changed('bookings'),walls=changed('hits','allyHits'),
            leaderChanges=changed('thirds'),latestLeader=max(lead),earliestLeader=min(lead),
            finishes=len(both),delayed=sum(x>0 for x in both),earlier=sum(x<0 for x in both),
            latest=max(both,default=None),earliest=min(both,default=None),
            worst=dict(start=worst[0]['order']['startMs'],burst=worst[0]['order']['burstMs'],
                       target=worst[0]['target'],first=worst[0]['change'],second=worst[0]['second'],
                       step=worst[2]['follower']['brake'],resume=worst[2]['follower']['resume'],
                       gap=worst[2]['gap'],withinMs=worst[2]['withinMs'],closest=worst[2]['closest']) if worst else None)
    return summary


def stopping(case):
    positions=case['results'][0]['tape']
    result=[]
    for step in range(331,338):
        _,ms,ax,az,bx,bz,vx,vz,wx,wz=positions[step-1][:10]
        va,vb=hypot(vx,vz),hypot(wx,wz)
        x,z=ax-bx,az-bz
        def coast(delay):
            # Both actors are on level ground, with move scale 1.
            return hypot(x+vx*(delay+va/120)-wx*(delay+vb/120),z+vz*(delay+va/120)-wz*(delay+vb/120))
        result.append(dict(step=step,ms=ms,now=hypot(x,z),speedA=va,speedB=vb,
                    align=(vx*wx+vz*wz)/(va*vb),along=(x*wx+z*wz)/vb,
                    brakeA=va**2/120,brakeB=vb**2/120,bothNeutral=coast(0),after100=coast(.1)))
    assert result[1]['after100']>.9>result[2]['after100']
    return result


def rotation(cost,profile,focus):
    # Reuse the four-position Quilltip rotation. Its first label is the
    # fixed reference, so map rule names by index in a temporary view.
    labels=dict(zip(RULES,q.RULES))
    def remap(data):
        return dict(data,rows=[dict(row,results=[dict(r,rule=labels[r['rule']]) for r in row['results']])
                               for row in data['rows']])
    timing=q.timing(remap(cost),remap(profile),remap(focus))
    for k in ('all','case1700'):
        timing[k]={name:timing[k][labels[name]] for name in RULES}
    return timing


def repeat(out,pub=None,work=None):
    if pub:
        work=work.resolve()
        pub=pub.resolve()
        assert (work/'server.sha256').read_text()==bench.load(out/'comparison.json')['server']
        assert hashlib.sha256((pub/'PrismYard.Server.dll').read_bytes()).hexdigest()==(work/'server.sha256').read_text()
        for mode in ('timing','profile'):
            os.environ['NIGHTPOST_MODE']=mode
            file=work/('repeat-'+mode+'.json')
            bench.original.run('dotnet',(work/'nightpost.txt').read_text(),pub,file,'wide')
        for mode in ('timing','profile'):
            q.zipped(out/('repeat-'+mode+'.json.gz'),bench.load(work/('repeat-'+mode+'.json')))
    data=rotation(*(bench.load(out/(k+'.json.gz')) for k in ('repeat-timing','repeat-profile','focus')))
    dest=out/'repeat.json'
    if pub:
        dest.write_bytes((json.dumps(data,indent=2)+'\n').encode())
    assert data==bench.load(dest)
    if pub:
        print(data['all'])


def analyze(sources,focus,cost,profile):
    case=[r for r in focus['rows'] if r['order']['startMs']==1700]
    assert len(case)==2 and case[0]['results']==case[1]['results']
    detail=q.profile(case[0])
    assert detail['soon']['command'][0]==337 and detail['soon']['step']==347
    assert detail['stop']['command'][0]==333
    timing=rotation(cost,profile,focus)
    report=dict(server=focus['server'],mapRevision=focus['mapRevision'],timing=timing,
                focus=detail,decisions=stopping(case[0]),**{order:{} for order in q.ORDERS})
    history=bench.load(q.HERE/'start.json.gz')
    for tag in (*SETS,'grid'):
        raw=sources(tag)
        assert raw['mapRevision']==report['mapRevision']
        compare(raw,tag,history.get(tag))
        for i,order in enumerate(q.ORDERS):
            rows=raw['rows'][i::2]
            assert all(r['allyFirst']==bool(i) for r in rows)
            report[order][tag]=stats(rows)
            if tag=='pairs':
                for ms in (2640,2750):
                    report[order][str(ms)]=stats([r for r in rows if r['order']['startMs']==ms])
            if tag=='early':
                boundary=[]
                for r in rows:
                    if r['order']['burstMs'] or r['order']['startMs'] not in (1628,1629):
                        continue
                    s=r['results'][-1]
                    boundary.append(dict(start=r['order']['startMs'],brake=s['follower']['brake'],
                                        plans=s['plans'],shared=[b['shared'] for b in s['bookings']],
                                        minimum=s['gap'],step=s['closest'],spans=s['spans']))
                assert [b['brake'] for b in boundary]==[0,332]
                report[order]['boundary']=boundary
            axial=report[order][tag]['along']
            assert all(axial[k]==0 for k in ('newBrakes','skipped','plans','walls','reservations',
                                               'leaderChanges','overlapsAdded','misses'))
            if tag=='grid':
                assert axial['active']==432 and axial['overlapsCleared']==43
            if tag=='stress':
                assert report[order][tag]['stop']['misses']==0
                assert report[order][tag]['stop']['active']==222
                assert report[order][tag]['soon']['misses']==8
                chosen=next(r for r in rows if key(r)==key(case[i]))
                for k,measurement in enumerate(detail.values()):
                    assert measurement['minimum']==chosen['results'][k]['gap']
    return report


def seal(work,out):
    out.mkdir(exist_ok=True,parents=True)
    def read(tag):
        data=pack(bench.load(work/(tag+'.json')),tag)
        q.zipped(out/(tag+'.json.gz'),data)
        return data
    checks=[]
    for name in CHECKS:
        data=bench.load(work/(name+'.json'))
        if name=='focus':
            data['server']=(work/'server.sha256').read_text()
            for row in data['rows']:
                if row['order']['startMs']!=1700:
                    for r in row['results']:
                        del r['tape'],r['samples']
        checks.append(data)
        q.zipped(out/(name+'.json.gz'),data)
    report=analyze(read,*checks)
    (out/'comparison.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('action',choices=('capture','timing','seal','repeat','verify'))
    p.add_argument('paths',type=Path,nargs='*')
    p.add_argument('--out',type=Path,default=HERE)
    args=p.parse_args()
    if not __debug__:
        p.error('Use Python with assertions enabled')
    if args.action=='capture':
        build(*args.paths)
        capture(*args.paths,['focus',*SETS])
        dense(*args.paths)
    elif args.action=='timing':
        capture(*args.paths,['timing','profile'])
    elif args.action=='repeat':
        repeat(args.out,*args.paths)
    elif args.action=='seal':
        seal(*args.paths,args.out)
    else:
        def read(tag):
            return bench.load(args.out/(tag+'.json.gz'))
        assert analyze(read,*(read(n) for n in CHECKS))==bench.load(args.out/'comparison.json')
        if (args.out/'repeat.json').exists():
            repeat(args.out)
        print('Verified Quilltip replay, both planning orders, timing and extra clock grid.')
