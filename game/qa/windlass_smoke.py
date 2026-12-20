"""Verify Windlass's C5 replay and game data from any local checkout."""
from argparse import ArgumentParser
from tempfile import TemporaryDirectory
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import urlopen

import windlass_trace

HERE = windlass_trace.HERE.parent


def read(name):
    return json.loads((HERE / (name+'.json')).read_bytes())


def verify(url):
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    release = read('release')
    atlas = read('atlas')['sectors']
    traces = windlass_trace.verify()
    sweep = read('sweep/comparison')
    photos = read('views/comparison')
    checks = read('checks/regression')
    assert len(atlas)==checks['worlds']==24 and not release['changedWorlds']
    assert not release['changedFiles'] and release['serverFiles']==read('portable')['serverFiles']
    for key,sector in atlas.items():
        assert sector['before']==sector['after']==release['worlds'][key]
    assert traces['savedMs']==345 and traces['remainingMs']==195
    assert release['worlds']['cape-town']==photos['mapRevision']==read('portable')['version']
    assert release['serverSha256']==checks['assemblies']['after']
    for tag in ('before','after'):
        server = traces['builds'][tag]['server']
        assert server==photos['editions'][tag]['server']==checks['assemblies'][tag]
        assert server==sweep['servers'][tag]['server']
        assert checks['audio'][tag]['persisted']
        assert traces['builds'][tag]['revision']==photos['mapRevision']
        assert checks['audio'][tag]['defaults']=={'bed':False,'steps':False}
        assert not checks['audio'][tag]['pageErrors']
    assert sweep['loft']['visits']==25600 and sweep['probe']['visits']==8640
    assert sweep['loft']['earlier']==40 and not sweep['loft']['later'] and not sweep['loft']['after']
    probe=sweep['probe']
    assert probe['earlier']==5460 and probe['later']==124 and not probe['addedByVisit']
    assert probe['before']=={'20':36,'40':60} and probe['after']=={'40':20}
    assert checks['motion']['visits']==2368 and checks['chase']['arrived']==384
    assert checks['guidedWalks']==22 and checks['walkProgress']==98
    assert checks['sight']['samples']==2211840 and checks['openings']==3072
    assert {r['input'] for r in read('live') if not r['browserErrors'] and r['replayed']}=={'keyboard','touch'}
    for key,stamp in read('viewer')['files'].items():
        assert sha256((HERE/key).read_bytes()).hexdigest()==stamp, key
    for mode in ('canvas','webgl'):
        controls = photos['approvals']['controls'][mode]
        assert controls['sectors']==96 and controls['targets']==80
        assert controls['visible']==68 and len(controls['occluded'])==12
        frames=photos['frames'][mode]
        assert len(frames)==8
        for row in frames:
            for tag in ('before','after'):
                assert (HERE/row[tag]['path']).is_file()
    for test in read('viewer')['tests']:
        assert test['pairs']==16 and test['steps']==221 and not test['errors']
    print('Windlass verified. 24 sectors, 25,600 eastern visits, 345 ms saved on C5.')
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
    cli.add_argument('--build',type=Path,help='Replay C5 in a local .NET Release build')
    args=cli.parse_args()
    verify(args.url)
    if args.build:
        with TemporaryDirectory() as temp:
            folder=Path(temp)
            windlass_trace.capture(args.build.resolve(),folder/'actual.json',False)
            actual=json.loads((folder/'actual.json').read_bytes())
            expected=windlass_trace.stored(windlass_trace.HERE/'after.json.gz')
            for key in ('mapRevision','cells','blocks','intervals','frames','plan','ms'):
                assert actual[key]==expected[key],key
            print('All 483 C5 frames match. Arrival',actual['ms'],'ms.')
