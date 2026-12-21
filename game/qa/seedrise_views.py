"""Render both sides of the Glaze Circuit bowl with and without its five shoots."""
from argparse import ArgumentParser
from base64 import b64decode
from collections import Counter
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright
from airwave_views import OPEN, LOAD_800, SNAP

ROOT = Path(__file__).resolve().parents[1]/'verification/arda-worlds/seedrise'
BASE = ROOT.parent/'pinroll/bowl'
WORLD = 'seoul'
MODES = [('smooth',288,140,122), ('webgl',800,450,450), ('canvas',640,360,360)]
PREPARE = """async candidate => {
  const ordinary = view.scene;
  const {showExhibit} = await import('/exhibit-switch.js');
  const changed = candidate ? ordinary.joinedTrayScene() : ordinary;
  if (candidate && (ordinary === changed || changed !== ordinary.joinedTrayScene()))
    throw Error('Joined scene must be independent and cached');
  window.switchTray = bare => showExhibit(view, bare ? changed : ordinary);
  const signature = async scene => {
    const shell = JSON.stringify([scene.instances,scene.frontline,scene.materials,
      scene.meshes.filter(m=>m.id!=='frontline-salvage')]).replaceAll(location.origin,'');
    const hash = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(shell));
    const tray = scene.meshes.find(m=>m.id==='frontline-salvage');
    return {scene:Array.from(new Uint8Array(hash),v=>v.toString(16).padStart(2,'0')).join(''),
      faces:tray.faces.map(f=>[f.material,...f.indices.map(i=>tray.vertices[i])])};
  };
  return [await signature(ordinary),await signature(changed)];
}"""


def cameras():
    study = json.loads((BASE/'study.json').read_bytes())
    return {v['step']:v['camera'] for v in study['tours'][1]['visits'] if v['step'] in ('repair','grow')}


def frames():
    for side,pose in cameras().items():
        for mode,w,h1,h2 in MODES:
            for zoom in (1,2):
                for angle,offset in [('left',-.09),('centre',0),('right',.09)]:
                    actor=dict(id='viewer',x=pose['x'],z=pose['z'],y=0,yaw=pose['yaw']+offset,crouching=zoom==2)
                    yield f'{mode}-{side}-{zoom}-{angle}',dict(actor=actor,zoom=zoom,mode=mode,w=w,h=h1 if side=='repair' else h2)


def pixels(a,b):
    assert a.size==b.size
    r,g,b=ImageChops.difference(a,b).split()
    d=ImageChops.lighter(r,ImageChops.lighter(g,b))
    hist=d.histogram()
    return dict(pixels=sum(hist[1:]),strong=sum(hist[32:]),bounds=list(d.getbbox() or []))


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def read(p):
    return Image.open(p).convert('RGB')


def inspect_geometry(original,joined):
    assert original['scene']==joined['scene']
    a,b=original['faces'],joined['faces']
    assert len(a)==621 and len(b)==581
    remaining=iter(b)
    wanted=next(remaining)
    removed=[]
    for face in a:
        if face==wanted:
            wanted=next(remaining,None)
        else:
            removed.append(face)
    assert wanted is None and len(removed)==40
    faces=Counter()
    for mat,*points in removed:
        assert len(points)==3
        sign='near' if points[0][2]>0 else 'far'
        assert all((v[2]>0)==(sign=='near') for v in points)
        faces[sign+'-'+mat]+=1
    assert faces==Counter({s+'-'+m:10 for s in ('near','far') for m in ('seedLeaf','seedVein')})
    return dict(unchangedScene=original['scene'],ordinary=len(a),joined=len(b),omitted=dict(faces),
                removed=removed,kept=sha256(json.dumps(b).encode()).hexdigest())


def capture(folder,before,after):
    folder.mkdir(parents=True,exist_ok=True)
    sectors=json.loads((ROOT/'atlas.json').read_bytes())['sectors']
    versions={}
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for name,url in [('before',before),('after',after)]:
            page=browser.new_page()
            page.goto(url.rstrip('/')+'/health')
            page.evaluate(OPEN)
            versions[name]=page.evaluate(LOAD_800,WORLD)
            assert versions[name]==sectors[WORLD][name]
            ordinary,variant=page.evaluate(PREPARE,name=='after')
            if name=='before':
                assert ordinary==variant
                baseline=ordinary
            else:
                assert baseline==ordinary
                geometry=inspect_geometry(ordinary,variant)
            for phase in (['before'] if name=='before' else ['joined','grown','repeat']):
                if name=='after':
                    page.evaluate('bare=>switchTray(bare)',phase!='grown')
                for key,options in frames():
                    raw=b64decode(page.evaluate(SNAP,options))
                    shot=Image.open(BytesIO(raw)).convert('RGB')
                    file=folder/(('joined' if phase=='repeat' else phase)+'-'+key+'.webp')
                    if phase!='repeat':
                        shot.save(file,lossless=True,method=3)
                    assert pixels(shot,read(file))['pixels']==0
            page.close()
    data=dict(versions=versions,geometry=geometry,pairs=compare(folder),repeated=36)
    (folder/'views.json').write_bytes((json.dumps(data,indent=2)+'\n').encode())


def compare(folder):
    result={}
    for key,settings in frames():
        files={k:folder/f'{k}-{key}.webp' for k in ('before','joined','grown')}
        a,b,c=map(read,files.values())
        assert a.size==(settings['w'],settings['h'])
        assert pixels(a,c)['pixels']==0,key
        delta=pixels(a,b)
        assert delta['strong']>0,key
        if key.endswith('-2-centre'):
            for tag,img in [('installed',a),('bare',b)]:
                assert pixels(img,read(BASE/f'{tag}-{key[:-9]}.webp'))['pixels']==0,key
        result[key]=dict(**delta,sha256={k:digest(p) for k,p in files.items()})
    return result


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('capture','verify'))
    parser.add_argument('--before',default='http://127.0.0.1:5081')
    parser.add_argument('--after',default='http://127.0.0.1:7288')
    parser.add_argument('--folder',type=Path,default=ROOT/'views')
    args=parser.parse_args()
    if args.action=='capture':
        capture(args.folder,args.before,args.after)
    data=json.loads((args.folder/'views.json').read_bytes())
    assert data['pairs']==compare(args.folder)
    print(len(data['pairs']),'identical grown views and visible changes at the joined bowl')
