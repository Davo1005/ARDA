"""Run Roundtrip checkpoint QA without browser dependencies. Requires Python 3.10+."""
import argparse
import hashlib
import json
from pathlib import Path
from urllib.request import urlopen

GAME = Path(__file__).resolve().parents[1]
REPORT = GAME/'verification/arda-worlds/roundtrip'
SERVER = GAME/'work/full-game/PrismYard.Server'


def read(name):
    return json.loads((REPORT/(name+'.json')).read_bytes())


def digest(data):
    return hashlib.sha256(data).hexdigest()


def verify_preview(release, archive):
    preview=read('distribution/verification')
    assert preview['worlds']==release['worlds'] and preview['servedAssets']==1243
    if archive:
        assert archive.stat().st_size==preview['bytes']
        assert digest(archive.read_bytes())==preview['sha256']
        print('Matched the tested Windows archive.')
    restore=read('distribution/upgrade')
    assert restore['current']==preview['commit']
    assert all(restore[k] for k in ('retainedAccount','restoredAccount',
                                   'installationsUnchanged','backupUnchanged'))
    modes=read('distribution/modes')
    assert modes['development']==release['serverSha256']
    assert modes['package']==preview['serverSha256']
    objectives={('zone-control','opal-viaduct'),('zone-control','cinder-library'),
                ('relay-run','opal-viaduct')}
    assert {(r['mode'],r['key']) for r in modes['checks']}==objectives
    for row in modes['checks']:
        assert row['done']==1 and all(r['cooling'] for r in row['logs'])
        assert [r['winner'] for r in row['logs']]==[None,'cyan','amber','cyan']
    wire=read('distribution/zip-wire')
    assert wire['archiveSha256']==preview['sha256'] and wire['installationUnchanged']
    assert wire['commit']==preview['commit'] and wire['server']==preview['serverSha256']
    assert {(s['mode'],s['world']) for s in wire['samples']}==objectives|{
        ('casual','tokyo'),('gun-game','tokyo')}
    for row in wire['samples']:
        assert row['sameStateStream'] and row['sameOrderedShots']
        assert row['perSeatStates']==[row['publicStates']]*16
        assert row['accepted']==48 and row['beaconRecipients']==8 and row['negotiated']==15
    no_film=read('distribution/no-film')
    assert no_film['commit']==preview['commit'] and no_film['worlds']==release['worlds']
    assert no_film['registrationAndReload'] and no_film['trailerRequests']==0
    assert len(no_film['excluded'])==5 and no_film['servedAssets']==1238
    assert set(no_film['missing404'])=={
        '/'+name+suffix for name in no_film['excluded']
        for suffix in ('','?v=f700b6d02da7','.gz','.br')}
    for name,expected in no_film['excluded'].items():
        assert digest((SERVER/'wwwroot'/name).read_bytes())==expected
    ranked=read('ranked/report')
    assert ranked['allSameIds'] and ranked['matches']==2
    for key,row in ranked['steps'].items():
        assert digest((REPORT/'ranked'/(key+'.jpg')).read_bytes())==row['photo']
    print('Matched the Windows preview, rollback, three objective series and film exclusion records.')


def check(url, archive):
    release = read('release')
    verify_preview(release,archive)
    worlds = release['worlds']
    assert len(worlds)==24
    for path,expected in release['sources'].items():
        assert digest((SERVER/path).read_bytes())==expected,path
    for path,expected in release['evidence'].items():
        assert digest((REPORT/path).read_bytes())==expected,path
    server=release['serverSha256']
    native_bytes=(REPORT.parent/'trigger/combat/combat.json').read_bytes()
    assert digest(native_bytes)==read('movement')['combat']
    native=json.loads(native_bytes)
    assert native['depletionShots']==666 and native['cooldownPairs']==441
    assert native['knives']==[35,36,37,38]
    profiles=native['profiles']
    assert [p['slot'] for p in profiles]==list(range(18,35))
    assert sum(p['automatic'] for p in profiles)==10
    assert all(p['damage']==sorted(p['damage'],reverse=True) for p in profiles)
    movement=read('movement')
    assert movement['assemblies']['after']==server
    baseline=REPORT.parent/movement['sharedResults']
    assert digest(baseline.read_bytes())==movement['hash']
    stats=json.loads(baseline.read_bytes())
    assert set(stats)==set(movement['sameFields'])|{'assemblies'}
    assert (stats['spawnJumps'],stats['rampCrossings'],stats['paths'])==(3840,1920,286)
    chase=read('chase/chase')
    assert chase['assemblies']['after']==server and chase['pursuit']['arrived']==384
    assert chase['pursuit']['emptyPlans']==0 and len(chase['rooms'])==30
    fx=read('effects/effects')
    assert fx['servers'][1]==server and len(fx['shots'])==36 and len(fx['views'])==68
    defaults=fx['audio']['after']['defaults']
    assert not defaults['bed'] and not defaults['steps']
    scores=read('series/report')['scores']['after']
    assert scores['checkpoints']==17 and min(scores['casualMs'])>=89000
    assert scores['quickReady'] and scores['restart']=='Play again'
    assert scores['passXP']['reset']==[50,50]
    assert [pair[0] for pair in scores['gunStages']]==['1/3','2/3','3/3']
    for label,enabled in [('before',False),('after',True)]:
        full=read('network/full-'+label)
        bursts=read('network/'+label)
        assert full['server']==bursts['server']==fx['servers'][int(enabled)]
        assert full['seats']==16 and full['elapsed']>=89 and full['accepted']==80
        assert full['samePublicStates'] and full['negotiated']==enabled and full['rematchReady']
        assert len(full['perSeatBytes'])==16 and len(bursts['samples'])==3
        for trial in bursts['samples']:
            assert trial['beaconRecipients']==8 and trial['seats']==16
            assert trial['accepted']==48 and trial['publicStates']==95 and trial['sameStateStream']
            assert trial['negotiated']==(15 if enabled else 0)
            assert trial['medianRatio']<0.5 if enabled else trial['medianRatio']==1
        for browser in read('network/browser')[label]:
            assert browser['server']==full['server'] and browser['frames']>0
            assert ('permessage-deflate' in browser['extension'])==enabled
    print('Matched sources, 21 slots, movement, effects, pursuits, replay and 16-seat reports.')
    if url:
        def get(path):
            return urlopen(url.rstrip('/')+'/'+path,timeout=10).read()
        assert json.loads(get('health'))['status']=='ok'
        assert {w['key']:w['mapRevision'] for w in json.loads(get('api/worlds'))['worlds']}==worlds
        for path,expected in release['changedFiles'].items():
            assert digest(get(path))==expected,path
        print('Matched 24 map versions and client assets on',url)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--url')
    if not __debug__:
        parser.error('Do not disable assertions.')
    parser.add_argument('--archive',type=Path,help='Optional original Windows ZIP to compare')
    args=parser.parse_args()
    check(args.url,args.archive)
