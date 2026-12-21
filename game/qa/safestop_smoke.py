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


def check(url):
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
    check(parser.parse_args().url)
