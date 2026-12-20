"""Check the Chalkline handoff and, optionally, a running ARDA player."""
from argparse import ArgumentParser
from hashlib import sha256
import gzip
import json
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
PROOF = ROOT/'verification/arda-worlds/chalkline'
WEB = ROOT/'work/full-game/PrismYard.Server/wwwroot'
WORLD = 'lisbon'


def read(key):
    return json.loads((PROOF/(key+'.json')).read_bytes())


def digest(file):
    return sha256(file.read_bytes()).hexdigest()


def verify():
    release, atlas = read('release'), read('atlas')['sectors']
    assert len(atlas) == 24
    assert [k for k,v in atlas.items() if v['before'] != v['after']] == [WORLD]
    assert release['worlds'] == {k:v['after'] for k,v in atlas.items()}
    assert read('portable')['changed'] == release['changedFiles']
    assert set(release['changedFiles']) == {'assets/worlds/lisbon/fanlight.js',
                                           'assets/sector-atlas/16-front-now.webp'}
    for path, value in release['changedFiles'].items():
        assert digest(WEB/path) == value, path
    plates = [photo for area in atlas.values() for view in area['poses'] for photo in view['photos'].values()]
    assert len(plates) == 144
    for plate in plates:
        assert digest(WEB/'assets/sector-atlas'/plate['file']) == plate['sha256']
    viewer = read('viewer')
    for name,value in viewer['files'].items():
        assert digest(PROOF/name) == value, name
    assert [v['width'] for v in viewer['results']] == [1280,760,320]
    assert all(v['pairs']==66 and v['steps']==589 for v in viewer['results'])
    photos = read('street/comparison')
    for edition,record in photos['editions'].items():
        assert record['mapRevision'] == atlas[WORLD][edition]
        assert len(record['files']) == 18
        for path,value in record['files'].items():
            assert digest(PROOF/'street'/edition/path) == value
    lamp, routes = read('lamp/comparison'), read('routes')
    for stage in ('before','after'):
        assert lamp[stage] == routes['editions'][stage]['revision'] == atlas[WORLD][stage]
    assert len(routes['nearby']) == 224 and routes['positions'] == 27519
    assert routes['clear'] == 94668 and routes['unmarked'] == 1150
    assert lamp['paint']['pilotMatches'] == dict(masks=600,photos=30)
    assert sum(lamp['paint']['materials'].values()) == 72
    assert len(lamp['frames']['narrow']) == 16
    for mode in lamp['frames'].values():
        for row in mode:
            assert row['before']['body'] == row['after']['body'] > 0
            for stage in ('before','after'):
                assert (PROOF/row[stage]['path']).is_file()
    controls = [v for group in ('equipped','unarmed') for v in lamp[group].values()]
    assert len(controls)==8
    for group in controls:
        for key, expected in [('success',448), ('glass',280)]:
            test = group[key]
            assert test['total']==expected and not test['changed'] and not test['lostRGB']
        assert group['success']['visible']==448
    narrow = lamp['equipped']['360-off']['t125']['glass/AB/a2/c7/native/125']
    assert all(f['body']==f['onBody']==4 for f in narrow)
    signal = read('checks/signal')
    assert len(signal['poses'])==11 and all(v['overlap']==0 for v in signal['rendering'].values())
    checks = read('checks/regression')
    assert checks['assemblies'] == {k:v['server'] for k,v in routes['editions'].items()}
    assert checks['worlds']==24 and checks['starts']==384 and checks['cover']==150
    assert checks['motion']['visits']==2368 and not checks['motion']['wallContacts']
    assert checks['chase']['arrived']==384 and checks['guidedWalks']==22
    for audio in checks['audio'].values():
        assert audio['defaults']==dict(bed=False,steps=False) and audio['persisted']
    assert {r['input'] for r in read('live') if not r['browserErrors']} == {'keyboard','touch'}
    salt = read('salt/comparison')
    assert salt['suites']['traffic']['later']==35 and salt['suites']['traffic']['visits']==725
    pilot = read('salt/disjoint')
    assert pilot['counts']['earlier']==430 and pilot['counts']['later']==0 and len(pilot['longer'])==2
    timing = read('timing')
    assert set(timing['modes'])=={'canvas','webgl','narrow'}
    archive = PROOF/timing['archive']
    assert digest(archive) == timing['archiveSha256']
    samples = json.loads(gzip.decompress(archive.read_bytes()))
    for mode, group in timing['modes'].items():
        assert len(samples[mode]) == group['blocks'] == 144
        assert all(len(block[tag]['out'])==6 for tag in ('before','after','control') for block in samples[mode])
    print('24 worlds, 144 atlas views, 66 photo pairs, 224 hits and two private traffic trials verified.')
    return release


def running(url,release):
    def fetch(path):
        return urlopen(url.rstrip('/')+'/'+path,timeout=12).read()
    assert json.loads(fetch('health'))['status']=='ok'
    assert {w['key']:w['mapRevision'] for w in json.loads(fetch('api/worlds'))['worlds']} == release['worlds']
    for path,value in release['changedFiles'].items():
        assert sha256(fetch(path)).hexdigest()==value, path
    print('Running catalog, lamp and atlas match',url)


if __name__=='__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--url')
    args = parser.parse_args()
    if not __debug__:
        parser.error('Run with assertions enabled')
    result = verify()
    if args.url:
        running(args.url,result)
