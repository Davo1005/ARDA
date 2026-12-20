"""Salt Archive paired WebGL timings. Run both editions on isolated loopback URLs."""
import argparse
import math
from pathlib import Path
from statistics import median

from playwright.sync_api import sync_playwright

from equipment_comparison import LOAD, OPEN, write
from platform_cover_check import compare_actor

# First six use the exact Brinefold inspection positions. Both drawer stops
# turn through a wider arc, starting at the centre of the face.
CAMERAS = """const poses={};
for (const [key,x,z,u,v] of [
  ['wall',18.91,0,12.3,0],['eye',21.2,-7.5,24.6,-7.5],
  ['fox',35.73,-6.15,32.287,-6.15],['case',30.4,-11.41,30.4,-6.15],
  ['band',30.447,1,35.625,1],['cold',32.34,7.5,28.434,7.5],
  ['drawers-west',21.23,-7.5,26.5,-7.5],['drawers-east',31.56,-7.5,26.5,-7.5]
]) poses[key]={x,y:0,z,yaw:Math.atan2(u-x,v-z)};"""
SETUP = LOAD.replace('/* CAMERAS */', CAMERAS).replace('/* GEOMETRY */', 'const shapes={};')

TIME = """async ({pose,zoom,tier,first,count,swing,hash})=>{
  const r=view.depot,gl=r.gl, out=[], pixel=new Uint8Array(4);
  const frame={...pose,id:'sidelight-camera',crouching:zoom===2};
  view.environmentDetail=tier;
  view.exploreMagnified=zoom===2;
  // Measure synchronous completion. A readback is required on ANGLE.
  const sync=()=>{gl.finish();gl.readPixels(400,225,1,1,gl.RGBA,gl.UNSIGNED_BYTE,pixel)};
  for(let i=first;i<first+count;i++){
    const yaw=pose.yaw+(swing ? .55*Math.sin(i*Math.PI/12):.03*Math.sin(i*.26));
    r.lastView=null;r.stillReady=false;
    const start=performance.now();
    view.render(frame,[],yaw,4500+i*1000/60,false);
    const sent=performance.now();
    sync();
    out.push([+(sent-start).toFixed(3),+(performance.now()-start).toFixed(3)]);
  }
  if(gl.getError()!==gl.NO_ERROR||view.canvas.width!==800||view.canvas.height!==450)
    throw Error('Unexpected WebGL state');
  if(hash){
    const raw=view.ctx.getImageData(0,0,800,450).data;
    const bytes=new Uint8Array(await crypto.subtle.digest('SHA-256',raw));
    return Array.from(bytes,n=>n.toString(16).padStart(2,'0')).join('');
  }
  const idle=performance.now();
  sync();
  return {out,idle:+(performance.now()-idle).toFixed(3)};
}"""

def stats(times):
    times = sorted(times)
    return dict(n=len(times), median=round(median(times), 3),
                p95=times[math.ceil(len(times)*.95)-1])


def paired(rows):
    def summary(key):
        frames = [frame for row in rows for frame in row[key]['out']]
        return dict(finish=stats(t[1] for t in frames), submit=stats(t[0] for t in frames),
                    idle=stats(row[key]['idle'] for row in rows))
    # Each pair sees the same six-frame sequence and the same zoom/quality.
    diffs = [median(t[1] for t in row['after']['out']) -
             median(t[1] for t in row['before']['out']) for row in rows]
    return dict(before=summary('before'), after=summary('after'),
                pairedBlockMedianDelta=round(median(diffs), 3),
                fasterBlocks=sum(d<0 for d in diffs), blocks=len(rows))


def masks(pages, poses):
    result = []
    for side, x in [('west',29.10), ('east',23.90)]:
        eye = poses['drawers-'+side]
        for z in (-7.5, -8.01, -8.49, -9.11):
            for crouching in (False, True):
                row = compare_actor(pages, eye, dict(x=x,z=z,crouching=crouching))
                result.append(row)
    return result


def measure(urls, output, rounds, exact):
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        pages = [browser.new_page() for _ in urls]
        info = []
        for page, url in zip(pages, urls):
            page.goto(url.rstrip('/')+'/health')
            page.evaluate(OPEN)
            info.append(page.evaluate(SETUP, dict(world='salt-archive', weather='dust')))
        for key in ('blocks', 'surfaces', 'cover', 'poses'):
            assert info[0][key] == info[1][key], key
        rev = [i['revision'] for i in info]
        poses = info[0]['poses']
        rows, hashes, groups = [], {}, {}
        for tier in (1, .5, 0):
            for cycle in range(rounds):
                for name, p in poses.items():
                    swing = name.startswith('drawers-')
                    for zoom in (1, 2):
                        setup = dict(pose=p, tier=tier, zoom=zoom, swing=swing)
                        for page in pages:
                            page.evaluate(TIME, dict(setup, first=-4, count=4))
                        for i in range(4):
                            lead = (i+cycle+zoom) % 2
                            row = dict(name=name, zoom=zoom, cycle=cycle, tier=tier,
                                       swing=swing, first=6*i, lead=lead)
                            for j in (lead, 1-lead):
                                row[['before','after'][j]] = pages[j].evaluate(
                                    TIME, dict(setup, first=6*i, count=6))
                            rows.append(row)
            for swing, group in [(False,'inspection'),(True,'drawers')]:
                key = f'{tier}/{group}'
                groups[key] = paired([r for r in rows if r['tier']==tier and r['swing']==swing])
                print(key, *(groups[key][side]['finish'] for side in ('before','after')), flush=True)

        for tier in (1, .5, 0):
            for name, p in poses.items():
                swing = name.startswith('drawers-')
                for zoom in (1, 2):
                    for i in ((0,6,18) if swing else (0,)):
                        args = dict(pose=p, tier=tier, zoom=zoom, swing=swing, first=i, count=1, hash=True)
                        hashes[f'{tier}/{name}/{zoom}/{i}'] = [page.evaluate(TIME,args) for page in pages]
        changed = [k for k, pair in hashes.items() if pair[0]!=pair[1]]
        actors = masks(pages, poses)
        tiers = [t for row in actors for t in row['tiers']]
        assert any(0<t['before']<t['possible'] for t in tiers)
        ident = sum(not (t['lost'] or t['gained']) for t in tiers)
        output.parent.mkdir(parents=True, exist_ok=True)
        write(output, dict(revisions=rev, chrome=browser.version, poses=poses, groups=groups,
            method=('800x450 desktop WebGL. High 1, Balanced 0.5, Low 0. 1x standing, 2x crouched. '
                    'Four warmups, then four alternating six-frame blocks at 60 Hz simulation. '
                    'Inspection yaw adds 0.03 sin(0.26 i), swivel adds 0.55 sin(pi i / 12) rad. '
                    'Milliseconds from render start to submission and to synchronous finish plus '
                    'one pixel readback. Idle repeats the same readback without a draw after each '
                    'block. Not GPU timer queries, gameplay FPS or handset results. '
                    'Untimed RGBA SHA256 at centre and both swivel limits. '
                    '360x204 WebGL actor alpha masks behind both drawer ends against clear depth.'),
            frames=hashes, changed=changed, actors=actors, identicalMasks=ident, rows=rows))
        print('Changed RGBA',len(changed),'/',len(hashes),'identical actor masks',ident,'/',len(tiers))
        assert ident == len(tiers), 'Drawer mask changed'
        if exact:
            assert not changed, 'Expected byte-identical frames'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('output', type=Path)
    parser.add_argument('--rounds', type=int, default=1, choices=range(1, 11))
    parser.add_argument('--exact', action='store_true', help='Require identical RGBA at control poses')
    args = parser.parse_args()
    measure([args.before,args.after], args.output,args.rounds,args.exact)
