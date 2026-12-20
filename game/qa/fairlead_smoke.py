"""Check Fairlead's saved trials, plus an optional live catalog and native build."""
from argparse import ArgumentParser
from hashlib import sha256
import gzip
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from urllib.request import urlopen


GAME = Path(__file__).resolve().parents[1]
HERE = GAME / 'verification/arda-worlds/fairlead'


def read(name):
    return json.loads((HERE/(name + '.json')).read_bytes())


def packed(name):
    return json.loads(gzip.decompress((HERE/(name + '.json.gz')).read_bytes()))


def check_turns():
    photos = read('views/comparison')
    traces = {stage: packed('views/'+stage) for stage in ('before','after')}
    assert len(photos['photographs']) == photos['backgroundMatches'] == 48
    assert sha256((HERE/'views/frames.js').read_bytes()).hexdigest() == photos['jsSha256']
    for row in photos['photographs']:
        assert row['beforePixels'] > 0 and row['afterPixels'] > 0
        assert row['afterRailMm'] > 0 and not row['afterContacts']
        assert (row['beforeRailMm'] == 0) == (row['step'] == 209 and row['replacement'] in (38,63))
        assert all((HERE/row[stage]).is_file() for stage in traces)
    for i, dt in enumerate((37,38,63,64)):
        before, after = [traces[s]['traces'][i] for s in ('before','after')]
        assert before['spec'] == after['spec'] == [97,2,0,198,dt]
        assert before['plan'] == after['plan'] and before['cells'] == after['cells']
        assert before['ms'] == after['ms'] == 21001 + dt
        frames, current = before['frames'], after['frames']
        assert frames[:209] == current[:209] and len(frames) == len(current)
        assert current[-1]['contacts'] == 0
        if dt in (37,64):
            assert frames == current
        else:
            assert frames[209]['contacts'] == frames[-1]['contacts'] == 1
            assert current[209]['vx'] == current[209]['vz'] == 0
    return {k:v['server'] for k,v in traces.items()}


def verify():
    release = read('release')
    previous = read('../undertow/release')
    world = read('regression/regression')
    sweep = read('sweep/comparison')
    viewer = read('viewer')
    assert release['worlds'] == previous['worlds'] and len(release['worlds']) == 24
    assert not release['changedWorlds'] and not release['changedFiles']
    assert read('portable')['serverFiles'] == release['serverFiles']
    for name, digest in release['serverFiles'].items():
        assert sha256((GAME/'work/full-game/PrismYard.Server'/name).read_bytes()).hexdigest() == digest, name
    builds = {k:v['server'] for k,v in sweep['builds'].items()}
    assert builds == world['assemblies'] == check_turns()
    assert builds['before'] == previous['serverSha256'] and builds['after'] == release['serverSha256']
    for name, total, hits in [('extra',25600,336),('near',25600,520),('dense',25600,0),
                              ('probe',8640,0),('primary',25600,0),('main',2048,0)]:
        c = sweep[name]
        assert c['visits'] == c['equal'] == total
        assert not c['later'] and not c['earlier'] and not c['after']
        assert c['cleared'] == hits and not c['addedByVisit']
    assert sweep['priorLosses']['after']['preserved'] == 52
    assert sweep['fixed']['ticks'] == 20554 and sweep['variations']['samePlans'] == 3456
    assert world['worlds'] == 24 and world['guidedWalks'] == 22
    assert world['motion']['visits'] == 2368 and not world['motion']['wallContacts']
    assert world['chase']['arrived'] == 384 and world['chase']['pursuitContacts'] == 6
    assert world['openings'] == 3072 and world['sight']['samples'] == 2211840
    assert world['salt']['shelf']['count'] == 256 and len(world['salt']['orders']) == 6
    assert sum(x['identical'] for x in world['intervals'].values()) == 38720
    for audio in world['audio'].values():
        assert audio['defaults'] == dict(bed=False,steps=False) and audio['persisted'] and not audio['pageErrors']
    assert {r['input'] for r in read('live') if r['replayed'] and not r['browserErrors']} == {'keyboard','touch'}
    for name,digest in viewer['files'].items():
        assert sha256((HERE/name).read_bytes()).hexdigest() == digest, name
    assert len(viewer['tests']) == 3 and all(v['pairs']==48 and v['clocks']==434 and not v['errors'] for v in viewer['tests'])
    assert sum(v['pairs'] for v in read('lift/comparison')['identicalMasks'].values()) == 600
    assert read('salt/comparison')['side']['avoided'] == 1736
    assert len(packed('timing')['runs']) == 16
    print('24 worlds, 48 photo pairs, 434 shelf schedules, 856 contacts cleared.')
    return release


def native(path):
    import keelson_trace
    import undertow_quay
    expected = packed('views/after')
    with TemporaryDirectory() as scratch:
        folder = Path(scratch)
        with patch.object(undertow_quay, 'WORK', folder), patch.object(
                undertow_quay, 'clocks', lambda: [t['spec'] for t in expected['traces']]):
            undertow_quay.capture('rail',path)
        actual = json.loads((folder/'rail.json').read_bytes())
        assert actual == dict(expected,server=actual['server'])
        prior = json.loads(gzip.decompress((HERE.parent/'undertow/loft/after.json.gz').read_bytes()))
        with patch.object(undertow_quay, 'WORK', folder), patch.object(
                undertow_quay, 'clocks', lambda: [t['spec'] for t in prior['traces']]):
            undertow_quay.capture('earlier',path)
        earlier = json.loads((folder/'earlier.json').read_bytes())
        assert earlier == dict(prior,server=actual['server'])
        keelson_trace.capture(path,folder,'repeat')
        for clock in keelson_trace.CLOCKS:
            current = json.loads((folder/f'repeat-{clock}.json').read_bytes())
            reference = keelson_trace.load(keelson_trace.archive('after',clock))
            assert current == dict(reference,server=actual['server'])
    print('Four rail turns and seven earlier C5 controls match, including 20,839 ms.')


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--url')
    parser.add_argument('--build',type=Path)
    args = parser.parse_args()
    if not __debug__:
        parser.error('Run with assertions enabled')
    release = verify()
    if args.url:
        url = args.url.rstrip('/') + '/'
        assert json.load(urlopen(url+'health',timeout=8))['status'] == 'ok'
        worlds = json.load(urlopen(url+'api/worlds',timeout=8))['worlds']
        assert {w['key']:w['mapRevision'] for w in worlds} == release['worlds']
        print('Running catalog matches. Use --build for steering verification.')
    if args.build:
        native(args.build.resolve())
