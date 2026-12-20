"""Coil kitchen. Replay the two grazing stances, including diagnostic mesh removals."""
import argparse
import gzip
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

import brassline_edges as b
import pinwing_motion as motion
from kitchen_tangent import matrix

BASE='http://127.0.0.1:5081'
WORK=Path('.local-check/reedtip-edges')
OUT=b.ARCHIVE/'reedtip/edges'
PIN=motion.OUT

SELECT="""() => {
  const s=view.scene, groups={},remove=new Map();
  for(const m of s.meshes) for(const [i,f] of m.faces.entries()){
    const v=f.indices.map(i=>m.vertices[i]), at=d=>v.map(p=>p[d]);
    const bounds=[0,1,2].map(d=>[Math.min(...at(d)),Math.max(...at(d))]);
    const [[l,r],[b,t],[n,q]]=bounds;
    let group;
    if(m.id==='tokyo-lantern-court'){
      if(l>51.94 && r<52.26 && n>-9.88 && q< -4.68 && t<=1.39 && b>=-.01 && i>=1565){
        if(f.material==='soba-tile') group='tile';
        else if(f.material==='soba-cedar')group='cedar';
        else if(f.material==='soba-beam')group='slats';
      }else if(n>-7.6&&q< -6.38&&t<1.06&&l>=45.6&&r<51.81&&['soba-beam','soba-end','soba-cedar'].includes(f.material))group='counter';
      else if(l>51.94&&r<52.26&&n> -2.64&&q<-.58&&t<1.39&&i>=1673&&['soba-beam','soba-tile','soba-cedar'].includes(f.material))group='north';
    }
    if(m.id==='shutterfin-counter')group='counter';
    if(group){ (groups[group]??=[]).push([m.id,i]); remove.set(f,group); }
  }
  window.exclude=parts=>{
    const meshes=s.meshes.map(m=>{
      const faces=m.faces.filter(f=>!parts.includes(remove.get(f)));
      if(!parts.includes('flush')&&!parts.includes('lower'))return {...m,faces};
      const vertices=m.vertices.slice();
      const mapped=faces.map(f=>{
        if(remove.get(f)!=='tile')return f;
        const indices=f.indices.map(i=>{
          const [x,y,z]=m.vertices[i];
          return vertices.push([Math.min(52.19, Math.max(52.01,x)),parts.includes('lower')?y-.10:y,Math.min(-4.71,Math.max(-9.85,z))])-1;
        });
        return {...f,indices};
      });
      return {...m,vertices,faces:mapped};
    });
    view.scene={...s,meshes};
    view.depot.setScene(view.scene,'tokyo');
    view.depot.lastView=null;
  };
  return Object.fromEntries(Object.entries(groups).map(([k,v])=>[k,[v.length,v[0],v.at(-1)]]));
}"""
ACTOR=b.ACTOR.replace('[1,.5,0]','[1]').replace('[false,true]','[false]')
SW=b.SOFTWARE.replace('montreal',b.COIL)
CHECK="""async items=>{
 const out={};
 for(const [key,cfg] of Object.entries(items)){
   const [g]=(await glProbe(cfg)).samples,[c]=await frostActor(cfg);
   out[key]=[g.visible,c.visible];
 }
 return out;
}"""

def setup(browser,url):
    page=browser.new_page()
    def rig(route):
        r=route.fetch()
        extra=b.JOINTS.replace('rigFor(actor)','rigFor(actor,globalThis.view?.scene?.crewOutfit)')
        route.fulfill(response=r,body=r.text()+'\n'+extra)
    page.route('**/world-renderer.js*',rig)
    page.route('**/loadout-model.js*',lambda r:b.hook(r,'body'))
    page.goto(url+'/health')
    page.evaluate(b.OPEN)
    rev=page.evaluate(b.SETUP.replace('montreal',b.COIL),[])['revision']
    page.evaluate('()=>{window.glProbe='+ACTOR+'}')
    return page,rev

def archive():
    return json.loads(gzip.decompress((PIN/'room.json.gz').read_bytes()))


CROSS="""async q=>{
 const {brasslineJoints}=await import('/world-renderer.js');
 const wall=view.layout.blocks.find(b=>b.x===52.1 && b.z===-7.28);
 const ray=q.r, c=q.cfg,cam=c.camera;
 const actor={...c.targets[0],id:'target',team:c.targetTeam,grounded:true,y:0,
    activeSlot:c.slot,yaw:c.heading,modelId:c.model,walkAmount:c.amount,walkPhase:c.phase};
 const eye=cornerEye(cam), x=wall.x-wall.w/2, z=wall.z+wall.d/2;
 const t=(x-cam.x)/ray.ray[0];
 const side=(cam.z+t*ray.ray[2]-z)*1000;
 const pts=[];
 for(const p of brasslineJoints(actor,4500,view.floorAt.heightAt)){
   const used=new Set(p.faces.flatMap(f=>f.indices));
   for(const i of used){
     const [u,v,w]=p.vertices[i], f=(x-cam.x)/(u-cam.x);
     pts.push({part:p.id,h:eye+(v-eye)*f,sideMm:(cam.z+(w-cam.z)*f-z)*1000});
   }
 }
 const maxSide=pts.reduce((a,b)=>a.sideMm>b.sideMm?a:b);
 const highest=pts.reduce((a,b)=>a.h>b.h?a:b);
 return {entryM:ray.entry,shotY:ray.source[1]+t*ray.ray[1],eye,wallX:x,endZ:z,
         nativeSpareMm:side,vertices:pts.length,maxSide,highest,
         beyondEnd:pts.filter(p=>p.sideMm>0).length,
         overWall:pts.filter(p=>p.h>wall.h).length,
         geometry:brassline(ray,c)};
}"""

def isolate(browser,url,room):
    data={k:v for k,v in matrix(room).items() if k.endswith('/-1')}
    # A positive control in the separate yard, outside the kitchen footprint.
    yard='return/0/cyan/SS/1/12/103'
    data[yard]=motion.configure(yard,room['rows'][yard])
    p,rev=setup(browser,url)
    groups=p.evaluate(SELECT)
    assert groups['cedar'][0]==groups['tile'][0]==6,groups
    assert groups['slats'][0]==96
    print('Kitchen controls',groups,flush=True)
    series={}
    for mode in ('actual','tile','flush','lower','slats','cedar','cedar slats tile','counter','north','restore'):
        p.evaluate('x=>exclude(x)',mode.split())
        p.evaluate(SW)
        series[mode]=p.evaluate(CHECK,data)
        print(mode,[v for k,v in series[mode].items() if 'wayfinder' in k or k==yard],flush=True)
    assert series['actual']==series['restore']==series['counter']==series['north']
    for k in series['actual']:
        if '/1/0/' not in k:
            assert min(series['actual'][k])>0
            continue
        assert series['actual'][k]==series['flush'][k]==series['slats'][k]==[0,0]
        assert min(series['cedar'][k])>0 and all(bool(v)==('/SC/' in k) for v in series['tile'][k])
    assert all(v[yard]==series['actual'][yard] for v in series.values())
    p.close()
    b.write(WORK/'isolation.json',dict(revision=rev,removed=groups,series=series))


def crossings(browser,url,stage,room):
    p,rev=setup(browser,url)
    assert rev==room['maps'][b.COIL]
    p.evaluate((b.QA/'brassline_edges.js').read_text())
    p.evaluate("window.brassPart='full'")
    details={}
    for k,cfg in matrix(room).items():
        if not k.endswith('/-1'):
            continue
        rec=room['rows'][k.rsplit('/',2)[0]]
        details[k]=p.evaluate(CROSS,dict(r=rec,cfg=cfg))
    p.close()
    b.write(WORK/stage/'crossings.json',details)
    print(stage,'SC',details['lane/0/amber/SC/1/0/107/wayfinder/-1'],flush=True)


def run_browser(stage,url):
    motion.WORK=WORK
    motion.OUT=OUT
    room=b.read(WORK/stage/'room.json')
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        motion.masks(browser,url,stage,room)
        if stage=='before':
            isolate(browser,url,room)
        crossings(browser,url,stage,room)
        motion.photo(browser,url,stage,room)
        lowphoto(browser,stage,url)

def stage(which,url):
    # The only production changes are visual. Replay exactly Pinwing's matched native poses.
    room=archive()
    import urllib.request
    with urllib.request.urlopen(url+'/api/arena?world=tokyo') as response:
        rev=json.load(response)['mapRevision']
    room['maps'][b.COIL]=rev
    (WORK/which).mkdir(parents=True,exist_ok=True)
    b.write(WORK/which/'room.json',room)
    run_browser(which,url)

def lowphoto(browser,which,url):
    from prismline_art import FRAME,LOAD
    import io,base64
    from PIL import Image
    room=b.read(WORK/which/'room.json')
    folder=OUT/which
    folder.mkdir(exist_ok=True,parents=True)
    photos={}
    p=browser.new_page(viewport=dict(width=640,height=360))
    p.goto(url+'/health')
    p.evaluate(b.OPEN)
    assert p.evaluate(LOAD,b.COIL)==room['maps'][b.COIL]
    for tick in (0,3):
        key=f'lane/0/amber/CC/-1/{tick}/107'
        r=room['rows'][key]
        cfg=motion.configure(key,r)
        common=dict(y=0,modelId='wayfinder',grounded=True,activeSlot=19,activeSkinId='m4a4-base',walkAmount=0,walkPhase=0)
        camera={**common,**cfg['camera'],'id':r['shooter'],'team':'cyan'}
        target=dict(common,**cfg['targets'][0],yaw=r['heading'],team=cfg['targetTeam'],id=r['target'])
        q=dict(camera=camera,actors=[target],active=True,timeMs=4500)
        for gpu in (True,False):
            mode='webgl' if gpu else 'canvas'
            snap=p.evaluate(FRAME,dict(q=q,gpu=gpu))
            img=Image.open(io.BytesIO(base64.b64decode(snap['pixels']))).convert('RGB')
            file=folder/f'low-{tick}-{mode}.webp'
            img.save(file,lossless=True,method=1)
            assert Image.open(file).convert('RGB').tobytes()==img.tobytes()
            pts=snap['support']
            xs=[i%640 for i in pts]
            ys=[i//640 for i in pts]
            rect=[min(xs),min(ys),max(xs)+1,max(ys)+1] if xs else None
            photos[file.name]=dict(key=key,tick=tick,recipient=r['recipient'],entry=r['entry'],
                rgb=len(pts),contrast32=len(snap['salient']),bounds=rect,sha256=b.sha(file))
    b.write(WORK/which/'low.json',photos)
    print(which,'low',[(k,r['rgb']) for k,r in photos.items()],flush=True)

def masks(tag):
    return {k:b.read(WORK/tag/(k+'.json')) for k in ('body','hand','gear')}


def totals(left,right,rows,i):
    before=[k for k,x in left.items() if x[i]]
    after=[k for k,x in right.items() if x[i]]
    accepted=[k for k in left if rows[k]['recipient']==rows[k]['target']]
    return dict(total=len(left),accepted=len(accepted),
                visibleBefore=len(before),visibleAfter=len(after),
                gained=[k for k in after if k not in before],
                lost=[k for k in before if k not in after],
                fewer=[k for k in before if left[k][i]>right[k][i]],
                unseenBefore=[k for k in accepted if k not in before],
                unseenAfter=[k for k in accepted if k not in after],
                changed=sum(left[k][i+2]!=right[k][i+2] for k in left))


def seal():
    motion.WORK=WORK
    motion.OUT=OUT
    editions=('before','after')
    data={k:masks(k) for k in editions}
    room=archive()
    before,after=data.values()
    assert before==json.loads(gzip.decompress((PIN/'after-masks.json.gz').read_bytes()))
    report=dict(native=b.sha(PIN/'room.json.gz'),cases=656,editions={},parts={})
    test=b.read(WORK/'isolation.json')
    for edition in editions:
        folder=WORK/edition
        replay=b.read(folder/'room.json')
        # The same scratch path can be reused after a private pilot.
        for key in ('body','hand','gear','crossings','photos','low'):
            assert (folder/(key+'.json')).stat().st_mtime_ns >= (folder/'room.json').stat().st_mtime_ns
        assert replay['rows']==room['rows'] and replay['radius']==.45
        photos={**b.read(folder/'photos.json'),**b.read(folder/'low.json')}
        assert len(photos)==16 and set(photos)=={p.name for p in (OUT/edition).glob('*.webp')}
        for file,v in photos.items():
            assert v['sha256']==b.sha(OUT/edition/file)
            if file.startswith(('lane-hidden','low-0-')):
                assert bool(v['rgb'])==(edition=='after')
            assert room['rows'][v['key']]['recipient']==v['recipient']
        crossings=b.read(folder/'crossings.json')
        for role in ('SC','CC'):
            c=crossings[f'lane/0/amber/{role}/1/0/107/wayfinder/-1']
            assert .99<c['nativeSpareMm']<1.05 and c['beyondEnd']==0
            assert not c['geometry']['body'] and not c['geometry']['crosshair']
            assert c['geometry']['shotMesh']['d']>c['entryM']
        report['editions'][edition]=dict(revision=replay['maps'][b.COIL],photos=photos,
                                           crossings=crossings,tracks=motion.report(edition))
    assert report['editions']['before']['revision']==test['revision']
    for file,v in report['editions']['before']['photos'].items():
        if file.startswith('return'):
            assert v==report['editions']['after']['photos'][file]
    for part in before:
        left,right=before[part],after[part]
        assert len(left)==656 and left.keys()==right.keys()
        assert all(left[k]==right[k] for k in left if k.startswith('return'))
        layers=report['parts'][part]={}
        for i,mode in enumerate(('webgl','canvas')):
            info=layers[mode]=totals(left,right,room['rows'],i)
            assert not info['lost'] and not info['fewer']
            if part=='body':
                assert info['accepted']==430 and not info['unseenAfter']
            print(mode,part,'lost',len(info['lost']),'gained',len(info['gained']),
                  'fewer',len(info['fewer']),'hidden hits',len(info['unseenAfter']))
    motion.pack('after-masks',after)
    b.write(OUT/'isolation.json',test)
    b.write(OUT/'comparison.json',report)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=('before','after','seal'))
    p.add_argument('--url',help='Running game base URL')
    args=p.parse_args()
    if args.action=='seal':
        seal()
    else:
        stage(args.action,args.url or (BASE if args.action=='before' else 'http://127.0.0.1:7202'))
