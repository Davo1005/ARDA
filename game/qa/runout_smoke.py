"""Verify Runout's A2 replay and game data from any local checkout."""
from argparse import ArgumentParser
from tempfile import TemporaryDirectory
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import urlopen

import runout_trace

HERE = runout_trace.OUT.parent


def read(name):
    return json.loads((HERE / (name+'.json')).read_bytes())


def verify(url):
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    release = read('release')
    atlas = read('atlas')['sectors']
    traces = runout_trace.verify()
    sweep = read('sweep/comparison')
    photos = read('views/comparison')
    checks = read('checks/regression')
    assert len(atlas)==checks['worlds']==24 and not release['changedWorlds']
    assert not release['changedFiles'] and release['serverFiles']==read('portable')['serverFiles']
    for key,sector in atlas.items():
        assert sector['before']==sector['after']==release['worlds'][key]
    assert traces['savedMs']==251 and traces['radiusMm']==75
    assert release['worlds']['montreal']==photos['mapRevision']==read('portable')['version']
    assert release['serverSha256']==checks['assemblies']['after']
    for tag in ('before','after'):
        server = traces['builds'][tag]['server']
        assert server==photos['editions'][tag]['server']==checks['assemblies'][tag]
        assert server==sweep['builds'][tag]['server']
        assert traces['builds'][tag]['revision']==photos['mapRevision']
        assert checks['audio'][tag]['defaults']=={'bed':False,'steps':False}
        assert not checks['audio'][tag]['pageErrors']
    matrix = sweep['matrix']
    assert matrix['total']==25344 and matrix['earlier']==440 and not matrix['later']
    assert sweep['regularChanges']['earlier']==20 and not sweep['regularChanges']['later']
    assert checks['motion']['visits']==2368 and checks['chase']['arrived']==384
    assert checks['guidedWalks']==22 and checks['walkProgress']==98
    assert checks['intervals']['tiller']['visits']==25600 and checks['intervals']['tiller']['earlier']==688
    assert checks['intervals']['typebar-rates']['earlier']==16
    assert checks['sight']['samples']==2211840 and checks['openings']==3072
    assert {r['input'] for r in read('live') if not r['browserErrors'] and r['replayed']}=={'keyboard','touch'}
    for key,stamp in read('viewer')['files'].items():
        assert sha256((HERE/key).read_bytes()).hexdigest()==stamp, key
    for mode in ('canvas','webgl'):
        controls = photos['approvals']['controls'][mode]
        assert controls['standing']==120 and controls['actorMasks']==112
        assert controls['visible']==104 and len(controls['hidden'])==8
        frames=photos['frames'][mode]
        assert len(frames)==8
        for row in frames:
            for tag in ('before','after'):
                assert (HERE/row[tag]['path']).is_file()
    for test in read('viewer')['tests']:
        assert test['pairs']==16 and test['steps']==8 and not test['errors']
    print('Runout verified. 24 sectors, 25,344 interval visits, 251 ms saved on A2.')
    if url:
        def fetch(path):
            return json.load(urlopen(url.rstrip('/')+'/'+path,timeout=8))
        assert fetch('health')['status']=='ok'
        worlds = fetch('api/worlds')['worlds']
        assert {w['key']:w['mapRevision'] for w in worlds}==release['worlds']
        assert fetch('api/arena?world=montreal')['mapRevision']==photos['mapRevision']
        print('Live sector data matches',url)


if __name__=='__main__':
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('--url',help='Local player, e.g. http://127.0.0.1:5081')
    cli.add_argument('--build',type=Path,help='Replay two routes in a local .NET Release build')
    args=cli.parse_args()
    verify(args.url)
    if args.build:
        with TemporaryDirectory() as temp:
            folder=Path(temp)
            runout_trace.capture(args.build.resolve(),folder,'after')
            for clock in (94,99):
                expected=runout_trace.read(runout_trace.archive('after',clock))
                actual=runout_trace.read(folder/f'after-{clock}.json')
                # Assembly hashes can vary with the SDK and source directory.
                for name in ('mapRevision','radius','surfaces','blocks','traces'):
                    assert actual[name]==expected[name], (clock,name)
            print('Both clocks match all recorded A2 and C2 frames.')
