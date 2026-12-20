"""Measure how much the single flattened frame depends on yaw, plus a private cut."""
from argparse import ArgumentParser
from base64 import b64decode, b64encode
from hashlib import sha256
from io import BytesIO
from math import atan
import gzip
import json

from PIL import Image
from playwright.sync_api import sync_playwright

from sealcut_cut import ROOT, OPEN, LOAD_800, SHOT, TURNS, VARIANTS, cameras, readout

OUT=ROOT/'tip'
TESTS=('game','deeper')
# Same gold, rim and outer width in the second tab. Lower the notch and point.
# Lift the shoulder edges slightly. No edits to files served by the game.
EDITS=[('y-.073*w','y-.096*w'),('y+.092*w','y+.095*w'),
       ('y-.02*w','y-.016*w'),('y-.186*w','y-.194*w')]


def sample(browser,url,version):
    rig=cameras()
    tape={}
    for variant in VARIANTS:
        page=browser.new_page()

        def override(route):
            response=route.fetch()
            src=response.text()
            for a,b in EDITS if version=='deeper' else []:
                assert src.count(a)==1
                src=src.replace(a,b)
            marker='for(const k of [-1,1])shape(night,21,'
            assert src.count(marker)==1
            options={'whole':'[-1,1]','blank':'[]','negative':'[-1]','positive':'[1]'}
            route.fulfill(response=response,body=src.replace(marker,marker.replace('[-1,1]',options[variant])))

        if version!='game' or variant!='whole':
            page.route('**/worlds/tokyo/shelter.js*',override)
        page.goto(url.rstrip('/')+'/health')
        page.evaluate(OPEN)
        revision=page.evaluate(LOAD_800,'tokyo')
        assert revision==json.loads((ROOT/'atlas.json').read_bytes())['sectors']['tokyo']['after']
        for step in (474,475,476):
            original=rig[f'walk-0-{step}']['pose']
            for aa in (0,1):
                for n in TURNS:
                    args=dict(aa=bool(aa),pose=dict(original,yaw=original['yaw']+atan(n/(16*255))))
                    raw=b64decode(page.evaluate(SHOT,args))
                    img=Image.open(BytesIO(raw)).convert('RGB')
                    tile=img.crop((163,101,197,139))
                    tape.setdefault(f'{step}/{aa}/{n}',{})[variant]=b64encode(tile.tobytes()).decode()
        page.close()
        print(version,variant,flush=True)
    return tape


def report(raw):
    previous=json.loads(gzip.decompress((ROOT/'cut/tiles.json.gz').read_bytes()))['after']['tiles']
    data=json.loads(gzip.decompress(raw))
    results=dict(sha256=sha256(raw).hexdigest())
    for version in TESTS:
        assert len(data[version])==102
        results[version]={}
        for step in (474,475,476):
            for aa in (0,1):
                stats=[]
                for n in TURNS:
                    tiles=[]
                    for part in VARIANTS:
                        value=data[version][f'{step}/{aa}/{n}'][part]
                        tile=Image.frombytes('RGB',(34,38),b64decode(value))
                        if n==0 and version=='game':
                            source=previous[f'walk-{aa}-{step}'][part]
                            ref=Image.frombytes('RGB',(88,98),b64decode(source))
                            assert ref.crop((27,3,61,41)).tobytes()==tile.tobytes()
                        tiles.append(tile)
                    stats.append(readout(tiles)['strong'])
                row=results[version][f'{step}/{aa}']=dict(
                    arms=sum(all(s['arms'])for s in stats),
                    misses=[n for n,s in zip(TURNS,stats)if not s['v']],
                    v=sum(s['v'] for s in stats),centre=stats[8])
                print(version,step,aa,row['arms'],row['v'],row['misses'])
    assert not results['game']['475/1']['centre']['v']
    return results


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--url')
    args=ap.parse_args()
    OUT.mkdir(exist_ok=True)
    path=OUT/'offsets.json.gz'
    if args.url:
        with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
            data={k:sample(browser,args.url,k) for k in TESTS}
        path.write_bytes(gzip.compress(json.dumps(data,separators=(',',':')).encode(),mtime=0))
        (OUT/'comparison.json').write_bytes((json.dumps(report(path.read_bytes()),indent=2)+'\n').encode())
    assert report(path.read_bytes())==json.loads((OUT/'comparison.json').read_bytes())
