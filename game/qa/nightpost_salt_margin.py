"""Trace the two remaining 95 ms cases, using copies of the private risk policy."""
from pathlib import Path
import os
import json
from argparse import ArgumentParser
import nightpost_salt as d

QA,bench=d.QA,d.bench
RULES=('stop','along','pad','wide')


def capture(pub,work):
    pub,work=pub.resolve(),work.resolve()
    sub=work/'pad'
    sub.mkdir(exist_ok=True)
    source=(work/'Cases.cs').read_text()
    source=bench.replace(source,json.dumps(d.RULES),json.dumps(RULES))
    source=bench.replace(source,'stress?366:', 'stress?330:')
    source=bench.replace(source,'stress?[[1,100],[100,1],[33,75],[75,33],[75,100],[100,75]]',
                        'stress?[[95,95],[95,100]]')
    source=bench.replace(source,'bool focus=mode=="focus"', 'bool focus=mode=="stress"')
    (sub/'Probe.cs').write_bytes(source.encode())
    src=bench.replace((QA/'nightpost_salt.cs').read_text(),
        'if ((rule=="along"?rx*x+rz*z:double.Hypot(rx,rz))>diameter) return false;',
        '''double limit=diameter+(rule=="pad"?.06:rule=="wide"?.12:0);
        if ((rule=="along"?rx*x+rz*z:double.Hypot(rx,rz))>limit) return false;''')
    (sub/'Margin.cs').write_bytes(src.encode())
    exe=bench.original.tw.build(sub,pub,[work/'TrialRoute.cs',work/'Replay.cs',QA/'undertow_forecast.cs',
        work/'Schedules.cs',work/'Separation.cs',work/'Gap.cs',QA/'goldtrace_salt.cs',QA/'sealwake_salt.cs',
        sub/'Probe.cs',QA/'loomshade_salt.cs',work/'Half.cs',work/'Entry.cs',
        QA/'quilltip_salt.cs',QA/'quilltip_salt_start.cs',sub/'Margin.cs'])
    os.environ['NIGHTPOST_MODE']='stress'
    bench.original.run('dotnet',exe,pub,work/'margin.json','wide')


def check(raw,out):
    grid=bench.load(out/'grid.json.gz')
    assert raw['mapRevision']==grid['mapRevision']
    rows=raw['rows']
    assert [(r['target'],r['change'],r['second'],r['allyFirst']) for r in rows]==[
        (330,95,ms,flag) for ms in (95,100) for flag in (False,True)]
    result={}
    for i,r in enumerate(rows):
        assert [z['rule'] for z in r['results']]==list(RULES)
        previous=next(v for v in grid['rows'] if d.key(v)==d.key(r))
        for tested,old in zip(r['results'][:2],previous['results'][1:],strict=True):
            assert all(tested[k]==old[k] for k in d.STABLE if k!='follower')
            assert d.near(tested)['gap']==old['gap']
        assert r['results']==rows[i//2*2]['results']
        measurements=d.q.profile(r)
        assert measurements['stop']['minimum']<.9 and measurements['stop']['command'][0]==332
        assert all(measurements[k]['minimum']>.9 and measurements[k]['command'][0]==331 for k in RULES[1:])
        _,time,ax,az,bx,bz,vx,vz,wx,wz,*_=r['results'][0]['tape'][330]
        a=d.hypot(vx,vz)
        b=d.hypot(wx,wz)
        x=ax-bx+vx*(.1+a/120)-wx*(.1+b/120)
        z=az-bz+vz*(.1+a/120)-wz*(.1+b/120)
        result[str(r['second'])]=dict(inputMs=time,radial=d.hypot(x,z),along=(x*wx+z*wz)/b,tests=measurements)
    return result


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('action',choices=('capture','verify'))
    p.add_argument('paths',type=Path,nargs='*')
    p.add_argument('--out',type=Path,default=d.HERE)
    args=p.parse_args()
    if not __debug__:
        p.error('Enable assertions.')
    path=args.out/'margin.json.gz'
    detail=args.out/'margin.json'
    if args.action=='capture':
        capture(*args.paths)
        raw=bench.load(args.paths[1]/'margin.json')
        report=check(raw,args.out)
        d.q.zipped(path,raw)
        detail.write_bytes((json.dumps(report,indent=2)+'\n').encode())
    assert check(bench.load(path),args.out)==bench.load(detail)
    print('Verified both 95 ms residuals in each planning order.')
