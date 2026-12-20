"""Check the saved Filigree comparison, with optional verification of a local player."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import urlopen


ROOT = Path(__file__).resolve().parents[1]
PROOF = ROOT / 'verification/arda-worlds/filigree'
KEY = 'lisbon'
LAMP = 'assets/worlds/lisbon/fanlight.js'
PLATE = 'assets/sector-atlas/16-front-now.webp'


def read(name):
    return json.loads((PROOF / (name+'.json')).read_bytes())


def constant(name, variable):
    raw = (PROOF / name).read_text(encoding='utf8').strip()
    prefix = f'const {variable} = '
    assert raw.startswith(prefix) and raw.endswith(';')
    return json.loads(raw[len(prefix):-1])


def files(folder, table):
    for name, digest in table.items():
        assert sha256((PROOF / folder / name).read_bytes()).hexdigest() == digest, name


def verify(url):
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    release = read('release')
    photos = read('views/comparison')
    motion = constant('motion/frames.js', 'motion')
    trials = [read('motion/'+label) for label in ('trial', 'across')]
    routes = read('routes/comparison')
    masks = read('lamp/comparison')
    checks = read('checks/regression')
    timing = read('timing')
    signal = read('signal')
    atlas = read('atlas')['sectors']
    plates = read('plates')
    assert len(atlas) == 24 and [k for k,v in atlas.items() if v['before'] != v['after']] == [KEY]
    assert release['worlds'] == {k:v['after'] for k,v in atlas.items()}
    assert set(release['changedFiles']) == {LAMP, PLATE}
    assert release['changedFiles'] == read('portable')['changed']
    assert release['changedFiles'][PLATE] == plates['views']['Signal relay']['new']
    assert sum(v['raw']['pixels'] for v in plates['views'].values()) == 3
    for entry in atlas[KEY]['poses']:
        assert entry['photos']['now']['sha256'] == plates['views'][entry['name']]['new']
    assert signal['source'] == release['changedFiles'][LAMP] and len(signal['hashes']) == 22
    assert min(signal['unique'].values()) >= 2
    for tag in ('before', 'after'):
        rev = atlas[KEY][tag]
        edition = photos['editions'][tag]
        assert edition['mapRevision'] == motion[tag] == masks[tag] == timing['revisions'][tag] == rev
        assert routes['editions'][tag]['mapRevision'] == signal[tag] == plates[tag] == rev
        assert routes['editions'][tag]['serverSha256'] == checks['assemblies'][tag]
        assert len(edition['files']) == 24
        files('views/'+tag, edition['files'])
        for mode in ('webgl', 'canvas'):
            for name, ms in [('signal', 4000), ('half-lit', 675)]:
                assert edition['files'][f'{name}-{mode}.webp'] == signal['hashes'][f'signal{ms}-{mode}.webp']
    assert timing['revisions']['control'] == motion['before'] and len(timing['samples']) == 360
    assert set(photos['changed']) == {'fanlight-frame'} and photos['faces'] == 304
    assert len(motion['counts']) == len(motion['names']) == 8
    assert {f for pair in motion['names'].values() for f in pair} == motion['files'].keys()
    files('motion', motion['files'])
    files('', read('viewer')['files'])
    for trial in trials:
        actual = trial['variants']['14']
        assert trial['revision'] == motion['before'] and actual['source'] == signal['source']
        for name, result in actual['paths'].items():
            counts = motion['counts'][name]
            assert counts == result['counts'] and len(counts) == 61
            if name.startswith('north-'):
                assert not any(counts)
            else:
                assert min(counts) > 0
    assert trials[1]['variants']['12']['paths']['wall-canvas']['missing'] == 1
    gauges = constant('gauges.js', 'gauges')
    geometry = read('routes/gauges')
    assert len(gauges) == len(geometry) == 8
    for width, entry in geometry.items():
        packed = entry['packed']
        assert gauges[width] == [packed['added'],round(min(x[0] for x in packed['minEdgeMm']),4)]
    assert max(gauges, key=lambda k:gauges[k][1]) == '14'
    frame = routes['frame']
    assert frame['widthMm'] == 14 and frame['after']['marked']-frame['before']['marked'] == 44
    assert frame['after']['newBlocks'] == 0 and frame['legacyTies'] == 320
    for audience in ('equipped', 'body'):
        totals = masks['totals'][audience]
        for group, n in [('hit',1216), ('open',576), ('marked',704)]:
            result = totals[group]
            assert result['total'] == result['visible'] == result['visibleAfter'] == n
    assert {r['input'] for r in read('live') if not r['browserErrors']} == {'keyboard','touch'}
    print('Filigree verified. 24 photo pairs, 488 movement pairs, eight widths, 44 new lines and 24 worlds.')
    if url:
        def fetch(path):
            return urlopen(url.rstrip('/') + '/' + path, timeout=8).read()
        worlds = json.loads(fetch('api/worlds'))['worlds']
        assert {w['key']:w['mapRevision'] for w in worlds} == release['worlds']
        assert json.loads(fetch('api/arena?world='+KEY))['mapRevision'] == motion['after']
        for path, expected in release['changedFiles'].items():
            assert sha256(fetch(path)).hexdigest() == expected
        print('Live player matches', url)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--url', help='Player URL, e.g. http://127.0.0.1:5081')
    verify(parser.parse_args().url)
