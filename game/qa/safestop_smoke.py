"""Run Safestop checkpoint QA without browser dependencies. Requires Python 3.10+."""
import argparse
import hashlib
import json
from pathlib import Path
from urllib.request import urlopen

GAME = Path(__file__).resolve().parents[1]
REPORT = GAME/'verification/arda-worlds/safestop'
SERVER = GAME/'work/full-game/PrismYard.Server'


def read(name):
    return json.loads((REPORT/(name+'.json')).read_bytes())


def digest(data):
    return hashlib.sha256(data).hexdigest()


def check(url, archive):
    release = read('release')
    worlds = release['worlds']
    assert len(worlds)==24
    for path,expected in release['sources'].items():
        assert digest((SERVER/path).read_bytes())==expected,path
    for path,expected in release['evidence'].items():
        assert digest((REPORT/path).read_bytes())==expected,path
    previous=json.loads((REPORT.parent/'continuity/release.json').read_bytes())
    assert worlds==previous['worlds']
    server=release['serverSha256']
    regression=read('regression')
    assert regression['server']==server and regression['prior']==previous['serverSha256']
    baseline=(REPORT.parent/'stride/movement/movement.json').read_bytes()
    assert digest(baseline)==regression['movementSha']
    movement=json.loads(baseline)
    assert set(movement)==set(regression['checks'])|{'assemblies','sectors'}
    assert movement['walks']==22 and movement['saved']==98
    for sector,prior in zip(regression['sectors'],movement['sectors'],strict=True):
        assert sector==dict(prior,mapRevision=worlds[prior['key']])
    assert digest((REPORT.parent/'roundtrip/chase/chase.json').read_bytes())==regression['routes']
    assert regression['series']['passXP']['reset']==[50,50]
    assert read('controls/ranked')['server']==server and read('controls/ranked')['leaderRestored']
    for label,fixed in [('before',False),('after',True)]:
        check=read('controls/'+label)
        assert check['assembly']==(server if fixed else regression['prior'])
        assert check['waitingOut']['sprinting']!=fixed
        assert check['afterFlush']['grounded']==fixed
        assert check['afterFlush']['pulseSequence']==int(not fixed)
        assert check['waitingIn']['sprinting']!=fixed
        stopped=check['waitingIn']['pulseSequence']==check['recovered']['pulseSequence']
        assert stopped==fixed and check['delayed']['crouching'] and not check['errors']
        assert not check['released']['crouching'] and not check['released']['sprinting']
        for key,value in check['photos'].items():
            assert digest((REPORT/'controls'/(label+'-'+key+'.jpg')).read_bytes())==value
        tape=read('controls/motion-'+label)
        assert tape['worlds']==worlds and tape['assembly']==check['assembly']
        assert [row['crossings'] for row in tape['results']]==[0,0,0,0 if fixed else 278]
        assert all(row['lanes']==768 for row in tape['results'])
    clock=read('controls/clock')
    assert set(clock['worlds'])==set(worlds) and clock['teams']==2 and clock['assembly']==server
    assert (clock['lastAcceptedMs'],clock['firstExpiredMs'])==(650,651)
    assert clock['previousRoundIgnored'] and clock['legacyHeld']
    assert read('controls/after')['client']==release['changedFiles']['client.js']
    assert read('controls/motion-after')['source']==release['changedFiles']['rival-motion.js']
    assert len(read('audio/checks')['after']['checks'])==24
    assert read('audio/checks')['after']['sha256']['client.js']==release['changedFiles']['client.js']
    runs=read('rooms/report')
    for k,sha in [('before',regression['prior']),('after',regression['firstBuild']),('repeat',server)]:
        assert runs[k]['assembly']==sha
        assert runs[k]['single']['shots']==320 and runs[k]['concurrent']['shots']==640
    print('Matched release files, browser replays, clock boundaries, trajectories and room reports.')
    order=read('rooms/order/report')
    assert order['assembly']=={'candidate':server,'baseline':regression['prior']}
    assert len(order['windows'])==8
    assert order['candidate']['shots']==order['baseline']['shots']==1280
    assert order['samples']==digest((REPORT/'rooms/order/samples.json.gz').read_bytes())
    preview=read('distribution/verification')
    assert preview['checkpoint']=='safestop' and not preview['legacyTitlePages']
    assert preview['worlds']==worlds and preview['servedAssets']==1243
    if archive:
        assert archive.stat().st_size==preview['bytes']
        assert digest(archive.read_bytes())==preview['sha256']
        print('Matched the tested Windows ZIP.')
    upgrade=read('distribution/upgrade')
    assert upgrade['current']==preview['commit']
    assert all(upgrade[k] for k in ('retainedAccount','restoredAccount',
                                    'installationsUnchanged','backupUnchanged'))
    replay=read('distribution/archive-play')
    assert replay['assembly']==preview['serverSha256']
    assert replay['commit']==preview['commit'] and replay['archiveSha256']==preview['sha256']
    assert replay['installationUnchanged'] and len(replay['cases'])==2
    for recorded,archived in zip(regression['reconnections'],replay['cases'],strict=True):
        assert archived['mode']==recorded['mode']
        assert archived['finalSequences']==recorded['finalSequences']
        assert sum(archived['finalSequences'])==104 and len(archived['trials'])==2
    actual=read('distribution/archive-input')
    assert actual['clock']==dict(clock,assembly=preview['serverSha256'])
    assert actual['client']==release['changedFiles']['client.js']
    assert actual['commit']==preview['commit'] and actual['archiveSha256']==preview['sha256']
    assert actual['installationUnchanged']
    observed=actual['controls']
    assert not observed['errors'] and observed['heldInputs']>=5
    assert not observed['waitingOut']['sprinting'] and not observed['waitingIn']['sprinting']
    assert observed['afterFlush']['grounded'] and observed['afterFlush']['pulseSequence']==0
    assert observed['recovered']['pulseSequence']==observed['waitingIn']['pulseSequence']
    assert observed['delayed']['crouching'] and not observed['released']['crouching']
    assert observed['delayed']['pulseSequence']>=observed['recovered']['pulseSequence']+2
    rehearsal=read('distribution/no-film')
    assert rehearsal['commit']==preview['commit'] and rehearsal['worlds']==worlds
    assert rehearsal['registrationAndReload'] and rehearsal['trailerRequests']==0
    assert len(rehearsal['missing404'])==20 and rehearsal['servedAssets']==1238
    print('Verified archived play, rollback and the isolated film removal test.')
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
    parser.add_argument('--archive',type=Path,help='Optional original ZIP to compare')
    args=parser.parse_args()
    check(args.url,args.archive)
