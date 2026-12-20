"""Compare the two street turns at the end of the bookbinder's balcony."""
import argparse
import json
from math import pi
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

from clasp_views import ART, SIZE, save, sha
from frontline_render_check import OPEN
from prismline_art import LOAD

POSES = {
    'approach': (-13.4, 20.2, pi),
    'return': (-13.55, 14.85, 0),
    'timed': (-13.945, 20.2, pi),
    'tram': (-19.3, 14.85, pi/2),
    'door': (-19.15, 20.2, pi/2),
    'deck': (-8.8, 17.25, -pi/2),
    'fascia': (-4.7, 17.25, -pi/2),
    'white': (-13.4, 23.3, pi),
    'gold': (-13.4, 11.7, 0),
    'exchange': (-21.55, 3.35, -pi/2),
    'cabinet': (4.35, 12.25, -pi/2),
    'streetcar': (-22.05, -18.5, pi/2),
    'signal': (3, 18.6, 0),
}
CONTROLS = ('exchange', 'streetcar', 'signal')


def cameras():
    route = Path(__file__).resolve().parents[1] / 'verification/arda-worlds/quillbend/routes/after-turn.json'
    walk = json.loads(route.read_text(encoding='utf-8-sig'))
    timing = next(track for track in walk['samples'] if track['hz']==60)
    first = timing['frames'][timing['turn']['tick']]
    assert first['leg']=='south' and first['tick']==1
    assert POSES['timed']==(first['x'],first['z'],first['yaw'])
    for tag,marker in [('approach','gate'),('return','next')]:
        assert POSES[tag][:2]==(walk[marker]['x'],walk[marker]['z'])
    return {
        f"{tag}-{'c' if crouch else 's'}-{zoom}x": dict(
            tag=tag, x=x, y=0, z=z, yaw=yaw, zoom=zoom, crouch=crouch,
            tick=1 if tag=='timed' else None, active=False)
        for tag,(x,z,yaw) in POSES.items()
        for crouch in (False, True) for zoom in (1,2)
    }


# Identity check. The only additional triangles are paint above the observer
# on the fascia or below ground on the paving. There is no camera pitch.
IDENTITY = """async after=>{
  const {worldTriangles}=await import('/depot-renderer.js');
  const {scene,world}=view;
  const paint=scene.meshes.find(m=>m.id==='ink-quill');
  if(!!paint!==after)throw Error('Check build order');
  const old={...scene,meshes:scene.meshes.filter(m=>m!==paint),
             instances:scene.instances.filter(i=>i.mesh!=='ink-quill')};
  const data=worldTriangles(old,world).data;
  const a=await crypto.subtle.digest('SHA-256',data);
  const digest=Array.from(new Uint8Array(a),x=>x.toString(16).padStart(2,'0')).join('');
  const stats={digest,retained:data.length/24,above:0,below:0};
  if(!paint)return stats;
  if(!paint.decoration)throw Error('Not decorative');
  for (const face of paint.faces){
    const points=face.indices.map(i=>paint.vertices[i]);
    if(points.every(p=>p[1]>2.51&&p[1]<2.75))stats.above+=points.length-2;
    else if(points.every(p=>p[1]<0&&p[1]>-.032))stats.below+=points.length-2;
    else throw Error('Outside painted layers');
  }
  return stats;
}"""


def capture(browser,url,folder,after):
    page=browser.new_page()
    page.goto(url.rstrip('/')+'/health')
    page.evaluate(OPEN)
    revision=page.evaluate(LOAD.replace('view.art.skyline','view.art?.skyline'),'melbourne')
    geometry=page.evaluate(IDENTITY,after)
    shots=cameras()
    photos=page.evaluate(ART,shots)
    page.close()
    folder.mkdir(parents=True,exist_ok=True)
    for key,png in photos.items():
        save(folder,key,png,shots[key])
    return dict(mapRevision=revision,geometry=geometry,shots=shots)


def measure(delta):
    hist=delta.histogram()
    return dict(pixels=sum(hist[1:]),strong=sum(hist[32:]),
                boundsLTRB=delta.getbbox(),maxDelta=delta.getextrema()[1])


def compare(out,editions):
    old,new=(editions[k] for k in ('before','after'))
    assert old['mapRevision'] != new['mapRevision']
    assert old['geometry']['digest']==new['geometry']['digest']
    views=cameras()
    for name,edition in editions.items():
        assert set(views)==set(edition['shots'])=={p.stem for p in (out/name).glob('*.webp')}
    changes={}
    for key,planned in views.items():
        pictures=[]
        for name in ('before','after'):
            path=out/name/(key+'.webp')
            assert editions[name]['shots'][key]==dict(planned,sha256=sha(path.read_bytes()))
            image=Image.open(path).convert('RGB')
            assert image.size==SIZE
            pictures.append(image)
        r,g,b=ImageChops.difference(*pictures).split()
        delta=ImageChops.lighter(ImageChops.lighter(r,g),b)
        top,bottom=delta.copy(),delta.copy()
        top.paste(0,(0,180,640,360))
        bottom.paste(0,(0,0,640,180))
        row=measure(delta)
        row.update(fascia=measure(top),paving=measure(bottom))
        changes[key]=row
        if planned['tag']=='cabinet':
            # At this yaw both turns appear behind the right-hand edge of
            # the cabinet. Test the protected central strip independently.
            half=48*planned['zoom']
            row['cabinetPixels']=measure(delta.crop((320-half,0,320+half,360)))['pixels']
            assert row['cabinetPixels']==0,key
        if planned['tag'] in CONTROLS:
            assert not row['pixels'],key
        if planned['tag'] in ('approach','return','timed') and planned['zoom']==1:
            assert row['paving']['strong']>=100,key
    result=dict(views=list(views),editions=editions,changes=changes)
    (out/'visibility.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(len(views),'pairs,',sum(bool(r['pixels']) for r in changes.values()),'changed')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('out',type=Path)
    args=parser.parse_args()
    with sync_playwright() as p,p.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        editions={name:capture(browser,url,args.out/name,name=='after')
                  for name,url in [('before',args.before),('after',args.after)]}
    compare(args.out,editions)


if __name__=='__main__':
    main()
