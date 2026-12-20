"""Check the saved Glasswing comparison, with optional verification of a local player."""
from argparse import ArgumentParser
from hashlib import sha256
import gzip
import json
from pathlib import Path
from urllib.request import urlopen


ROOT = Path(__file__).resolve().parents[1]
PROOF = ROOT / 'verification/arda-worlds/glasswing'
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
    study = read('motion/study')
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
    assert set(photos['changed']) == {'fanlight-frame'} and photos['faces'] == 310
    assert len(motion['counts']) == len(motion['names']) == 8
    assert {f for pair in motion['names'].values() for f in pair} == motion['files'].keys()
    files('motion', motion['files'])
    files('', read('viewer')['files'])
    assert study['before']==motion['before'] and study['final']==signal['source']
    trials = read('lamp/pilots')
    assert set(study['variants']) == set(trials) == set('abcdef')
    for name, sample in study['variants'].items():
        assert sample['source'] == trials[name]['source']
    assert study['variants']['a']['paths']['wall-canvas']['missing']==1
    for k,r in study['variants']['e']['paths'].items():
        assert len(motion['counts'][k])==61 and r['counts']==motion['counts'][k] and min(r['counts'])>0
    assert routes['coverage']['before']['marked']==1218
    coverage=routes['coverage']['after']
    assert (coverage['marked'],coverage['missed'],coverage['newBlocks'])==(1226,1150,0)
    assert coverage['serverClear']==94668 and routes['positions']==27519
    assert routes['glass']['attempts']==10040 and routes['glass']['intended']==324
    assert checks['worlds']==24 and checks['chase']['arrived']==384
    assert checks['motion']['visits']==2368 and not checks['motion']['wallContacts']
    assert checks['openings']==3072 and checks['sight']['samples']==2211840
    for tag in ('before','after'):
        audio=checks['audio'][tag]
        assert audio['defaults']==dict(bed=False,steps=False) and audio['persisted'] and not audio['pageErrors']
    for branch in ('equipped','unarmed'):
        assert len(masks[branch])==4
        for data in masks[branch].values():
            assert data['success']['visible']==data['success']['total']==448
            assert data['glass']['total']==280 and not data['glass']['disappeared']
            assert not data['glass']['lostRGB'] and not data['success']['lostRGB']
    assert sha256((PROOF/'lamp/frames.js').read_bytes()).hexdigest()==masks['jsSha256']
    for tag in ('before', 'after'):
        archive = PROOF / 'lamp' / f'{tag}-photos.json.gz'
        images = json.loads(gzip.decompress(archive.read_bytes()))
        assert images['revision'] == masks[tag]
        for mode in ('webgl', 'canvas'):
            frames = masks['frames'][mode]
            entries = images['engines'][mode].values()
            assert len(frames) == len(entries) == 18
            assert {r[tag]['path'] for r in frames} == {r['path'] for r in entries}
            files('', {r['path']: r['sha256'] for r in entries})
    assert {r['input'] for r in read('live') if not r['browserErrors'] and r['replayed']}=={'keyboard','touch'}
    assert all(r['pairs']==60 and r['steps']==488 and not r['errors'] for r in read('viewer')['tests'])
    print('Glasswing verified. 60 photo pairs, 488 camera comparisons, 8 new marked lines and 24 worlds.')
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
