"""Real kite to 8v8 handoff. Same page, isolated account, temporary server data."""
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import json

from playwright.sync_api import sync_playwright
from twinfoil_routes_live import run
from sailframe_checks import serve

OUT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/loomshade/routes'


def check(stage,data):
    assert data['inspect'] and data['full']>=45 and len(data['samples'])>=20
    assert data['delivery']['tag']=='safe' and data['delivery']['faces']==(299 if stage=='before' else 305)
    assert data['activeCallbacks']==data['activeViews']
    assert not data['signals'] and not data['extra'] and data['faces']==108*data['activeCallbacks']
    assert all(s['bots']==15 and s['count']==16 for s in data['samples'])
    assert data['samples'][-1]['ms']>=3000 and any(s['moving'] for s in data['samples'])


def capture(stage,pub,port):
    with TemporaryDirectory(prefix='loomshade-') as tmp,serve(pub.resolve(),Path(tmp),port) as origin:
        with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
            result=run(browser,origin,stage)
    check(stage,result)
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/f'{stage}-live.json').write_bytes((json.dumps(result,separators=(',',':'))+'\n').encode())


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage',choices=('before','after'))
    parser.add_argument('--publication',type=Path)
    parser.add_argument('--port',type=int)
    args=parser.parse_args()
    name,port=('twinfoil',7280) if args.stage=='before' else ('loomshade',7281)
    capture(args.stage,args.publication or Path(f'.local-check/{name}-live'),args.port or port)
