"""Check the Starboard archive offline, optionally matching a running ARDA player."""
from argparse import ArgumentParser
from gzip import decompress
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import urlopen

from starboard_cadence import HERE, summarize

KEY = 'cape-town'
MODULE = 'assets/worlds/cape-town/repair-loft.js'


def read(name):
    return json.loads((HERE / (name+'.json')).read_bytes())


def digest(path):
    return sha256((HERE / path).read_bytes()).hexdigest()


def verify(url):
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    release = read('release')
    atlas = read('atlas')['sectors']
    routes = read('routes/comparison')
    masks = read('sight/comparison')
    photos = read('views/comparison')
    checks = read('checks/regression')
    timing = read('timing')
    assert len(atlas) == checks['worlds'] == 24
    assert [k for k,v in atlas.items() if v['before'] != v['after']] == release['changedWorlds'] == [KEY]
    assert release['worlds'] == {k:v['after'] for k,v in atlas.items()}
    assert set(release['changedFiles']) == {MODULE}
    assert release['changedFiles'] == read('portable')['changed']
    assert release['serverSha256'] == checks['assemblies']['after']
    for i,(tag,name) in enumerate([('before','Filigree'),('after','Starboard')]):
        rev = atlas[KEY][tag]
        edition = photos['editions'][tag]
        assert rev == edition['mapRevision'] == masks[tag] == timing['revisions'][i]
        assert rev == routes['builds'][name]['revision']
        assert checks['assemblies'][tag] == routes['builds'][name]['server']
        assert checks['audio'][tag]['defaults'] == {'bed':False, 'steps':False}
        assert len(edition['files']) == 36
        for file,value in edition['files'].items():
            assert digest('views/'+tag+'/'+file) == value, file
    assert routes['firstPassingMm'] == 692 and routes['chosenMm'] == [740,695]
    fine = routes['fine']
    assert fine['packed'] == fine['stops'] == 120456
    assert fine['open'] == 2368 and fine['finalOnOpen'] == 0
    assert checks['motion']['visits'] == 2368 and checks['guidedWalks'] == 22
    trial = read('trial')['740-695']
    for mode,m in masks['modes'].items():
        assert len(m['blocked']['new']) == 8
        assert m['ramp']['total'] == 368 and not m['ramp']['changed']
        assert m['clear']['gain'] == trial[mode]['gain']
        for r in (m,m['zoom']):
            assert r['clear']['total'] == r['clear']['colourAfter'] == 112
            assert not r['clear']['smaller']
            assert r['roomHits']['total'] == 24 and not r['roomHits']['changed']
    assert digest('sight/frames.js') == masks['framesSha256']
    for file,value in read('viewer')['files'].items():
        assert digest(file) == value, file
    assert len(read('viewer')['tests']) == 2
    for result in read('viewer')['tests']:
        assert result['photoPairs'] == 36 and not result['errors']
        assert result['motionPairs'] + result['stillPairs'] == 84
    weather = json.loads(decompress((HERE/'weather.json.gz').read_bytes()))
    assert [weather[k] for k in ('before','after')] == timing['revisions']
    assert len(weather['shared']['rows']) == 28 and len(weather['motion']) == 67
    assert masks['frames'] == len(list((HERE/'sight').glob('*/*.webp'))) == 168
    assert len(timing['samples']) == 288
    assert summarize(json.loads(decompress((HERE/'cadence.json.gz').read_bytes()))) == read('cadence')
    assert {r['input'] for r in read('live') if r['world']==KEY and not r['browserErrors']} == {'keyboard','touch'}
    print('Starboard verified. 24 sectors, 120 photo pairs, 112 clear targets and 24 room hits.')
    if url:
        def fetch(path):
            return urlopen(url.rstrip('/')+'/'+path, timeout=8).read()
        worlds = json.loads(fetch('api/worlds'))['worlds']
        assert {w['key']:w['mapRevision'] for w in worlds} == release['worlds']
        assert json.loads(fetch('api/arena?world='+KEY))['mapRevision'] == atlas[KEY]['after']
        assert sha256(fetch(MODULE)).hexdigest() == release['changedFiles'][MODULE]
        print('Live player matches', url)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--url', help='Player URL, e.g. http://127.0.0.1:5081')
    verify(parser.parse_args().url)
