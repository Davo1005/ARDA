"""Matched Frostwheel workshop and delivery yard views from both published builds."""
import argparse
import json
from math import atan2, pi
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

from clasp_views import ART, SIZE, save, sha
from frontline_render_check import OPEN
from prismline_art import LOAD
from quillbend_views import measure

PRIOR=Path(__file__).resolve().parents[1]/'verification/arda-worlds/punchmark/workshop'
MAIN=('entry','turn','bench','rear','exit','courier','salvage','gate','turn-left','delivery','home')
MORE={
    'courier': (23.17,11.45,-pi/2),
    'salvage': (23.17,8.70,-pi/2),
    'gate': (23.62,16.55,0),
    'turn-left': (23.62,18.6,0),
    'freight': (19.8,18.6,0),
    'delivery': (19.8,18.6,atan2(11.5-19.8,22.55-18.6)),
    'home': (19.8,18.6,atan2(23.62-19.8,16.5-18.6)),
    'rail': (23.62,18.6,-pi/2),
    'studio': (13.6,22.54,-pi/2),
}


def cameras():
    reference=json.loads((PRIOR/'workshop.json').read_text())['shots']
    poses={tag:(v['x'],v['z'],v['yaw']) for tag,v in reference.items()}
    poses.update(MORE)
    return {
        f"{tag}-{'c' if crouch else 's'}-{zoom}x": dict(
            tag=tag,x=x,y=0,z=z,yaw=yaw,zoom=zoom,crouch=crouch,active=False)
        for tag,(x,z,yaw) in poses.items()
        for crouch in (False,True) for zoom in (1,2)
    }


# Exclude only the two new decorative meshes from the prepared world and
# verify the rest of the static triangle stream, including both wheels.
IDENTITY="""async after=>{
  const {scene,world}=view;
  const {worldTriangles}=await import('/depot-renderer.js');
  const selected=new Set(['goldspoke-repair','courier-yard']);
  const old={...scene,meshes:scene.meshes.filter(m=>!selected.has(m.id)),
    instances:scene.instances.filter(i=>!selected.has(i.mesh))};
  const data=worldTriangles(old,world).data;
  const hash=await crypto.subtle.digest('SHA-256',data);
  const digest=Array.from(new Uint8Array(hash),x=>x.toString(16).padStart(2,'0')).join('');
  const added={};
  for(const m of scene.meshes.filter(m=>selected.has(m.id))){
    if(!m.decoration)throw Error('Not decorative '+m.id);
    added[m.id]={faces:m.faces.length,triangles:m.faces.reduce((n,f)=>n+f.indices.length-2,0)};
  }
  if(Object.keys(added).length!==(after?2:0))throw Error('Unexpected geometry '+world);
  return {digest,retained:data.length/24,added};
}"""

CANVAS = (ART.replace('const result={},v=view;',
                      'const result={},v=view; v.depot=null;v.software=null;')
          .replace('v.depot.lastView=null;','').replace('v.depot.stillReady=false;','')
          .replace('v.software||v.depot.gl.getError()','!v.software'))


def capture(browser,url,folder,after):
    page=browser.new_page()
    page.goto(url.rstrip('/')+'/health')
    page.evaluate(OPEN)
    revision=page.evaluate(LOAD.replace('view.art.skyline','view.art?.skyline'),'montreal')
    geometry=page.evaluate(IDENTITY,after)
    shots=cameras()
    photos=page.evaluate(ART,shots)
    sample={k:v for k,v in shots.items() if v['tag'] in MAIN and v['zoom']==1+v['crouch']}
    fallback=page.evaluate(CANVAS,sample)
    page.close()
    folder.mkdir(parents=True,exist_ok=True)
    for key,png in photos.items():
        save(folder,key,png,shots[key])
    comparison=folder/'canvas'
    comparison.mkdir(exist_ok=True)
    for key,png in fallback.items():
        meta=shots[key]['canvas']={}
        save(comparison,key,png,meta)
    return dict(mapRevision=revision,geometry=geometry,shots=shots)


def compare(out,editions):
    old,new=(editions[name] for name in ('before','after'))
    references=json.loads((PRIOR/'workshop.json').read_text())
    assert old['mapRevision']==references['revision']!=new['mapRevision']
    assert old['geometry']['digest']==new['geometry']['digest']
    views=cameras()
    for name,edition in editions.items():
        assert set(views)==set(edition['shots'])=={p.stem for p in (out/name).glob('*.webp')}
        sample={k for k,v in views.items() if v['tag'] in MAIN and v['zoom']==1+v['crouch']}
        assert sample=={p.stem for p in (out/name/'canvas').glob('*.webp')}

    def difference(images):
        r,g,b=ImageChops.difference(*images).split()
        return measure(ImageChops.lighter(ImageChops.lighter(r,g),b))

    changes={}
    for key,planned in views.items():
        pictures=[]
        fallback=[]
        for name in ('before','after'):
            path=out/name/(key+'.webp')
            meta=dict(editions[name]['shots'][key])
            software=meta.pop('canvas',None)
            assert meta==dict(planned,sha256=sha(path.read_bytes()))
            if software:
                raw=path.parent/'canvas'/path.name
                assert software['sha256']==sha(raw.read_bytes())
                fallback.append(Image.open(raw).convert('RGB'))
            image=Image.open(path).convert('RGB')
            assert image.size==SIZE
            pictures.append(image)
        row=difference(pictures)
        tag=planned['tag']
        if tag in references['shots'] and key.endswith('-s-1x'):
            ref=PRIOR/(tag+'.webp')
            assert sha(ref.read_bytes())==references['shots'][tag]['sha256']
            row['reference']=difference([Image.open(ref).convert('RGB'),pictures[0]])
            assert row['reference']['pixels']==0,(key,row)
        if fallback:
            row['canvas']=difference(fallback)
        if tag in ('entry','turn','rear','courier','salvage') and key.endswith('-s-1x'):
            assert min(row['strong'],row['canvas']['strong'])>=100,key
        changes[key]=row
    result=dict(views=list(views),editions=editions,changes=changes)
    (out/'visibility.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(len(views),'WebGL pairs,',sum(r['pixels']>0 for r in changes.values()),'changed')
    print(len(sample),'Canvas pairs,',sum(changes[k]['canvas']['pixels']>0 for k in sample),'changed')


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
