"""Check Amberfold from a fresh checkout with Python 3.10+ and optionally a local game."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import urlopen

GAME=Path(__file__).resolve().parents[1]
ROOT=GAME/'verification/arda-worlds/amberfold'
WEB=GAME/'work/full-game/PrismYard.Server/wwwroot'
WORLD='yerevan'


def read(name):
    return json.loads((ROOT/(name+'.json')).read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def verify():
    release=read('release')
    atlas=read('atlas')
    sectors=atlas['sectors']
    assert len(sectors)==24 and atlas['source']==release['previousCommit']
    assert release['worlds']=={k:v['after'] for k,v in sectors.items()}
    assert {k for k,v in sectors.items() if v['before']!=v['after']}==set(release['changedWorlds'])=={WORLD}
    assets={k:digest(WEB/k) for k in (
        'assets/maps/yerevan.json','assets/worlds/yerevan/fourfold.js',
        'assets/sector-atlas/24-front-now.webp','assets/sector-atlas/24-machine-now.webp')}
    assert read('portable')['changed']==release['changedFiles']==assets
    for path,h in release['serverFiles'].items():
        assert digest(WEB.parent/path)==h
    images=[i for s in sectors.values() for p in s['poses'] for i in p['photos'].values()]
    assert len(images)==144
    for image in images:
        assert digest(WEB/'assets/sector-atlas'/image['file'])==image['sha256']
    views=read('plates')['views']
    assert {k:v['raw']['pixels'] for k,v in views.items()}=={
        'Assembly arm':78,'Station clock':0,'Clock echo':123}
    import gzip
    starts=json.loads(gzip.decompress((ROOT/'starts/room.json.gz').read_bytes()))
    assert starts['comparison']['passed'] and starts['comparison']['newOrTransferredSamples']==0
    assert starts['after']['acceptedShots']==32976
    assert starts['after']['serverSha256']==release['serverSha256']
    assert all(c['actualVictim'] is None for c in starts['after']['centreTrials'])
    races=read('starts/races')
    def table(stage):
        sector=races[stage]['sectors'][0]
        assert sector['summary']['cyanFirstEntries']==sector['summary']['amberFirstEntries']==64
        return dict(contacts=[leg['contactTicksByStartingSeat'] for leg in sector['legs']],
                    deck=[[[p['markADeckTicks'],p['markBDeckTicks']] for p in side['seats']] for side in sector['sides']])
    display=(ROOT/'races.js').read_text().strip().removeprefix('const races=').removesuffix(';')
    assert json.loads(display)==[table('baseline'),table('candidate')]
    marks=read('marks/results')
    assert digest(ROOT/'marks/pixels.json.gz')==marks['pixels']
    assert len(marks['measurements'])==10
    for pair in marks['measurements'].values():
        assert pair['after']['bright']>pair['before']['bright']
        assert pair['after']['box']==pair['before']['box']
    album=read('viewer')
    for name,value in album['files'].items():
        assert digest(ROOT/name)==value
    assert [r['width'] for r in album['results']]==[1280,760,390,320]
    assert all(r['pairs']==53 and r['pictures']==106 and r['checks']==128 for r in album['results'])
    story=read('story/tour')
    assert len(story['photos'])==40 and sum(m['visits'] for m in story['matches'])==208
    assert all(m['branches']==30 and m['look']==2 and m['restored'] for m in story['matches'])
    tests=read('checks/regression')
    assert tests['worlds']==24 and tests['starts']==384 and tests['guidedWalks']==22
    assert tests['moving']['samples']==2211840 and tests['cover']==150
    assert tests['revisions']=={key:[s['before'],s['after']] for key,s in sectors.items()}
    assert all(row['defaults']==dict(bed=False,steps=False) and row['persisted'] for row in tests['audio'].values())
    assert all(row['visits']==2368 and not row['wallContacts'] for row in (tests['motion']['before'],tests['motion']['after']))
    rose=tests['rose']
    assert rose['turns']==106 and rose['doorReturns']==416
    assert rose['shots']['spawn']['after']['centres']=={'.':1536}
    assert all(key.endswith('>.') for key in rose['shots']['spawn']['changes'])
    assert rose['shots']['local']['changes']=={'7>*':60,'7>.':12}
    timing=read('timing')
    assert timing['versions']=={k:sectors[WORLD][k] for k in ('before','after')}
    assert len(timing['modes'])==3
    for data in timing['modes'].values():
        assert len(data['rows'])==24
        assert all(len(b['before']['samples'])==len(b['after']['samples'])==24 for b in data['rows'])
    rows=read('live')
    assert {r['port'] for r in rows}=={5080,5081}
    assert {r['input'] for r in rows}=={'touch','keyboard'}
    for r in rows:
        assert r['restored'] and not r['browserErrors'] and r['revision']==release['worlds'][WORLD]
        assert r['visits']==52 and r['returns']==3 and r['postcards']==4 and r['immediate']==4
    print('Checked 24 worlds, 144 atlas files, 32,976 starting shots, 53 picture pairs and both local replays.')
    return release


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--url')
    args=parser.parse_args()
    if not __debug__:
        parser.error('Assertions must be enabled')
    release=verify()
    if args.url:
        def fetch(path):
            return urlopen(args.url.rstrip('/')+'/'+path,timeout=12).read()
        assert json.loads(fetch('health'))['status']=='ok'
        assert {w['key']:w['mapRevision'] for w in json.loads(fetch('api/worlds'))['worlds']}==release['worlds']
        for k,h in release['changedFiles'].items():
            assert sha256(fetch(k)).hexdigest()==h,k
        print('Amberfold matches the running game at',args.url)
