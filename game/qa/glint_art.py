"""Glint. Inspect tiny rival traces with unmarked lossless frames and separate support maps."""
import argparse
import base64
import hashlib
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

from frontline_render_check import OPEN, write
from prismline_art import FRAME, LOAD, MODES, OPAL

# Keep the normal Prismline render path with its original movement reset and
# view settings. Preserve the empty reference as well as the occupied frame.
MEASURE = FRAME.replace(
    "return {pixels:canvas.toDataURL('image/png').split(',')[1],support,salient};",
    """const hits=support.map(i=>[i%w,Math.floor(i/w),
       Math.max(...[0,1,2].map(c=>Math.abs(image[4*i+c]-base[4*i+c])))]);
    window.pair??={};
    window.pair[gpu?'WebGL':'Canvas']={empty:base,rival:image,hits};
    return {pixels:hits.length,strong:salient.length,peak:Math.max(0,...hits.map(h=>h[2])),hits};""")

PHOTOS = """({mode,crop})=>{
  const {empty,rival,hits}=pair[mode],w=640,h=360;
  const {x,y,width,height,scale}=crop;
  const surface=()=>{
    const plane=document.createElement('canvas');
    plane.width=w; plane.height=h;
    const ctx=plane.getContext('2d',{willReadFrequently:true});
    ctx.imageSmoothingEnabled=false;
    return ctx;
  };
  const source=surface(), close=surface();
  const encode=ctx=>ctx.canvas.toDataURL('image/png').split(',')[1];
  const photos={};
  for(const [label,raw] of [['Empty',empty],['Rival',rival]]){
    source.putImageData(new ImageData(raw,w,h),0,0);
    photos[label.toLowerCase()]=encode(source);
    close.drawImage(source.canvas,x,y,width,height,0,0,w,h);
    const actual=close.getImageData(0,0,w,h).data;
    for(let j=0;j<h;j++)for(let i=0;i<w;i++){
      const origin=(x+Math.floor(i/scale))+(y+Math.floor(j/scale))*w;
      for(let c=0;c<4;c++)if(actual[4*(i+j*w)+c]!==raw[4*origin+c])throw Error('Crop drift');
    }
    photos['crop'+label]=encode(close);
  }
  close.fillStyle='rgba(0,5,16,.64)';
  close.fillRect(0,0,w,h);
  close.fillStyle='#ff42a4';
  for(const [u,v] of hits){
    if(u<x||u>=x+width||v<y||v>=y+height)throw Error('Trace outside detail');
    close.fillRect((u-x)*scale,(v-y)*scale,scale,scale);
  }
  photos.overlay=encode(close);
  return photos;
}"""


def framing(rows):
    # Cover the same region in both renderers, including a zero-pixel panel.
    points = [p for row in rows.values() for p in row['hits']]
    xs, ys, _ = zip(*points, strict=True)
    scale = 20 if max(ys)-min(ys) < 14 else 10
    w, h = 640//scale, 360//scale
    x = (min(xs)+max(xs))//2 - w//2
    y = (min(ys)+max(ys))//2 - h//2
    assert 0 <= x <= 640-w and 0 <= y <= 360-h
    return dict(x=x, y=y, width=w, height=h, scale=scale)


def capture(url, source, output):
    output.mkdir(exist_ok=True, parents=True)
    poses = json.loads(source.read_bytes())
    keys = poses['edge'] + poses['prior'] + poses['controls']
    assert len(set(keys)) == len(poses['poses']) == 13
    report = dict(revision=poses['revision'], source=hashlib.sha256(source.read_bytes()).hexdigest(),
                  renders={m: {} for m in MODES}, details={}, photos=[])
    files = {}
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        page = browser.new_page(viewport=dict(width=640, height=360))
        page.goto(url.rstrip('/')+'/health')
        page.evaluate(OPEN)
        actual = page.evaluate(LOAD, OPAL)
        assert actual == poses['revision']
        report['samples'] = page.evaluate('()=>view.depot.gl.getParameter(view.depot.gl.SAMPLES)')
        assert report['samples'] == 4
        for key in keys:
            control = key in poses['controls']
            active = key in poses['edge']
            q = dict(poses['poses'][key], active=active)
            assert [a['id'] for a in q['actors']] == [q['target']]
            assert poses['labels'][key]['pulse'] == control
            rows = {m: page.evaluate(MEASURE, dict(q=q, gpu=m == 'WebGL')) for m in MODES}
            assert rows['WebGL']['pixels'] > 0 and (rows['Canvas']['pixels'] > 0) == control, key
            crop = framing(rows)
            report['details'][key] = dict(poses['labels'][key], active=active, target=q['target'], crop=crop)
            for mode, row in rows.items():
                shots = page.evaluate(PHOTOS, dict(mode=mode, crop=crop))
                for label, encoded in shots.items():
                    data = base64.b64decode(encoded)
                    digest = hashlib.sha256(data).digest()
                    if digest not in files:
                        name = f"{mode.lower()}-{key.replace('/', '-')}-{label}.png"
                        (output/name).write_bytes(data)
                        report['photos'].append(name)
                        files[digest] = name
                    row[label] = files[digest]
                assert (row['empty'] == row['rival']) == (row['pixels'] == 0)
                assert (row['cropEmpty'] == row['cropRival']) == (row['pixels'] == 0)
                report['renders'][mode][key] = row
            print(key, *(r['pixels'] for r in rows.values()), flush=True)
    report['method'] = (
        'Regular 640 × 360 frames, active equipment for the C4 edge and unheld for the earlier '
        'crossings and two controls. Empty removes the one rival. Hits are [x, y, largest absolute '
        'RGB channel change] from the top left, zero based. Strong counts changes of 32 or above. '
        'Both detail images are exact nearest-neighbour enlargements of the same rectangle. '
        'Only the overlay dims the occupied scene and marks changed samples pink. No mark means '
        'no visible colour difference. Matching PNG payloads share filenames.')
    write(output/'glint.json', report)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('url')
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    capture(args.url, args.source, args.output)
