"""Record where the Frostwheel 94/60 ms return loses 45 ms against Typebar."""
from argparse import ArgumentParser
from gzip import compress, decompress
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory

QA = Path(__file__).resolve().parent
OUT = QA.parent/'verification/arda-worlds/tiller/return'


def capture(publication):
    import spoke_trace as visitor
    with TemporaryDirectory() as temporary:
        folder = Path(temporary)
        project = folder/'Visitor.csproj'
        code = visitor.driver().replace('schedules[3][3] = 99;', 'schedules[3][3] = 94;')
        code = code.replace('schedules[3][7] = 54;', 'schedules[3][7] = 60;')
        project.write_bytes((QA/'wheeltrack_checks.csproj').read_bytes().replace(b'wheeltrack_checks.cs',b'Visitor.cs'))
        (folder/'Visitor.cs').write_text(code,encoding='utf8')
        visitor.run('dotnet','build',project,'-c','Release','--artifacts-path',folder/'obj',
                    '-o',folder/'bin',f'-p:GameDir={publication.resolve()}','-v:q')
        result = folder/'return.json'
        visitor.run('dotnet',folder/'bin/BotNavigationChecks.dll',publication,result,'99',visitor.ice.PRIOR)
        return result.read_bytes()


def compare(a,b):
    def visit(document,seat):
        return document['traces'][seat+'/opposing-spawn']
    result = {}
    for seat in ('a2','c2'):
        runs = [visit(r,seat) for r in (a,b)]
        assert runs[0]['plans']==runs[1]['plans'] and len(runs[0]['plans'])==1
        x,y = (r['frames'] for r in runs)
        for frames in (x,y):
            assert all(f['dt']==[3,71,36,94,5,43,2,60][i%8] and f['grounded']
                       and not f['contacts'] for i,f in enumerate(frames))
        result[seat] = dict(typebarMs=x[-1]['elapsedMs'],tillerMs=y[-1]['elapsedMs'],
             firstChange=next(i for i,(u,v) in enumerate(zip(x,y)) if u!=v))
    assert result['a2']==dict(typebarMs=11199,tillerMs=11244,firstChange=96)
    assert result['c2']['tillerMs']==13711
    focus=visit(b,'a2')
    point=focus['plans'][0]['points'][-1]
    frames=focus['frames']
    distances={str(f['tick']):round(1000*math.hypot(f['x']-point['x'],f['z']-point['z']),4)
               for f in frames[278:]}
    assert frames[278]['z']>point['z']>frames[279]['z']
    assert min(distances[str(t)] for t in range(278,285))>75>distances['285']
    return dict(tiller=b['server'],typebar=a['server'],runs=result,goal=point,arrivalRadiusMm=75,
                distanceMm=distances,exitSelection=[next(f['tick'] for f in visit(r,'a2')['frames']
                if f['cursor']==136) for r in (a,b)])


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('action',choices=('verify','capture'))
    cli.add_argument('--typebar',type=Path)
    cli.add_argument('--tiller',type=Path)
    args=cli.parse_args()
    if args.action=='capture':
        OUT.mkdir(parents=True,exist_ok=True)
        for tag,build in [('typebar',args.typebar),('tiller',args.tiller)]:
            (OUT/(tag+'.json.gz')).write_bytes(compress(capture(build),mtime=0))
    report=compare(*(json.loads(decompress((OUT/(k+'.json.gz')).read_bytes())) for k in ('typebar','tiller')))
    summary=OUT/'comparison.json'
    if args.action=='capture':
        summary.write_bytes((json.dumps(report,indent=2)+'\n').encode())
    assert report==json.loads(summary.read_bytes())
    print(report)
