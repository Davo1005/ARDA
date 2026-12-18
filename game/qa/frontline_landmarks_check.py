"""Verify fittings and compare viewpoints on the old and new publications."""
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


# Direct street and skyline views. The cutter lies beyond the south boundary.
RELAY = {
    "depot": ((-.418, -10.774, .296151), (13.7, 14.22, 1, 0)),
    "kestrel-cableway": ((18, -29.66, -0.679029), (1, -29, 21.38, -13.45)),
    "cape-town": ((24.869, .314, -2.350799), (17, -17, 14, -46)),
}


SIGNAL = {
    "melbourne": ((.15, 17.435, -3.064573), (4, 10.25, 3.8, -32)),
    "rio-de-janeiro": ((2.054, 25.721, -2.709203), (7, -18, -3.62, 7.39)),
    "lisbon": ((24.897, -6.537, -2.629622), (24, -34, 6, -13.75)),
}


DISPATCH = {
    "tokyo": ((3.265, 11.698, -3.11475), (0, -16, 0, 0)),
    "observatory": ((11.359, -8.063, -.069088), (5.8, -13.7, -13, -1.5)),
    "opal-viaduct": ((-1.506, -19.587, -.584325), (2, -37, 0, -14)),
    "saffron-tideworks": ((21.135, -9.137, -2.464758), (2, -31, 4.5, -6)),
}


CANOPY = {
    "rain-gardens": ((-12.692, 9.107, -1.141593), (5, -36, 1, -8)),
    "kiln-arcade": ((7.302, -13.789, 2.618407), (2, -38, 0, -10)),
    "cloudbell-conservatory": ((5.289, -1.468, 1.098465), (40, -20, 2.4, 0)),
    "marrakesh": ((4.827, -14.739, 2.618407), (12, -27, 1, -13)),
}


FOLIO = {
    "cinder-library": ((8, -25, math.atan2(-1.1, 4.1)), (-11, -31, -2, -10)),
    "harbor": ((-2.179, -6.511, 1.098407), (-3, -11, -10, -17)),
    "depot": ((-2.003, -7.511, -1.061593), (10, 14.45, -2, 0)),
}


DETAILS = {
    "cinder-library": (16, 20, math.pi/2),
    "harbor": (-4, 0, -math.pi/2),
    "depot": (4, -7, math.pi),
    "rain-gardens": (7.22, -3.06, math.pi),
    "kiln-arcade": (-4.976, -7.792, math.pi),
    "cloudbell-conservatory": (-16.35, 4.09, 1.544480),
    "marrakesh": (-3.72, 8.547, 0),
    "tokyo": (-8.6, -3.55, 0),
    "observatory": (-7.44, -7.51, -.079304),
    "opal-viaduct": (4.602, -18, 0),
    "saffron-tideworks": (6.11, -9.4, 0),
    "melbourne": (19, -.42, math.pi),
    "rio-de-janeiro": (-2.07, 3.27, math.atan2(-3.5+2.07, 6.46-3.27)),
    "lisbon": (2.55, -8.07, 0),
}


# Wide views across every district, compared with the pre-Frontlines game.
DISTRICTS = {key: target for views in (VIEWS, RELAY, SIGNAL, DISPATCH, CANOPY)
             for key, (_, target) in views.items()}
DISTRICTS.update({
    **{key: target for key, (_, target) in FOLIO.items()},
    "tideglass-works": (20, -23, 18, -2),
    "reedline-conservatory": (-31, -16, -8, -3),
    "gyumri": (18, 9, 11, 12),
    "stockholm": (11.5, 3, 9, -7),
    "yerevan": (4, -9, -5, -16),
})


def capture(before, after, folder, key, shot, x, z, yaw):
    pose = dict(x=x, y=0, z=z, yaw=yaw)
    scene = dict(world=key, pose=pose, software=False, updated=True)
    old = before.evaluate(FRAME, dict(scene, updated=shot != "district"))
    new = after.evaluate(FRAME, scene)
    assert old["revision"] != new["revision"]
    for page in (before, after):
        assert page.evaluate("""({x,z})=>{
            const arena=view.layout;
            return Math.max(Math.abs(x),Math.abs(z))<=arena.halfSize-.45 &&
                !arena.blocks.some(b=>Math.abs(b.x-x)<b.w/2+.45 && Math.abs(b.z-z)<b.d/2+.45);
        }""", pose), (key, shot, pose)
    if shot in ("roof", "landmark", "detail", "vehicle", "district", "building", "meter", "heron", "east-bank", "pottery"):
        # Reject a legal camera hidden behind a wall or inside a lower tunnel.
        difference = after.evaluate("""async ([old,now,detail,wide])=>{
            const c=document.createElement('canvas');c.width=800;c.height=450;
            const g=c.getContext('2d',{willReadFrequently:true});
            async function roi(src){
                const img=new Image();img.src=src;await img.decode();g.drawImage(img,0,0);
                if(wide)return g.getImageData(70,40,660,330).data;
                return g.getImageData(300,detail?150:0,200,detail?260:150).data;
            }
            const a=await roi(old),b=await roi(now);
            let changed=0;
            for(let i=0;i<a.length;i+=4)
                if(Math.abs(a[i]-b[i])+Math.abs(a[i+1]-b[i+1])+Math.abs(a[i+2]-b[i+2])>55)changed++;
            return changed;
        }""",[old['jpeg'], new['jpeg'], shot in ("detail", "vehicle"), shot in ("district", "meter", "heron", "east-bank", "pottery")])
        assert difference>500, (key, shot, "obscured", difference)
    name = new["name"]
    data = after.evaluate(PAIR, [old['jpeg'], new['jpeg'], name])
    image = shot+'-'+name.lower().replace(' ', '-')+'.jpg'
    (folder/image).write_bytes(base64.b64decode(data))
    return dict(name=name, shot=shot, image=image, pose=pose, before=old['revision'], after=new['revision'])


def water_route(old, new, output):
    key = 'marrakesh'
    views = {
        'heron': (-20.125, -8.125, -20.125, 2.84),
        'meter': (-20.125, 2.125, -20.125, -17.4),
        'east-bank': (-25.75, -10, -19.32, 2.84),
        'pottery': (-23.72, -10.1, -20, -17.4)
    }
    photos = []
    for name, (x, z, tx, tz) in views.items():
        shot = capture(old, new, output, key, name, x, z, math.atan2(tx-x, tz-z))
        photos.append(shot)
    fixtures = new.evaluate("""()=>{
        const fields = {};
        for (const [id, x, z, w, d, h, side] of [
            ['heron',-18.55,3.02,8.30,.36,4.48,-1],
            ['meter',-20,-20,8,5.2,5.4,1]
        ]){
            const block=view.layout.blocks.find(b=>b.x===x && b.z===z);
            if(!block || block.w!==w || block.d!==d || block.h!==h)throw Error('Different host wall '+id);
            const m=view.scene.meshes.find(m=>m.id==='frontline-'+id);
            if(!m?.vertices.length)throw Error('Missing mark '+id);
            let relief=0;
            for(const [a,b,c] of m.vertices){
                const offset=(c-z)*side-d/2;
                if(![a,b,c].every(Number.isFinite) || b<0 || Math.abs(a-x)>w/2 ||
                   (b<h && offset>.105) || (b>=h && Math.abs(c-z)>d/2))
                    throw Error('Detached fitting '+id+' '+[a,b,c]);
                relief=Math.max(relief,offset);
            }
            fields[id]={vertices:m.vertices.length, reliefM:+relief.toFixed(4)};
        }
        return fields;
    }""")
    write(output/'landmarks.json', dict(photos=photos, fixtures=fixtures))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("current")
    parser.add_argument("prior")
    parser.add_argument("output", type=Path)
    parser.add_argument("--suite", choices=("sightlines", "relay", "signal", "dispatch", "canopy", "folio", "districts", "loom"), default="sightlines")
    opts = parser.parse_args()
    roof = opts.suite == "sightlines"
    opts.output.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome") as browser:
        old, new = browser.new_page(), browser.new_page()
        for page, origin in [(old, opts.prior), (new, opts.current)]:
            page.goto(origin + '/health')
            page.evaluate(OPEN)
        rows = []
        if opts.suite == "loom":
            water_route(old, new, opts.output)
            return
        if opts.suite == "districts":
            assert len(DISTRICTS) == 24
            for key, (x, z, tx, tz) in DISTRICTS.items():
                rows.append(capture(old, new, opts.output, key, "district", x, z, math.atan2(tx-x, tz-z)))
                print(rows[-1]["name"], flush=True)
            write(opts.output/'districts.json', rows)
            return
        views = {"sightlines": VIEWS, "relay": RELAY, "signal": SIGNAL, "dispatch": DISPATCH, "canopy": CANOPY, "folio": FOLIO}
        for key, (street, rooftop) in views[opts.suite].items():
            near = capture(old, new, opts.output, key, "street", *street)
            if key not in ("montreal", "cape-town", "lisbon"):
                near["screens"] = new.evaluate(COVER)
            rows.append(near)
            x, z, tx, tz = rooftop
            far = capture(old, new, opts.output, key, "roof" if roof else "landmark", x, z, math.atan2(tx-x, tz-z))
            height = new.evaluate("""suite=>{
                const id='frontline-'+(suite==='sightlines'?'roof':suite);
                const m=view.scene.meshes.find(m=>m.id===id);
                if(!m || m.vertices.flat().some(n=>!Number.isFinite(n)))throw Error('Invalid landmark');
                // Keep low fittings within solid footprints. The market canopy clears 3.2 m.
                if(suite!=='sightlines'){
                    const clinic=suite==='signal' && view.layout.world==='lisbon';
                    const clearance=clinic?3.2:3.5, relief=.001;
                    const {blocks,halfSize}=view.layout;
                    for(const face of m.faces){
                        const p=face.indices.map(i=>m.vertices[i]);
                        if(p.every(v=>v[1]>=clearance))continue;
                        if([0,2].some(i=>[-1,1].some(s=>p.every(v=>s*v[i]>halfSize))))continue;
                        if(blocks.some(b=>p.every(([x,y,z])=>Math.abs(x-b.x)<=b.w/2+relief &&
                            Math.abs(z-b.z)<=b.d/2+relief && b.h>=Math.min(3,y))))continue;
                        throw Error('Fitting in player space '+JSON.stringify(p));
                    }
                }
                return Math.min(...m.vertices.map(point=>point[1]));
            }""", opts.suite)
            if roof:
                assert height >= 4, (key, height)
            far["minimumHeightM"] = round(height, 3)
            rows.append(far)
            if opts.suite in ("signal", "dispatch", "canopy", "folio"):
                detail = capture(old, new, opts.output, key, "detail", *DETAILS[key])
                detail["fixtureVertices"] = new.evaluate("""()=>{
                    const m=view.scene.meshes.find(m=>m.id==='frontline-workbench');
                    if(!m?.vertices.length || m.vertices.flat().some(n=>!Number.isFinite(n)))
                        throw Error('Missing or invalid interior fittings');
                    // Allow up to 11 cm of relief on the front of a wall or counter.
                    for(const [x,y,z] of m.vertices){
                        if(!view.layout.blocks.some(b=>Math.abs(x-b.x)<=b.w/2+.111 &&
                            Math.abs(z-b.z)<=b.d/2+.111 && y>=0 && y<=b.h+.001))
                            throw Error('Detached interior fitting '+[x,y,z]);
                    }
                    return m.vertices.length;
                }""")
                rows.append(detail)
                if opts.suite == "folio":
                    x, z, tx, tz = {"cinder-library": (15, -5, 16, 15), "harbor": (0, 14, -10, 0),
                                    "depot": (0, -14.3, 0, 0)}[key]
                    rows.append(capture(old, new, opts.output, key, "building", x, z, math.atan2(tx-x, tz-z)))
                if opts.suite == "dispatch" and key in ("tokyo", "opal-viaduct"):
                    x, z, yaw = (-3.062, -20.318, -.174533) if key=="tokyo" else (-8.861, -17.25, -.261799)
                    rows.append(capture(old, new, opts.output, key, "vehicle", x, z, yaw))
            print(near["name"], near.get("screens",0), height, flush=True)
        write(opts.output/'landmarks.json', rows)


if __name__ == "__main__":
    main()
