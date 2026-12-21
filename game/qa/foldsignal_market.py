"""Photograph both faces of Gate 07 and compare the 24 established sky viewpoints."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

from echofoil_sky import STOPS, TRACK
from frontline_render_check import OPEN, write
from prismline_art import LOAD

ROOT = Path(__file__).resolve().parents[1]/'verification/arda-worlds/foldsignal'
MARKET = 'tokyo'
# The district photo uses the game's own button pose. The other lane
# cameras look straight through the open street in the opposite direction
# or frame the two faces of the gantry from outside the pillars.
EXTRA = {
    'district': 'district',
    'return': [0, 22, 0, 3],
    'wings': [-5.49, -13.4, -5.49, 3],
    'reader': [5.49, -13.4, 5.49, 3],
    'west': [-7.15, 20.4, -5.4, 3],
    'east': [7.15, 20.4, 5.4, 3],
}
FRAME = """async ({key, camera, width, height, photo}) => {
  const {frontlineStops,districtView} = await import('/frontline-tour.js');
  const {SoloCamera} = await import('/solo-camera.js');
  const {canvas, layout} = view;
  let target;
  if (typeof camera === 'number') target = frontlineStops(key,view.scene)[camera-1];
  else if (camera === 'district') target = districtView(key);
  else {
    const [x,z,tx,tz]=camera;
    target={x,z,yaw:Math.atan2(tx-x,tz-z)};
    if (layout.blocks.some(b=>Math.abs(b.x-x)<.45+b.w*.5 && Math.abs(b.z-z)<.45+b.d*.5))
      throw Error("Study camera would start in solid cover");
  }
  const {x,y,z,yaw}=new SoloCamera(layout,target);
  const player={id:"field-camera",x,y,z,yaw};
  canvas.style.width=width+"px";
  canvas.style.height=height+"px";
  for(let i=0;i<2;i++){
    view.movement.reset();
    if(view.depot)view.depot.lastView=null;
    view.render(player,[],yaw,4500,false,[],[],[],null);
    await Promise.all(finishes);
    await new Promise(requestAnimationFrame);
  }
  if(canvas.width!==width || canvas.height!==height || view.depot?.gl.getError())
    throw Error("Raster unavailable");
  return {pose:[x,y,z,yaw], png:canvas.toDataURL().split(",")[1],
          webp:photo?canvas.toDataURL("image/webp",.96).split(",")[1]:null};
}"""


def compare(tabs, key, name, camera, size, out, keep):
    images, photos, poses = [], {}, []
    for side, page in tabs.items():
        page.bring_to_front()
        result = page.evaluate(FRAME, dict(key=key, camera=camera, width=size[0], height=size[1], photo=keep))
        poses.append(result["pose"])
        data = b64decode(result['png'])
        image = Image.open(BytesIO(data)).convert("RGB")
        assert image.size == size
        images.append(image)
        if keep:
            file = f'{name}-{side}.webp'
            data = b64decode(result['webp'])
            assert data[8:12] == b"WEBP"
            (out/file).write_bytes(data)
            photos[side] = dict(file=file, sha256=sha256(data).hexdigest())
    assert poses[0] == poses[1]
    difference = ImageChops.difference(*images)
    r, g, b = difference.split()
    mask = ImageChops.lighter(r, ImageChops.lighter(g, b))
    pixels = mask.width*mask.height - mask.histogram()[0]
    bounds = mask.getbbox()
    row = dict(pose=poses[0], size=list(size), bounds=bounds, pixels=pixels, photos=photos,
               raw=[sha256(frame.tobytes()).hexdigest() for frame in images])
    if name in ('district', 'return'):
        # The central address, lamps and carriage windows lie inside
        # these conservative crops at 1280 x 720 in the two lane views.
        row['unchanged'] = {}
        for field, rect in [('address', (525, 140, 755, 188) if name=='district' else (526, 150, 754, 188)),
                            ('windows', (330, 40, 930, 84))]:
            row['unchanged'][field] = mask.crop(rect).getbbox() is None
    print(key, name, pixels, bounds, row.get('unchanged',''), flush=True)
    return row


def record(browser, hosts, mode, out, sectors, only):
    load = LOAD.replace('view.art.skyline', 'view.art?.skyline').replace('view.setArena(arena)', 'view.setArena(arena,true)')
    if mode == 'canvas':
        load = load.replace('!view.depot?.gl','view.depot').replace("if(world==='depot')","if(false)")
    tabs, errors, records = {}, [], {}
    for side, url in hosts.items():
        page = tabs[side] = browser.new_page(viewport=dict(width=1280, height=720))
        page.on('pageerror', lambda exc: errors.append(str(exc)))
        page.goto(url.rstrip('/')+'/health')
        page.evaluate(TRACK)
        page.evaluate(OPEN)
    for key in [MARKET] + [k for k in STOPS if not only and k!=MARKET]:
        for side, page in tabs.items():
            page.bring_to_front()
            assert page.evaluate(load, key) == sectors[key][side]
        scenes = records[key] = {}
        def capture(name, camera, size):
            scenes[name] = compare(tabs,key,name,camera,size,out,mode=='webgl' and key==MARKET)
        capture('truck' if key==MARKET else 'sky', STOPS[key][0], (960,540))
        if key==MARKET:
            for name, camera in EXTRA.items():
                capture(name, camera, (1280,720))
            for name, size in [('short',(568,100)),('narrow',(480,128)),('portrait',(288,211))]:
                capture(name, 1, size)
    assert not errors, errors
    return records


def run(before, after, out, only=False):
    out.mkdir(parents=True,exist_ok=True)
    sectors = json.loads((ROOT/'atlas.json').read_bytes())['sectors']
    report = {}
    with sync_playwright() as pw:
        for mode, flag in [('webgl','--enable-unsafe-swiftshader'),('canvas','--disable-webgl')]:
            with pw.chromium.launch(channel="chrome",args=[flag,'--mute-audio','--disable-accelerated-2d-canvas']) as browser:
                report[mode] = record(browser,dict(before=before, after=after),mode,out,sectors,only)
            write(out/'frames.json', report)
    for key in report['webgl']:
        for name, item in report['webgl'][key].items():
            other = report['canvas'][key][name]
            assert item['pose'] == other['pose']
            for test in (item, other):
                assert (test['pixels']>0)==(key==MARKET), (key, name)
                assert all(test.get('unchanged',{}).values()), (key,name)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("before")
    parser.add_argument("after")
    parser.add_argument("out", type=Path)
    parser.add_argument("--only-market",action="store_true")
    args=parser.parse_args()
    run(args.before,args.after,args.out,args.only_market)
