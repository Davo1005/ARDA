"""Check scene restoration in Cableway using two haulback_tour_check runs."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
import json
import shutil

OUT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/seedrise/cableway'


def check(data):
    assert set(data)=={'before','after'}
    assert len(data['before'])==len(data['after'])==6
    exact=0
    for a,b in zip(data['before'],data['after']):
        assert a['photos'].keys()==b['photos'].keys()
        assert all(a[k]==b[k] for k in a if k!='photos')
        assert not b['errors'] and len(b['visits'])==33
        if b['mode']=='webgl':
            assert a['postcard']['exactFrame']
            card=b['postcard']
            assert sha256((OUT/card['file']).read_bytes()).hexdigest()==card['sha256']
        exact+=sum(v==b['photos'][k] for k,v in a['photos'].items())
    print('198 paired visits, 4 exact postcards and',exact,'identical window captures')


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('seal','verify'))
    parser.add_argument('--folder',type=Path)
    args=parser.parse_args()
    path=OUT/'controls.json'
    if args.action=='seal':
        OUT.mkdir(parents=True,exist_ok=True)
        result={}
        for tag in ('before','after'):
            folder=args.folder/('haul-'+tag)
            result[tag]=json.loads((folder/'controls.json').read_bytes())
            for row in result[tag]:
                card=row.get('postcard')
                for k,h in list(row['photos'].items())+([(card['file'],card['sha256'])] if card else []):
                    assert sha256((folder/k).read_bytes()).hexdigest()==h
                if card:shutil.copyfile(folder/card['file'],OUT/card['file'])
        check(result)
        path.write_bytes((json.dumps(result,indent=2)+'\n').encode())
    else:
        check(json.loads(path.read_bytes()))
