"""Verify Eyelet evidence offline or compare it with a running ARDA player."""
from argparse import ArgumentParser
from gzip import decompress
from hashlib import sha256
import json
from urllib.request import urlopen

import eyelet_approach
import eyelet_layers

HERE=eyelet_layers.HERE
KEY='cape-town'
MODULE='assets/worlds/cape-town/repair-loft.js'


def read(name):
    return json.loads((HERE/(name+'.json')).read_bytes())


def verify(url):
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    report=eyelet_layers.verify()
    eyelet_approach.verify()
    release=read('release')
    atlas=read('atlas')['sectors']
    photos=read('views/comparison')
    controls=read('checks/regression')
    cost=read('cost/comparison')
    assert report['removedMm2']==4728780 and report['triangles']==[555,609]
    assert len(atlas)==controls['worlds']==24
    assert [k for k,v in atlas.items() if v['before']!=v['after']]==release['changedWorlds']==[KEY]
    assert release['worlds']=={k:v['after'] for k,v in atlas.items()}
    assert set(release['changedFiles'])=={MODULE}
    assert release['changedFiles']==read('portable')['changed']
    assert release['serverSha256']==controls['assemblies']['after']
    assert cost['arms']['A']==cost['arms']['B']
    for tag,arm in [('before','A'),('after','C')]:
        raw=json.loads(decompress((HERE/'views'/(tag+'.json.gz')).read_bytes()))
        edition=photos['editions'][tag]
        assert raw['mapRevision']==atlas[KEY][tag]==edition['mapRevision']==cost['arms'][arm]['revision']
        assert controls['audio'][tag]['defaults']=={'bed':False,'steps':False}
        assert not controls['audio'][tag]['pageErrors']
        assert controls['audio'][tag]['persisted']
        if tag=='after':
            assert raw['source']==release['changedFiles'][MODULE]
    assert photos['unchangedMeshes']==32 and len(photos['poses'])==14
    assert len(photos['crops'])==28 and len(photos['examples'])==10
    actors=[json.loads(decompress((HERE/'views'/(tag+'-actors.json.gz')).read_bytes()))['examples']
            for tag in ('before','after')]
    assert actors[0]==actors[1]
    assert controls['quay']['silhouettes']['paired']==2310
    assert cost['boat']['blocks']==96 and cost['boat']['faster']==84
    assert cost['standard']['arms']['C']['finish']['n']==1728
    keys=set()
    for group in ('crops','examples'):
        for key,pair in photos[group].items():
            assert pair['pixels']==0
            keys.add(key)
    for name in keys:
        path=HERE/'views'/name
        digest=sha256(path.read_bytes()).hexdigest()
        if name in photos['examples']:
            assert actors[0][name]==digest
        else:
            assert photos['editions']['before']['files'][name]==photos['editions']['after']['files'][name]==digest
    assert controls['motion']['visits']==2368 and controls['chase']['arrived']==384
    assert controls['openings']==3072 and controls['guidedWalks']==22
    assert {r['input'] for r in read('live') if not r['browserErrors'] and r['replayed']}=={'keyboard','touch'}
    for name,digest in read('viewer')['files'].items():
        assert sha256((HERE/name).read_bytes()).hexdigest()==digest
    for result in read('viewer')['tests']:
        assert result['diagrams']==15 and result['pictures']==38 and not result['errors']
    print('Eyelet verified. 24 sectors, nine open borders, 38 matching photo pairs.')
    if url:
        def fetch(name):
            return urlopen(url.rstrip('/')+'/'+name,timeout=8).read()
        assert json.loads(fetch('health'))['status']=='ok'
        worlds=json.loads(fetch('api/worlds'))['worlds']
        assert release['worlds']=={w['key']:w['mapRevision'] for w in worlds}
        assert json.loads(fetch('api/arena?world='+KEY))['mapRevision']==release['worlds'][KEY]
        assert sha256(fetch(MODULE)).hexdigest()==release['changedFiles'][MODULE]
        print('Player matches',url)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--url',help='Local player address, for example http://127.0.0.1:5081')
    verify(parser.parse_args().url)
