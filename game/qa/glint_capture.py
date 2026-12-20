"""Capture the three Sector atlas angles on the original and current game."""
import argparse
import base64
import hashlib
import json
import json
from pathlib import Path

from playwright.sync_api import sync_playwright
from frontline_render_check import OPEN, write
from prismline_art import LOAD

VIEWS = """async key=>{
 const {frontlineStops,crewView,machineLog}=await import('/frontline-tour.js');
 const stops=frontlineStops(key,view.scene);
 const poses=[stops[0],crewView(key,view.scene),machineLog(key,view.scene)];
 return poses.map(({x,z,yaw,name,arrivalClue,index})=>({x,y:0,z,yaw,name,arrivalClue,index}));
}"""

FRAME = """async ({pose,modern})=>{
 if(!!view.scene.frontline!==modern)throw Error('Unexpected map era');
 const camera={id:'field-camera',x:pose.x,y:0,z:pose.z,yaw:pose.yaw};
 const canvas=view.canvas;
 for(let i=0;i<2;i++){
   view.movement?.reset();
   view.depot.lastView=null;
   view.render(camera,[],camera.yaw,4500,false,[],[],[],null);
   await new Promise(requestAnimationFrame);
 }
 if(canvas.width!==960||canvas.height!==540||view.depot.gl.getError())throw Error('Raster unavailable');
 const rgba=view.ctx.getImageData(0,0,960,540).data, hues=new Set();
 for(let i=0;i<rgba.length;i+=388)hues.add(65536*rgba[i]+256*rgba[i+1]+rgba[i+2]);
 if(hues.size<2)throw Error('Flat view '+pose.name);
 const img=canvas.toDataURL('image/webp',.91);
 if(!img.startsWith('data:image/webp;'))throw Error('WebP unavailable');
 return [img.split(',')[1],hues.size];
}"""


def write_catalogue(ledger, target):
    data = {}
    for i, (key, sector) in enumerate(ledger['sectors'].items(), 1):
        views = [[view['name'], view['arrivalClue'].split(" \u00b7 ", 1)[1]]
                 for view in sector['poses']]
        data[key] = dict(number=f"{i:02}", views=views)
    text = json.dumps(data, ensure_ascii=False, indent=2)
    header = "// Field journal photographs. Stable plate numbers match the archived capture manifest.\n"
    (target/'views.js').write_bytes((header+'export const atlasViews='+text+';\n').encode())


def capture(first, current, output):
    output.mkdir(exist_ok=True, parents=True)
    target = output/'sectors'
    target.mkdir(exist_ok=True)
    ledger = dict(source="568ef297824f85b71237c122e7ae01049af31a8b",
                  resolution=[960, 540], timeMs=4500, sectors={})
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        errors = []
        pages = []
        for url in (first, current):
            page = browser.new_page(viewport={"width":960,"height":540})
            page.on("pageerror", lambda exc: errors.append(str(exc)))
            page.goto(url.rstrip('/')+'/health')
            page.evaluate(OPEN)
            pages.append(page)
        names = pages[1].evaluate("""async()=>Object.entries((await import('/assets/sector-profiles.js')).sectors)
                                    .map(([key,sector])=>[key,sector.name])""")
        assert len(names) == 24
        for i, (key, name) in enumerate(names, 1):
            revs = [p.evaluate(LOAD.replace('width:640px;height:360px', 'width:960px;height:540px')
                               .replace('view.art.skyline','view.art?.skyline'), key) for p in pages]
            assert revs[0]!=revs[1]
            poses = pages[1].evaluate(VIEWS, key)
            row = dict(name=name, before=revs[0], after=revs[1], poses=poses)
            for tag, pose in zip(('front', 'crew', 'machine'), poses, strict=True):
                pose['photos'] = {}
                for j, era in enumerate(('then', 'now')):
                    encoded, hues = pages[j].evaluate(FRAME, dict(pose=pose, modern=j==1))
                    blob = base64.b64decode(encoded)
                    filename = f"{i:02}-{tag}-{era}.webp"
                    (target/filename).write_bytes(blob)
                    pose['photos'][era] = dict(file=filename, colours=hues, sha256=hashlib.sha256(blob).hexdigest())
                assert pose['photos']['then']['sha256'] != pose['photos']['now']['sha256']
            ledger['sectors'][key] = row
            write(output/'atlas.json', ledger)
            print(i, name, flush=True)
        assert not errors, errors
    write_catalogue(ledger, target)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('first')
    parser.add_argument('current')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    capture(args.first, args.current, args.output)
