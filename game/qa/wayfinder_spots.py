"""Photograph each shelter and far outpost using the same camera as Explore."""
import argparse
import base64
from hashlib import sha256
import json
from pathlib import Path

from glint_capture import FRAME, LOAD, OPEN, sync_playwright

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/wayfinder'
SPOTS="""async key=>{
    const {frontlineStops,coverView}=await import('/frontline-tour.js');
    const [near,,far]=frontlineStops(key,view.scene);
    const cover=coverView(key,view.scene);
    return [near,cover,far].map(({x,z,yaw,name,action,arrivalClue})=>({x,z,yaw,name,action,arrivalClue}));
}"""


def photograph(browser,url,folder):
    page=browser.new_page(viewport=dict(width=960,height=540))
    page.goto(url.rstrip('/')+'/health')
    page.evaluate(OPEN)
    load=LOAD.replace('width:640px;height:360px','width:960px;height:540px')
    load=load.replace('view.art.skyline','view.art?.skyline')
    atlas=json.loads((ROOT/'atlas.json').read_bytes())
    rows={}
    for number,(key,entry) in enumerate(atlas['sectors'].items(),1):
        revision=page.evaluate(load,key)
        assert revision==entry['after']
        stops=page.evaluate(SPOTS,key)
        for label,pose in zip(('near','cover','far'),stops,strict=True):
            if label=='near':
                ref=entry['poses'][0]
                assert all(pose[k]==ref[k] for k in ('name','arrivalClue','x','z','yaw'))
                pose.update(file=ref['photos']['now']['file'],sha256=ref['photos']['now']['sha256'])
                continue
            photo,colours=page.evaluate(FRAME,dict(pose=pose,modern=True))
            data=base64.b64decode(photo)
            assert data[8:12]==b'WEBP' and colours>20
            name=f'{number:02}-{label}.webp'
            (folder/name).write_bytes(data)
            pose.update(file=name,sha256=sha256(data).hexdigest(),colours=colours)
        rows[key]=dict(name=entry['name'],revision=revision,stops=stops)
        print(entry['name'],stops[1]['name'],stops[2]['name'],flush=True)
    page.close()
    assert len({s['sha256'] for r in rows.values() for s in r['stops']})==72
    (folder/'spots.json').write_bytes((json.dumps(rows,indent=2,ensure_ascii=False)+'\n').encode())


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--url',required=True)
    parser.add_argument('--folder',type=Path,default=Path('.local-check/wayfinder-spots'))
    args=parser.parse_args()
    args.folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        photograph(browser,args.url,args.folder)
