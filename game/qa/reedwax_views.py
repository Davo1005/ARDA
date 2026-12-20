"""Compare the original Sunplume walk with both gate signs installed."""
from pathlib import Path
from argparse import ArgumentParser
from hashlib import sha256
from urllib.request import urlopen
import gzip
import json
from playwright.sync_api import sync_playwright
from sunplume_views import collect,seal,thresholds

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds'
OUT=ROOT/'reedwax/views'


def capture(before,after):
    source=ROOT/'sunplume/routes/walk.json.gz'
    raw=gzip.decompress(source.read_bytes())
    assert sha256(raw).hexdigest()==json.loads((source.parent/'comparison.json').read_bytes())['after']['files']['walk.json']
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for tag,url in [('before',before),('after',after)]:
            data=json.loads(raw)
            data['mapRevision']=json.load(urlopen(url.rstrip('/')+'/api/arena?world=gyumri'))['mapRevision']
            report=collect(browser,url,data,OUT/tag,True)
            (OUT/f'{tag}.json').write_bytes(json.dumps(report).encode())
            print(tag,report['faces'],flush=True)
    seal(OUT)
    for tag in ['before','after']:
        (OUT/f'{tag}.json').unlink()


def verify():
    d=json.loads((OUT/'visibility.json').read_bytes())
    assert len(d['views'])==len(d['changes'])==48
    old,new=[d['editions'][name]for name in ('before','after')]
    assert old['mapRevision']!=new['mapRevision']
    assert old['first']==thresholds(old)==new['first']==thresholds(new)
    for k in d['views']:
        a,b=[book['shots'][k] for book in (old,new)]
        assert all(a[t]==b[t] for t in ('tick','x','y','z','yaw','zoom','crouch','bowl','key','copper'))
        for tag,row in [('before',a),('after',b)]:
            assert sha256((OUT/tag/(k+'.webp')).read_bytes()).hexdigest()==row['sha256']
    print('48 paired camera views, bowl and key controls and walk thresholds verified.')


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--before')
    ap.add_argument('--after')
    args=ap.parse_args()
    if args.before:
        capture(args.before,args.after)
    verify()
