"""Run Trigger checkpoint QA without browser dependencies. Requires Python 3.10+."""
import argparse
import hashlib
import json
from pathlib import Path
from urllib.request import urlopen

GAME = Path(__file__).resolve().parents[1]
REPORT = GAME/'verification/arda-worlds/trigger'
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
    native = read('combat/combat')
    assert native['assembly']==release['serverSha256']
    assert native['depletionShots']==666 and native['cooldownPairs']==441
    assert native['knives']==[35,36,37,38]
    profiles=native['profiles']
    assert [p['slot'] for p in profiles]==list(range(18,35))
    assert sum(p['automatic'] for p in profiles)==10
    assert all(p['damage']==sorted(p['damage'],reverse=True) for p in profiles)
    movement=read('movement')
    assert movement['assemblies']['after']==native['assembly']
    baseline=REPORT.parent/movement['sharedResults']
    assert digest(baseline.read_bytes())==movement['hash']
    stats=json.loads(baseline.read_bytes())
    assert set(stats)==set(movement['sameFields'])|{'assemblies'}
    assert (stats['spawnJumps'],stats['rampCrossings'],stats['paths'])==(3840,1920,286)
    assert len(read('input/input')['unit']['checks'])==33
    rooms=read('room/report')['scores']['after']
    assert rooms['0']['automatic']>rooms['100']['automatic']>1
    assert rooms['0']['single']==rooms['100']['single']==1
    check_return=read('return')
    assert check_return['afterBurst']==check_return['afterInterruptedReload']
    end=check_return['afterReload']
    assert end['loaded']==12 and end['reserve']+end['pulseSequence']==24
    print('Verified published source hashes, 21 items, room evidence, reconnect and movement.')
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
