"""Check the Bluewake evidence offline. Optionally check a local game with --url."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import urlopen


ROOT=Path(__file__).resolve().parents[1]
PROOF=ROOT/'verification/arda-worlds/bluewake'
KEY='lisbon'


def read(name):
    return json.loads((PROOF/(name+'.json')).read_bytes())


def verify(url):
    if not __debug__:
        raise SystemExit('Enable Python assertions.')
    release=read('release')
    shots=read('views/comparison')
    trials=read('motion/trial')
    timings=read('timing')
    lamp=read('lamp/comparison')
    routes=read('routes/comparison')
    atlas=read('atlas')['sectors']
    script=(PROOF/'motion/frames.js').read_text(encoding='utf8').strip()
    assert script.startswith('const motion = ') and script.endswith(';')
    motion=json.loads(script[len('const motion = '):-1])
    for edition in ('before','after'):
        entry=shots['editions'][edition]
        expected=atlas[KEY][edition]
        assert motion[edition]==entry['mapRevision']==lamp[edition]==expected
        assert routes['editions'][edition]['mapRevision']==timings['revisions'][edition]==expected
        assert len(entry['files'])==22
        for name,digest in entry['files'].items():
            assert sha256((PROOF/'views'/edition/name).read_bytes()).hexdigest()==digest,name
    assert trials['revision']==timings['revisions']['control']==motion['before']
    assert trials['variants']['12']['source']==release['changedFiles']['assets/worlds/lisbon/fanlight.js']
    assert len(motion['files'])==8 and len(motion['counts'])==4
    for name,digest in motion['files'].items():
        assert sha256((PROOF/'motion'/name).read_bytes()).hexdigest()==digest,name
    for key,counts in motion['counts'].items():
        assert counts==trials['variants']['12']['paths'][key]['counts']
        assert len(counts)==61 and min(counts)>=5
    assert min(int(h) for h,v in trials['variants'].items()
               if all(min(p['counts'])>=5 for p in v['paths'].values()))==12
    assert lamp['gauge']['contacts']==46 and lamp['gauge']['packedEdgeMm']>1
    assert len(timings['samples'])==360
    assert len(atlas)==24 and release['worlds']=={k:v['after'] for k,v in atlas.items()}
    assert [k for k,v in atlas.items() if v['before']!=v['after']]==[KEY]
    print('Verified 44 views, 244 movement pairs, 46 marked crossings and 24 map revisions.')
    if url:
        def get(path):
            return urlopen(url.rstrip('/')+'/'+path,timeout=8).read()
        worlds=json.loads(get('api/worlds'))['worlds']
        assert {w['key']:w['mapRevision'] for w in worlds}==release['worlds'],'Different game revision'
        assert json.loads(get('api/arena?world='+KEY))['mapRevision']==motion['after']
        for asset,digest in release['changedFiles'].items():
            assert sha256(get(asset)).hexdigest()==digest,asset
        print('Live player matches Bluewake.')


if __name__=='__main__':
    args=ArgumentParser(description=__doc__)
    args.add_argument('--url',help='Optional player origin, e.g. http://127.0.0.1:5081')
    verify(args.parse_args().url)
