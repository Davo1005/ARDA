"""Run Stride checkpoint QA without browser dependencies. Requires Python 3.10+."""
import argparse
import hashlib
import json
from pathlib import Path
from urllib.request import urlopen

GAME = Path(__file__).resolve().parents[1]
REPORT = GAME/'verification/arda-worlds/stride'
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
    stats = read('movement/movement')
    assert stats['assemblies']['after']==release['serverSha256']
    assert (stats['spawnJumps'],stats['rampCrossings'],stats['paths'])==(3840,1920,286)
    assert len(read('handling/handling')['files'])==8
    match = read('match/match')
    assert match['sprintKnife']['moveScale']==1.18 and match['crouchWins']['crouching']
    assert match['jump']['grounded'] is False and match['touchdown']['landingSequence']==1
    assert match['cancelled']['loaded']+1==match['loaded']['loaded']==match['start']['loaded']
    assert match['loaded']['reserve']+1==match['start']['reserve']
    print('Stride sources, evidence and recorded match checked.')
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
