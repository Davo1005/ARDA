"""Reproduce the two corner surveys without changing a game file or a room."""
import argparse
import math
from itertools import product
import gzip
import json
from pathlib import Path
import subprocess
from playwright.sync_api import sync_playwright
from lampline_check import OPEN, SAMPLE, probe_path
from afterrain_visibility import isolate
from bellcord_visibility import VIEWS
from wildleaf_visibility import local_views, race_views
from vellum_visibility import VELLUM
from tideprint_visibility import screen_cases, race_cases
from sunletter_visibility import measure
from bookcloth_views import cameras
from bookcloth_readability import cases, PROBE, scene, sample, comparison, stats

HERE = Path(__file__).resolve().parent
BOOK = HERE.parent/'verification/arda-worlds/bookcloth'
TOOLS = {'saffron':'skiff_arrivals', 'cinder':'lantern_arrivals'}


def read(path):
    return json.loads(path.read_bytes())


def write(path, data):
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_text(json.dumps(data, ensure_ascii=False, separators=(',',':'))+'\n','utf8')


def native(pub, work, out):
    def build(tool):
        output = work/tool
        subprocess.run(['dotnet','build',HERE/(tool+'.csproj'),'-c','Release','--artifacts-path',output/'temp',
                        '-o', output/'bin', f'-p:GameDir={pub}', '-v:q'],check=True)
        return ['dotnet', output/'bin/BotNavigationChecks.dll']

    sweep = build('bookcloth_sweep')
    for level, name in TOOLS.items():
        folder = work/level
        sealed = folder/'sealed'
        sealed.mkdir(parents=True,exist_ok=True)
        call = [*build(name),pub,folder/'before-native.json']
        if level == 'cinder':
            call.append(sealed/'before-cinder-static.json')
        else:
            subprocess.run([*build('fernspring_edges'),pub,sealed/'before-saffron-static.json'],check=True)
        subprocess.run(call,check=True)
        if level=='cinder':
            signed = read(BOOK/'cinder/native/after-cinder-static.json')
            fresh = read(sealed/'before-cinder-static.json')
            assert signed['poses']==fresh['poses'] and signed['trials']==fresh['trials']
        subprocess.run(['node', HERE/(name+'.mjs'),pub,folder,'before'],check=True)
        path = sealed/f'before-{level}-readability.json'
        given = BOOK/level/'native'/f'after-{level}-readability.json.gz'
        old = json.loads(gzip.decompress(given.read_bytes()))
        new = read(path)
        assert old['poses']==new['poses'] and old['labels']==new['labels']
        subprocess.run([*sweep,pub,path,work/(level+'-input.json')],check=True)
    subprocess.run(['node',HERE/'fernspring_edges.mjs',pub,work,out],check=True)



APPLY = """async ({part,faces,world,boxes})=>{
  const {box}=await import('/assets/depot/geometry.js');
  const m=view.scene.meshes.find(m=>m.id===part);
  if (!m.decoration || m.faces.length!==faces) throw Error('Changed scene');
  const replacement={...m,vertices:m.vertices.slice(),faces:m.faces.slice()};
  for(const coords of boxes) box(replacement,...coords);
  const meshes=view.scene.meshes.map(p=>p===m?replacement:p);
  view.depot.setScene({...view.scene,meshes},world);
}"""


def apply(page,meta,name):
    boxes = meta['variants'][name]['boxes'] if name!='base' else []
    page.evaluate(APPLY,dict(part=meta['part'],faces=meta['faces'],world=meta['world'],boxes=boxes))


def load_gz(path):
    return json.loads(gzip.decompress(path.read_bytes()))


def readability(browser,url,work,out,level,meta,variants,pilot):
    tests={}
    groups={}
    prior={'off':{},'on':{}}
    for stage in ('fixed','native','delayed', *(['team'] if level=='saffron' else [])):
        archive=load_gz(BOOK/f'readability/after/{level}-{stage}.json.gz')
        rev,queries,classes,_ = cases(work,level,'before',stage)
        assert rev==meta['revision']==archive['revision'] and classes==archive['groups']
        for k,q in queries.items():
            g=classes[k]
            if pilot and g not in ('C8','edge') and not ('/14/' in k and g=='damage' and stage!='fixed'):
                continue
            key=stage+'/'+k
            tests[key]=q
            groups[key]=g
            for mode in prior:
                prior[mode][key]=archive['rows'][mode][k]
    page,rev=scene(browser,url,meta['world'],partial=True)
    assert rev==meta['revision']
    page.evaluate(PROBE.replace('![0,14].includes(others.length)','![0,13,14].includes(others.length)'))
    for name in variants:
        apply(page,meta,name)
        rows=sample(page,tests,[],{})
        def bundle(r):
            return dict(rows=r,groups=groups,revision=rev,counts=stats(r,groups))
        changes=comparison(bundle(prior),bundle(rows),False)
        print(level,name,changes['totals'],flush=True)
        if name=='base':
            assert prior==rows
        result=dict(chrome=browser.version,revision=rev,variant=name,**changes)
        dest=work/'pilot' if pilot else out
        write(dest/f'{level}-{name}-colour.json',result)
    page.close()



def pilot_result(work,out,meta,level):
    report=dict(world=meta['world'],revision=meta['revision'],variants={})
    for key in ['base',*meta['variants']]:
        data=read(work/'pilot'/f'{level}-{key}-colour.json')
        changes=data['changed']
        report['variants'][key]=dict(**data['totals'],
            c8Changes=sum(row['group']=='C8' for row in changes),
            lostSignal=[[r['mode'],r['key'],r['before'][0]] for r in changes
                        if r['before'][0] and not r['after'][0]],
            lostPixels=sum(len(r['lost']) for r in changes),
            fewerBodyPixels=sum(len(r['bodyLost']) for r in changes))
        report['chrome']=data['chrome']
    write(out/f'{level}-pilot.json',report)


def motion_queries(page,level):
    poses=load_gz(BOOK/level/'motion/poses.json.gz')
    if level=='saffron':
        queries={}
        for start in (0,3):
            local=dict(sites=poses['sites'][start:start+3],routes=poses['routes'][start*16:(start+3)*16])
            queries.update(screen_cases(page,local)[0])
        for name,field in [('contact','assignments'),('parked','parked'),('single','single')]:
            queries.update(race_cases(page,dict(assignments=poses[field]),name)[0])
    else:
        queries=local_views(page,poses)[0]
        for stopped in [False,True]:
            queries.update(race_views(page,poses,dict(assignments=poses['parked']),stopped,VELLUM)[0])
        queries.update(poses['archive'])
    return queries


def overlaps(q,bounds,boxes,w,h):
    # Project all eight corners of each added opaque box into the renderer's
    # view. The original, unobstructed character bounds already include two
    # pixels of pad. Allow two more to cover resolve and rounding. Send any
    # near-plane ambiguity to WebGL as well. No texture or colour inference.
    if bounds is None:
        return False  # No unoccluded pixel exists for this actor, even without depth.
    camera=q['camera']
    x,z=camera['x'],camera['z']
    eye=camera.get('y',0)+1.33-(.38 if camera['crouching'] else 0)
    sn,cs=math.sin(camera['yaw']),math.cos(camera['yaw'])
    u,v,dx,dy=bounds
    focal=min(.77*w,1.25*h)
    for _,cx,cy,cz,bx,by,bz in boxes:
        points=[]
        for px,pz in product((cx-x-bx/2,cx-x+bx/2),(cz-z-bz/2,cz-z+bz/2)):
            depth=px*sn+pz*cs
            if depth<=.06:
                continue
            fx=w/2+focal*(px*cs-pz*sn)/depth
            y=h/2-focal*(cy-eye)/depth
            radius=focal*by/2/depth
            points.append((fx,y-radius,y+radius))
        if not points:
            continue
        if len(points)!=4:
            return True
        xx,lo,hi=zip(*points)
        if max(xx)>=u-2 and min(xx)<=u+dx+2 and max(hi)>=v-2 and min(lo)<=v+dy+2:
            return True
    return False


def motion(browser,url,work,out,level,meta,variants):
    records=load_gz(BOOK/level/'motion/samples.json.gz')
    results={v:{} for v in variants}
    queries=None
    for mode,(w,h,smooth) in VIEWS.items():
        page=browser.new_page(viewport=dict(width=w,height=h))
        page.route('**/world-renderer.js*',isolate)
        page.goto(url.rstrip('/')+'/health')
        assert page.evaluate(OPEN.replace('gyumri',meta['world']))==meta['revision']
        page.evaluate(probe_path().read_text('utf-8-sig'),dict(width=w,height=h,smooth=smooth))
        page.evaluate("src=>{window.readBody=(0,eval)(src)}", SAMPLE)
        if queries is None:
            queries=motion_queries(page,level)
        archived=records[mode]
        assert queries.keys()==archived.keys(),(len(queries),len(archived),list(archived.keys()-queries.keys())[:4])
        for variant in variants:
            boxes=meta['variants'][variant]['boxes']
            active={k:q for k,q in queries.items() if overlaps(q,archived[k]['after']['box'],boxes,w,h)}
            print('projected',level,variant,mode,len(active),len(archived),flush=True)
            apply(page,meta,variant)
            test=measure(page,active)
            diffs=[]
            ncolour=0
            for key,row in test.items():
                old=archived[key]['after']
                assert old['box']==row['box'] and old['unobstructed']==row['unobstructed'],key
                ncolour+=int(old['colourSupportHash']!=row['colourSupportHash'])
                if row['bodyHash']!=old['bodyHash'] or bool(row['onBody'])!=bool(old['onBody']):
                    diffs.append(dict(key=key,mask=row['bodyHash']!=old['bodyHash'],body=[old['body'],row['body']],
                                      alpha=[old['alpha'],row['alpha']],colour=[old['onBody'],row['onBody']]))
            controls={k:active[k] for k in [*[d['key'] for d in diffs], *list(active)[:3]]}
            apply(page,meta,'base')
            restored=measure(page,controls)
            assert all(archived[k]['after']['bodyHash']==v['bodyHash'] for k,v in restored.items())
            totals=dict(checked=len(archived),disjoint=len(archived)-len(active),rendered=len(active),
                        restored=len(restored),alphaChanged=sum(d['mask'] for d in diffs),
                        visibilityChanged=sum(any(bool(d[f][0])!=bool(d[f][1]) for f in ('body','colour')) for d in diffs),
                        fewerPixels=sum(d['body'][1]<d['body'][0] for d in diffs),colourSupportChanged=ncolour)
            print(level,mode,variant,totals,flush=True)
            results[variant][mode]=dict(**totals,changes=diffs)
            write(work/f'{level}-motion.json',results)
        page.close()
    write(out/f'{level}-motion.json',dict(chrome=browser.version,revision=meta['revision'],views=results))


SURFACE = """async ({poses,config})=>{
  const {box}=await import('/assets/depot/geometry.js');
  const {part,world,variants}=config,r=view.depot,m=view.scene.meshes.find(m=>m.id===part);
  const add={...m,vertices:m.vertices.slice(),faces:m.faces.slice()};
  for(const coords of variants.foil.boxes)box(add,...coords);
  const amended={...view.scene,meshes:view.scene.meshes.map(p=>p===m?add:p)};
  const render=scene=>{
    r.setScene(scene,world);
    const rows=[];
    for(const [name,w,h,smooth] of [['360-off',360,204,false],['360-on',360,204,true],
                                    ['640-off',640,360,false],['960-off',960,540,false]]){
      const surface=document.createElement('canvas');
      surface.width=w;surface.height=h;
      const ctx=surface.getContext('2d',{willReadFrequently:true});
      r.smoothSmallScreens=smooth;
      r.environmentDetail=1;
      for(const [id,q] of Object.entries(poses)){
        const camera={...q.pose,id:'field-camera',y:0},focal=Math.min(w*.77,h*1.25)*q.zoom;
        r.lastView=null;r.stillReady=false;
        ctx.clearRect(0,0,w,h);
        if(!r.draw(ctx,camera,[],camera.yaw,4500,focal,boardingEyeHeight(camera),[],view.floorAt.heightAt)||
           r.gl.getError()||r.surface.width!==w||r.surface.height!==h*(smooth?2:1))throw Error('Raster');
        rows.push([name,id,ctx.getImageData(0,0,w,h).data]);
      }
    }
    return rows;
  };
  const a=render(view.scene),b=render(amended),restored=render(view.scene);
  return a.map(([mode,id,A],i)=>{
    const B=b[i][2],R=restored[i][2];
    let pixels=0,peak=0,overFive=0;
    for(let j=0;j<A.length;j+=4){
      let d=0;
      for(let c=j;c<j+3;c++){
        if(A[c]!==R[c])throw Error('Backdrop drift');
        d=Math.max(d,Math.abs(A[c]-B[c]));
      }
      pixels+=d>0;overFive+=d>5;peak=Math.max(peak,d);
    }
    return {mode,id,pixels,peak,overFive};
  });
}"""


def surface(browser,url,out,level,meta):
    page,rev=scene(browser,url,meta['world'])
    assert rev==meta['revision']
    poses={tag:pose for world,tag,pose,index in cameras() if world==meta['world']}
    rows=page.evaluate(SURFACE,dict(poses=poses,config=meta))
    page.close()
    write(out/f'{level}-surface.json',dict(chrome=browser.version,revision=rev,poses=poses,views=rows))
    print(level,len(rows),sum(r['pixels']>0 for r in rows),max(r['pixels'] for r in rows),flush=True)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('game',type=Path)
    cli.add_argument('work',type=Path)
    cli.add_argument('out',type=Path)
    cli.add_argument('--job',choices=['native','pilot','colour','motion','surface'], default='native')
    cli.add_argument('--url',default='http://127.0.0.1:5081')
    cli.add_argument('--variants',nargs='+')
    cli.add_argument('--levels',nargs='+',default=list(TOOLS))
    args = cli.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    if args.job=='native':
        return native(args.game.resolve(),args.work.resolve(),args.out.resolve())
    scene_data=read(args.out/'geometry.json')
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for level in args.levels:
            meta=scene_data['worlds'][level]
            variants=args.variants or (['foil'] if args.job!='pilot' else ['base',*meta['variants']])
            if args.job=='surface':
                surface(browser,args.url,args.out,level,meta)
            elif args.job=='motion':
                motion(browser,args.url,args.work,args.out,level,meta,variants)
            else:
                readability(browser,args.url,args.work,args.out,level,meta,variants,args.job=='pilot')
                if args.job=='pilot':
                    pilot_result(args.work,args.out,meta,level)


if __name__=='__main__':
    main()
