"""Verify Daypost from a checkout, with an optional running game."""
from argparse import ArgumentParser
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import urlopen

GAME = Path(__file__).resolve().parents[1]
ROOT = GAME/'verification/arda-worlds/daypost'
WEB = GAME/'work/full-game/PrismYard.Server/wwwroot'
STORY = 'frontline-tour.js'
KEY = 'observatory'


def read(key):
    return json.loads((ROOT/(key+'.json')).read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def pictures():
    tour = read('tour')
    assert len(tour['photoPairs'])==62
    for name, pair in tour['photoPairs'].items():
        for tag in ('before','after'):
            assert digest(ROOT/'photos'/(tag+'-'+name))==pair[tag]
    runs = [tour['builds'][tag]['runs'] for tag in ('before','after')]
    assert [run['width'] for run in runs[1]]==[1120,320]
    for index,(before,after) in enumerate(zip(*runs,strict=True)):
        assert not before['errors'] and not after['errors'] and len(after['visits'])==56
        changes = []
        for i,(left,right) in enumerate(zip(before['visits'],after['visits'],strict=True)):
            old, new = deepcopy(left), right['camera']
            camera = old['camera']
            assert abs(camera['yaw']-new['yaw'])<1e-10
            camera['yaw'] = new['yaw']
            if right['step'] in ('letter','clear'):
                assert not new['zoom'] and not new['crouch']
                if camera['zoom']:
                    assert camera['crouch']
                    changes.append(dict(index=i,stop=right['step']))
                    camera.update(zoom=False,crouch=False)
            assert old==right
        assert changes==tour['framing'][index]
        assert [row['stop'] for row in changes]==['letter','clear','letter']
        assert {row['step'] for row in after['visits'] if row['step'].startswith('aim')}=={
            'aim'+str(i) for i in range(1,13)}
    viewer = read('viewer')
    assert [row['width'] for row in viewer['results']]==[1280,768,390,320]
    assert all(row['comparisons']==62 and row['pictures']==124 for row in viewer['results'])
    for path,value in viewer['files'].items():
        assert digest(ROOT/path)==value


def verify():
    release, portable = read('release'), read('portable')
    worlds = release['worlds']
    assert len(worlds)==24 and release['changedWorlds']==release['artWorlds']==[]
    assert release['storyWorlds']==[KEY]
    assert release['changedFiles']==portable['changed']=={STORY:digest(WEB/STORY)}
    assert release['serverFiles']==portable['serverFiles']
    for path,value in release['serverFiles'].items():
        assert digest(WEB.parent/path)==value
    atlas = read('atlas')
    assert atlas['source']==release['previousCommit']
    cards = set()
    assert set(atlas['sectors'])==set(worlds)
    for key,row in atlas['sectors'].items():
        assert row['before']==row['after']==worlds[key]
        for pose in row['poses']:
            for card in pose['photos'].values():
                cards.add(card['file'])
                assert digest(WEB/'assets/sector-atlas'/card['file'])==card['sha256']
    assert len(cards)==144
    assert all(not v['raw']['pixels'] for v in read('plates')['views'].values())
    checks = read('checks/regression')
    assert checks['assemblies']['after']==release['serverSha256']
    assert checks['client']['overview']==['letter','clear']
    assert checks['client']['changed'][STORY][1]==digest(WEB/STORY)
    assert checks['starts']==384 and checks['cover']==150 and checks['guidedWalks']==22
    assert checks['motion']['visits']==2368 and not checks['motion']['wallContacts']
    assert checks['chase']['arrived']==384 and checks['chase']['pursuitContacts']==6
    assert set(checks['geometry']['unchanged'])==set(worlds) and not checks['geometry']['changedMesh']
    assert checks['stations']['unchangedRgba']==144
    hill = checks['parallax']
    assert hill['movingSight']['samples']==92160 and hill['movingSight']['unchangedVisible']==17056
    assert hill['protection']['directedStarts']==256 and not hill['protection']['clear']
    assert hill['openings']['races']==128 and hill['circuits']['doors']==128
    for tag in ('before','after'):
        sound = checks['audio'][tag]
        assert sound['defaults']==dict(bed=False,steps=False) and sound['persisted'] and not sound['pageErrors']
    frames = read('frames')
    assert len(frames)==8 and all(row['manual']['zoom'] for row in frames)
    for row in frames:
        for stage in ('letter','clear'):
            assert not row[stage]['zoom']
            for name,count in [('badge',286),('dial',154)]:
                part = row[stage][name]
                assert part['vertices']==count and part['margin']>0 and not part['overlap']
    timing = read('timing')
    assert digest(ROOT/'timing.json.gz')==timing['blocksSha256']
    assert timing['revision']==worlds[KEY] and timing['zoom']==dict(before=2,after=1,control=2)
    assert set(timing['modes'])=={'webgl','narrow','canvas'}
    assert all(v['summary']['game']['blocks']==48 for v in timing['modes'].values())
    assert set(read('controls'))=={'rail','loft','100','99','0'}
    plays = read('live')
    assert {p['input'] for p in plays}=={'touch','keyboard'}
    for p in plays:
        assert p['script']==digest(WEB/STORY) and p['restored'] and p['sameAsPreview']
        assert not p['browserErrors'] and p['visits']==56 and len(p['branches'])==26
        assert p['branches']==plays[0]['branches']
    trial = read('edges/comparison')
    assert trial['private'] and trial['coverage']['all']['samples']==6656
    assert trial['coverage']['clear']['visible']==1536 and trial['coverage']['all']['hidden']==60
    assert [trial['visits'][key] for key in ('legs','hits','blocked','closed')]==[48,192,240,54]
    assert trial['studySource']==digest(GAME/'qa/daypost_edges.js')
    salt = read('salt/comparison')
    assert salt['server']==checks['assemblies']['before'] and salt['mapRevision']==worlds['salt-archive']
    for order in ('a1First','allyFirst'):
        supplement = salt['release'][order]['wide']['cap850']
        assert supplement['finishes']==335 and supplement['overlapsCleared']==216
        assert supplement['noBrakeClose']==33 and supplement['misses']==1
    pictures()
    print('Verified 24 worlds, 144 atlas images, 62 story pairs, both routes and both private studies.')
    return release


def live(url,release):
    def get(key):
        return urlopen(url.rstrip('/')+'/'+key,timeout=12).read()
    assert json.loads(get('health'))['status']=='ok'
    assert {row['key']:row['mapRevision'] for row in json.loads(get('api/worlds'))['worlds']}==release['worlds']
    assert sha256(get(STORY)).hexdigest()==release['changedFiles'][STORY]
    print('Daypost camera and map catalog match',url)


if __name__=='__main__':
    ap = ArgumentParser(description=__doc__)
    ap.add_argument('--url')
    args = ap.parse_args()
    if not __debug__:
        ap.error('Run with assertions enabled')
    data = verify()
    if args.url:
        live(args.url,data)
