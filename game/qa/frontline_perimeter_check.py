"""Check crossing sightlines, clearance and native before/after photographs."""
import argparse
import base64
from pathlib import Path

from playwright.sync_api import sync_playwright
from frontline_render_check import FRAME, OPEN, PAIR, write


# A signed boundary is tested from the corresponding end of the ramp.
# The two central station photographs also check the luggage against the lane.
VIEWS = {
    "salt-archive": ("S", "N"),
    "cinder-library": ("S", None),
    "opal-viaduct": ("S", None),
    "reedline-conservatory": (None, "W"),
    "cloudbell-conservatory": ("W", None),
    "gyumri": (None, "E"),
    "seoul": ("S", None),
    "tideglass-works": ("S", None),
    "cape-town": (None, "E"),
    "saffron-tideworks": (None, "N"),
    "yerevan": ("station", "station"),
    "tokyo": ("market", "market"),
}

CHECK = """async ([world, reverse])=>{
    const layout=await(await fetch('/api/arena?world='+world)).json();
    await view.setArena(layout);
    const {frontlineStops,returnCrossing}=await import('/frontline-tour.js');
    const front=frontlineStops(world,view.scene)[1];
    const back=returnCrossing(world,view.scene);
    const {x,z,yaw}=reverse?back:front;
    const bounds={};
    const models=new Map(view.scene.meshes.map(m=>[m.id,m]));
    for(const item of view.scene.instances){
        if(!item.mesh.startsWith('outer-works-'))continue;
        const edge=item.mesh.slice(-1);
        const [dx,dz]={S:[0,-1],N:[0,1],E:[1,0],W:[-1,0]}[edge];
        const [sx,,sz]=item.scale, [ox,,oz]=item.position;
        const c=Math.cos(item.rotationY),s=Math.sin(item.rotationY);
        const model=models.get(item.mesh);
        let minimum=Infinity;
        for(const [u,v,w] of model.vertices){
            const px=ox+c*u*sx+s*w*sz, pz=oz+c*w*sz-s*u*sx;
            if(![px,pz,v].every(Number.isFinite))throw Error('Non-finite vertex');
            minimum=Math.min(minimum,px*dx+pz*dz-layout.halfSize);
        }
        if(!(minimum>=4 && minimum<Infinity))throw Error('Perimeter breach '+world);
        bounds[edge]=+minimum.toFixed(3);
    }
    const station=models.get('platform-clock-benches-and-concourse');
    let furniture;
    if(station){
        const deck=view.scene.frontline.walkSurfaces[1];
        const inLane=([u,v,w])=>Math.abs(u-deck.x)<deck.width/2+.175 &&
            w>=Math.min(front.z,back.z)-.375 && w<=Math.max(front.z,back.z)+.625 && v>.075 && v<1.5;
        const potential=station.vertices.filter(inLane);
        // Test whole face bounds too. A long bench can cross the lane even
        // when none of its corners sit between the ramp edges.
        const laneFaces=station.faces.filter(({indices})=>{
            const points=indices.map(i=>station.vertices[i]);
            const range=(axis,lo,hi)=>points.some(p=>p[axis]>lo)&&points.some(p=>p[axis]<hi);
            return range(0,deck.x-deck.width/2-.175,deck.x+deck.width/2+.175)&&range(1,.075,1.5)&&
                range(2,Math.min(front.z,back.z)-.375,Math.max(front.z,back.z)+.625);
        });
        furniture={vertices:station.vertices.length,inLane:potential.length,overlappingFaces:laneFaces.length};
    }
    const {mapRevision,name,...physics}=layout;
    return {pose:{x,z,y:0,yaw},bounds,furniture,physics};
}"""

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('current')
    parser.add_argument('prior')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    rows = []
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        old, new = browser.new_page(), browser.new_page()
        for page, url in ((old,args.prior),(new,args.current)):
            page.goto(url+'/health')
            page.evaluate(OPEN)
        for key, edges in VIEWS.items():
            for side, edge in enumerate(edges):
                if not edge:
                    continue
                before, after = [p.evaluate(CHECK,[key,side]) for p in (old,new)]
                assert before['physics']==after['physics'] and before['pose']==after['pose'], key
                if edge=='station':
                    furniture = after['furniture']
                    assert furniture['vertices']==before['furniture']['vertices']
                    assert before['furniture']['inLane']>0 and furniture['inLane']==furniture['overlappingFaces']==0
                elif edge!='market':
                    assert edge in after['bounds'] and edge not in before['bounds'], (key,edge)
                frame=dict(world=key,pose=after['pose'],software=False,updated=True)
                left,right=[p.evaluate(FRAME,frame) for p in (old,new)]
                assert left['revision']!=right['revision']
                if edge=='market':
                    assert left['jpeg']==right['jpeg'], (key,side)
                else:
                    assert left['jpeg']!=right['jpeg'], (key,side)
                name=right['name']
                image='approach-'+name.lower().replace(' ','-')+('-return' if side else '')+'.jpg'
                pair=new.evaluate(PAIR,[left['jpeg'],right['jpeg'],name])
                (args.output/image).write_bytes(base64.b64decode(pair))
                row=dict(name=name,side='return' if side else 'first',image=image,pose=after['pose'],
                         before=left['revision'],after=right['revision'],boundaryMarginsM=after['bounds'])
                if edge=='station':
                    row['platform']=[before['furniture'],after['furniture']]
                rows.append(row)
                print(name, edge, flush=True)
    write(args.output/'perimeter.json',rows)


if __name__=='__main__':
    main()
