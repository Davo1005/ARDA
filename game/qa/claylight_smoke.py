"""Check Claylight from a fresh checkout with Python 3.10+ and optionally a local game."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import urlopen

GAME=Path(__file__).resolve().parents[1]
ROOT=GAME/'verification/arda-worlds/claylight'
WEB=GAME/'work/full-game/PrismYard.Server/wwwroot'
WORLD='seoul'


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
    assert {k for k,v in sectors.items() if v['before']!=v['after']}==set(release['changedWorlds'])==set(sectors)
    assets={k:digest(WEB/k) for k in ('arena.js','depot-renderer.js','world-renderer.js','yard.css')}
    assert read('portable')['changed']==release['changedFiles']==assets
    for path,h in release['serverFiles'].items():
        assert digest(WEB.parent/path)==h
    images=[i for s in sectors.values() for p in s['poses'] for i in p['photos'].values()]
    assert len(images)==144
    for image in images:
        assert digest(WEB/'assets/sector-atlas'/image['file'])==image['sha256']
    views=read('plates')['views']
    assert len(views)==3 and all(v['raw']['pixels']==0 for v in views.values())
    checks=read('checks/regression')
    assert checks['assemblies']['after']==release['serverSha256']
    assert checks['worlds']==24 and checks['geometry']['totals']['faces']==664546
    assert all(checks['served']['after'][k]==v for k,v in assets.items())
    assert checks['audio']['after']['defaults']==dict(bed=False,steps=False)
    assert checks['audio']['after']['persisted']
    glaze=read('glaze/checks')
    assert glaze['after']['revision']==release['worlds'][WORLD]
    assert glaze['poseFileChecks']==152 and glaze['canvasWarmChecks']==125
    assert glaze['before']['lighting']['reads']==97980 and glaze['after']['lighting']['reads']==65066
    assert glaze['after']['lighting']['bytes']==8136 and glaze['after']['expiredPerVisit']==[75,75]
    assert glaze['after']['canvasReturnsUsingSamePreparation']==6
    control=read('control/presence')
    angles=read('angles/angles')
    assert control['serverSha256']==angles['editions'][1]['serverSha256']==release['serverSha256']
    assert control['totalIntervals']==384*control['intervalsPerRace']==115200
    assert len(control['sectors'])==3 and all(s['revision'] in release['worlds'].values() for s in control['sectors'])
    assert angles['shots']==120336 and angles['centreMisses']==1104 and angles['intercepted']==0
    assert angles['byVictim']['a3']==672 and angles['byVictim']['a8']==336
    album=read('viewer')
    for name,value in album['files'].items():
        assert digest(ROOT/name)==value
    assert [r['width'] for r in album['results']]==[1280,760,390,320]
    assert all(r['pairs']==73 and r['pictures']==114 for r in album['results'])
    for name,pairs,views in (('story',40,108),('jar',17,146)):
        tour=read(name+'/tour')
        assert len(tour['photos'])==pairs and sum(m['visits'] for m in tour['matches'])==views
        assert all(m['restored'] for m in tour['matches'])
        for file,photos in tour['photos'].items():
            if file.endswith('.png'):
                assert photos['before']==photos['after']
            for stage in ('before','after'):
                assert album['files'][name+'/'+stage+'-'+file]==photos[stage]
        if name=='jar':
            assert digest(ROOT/'jar/records.json.gz')==tour['records']
            assert tour['narrow']['pairs']==384 and tour['narrow']['recovered']==224
            assert tour['narrow']['controls']==5784 and tour['narrow']['minBottom']>0
    timing=read('timing')
    assert len(read('repeat')['pairs'])==4
    for mode,count in (('canvas',16),('webgl',8)):
        data=timing[mode]
        assert len(data['pairs'])==count
        for pair in data['pairs']:
            for stage in ('before','after'):
                assert len(pair[stage])==2
                for row in pair[stage]:
                    assert row['meta']['revision']==sectors[WORLD][stage]
                    assert row['meta']['reused']==(mode=='canvas' and stage=='after')
    for file,world in [('live',WORLD),('jar/live','marrakesh')]:
        rows=read(file)
        assert {r['port'] for r in rows}=={5080,5081}
        assert {r['input'] for r in rows}=={'touch','keyboard'}
        for r in rows:
            assert r['restored'] and not r['browserErrors'] and r['revision']==release['worlds'][world]
            if file=='live':
                assert r['visits']==27 and r['immediate']==2 and r['postcards']==8
            else:
                assert r['visits']==(70 if r['input']=='touch' else 38)
    print('Checked 24 maps, 144 atlas files, 638 paired views, 57 photo pairs and four player replays.')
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
        print('Claylight matches the running game at',args.url)
