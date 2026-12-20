"""Verify Tiller's C5 replay and game data from any local checkout."""
from argparse import ArgumentParser
from gzip import decompress
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import urlopen

import tiller_clocks
import tiller_trace

HERE = tiller_trace.HERE.parent


def read(name):
    return json.loads((HERE / (name+'.json')).read_bytes())


def check_server(publication):
    from tempfile import TemporaryDirectory
    with TemporaryDirectory() as temp:
        path = Path(temp)/'c5.json'
        tiller_trace.capture(publication,path,False)
        run = json.loads(path.read_bytes())
    expected = read('traces/comparison')['builds']['after']
    actual = tiller_trace.check(run)
    for k in ('revision','plan','frames','contacts','ms'):
        assert actual[k]==expected[k], (k,actual[k],expected[k])
    print('Published server reproduced C5 in',actual['ms'],'ms with no wall contacts.')


def verify(url):
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    release = read('release')
    atlas = read('atlas')['sectors']
    traces = tiller_trace.verify()
    sweep = read('sweep/comparison')
    photos = read('views/comparison')
    checks = read('checks/regression')
    assert len(atlas)==checks['worlds']==24 and not release['changedWorlds']
    assert not release['changedFiles'] and release['serverFiles']==read('portable')['serverFiles']
    for key,sector in atlas.items():
        assert sector['before']==sector['after']==release['worlds'][key]
    clocks = tiller_clocks.compare(*(json.loads(decompress((HERE/f'traces/clocks-{tag}.json.gz').read_bytes()))
                                    for tag in ('before','after')))
    assert clocks==read('traces/clocks') and clocks['earlier']==208 and not clocks['later']
    assert release['worlds']['cape-town']==photos['mapRevision']==clocks['revision']
    assert release['serverSha256']==checks['assemblies']['after']
    for i,tag in enumerate(('before','after')):
        server = traces['builds'][tag]['server']
        assert server==photos['editions'][tag]['server']==checks['assemblies'][tag]
        assert server==clocks['servers'][i]==sweep['builds'][tag]['server']
        assert traces['builds'][tag]['revision']==photos['mapRevision']
        assert checks['audio'][tag]['defaults']=={'bed':False,'steps':False}
        assert not checks['audio'][tag]['pageErrors']
    assert sweep['main']['identical']==2048 and sweep['variations']['samePlans']==3456
    assert sweep['sweep']['clean']['clocks']==5052
    matrix = sweep['sweep']['tillerVsStarboard']
    assert matrix['visits']==8192 and matrix['earlier']==64 and not matrix['later']
    assert checks['motion']['visits']==2368 and checks['chase']['arrived']==384
    assert checks['guidedWalks']==22 and checks['walkProgress']==98
    assert sum(row['visits'] for row in checks['intervals'].values())==31708
    assert {r['input'] for r in read('live') if not r['browserErrors'] and r['replayed']}=={'keyboard','touch'}
    for key,stamp in read('viewer')['files'].items():
        assert sha256((HERE/key).read_bytes()).hexdigest()==stamp, key
    for mode in ('canvas','webgl'):
        controls = photos['approvals']['controls'][mode]
        assert controls['targets']==80 and controls['visible']==76
        assert sum(v['frames'] for v in controls['weather'].values())==170
        frames=photos['frames'][mode]
        assert len(frames)==8
        for row in frames:
            for tag in ('before','after'):
                assert (HERE/row[tag]['path']).is_file()
    for test in read('viewer')['tests']:
        assert test['pairs']==16 and test['steps']==84 and not test['errors']
    print('Tiller verified. 24 sectors, 25,600 east visits, 105 ms saved on C5.')
    if url:
        def fetch(path):
            return json.load(urlopen(url.rstrip('/')+'/'+path,timeout=8))
        assert fetch('health')['status']=='ok'
        worlds = fetch('api/worlds')['worlds']
        assert {w['key']:w['mapRevision'] for w in worlds}==release['worlds']
        assert fetch('api/arena?world=cape-town')['mapRevision']==photos['mapRevision']
        print('Live sector data matches',url)


if __name__=='__main__':
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('--url',help='Local player, e.g. http://127.0.0.1:5081')
    cli.add_argument('--build',type=Path,help='Path to a dotnet publish directory for a fresh native C5 replay')
    args=cli.parse_args()
    verify(args.url)
    if args.build:
        check_server(args.build)
