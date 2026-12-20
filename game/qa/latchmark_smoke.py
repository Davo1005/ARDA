"""Verify Latchmark from a clean checkout with Python's standard library."""
from argparse import ArgumentParser
from hashlib import sha256
import gzip
import json
from pathlib import Path
from urllib.request import urlopen

GAME = Path(__file__).resolve().parents[1]
ROOT = GAME/'verification/arda-worlds/latchmark'
WEB = GAME/'work/full-game/PrismYard.Server/wwwroot'
ASSET = 'assets/worlds/stockholm/icewire.js'
KEY = 'stockholm'


def read(name):
    return json.loads((ROOT/(name+'.json')).read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def check_views():
    views = read('views/comparison')
    assert len(views['after'])==90
    trials = json.loads(gzip.decompress((ROOT/'routes/trials.json.gz').read_bytes()))
    for tag in ('before', *views):
        report = read('views/'+tag+'/measurements')
        if tag!='before':
            variant=trials['bridge' if tag=='after' else tag]
            assert report['source']==variant['sha256']==sha256(variant['source'].encode()).hexdigest()
        assert len(report['photos']) == (90 if tag in ('before','after') else 6)
        for name, photo in report['photos'].items():
            assert digest(ROOT/'views'/tag/name)==photo['sha256'], name
    for mode in ('webgl','canvas','narrow'):
        pairs=[v for k,v in views['after'].items() if k.startswith(mode+'-') and '-a8-' in k]
        assert len(pairs)==10
        assert all(v['before']==0 and v['after']>=14 for v in pairs)
    viewer = read('viewer')
    assert [r['width'] for r in viewer['results']]==[1280,760,390,320]
    for row in viewer['results']:
        assert row['comparisons']==114 and row['states']==120 and row['samples']==1113
        assert row['cabinet']==5
    slip=read('slip/capture')
    assert len(slip['files'])==10 and slip['revision']==read('release')['worlds']['salt-archive']
    for path,value in slip['files'].items():
        assert digest(ROOT/'slip'/path)==value
    for name,checksum in viewer['files'].items():
        assert digest(ROOT/name)==checksum,name


def verify():
    release, checks, routes = read('release'), read('checks/regression'), read('routes/comparison')
    atlas=read('atlas')['sectors']
    assert len(atlas)==24 and [k for k,v in atlas.items() if v['before']!=v['after']]==[KEY]
    assert release['worlds']=={k:v['after'] for k,v in atlas.items()}
    plates=[p for area in atlas.values() for pose in area['poses'] for p in pose['photos'].values()]
    assert len(plates)==144
    for plate in plates:
        assert digest(WEB/'assets/sector-atlas'/plate['file'])==plate['sha256']
    assert all(s['old']==s['new'] and not s['raw']['pixels'] for s in read('plates')['views'].values())
    assert release['changedFiles']==read('portable')['changed']=={ASSET:digest(WEB/ASSET)}
    for stage, label in [('before','Chalkline'),('after','Latchmark')]:
        test=routes['builds'][label]
        photo=read('views/'+stage+'/measurements')
        assert photo['revision']==atlas[KEY][stage]==test['revision']
        assert photo['source']==test['source']
        assert checks['assemblies'][stage]==test['server']
        audio=checks['audio'][stage]
        assert audio['defaults']==dict(bed=False,steps=False) and audio['persisted']
    assert routes['builds']['Latchmark']['source']==digest(WEB/ASSET)
    assert routes['firstTick']==dict(cyan=187,moving=321,parked=322,amber=405)
    assert routes['positions']==12526 and routes['assignments']==128
    assert routes['feet']['samples']==4872
    assert sum(g['samples'] for g in routes['sight'].values())==10020
    assert all(not (g['depthChanges'] or g['visibleCountChanges']) for g in routes['sight'].values())
    assert checks['starts']==384 and checks['cover']==150 and checks['guidedWalks']==22
    assert checks['motion']['visits']==2368 and not checks['motion']['wallContacts']
    assert checks['ferry']['pursuits']['arrived']==16 and not checks['ferry']['pursuits']['pursuitContacts']
    assert {row['input'] for row in read('live') if not row['browserErrors']}=={'keyboard','touch'}
    timing=read('timing')
    assert digest(ROOT/'timing.json.gz')==timing['blocksSha256']
    assert set(timing['modes'])=={'webgl','canvas','narrow'}
    for mode in timing['modes'].values():
        assert mode['summary']['game']['blocks']==144
    salt=read('salt/comparison')
    for tag in ('a1First','allyFirst'):
        counts=salt[tag]['counts']
        assert counts['visits']==725 and counts['longer']==7 and counts['additionalEndSamples']==2
    check_views()
    print('24 worlds, 144 atlas images, 114 comparisons, 10,020 masks and both Salt Archive planning orders passed.')
    return release


def live(url,release):
    def fetch(path):
        return urlopen(url.rstrip('/')+'/'+path,timeout=12).read()
    assert json.loads(fetch('health'))['status']=='ok'
    assert {w['key']:w['mapRevision'] for w in json.loads(fetch('api/worlds'))['worlds']}==release['worlds']
    assert sha256(fetch(ASSET)).hexdigest()==release['changedFiles'][ASSET]
    print('Running catalog and rail match',url)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--url')
    args=ap.parse_args()
    if not __debug__:
        ap.error('Run with assertions enabled')
    release=verify()
    if args.url:
        live(args.url,release)
