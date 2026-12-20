"""Run every integral second interval from 1 through 100 ms in the eastern loft."""
from argparse import ArgumentParser
from collections import Counter
from gzip import compress, decompress
import json
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parents[1] / 'verification/arda-worlds/tiller/traces'
STEPS = [[3, i, 36, 100, 5, 43, 2, 56] for i in range(1, 101)]


def capture(folder, package):
    from caprail_trace import harness, run
    qa = Path(__file__).parent
    folder.mkdir(parents=True)
    project = folder/'Visit.csproj'
    project.write_bytes((qa/'wheeltrack_checks.csproj').read_bytes().replace(b'wheeltrack_checks.cs', b'Visit.cs'))
    code = harness()
    start = code.index('int[][] intervals=')
    begin = code.index('var trials=new List<object>();', start)
    end = code.index('if(args.Length==3&&args[2]=="bench")', begin)
    loop = code[begin:end]
    assert loop.count('foreach(bool east in new[]{true,false})') == 1
    loop = loop.replace('foreach(bool east in new[]{true,false})', 'foreach(bool east in new[]{true})')
    code = code[:start] + 'int[][] intervals=' + json.dumps(STEPS) + ';\n' + loop
    (folder/'Visit.cs').write_text(code, encoding='utf8')
    run('dotnet', 'build', project, '-c', 'Release', '--artifacts-path', folder/'obj',
        '-o', folder/'bin', f'-p:GameDir={package.resolve()}', '-v:q')
    out = folder/'raw.json'
    run('dotnet', folder/'bin/BotNavigationChecks.dll', package, out, 'all90')
    raw = json.loads(out.read_bytes())
    assert raw['intervals'] == STEPS
    return raw


def compare(before, after):
    assert before['mapRevision'] == after['mapRevision']
    assert before['server'] != after['server']
    assert before['intervals'] == after['intervals'] == STEPS
    seen = set()
    changes = Counter()
    for a,b in zip(before['trials'],after['trials'],strict=True):
        key = lambda row:(row['schedule']+1,row['phase'],row['id'],row['facing'])
        k = key(a)
        assert k == key(b) and k not in seen and a['east'] and b['east']
        seen.add(k)
        assert a['plans'] == b['plans'] and len(a['plans']) == 1
        assert a['arrived'] and b['arrived'] and not a['contacts'] and not b['contacts'], k
        if a['ms'] != b['ms']:
            changes[(k[0],b['ms']-a['ms'])] += 1
    assert len(seen) == 25600
    return dict(servers=[before['server'],after['server']],revision=before['mapRevision'],
                visits=len(seen),earlier=sum(n for (_,d),n in changes.items() if d<0),
                later=sum(n for (_,d),n in changes.items() if d>0),
                equal=len(seen)-sum(changes.values()),
                changes=[dict(second=i,deltaMs=d,visits=n) for (i,d),n in sorted(changes.items())])


if __name__ == '__main__':
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('action', choices=['before','after','compare','verify'])
    cli.add_argument('build', nargs='?', type=Path)
    args = cli.parse_args()
    HERE.mkdir(parents=True,exist_ok=True)
    def archive(key):
        return HERE/('clocks-'+key+'.json.gz')
    if args.action in ('before','after'):
        with TemporaryDirectory() as path:
            result = capture(Path(path)/'build', args.build)
        archive(args.action).write_bytes(compress(json.dumps(result,separators=(',',':')).encode(),mtime=0))
    else:
        report = compare(*(json.loads(decompress(archive(k).read_bytes())) for k in ('before','after')))
        file = HERE/'clocks.json'
        if args.action == 'compare':
            file.write_bytes((json.dumps(report,indent=2)+'\n').encode())
        assert report == json.loads(file.read_bytes())
        print(report)
