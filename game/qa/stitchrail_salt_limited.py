"""Check an extra 50 ms only when the wider warning first notices a conflict."""
import json
import os
from pathlib import Path
from argparse import ArgumentParser

import stitchrail_salt as s

b,a,d,q,QA,bench=s.b,s.a,s.d,s.q,s.QA,s.bench


def capture(pub,work):
    pub,work=pub.resolve(),work.resolve()
    sub=work/'selective'
    sub.mkdir(exist_ok=True)
    source=bench.replace((work/'Second.cs').read_text(),json.dumps(s.RULES),'["limited"]')
    source=source[:source.index('                        bool observe=')]+'''
                        bool observe=focus || follower.Advanced;
'''+source[source.index('                        samples.Ceiling='):]
    (sub/'Single.cs').write_bytes(source.encode())
    policy=bench.replace((work/'Hold.cs').read_text(),'private double ux,uz;',
                         'private double ux,uz; public bool Advanced {get;private set;}')
    policy=bench.replace(policy,'SlowTurn.Warn(rule,a,b,shared,world,ref ux,ref uz)',
        '''SlowTurn.Warn("reserve",a,b,shared,world,ref ux,ref uz) ||
            (Advanced=SlowTurn.Warn("entry",a,b,shared,world,ref ux,ref uz))''')
    policy=bench.replace(policy,'SecondPass.Hold(rule,elapsed-Start,offset,along);',
        '''SecondPass.Hold("reserve",elapsed-Start,offset,along) ||
                    (Advanced && elapsed-Start<1950 && offset<2*Arena.PlayerRadius+.06);''')
    (sub/'Policy.cs').write_bytes(policy.encode())
    exe=bench.original.tw.build(sub,pub,[work/'TrialRoute.cs',work/'Replay.cs',QA/'undertow_forecast.cs',
        work/'Schedules.cs',work/'Separation.cs',work/'Gap.cs',QA/'goldtrace_salt.cs',QA/'sealwake_salt.cs',
        sub/'Single.cs',QA/'loomshade_salt.cs',work/'Half.cs',sub/'Policy.cs',QA/'quilltip_salt.cs',
        QA/'quilltip_salt_start.cs',QA/'nightpost_salt.cs',QA/'airwave_salt.cs',work/'Warning.cs',QA/'stitchrail_salt.cs'])
    for k in ('residual','all','marker','idle','pairs','single','stress','grid','dense','jitter','edge','early'):
        os.environ['STITCHRAIL_MODE']=k
        bench.original.run('dotnet',exe,pub,sub/(k+'.json'),'wide')


def key_stats(rows):
    return a.digest([[z[k] for k in d.STABLE] for z in rows])


def analyze(data,work=None):
    airwave=a.read(a.HERE,'replay')
    boundleaf=a.read(b.HERE,'replay')
    report={key:{} for key in q.ORDERS}
    for tag in s.TAGS:
        baseline=s.source(airwave,boundleaf,tag)
        if work:
            raw=bench.load(work/'selective'/(tag+'.json'))
            assert raw['mapRevision']==boundleaf['mapRevision']
            changed=[]
            runs=[]
            for i,(r,x) in enumerate(zip(raw['rows'],baseline,strict=True)):
                assert d.key(r)==d.key(x)
                z,=r['results']
                flag=z['follower'].pop('advanced')
                if flag:
                    z.update(d.near(z))
                    del z['samples'],z['log']
                    changed.append([i,z])
                runs.append(z)
            data[tag]=dict(changed=changed,digest=key_stats(runs))
        packet=data[tag]
        for r in baseline:
            r['results']=r['results'][:2]
            r['results'][1]['rule']='limited'
        for i,item in packet['changed']:
            ref=baseline[i]['results'][0]
            assert item['follower']['brake'] and (
                not ref['follower']['brake'] or item['follower']['brake']<ref['follower']['brake'])
            baseline[i]['results'][1]=item
        assert packet['digest']==key_stats([r['results'][1] for r in baseline])
        for i,order in enumerate(q.ORDERS):
            rows=baseline[i::2]
            result=d.stats(rows)['limited']
            result['count']=len(rows)
            result['examples']=b.failed(rows,1)
            if tag in ('stress','grid','jitter','dense','marker'):
                assert not packet['changed'] and result['misses']==result['noBrakeClose']==0
            report[order][tag]=result
    if work:
        rows=bench.load(work/'selective/residual.json')['rows']
        assert rows[0]['results']==rows[1]['results']
        data['case']=rows[0]
    report['case']=q.profile(data['case'])['limited']
    assert report['case']['release'][0]==352 and report['case']['minimum']>.9
    return report


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('capture','seal','verify'))
    parser.add_argument('paths',type=Path,nargs='*')
    parser.add_argument('--out',type=Path,default=s.HERE)
    args=parser.parse_args()
    if not __debug__:
        parser.error('Enable assertions')
    if args.action=='capture':
        capture(*args.paths)
    elif args.action=='seal':
        args.out.mkdir(exist_ok=True,parents=True)
        data={}
        report=analyze(data,args.paths[0])
        q.zipped(args.out/'limited.json.gz',data)
        a.write(args.out/'limited.json',report)
    else:
        assert analyze(a.read(args.out,'limited'))==bench.load(args.out/'limited.json')
        print('Verified selective hold and both planning orders.')
