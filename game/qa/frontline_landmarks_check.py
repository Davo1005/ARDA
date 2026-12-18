"""Verify fittings and compare six viewpoints on the old and new publications."""
import argparse
import base64
import math
from pathlib import Path

from playwright.sync_api import sync_playwright

from frontline_cover_check import COVER
from frontline_render_check import FRAME, OPEN, PAIR, write


# Street pose followed by a clear position and target on the roofline.
VIEWS = {
    "seoul": ((-5.601, -22.13, .164355), (3.1, 12.7, 3.1, -17.3)),
    "salt-archive": ((22.327, 14.033, 3.060241), (33.5, 16.2, 8.42, 2.58)),
    "montreal": ((18.073, -6.685, -2.813142), (-9, -24.4, 7, -4.7)),
}


def capture(before, after, folder, key, shot, x, z, yaw):
    pose = dict(x=x, y=0, z=z, yaw=yaw)
    scene = dict(world=key, pose=pose, software=False, updated=True)
    old, new = (page.evaluate(FRAME, scene) for page in (before, after))
    assert old["revision"] != new["revision"]
    for page in (before, after):
        assert page.evaluate("""({x,z})=>{
            const arena=view.layout;
            return Math.max(Math.abs(x),Math.abs(z))<=arena.halfSize-.45 &&
                !arena.blocks.some(b=>Math.abs(b.x-x)<b.w/2+.45 && Math.abs(b.z-z)<b.d/2+.45);
        }""", pose), (key, shot, pose)
    if shot == "roof":
        # Reject a legal camera hidden behind a wall or inside a lower tunnel.
        difference = after.evaluate("""async ([old,now])=>{
            const c=document.createElement('canvas');c.width=800;c.height=450;
            const g=c.getContext('2d',{willReadFrequently:true});
            async function roi(src){
                const img=new Image();img.src=src;await img.decode();g.drawImage(img,0,0);
                return g.getImageData(300,0,200,150).data;
            }
            const a=await roi(old),b=await roi(now);
            let changed=0;
            for(let i=0;i<a.length;i+=4)
                if(Math.abs(a[i]-b[i])+Math.abs(a[i+1]-b[i+1])+Math.abs(a[i+2]-b[i+2])>55)changed++;
            return changed;
        }""",[old['jpeg'], new['jpeg']])
        assert difference>500, (key, "landmark obscured", difference)
    name = new["name"]
    data = after.evaluate(PAIR, [old['jpeg'], new['jpeg'], name])
    image = shot+'-'+name.lower().replace(' ', '-')+'.jpg'
    (folder/image).write_bytes(base64.b64decode(data))
    return dict(name=name, shot=shot, image=image, pose=pose, before=old['revision'], after=new['revision'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("current")
    parser.add_argument("prior")
    parser.add_argument("output", type=Path)
    opts = parser.parse_args()
    opts.output.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome") as browser:
        old, new = browser.new_page(), browser.new_page()
        for page, origin in [(old, opts.prior), (new, opts.current)]:
            page.goto(origin + '/health')
            page.evaluate(OPEN)
        rows = []
        for key, (street, rooftop) in VIEWS.items():
            near = capture(old, new, opts.output, key, "street", *street)
            if key != "montreal":
                near["screens"] = new.evaluate(COVER)
            rows.append(near)
            x, z, tx, tz = rooftop
            far = capture(old, new, opts.output, key, "roof", x, z, math.atan2(tx-x, tz-z))
            height = new.evaluate("""()=>{
                const m=view.scene.meshes.find(m=>m.id==='frontline-roof');
                if(!m || m.vertices.flat().some(n=>!Number.isFinite(n)))throw Error('Invalid landmark');
                return Math.min(...m.vertices.map(point=>point[1]));
            }""")
            assert height >= 4, (key, height)
            far["minimumHeightM"] = round(height, 3)
            rows.append(far)
            print(near["name"], near.get("screens",0), height, flush=True)
        write(opts.output/'landmarks.json', rows)


if __name__ == "__main__":
    main()
