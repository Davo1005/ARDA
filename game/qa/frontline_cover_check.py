import argparse
import base64
from pathlib import Path

from playwright.sync_api import sync_playwright

from frontline_render_check import FRAME, OPEN, PAIR, write

# Both editions use the exact same eye and heading, just outside the equipment.
VIEWS = {
    'tideglass-works': (27.595, -5.786, -2.080768),
    'reedline-conservatory': (-10.126, 20.888, -2.811109),
    'harbor': (3.629, 6.858, -.728628),
}

COVER = """() => {
    const {frontline,meshes,instances}=view.scene;
    const blocks=frontline.cover.slice(2);
    const panels=instances.filter(i=>i.mesh==="frontline-screen" || i.mesh.startsWith("frontline-screen-"));
    if(!blocks.length || panels.length!==blocks.length)throw Error('Missing cover');
    for(const [i,{x,z,w,d,h}] of blocks.entries()){
        const p=panels[i];
        const model=meshes.find(m=>m.id===p.mesh);
        if(p.position[0]!==x || p.position[1]!==0 || p.position[2]!==z ||
           p.scale[0]!==Math.max(w,d) || p.scale[1]!==h || p.scale[2]!==Math.min(w,d) ||
           p.rotationY!==(w<d?Math.PI/2:0))throw Error('Wrong solid transform');
        for(const axis of [0,1,2]){
            const values=model.vertices.map(v=>v[axis]);
            const lo=axis===1?0:-.5,hi=axis===1?1:.5;
            if(Math.min(...values)!==lo || Math.max(...values)!==hi)
                throw Error('Cover does not fit server block '+i+' '+axis);
        }
    }
    return blocks.length;
}"""


def main():
    parser=argparse.ArgumentParser(description="Compare three fitted screens with their original lanes.")
    parser.add_argument("current")
    parser.add_argument("prior")
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome") as browser:
        old, new = browser.new_page(), browser.new_page()
        for page, origin in [(old,args.prior),(new,args.current)]:
            page.goto(origin + '/health')
            page.evaluate(OPEN)
        rows=[]
        for key,(x,z,yaw) in VIEWS.items():
            pose=dict(x=x,y=0,z=z,yaw=yaw)
            scene=dict(world=key,pose=pose,software=False,updated=True)
            before, after = (page.evaluate(FRAME,scene) for page in (old,new))
            count=new.evaluate(COVER)
            name=after["name"]
            pair=new.evaluate(PAIR,[before['jpeg'],after['jpeg'],name])
            image='cover-'+name.lower().replace(' ','-')+'.jpg'
            (args.output/image).write_bytes(base64.b64decode(pair))
            rows.append(dict(name=name,pose=pose,before=before['revision'],after=after['revision'],
                             checked=count,image=image))
            print(name,count,flush=True)
        write(args.output/'panels.json',rows)


if __name__ == "__main__":
    main()
