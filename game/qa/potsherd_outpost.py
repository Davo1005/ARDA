"""Check the six captured Reedline outpost pairs, independently of a running game."""
from hashlib import sha256
from pathlib import Path
from urllib.request import urlopen
import gzip
import json
from argparse import ArgumentParser

BASE=Path(__file__).resolve().parents[1]
ROOT=BASE/'verification/arda-worlds/potsherd'
STUDY=ROOT/'outpost'
STEPS='trail reeds expanded grid expanded1 wide back crew lamp lampExpanded lampReturn'.split()
DESKTOP={'crew','lamp','lampReturn'}


def verify(url=None):
    data=json.loads(gzip.decompress((STUDY/'study.json.gz').read_bytes()))
    revision=json.loads((ROOT/'release.json').read_bytes())['worlds']['reedline-conservatory']
    if url:
        with urlopen(url.rstrip('/')+'/yard.css',timeout=8)as response:
            css=response.read().decode().replace('\r\n','\n')
        assert sha256(css.encode()).hexdigest()==data['shipped']
        anchor=data['anchor']
        assert css.count(anchor)==3
        trial=css.replace(anchor,anchor+data['insertAfter'])
        assert sha256(trial.encode()).hexdigest()==data['trial']
    sizes=[(1120,790),(1280,720),(1366,768),(1440,900),(320,568),(844,390)]
    photos=set()
    for frame,(w,h) in zip(data['screens'],sizes,strict=True):
        assert frame['size']==[w,h]
        for step,a,b in zip(STEPS,frame['before'],frame['after'],strict=True):
            assert a['step']==b['step']==step
            assert a['revision']==b['revision']==revision
            for key in ('pose','clue','buttons','grid','upper','expanded','horizontal'):
                assert a[key]==b[key],(w,step,key)
            for row in (a,b):
                if 'photo' in row:
                    assert sha256((STUDY/row['photo']).read_bytes()).hexdigest()==row['sha256']
                    photos.add(row['photo'])
            if w>=1000 and step in DESKTOP:
                assert a['overflow']>0 and a['hint'][5]<0
                assert b['overflow']==b['scroll']==0 and b['hint'][5]>29
                assert b['canvas'][5]>60 and b['canvas'][3]>400
                if step=='crew':
                    assert len(b['centres'])==3
                    assert all(p['overlay'] is None and max(p['rgb'])<40 for p in b['centres'])
            else:
                for k in ('hint','canvas','overflow','controls'):
                    assert a[k]==b[k],(w,step,k)
        print(w,frame['before'][7]['overflow'],frame['after'][7]['overflow'])
    assert len(photos)==8
    print('Verified 66 paired states across six sizes. The trial is private.')


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--url',help='Also confirm that the player still uses the baseline style')
    args=parser.parse_args()
    if not __debug__:
        parser.error('Enable assertions')
    verify(args.url)
