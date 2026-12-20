"""Collect measured lock pixels and synchronized A1/A2 samples for local viewing."""
from argparse import ArgumentParser
from hashlib import sha256
import gzip
import json
from math import dist
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]/'verification/arda-worlds/latchmark'


def read(key):
    return json.loads((ROOT/(key+'.json')).read_bytes())


def packed(key):
    return json.loads(gzip.decompress((ROOT/(key+'.json.gz')).read_bytes()))


def sample_tracks():
    cases=[]
    for case in packed('salt/focus'):
        left,right = [case[k].pop('track') for k in ('original','side')]
        values=[]
        for a,b in zip(left,right,strict=True):
            assert a[:2]==b[:2]
            if 2550 <= a[1] <= 3100:
                values.append([round(a[1],4),round(dist(a[2:4],a[4:]),6),round(dist(b[2:4],b[4:]),6)])
        assert len(values) >= 500
        for i,k in enumerate(('original','side'),1):
            assert abs(min(v[i] for v in values)-case[k]['minimum']) < .001
        cases.append(dict(case,values=values))
    return cases


def pictures():
    trials=packed('routes/trials')
    rows=read('views/comparison')
    for tag,frames in rows.items():
        trial=trials['bridge' if tag=='after' else tag]
        capture=read('views/'+tag+'/measurements')
        assert trial['sha256']==capture['source']==sha256(trial['source'].encode()).hexdigest()
        for name,row in frames.items():
            mode,key=name[:-5].split('-',1)
            actor=trial['delta'][mode].get(key)
            if actor:
                row['body']=actor['body']
            if tag=='after' and '-a8-' in name:
                assert row['before']==0 and row['after']>=14
    return rows


def data():
    items = dict(pictures=pictures(),focus=sample_tracks())
    return ('const ledger = '+json.dumps(items,separators=(',',':'))+';\n').encode()


if __name__ == '__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    js=ROOT/'ledger.js'
    payload=data()
    if args.write:
        js.write_bytes(payload)
    assert payload==js.read_bytes()
    print('Frame and separation measurements match the archived records.')
