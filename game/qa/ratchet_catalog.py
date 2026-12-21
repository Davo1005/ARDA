"""Render all firearm finishes from a verified extracted ARDA player."""
from argparse import ArgumentParser
from hashlib import sha256
import base64
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright
from verify_web_package import environment, local_game, require


RENDER="""async slot=>{
    const {isFirearm,playableTiles,quickSlots}=await import('/assets/loadout/ui/device-tiles.js');
    const {finishFamily}=await import('/assets/arda/devices/finishes/registry.js');
    const {devicePortrait}=await import('/assets/loadout/ui/device-portrait.js');
    const {getEconomyProp}=await import('/assets/economy/skins.js');
    if(!isFirearm(slot))throw Error('Invalid slot');
    const {key,name}=playableTiles.find(tile=>tile.slot===slot);
    const {finishes}=finishFamily(key);
    const w=704,h=360,c=document.createElement('canvas');
    c.width=3*w;
    c.height=4*h;
    const ctx=c.getContext('2d');
    const list=[{name:"Հիմնական",id:null},...finishes];
    const pixels=new Set();
    for(const [index,finish] of list.entries()){
        const prop=getEconomyProp(slot,finish.id);
        const view=devicePortrait(prop,w,h);
        const frame=new ImageData(new Uint8ClampedArray(view.pixels),w,h);
        const digest=await crypto.subtle.digest('SHA-256',frame.data);
        pixels.add(String(new Uint8Array(digest)));
        ctx.putImageData(frame,(index%3)*w,Math.floor(index/3)*h);
    }
    if(pixels.size!==11)throw Error('Missing or duplicate finish on '+name);
    return {name,slot,key,shortcut:1+quickSlots.indexOf(slot),
            labels:list.map(f=>f.name),atlas:c.toDataURL('image/webp',.98)};
}"""


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def render(game,receipt,out):
    record=json.loads(receipt.read_bytes())
    manifest=game/'SHA256SUMS'
    assert digest(manifest)==record['inventorySha256']
    for line in manifest.read_text('utf8').splitlines():
        expected,name=line.split('  ',1)
        assert (game/name).resolve().is_relative_to(game) and digest(game/name)==expected
    out.mkdir(exist_ok=False,parents=True)
    with TemporaryDirectory() as tmp,sync_playwright() as pw:
        root=Path(tmp)
        with local_game(root,game,environment(root)) as server,pw.chromium.launch(channel='chrome') as browser:
            page=browser.new_page()
            page.goto(f'http://127.0.0.1:{server.port}/health')
            report=dict(commit=record['commit'],archiveSha256=record['sha256'],chrome=browser.version,models=[])
            for slot in range(18,35):
                entry=page.evaluate(RENDER,slot)
                prefix,raw=entry.pop('atlas').split(',',1)
                assert prefix=='data:image/webp;base64' and len(set(entry['labels']))==11
                image=out/f'{slot}.webp'
                image.write_bytes(base64.b64decode(raw,validate=True))
                entry['sha256']=digest(image)
                report['models'].append(entry)
                print(slot,entry['name'],len(entry['labels']),flush=True)
    # A local HTML file can use the manifest offline without a fetch request.
    data=json.dumps(report,ensure_ascii=False,indent=2)
    (out/'catalog.js').write_bytes(('const catalog = '+data+';\n').encode())


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('game',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--receipt',type=Path,required=True)
    args=parser.parse_args()
    require(__debug__ and not args.out.resolve().is_relative_to(args.game.resolve()),'Use assertions and separate output')
    render(args.game.resolve(),args.receipt,args.out.resolve())
