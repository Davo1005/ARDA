"""Verify Wayfinder and Gatefold in two publications of the same 24 sectors."""
import argparse
from contextlib import contextmanager
from hashlib import sha256
from pathlib import Path
from shutil import copyfile

import bridgeview_checks as bridge
from wayfinder_checks import crossing_report
from chartfold_checks import trips, verify_mobile
import towline_checks as prior
import moorleaf_checks as release
from towline_checks import (BOTH, HERE, WORLD, benchmark, digest, goldrim, pier, read, save,
                            sync_playwright, tools)

PREVIOUS = HERE.parent / 'verification/arda-worlds/wayfinder'


@contextmanager
def release_names():
    # The original arrival recorder reads these names at capture and verification.
    saved=prior.EDITIONS
    try:
        prior.EDITIONS=('Wayfinder','Gatefold')
        yield
    finally:
        prior.EDITIONS=saved


def extra_file(root,tag,url):
    from urllib.request import urlopen
    values={}
    for key in ('exhibit-switch.js','assets/lobby-look/landmark-poses.js'):
        with urlopen(url+'/'+key,timeout=12) as response:
            values[key]=sha256(response.read()).hexdigest()
    save(root/(tag+'-extra.json'),values)


def delivery(load,folders):
    files=[]
    scenes=[]
    served={}
    for tag,folder in zip(BOTH,folders):
        data=load(tag+'-catalog')
        public=folder/'wwwroot'
        hashes={item.relative_to(public).as_posix():sha256(item.read_bytes()).hexdigest()
                for item in public.rglob('*') if item.is_file()}
        served[tag]=data.pop('served')|load(tag+'-resources')|load(tag+'-extra')
        assert all(hashes[key]==value for key,value in served[tag].items())
        scenes.append(data)
        files.append(hashes)
    old,new=files
    assert scenes[0]==scenes[1] and old.keys()==new.keys()
    changed=sorted(k for k in old if old[k]!=new[k])
    expected={'yard.css','assets/lobby-look/landmark-poses.js'}
    assert set(changed)=={k+s for k in expected for s in ('','.br','.gz')}
    assert all(served['before'][k]!=served['after'][k] for k in expected)
    return scenes[0],dict(files=len(new),changed=changed),served


# Evaluate the released camera in the actual entrance and at 60 Hz for the
# first 200 ms. Sweep a square exactly as SoloCamera.moveAxis does.
FOOTING="""async()=>{
    const {SoloCamera}=await import('/solo-camera.js');
    const {lobbyLandmarkPose}=await import('/assets/lobby-look/landmark-poses.js');
    const gap=p=>{
        let mm=Math.round(1000*(arena.halfSize-.45-Math.max(Math.abs(p.x),Math.abs(p.z)))), block=-1;
        arena.blocks.forEach((b,i)=>{
            if(p.y>=b.h)return;
            const x=Math.abs(p.x-b.x)-b.w/2-.45,z=Math.abs(p.z-b.z)-b.d/2-.45;
            const d=Math.round(1000*Math.max(x,z));
            if(d<mm){mm=d;block=i}
        });
        return {mm,block};
    };
    const runs=[],paths=[];
    for(const [pace,key] of [['walk',null],['run','ShiftLeft'],['crouch','ControlLeft']]){
        for(const dir of ['KeyW','KeyS','KeyA','KeyD']){
            const camera=new SoloCamera(arena,visit);
            if(key&&!camera.setKey(key,true))throw Error(key);
            if(!camera.setKey(dir,true))throw Error(dir);
            const points=[];
            for(let i=0;i<12;i++){
                const p=camera.step(1/60);
                if((pace==='run')!==p.sprinting||(pace==='crouch')!==p.crouching)throw Error('Pace');
                points.push([p.x,p.y,p.z,gap(p).mm]);
            }
            if(dir==='KeyW'||dir==='KeyS'){
                const touch=new SoloCamera(arena,visit);
                for(const [x,y,z] of points){
                    const p=touch.step(1/60,{pace,has:k=>k===(dir==='KeyW'?'ArrowUp':'ArrowDown')});
                    if(p.x!==x||p.y!==y||p.z!==z)throw Error('Touch path differs');
                }
            }
            const d=Math.round(1000*Math.hypot(camera.x-visit.x,camera.z-visit.z));
            runs.push({pace,dir,travel:d,gap:Math.min(...points.map(p=>p[3]))});
            paths.push(points);
        }
    }
    return {pose:visit,start:gap(visit),runs,paths,landmark:lobbyLandmarkPose(arena.mapId)??null};
}"""

def entrances(root,tag,url,mode,resume=False):
    from chartfold_clue import SECTORS,Tour
    from wayfinder_checks import FOCUS
    dest=root/(tag+'-'+mode)
    dest.mkdir(exist_ok=True)
    args=['--mute-audio']+(['--disable-webgl'] if mode=='canvas' else [])
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=args) as chrome:
        for key in ['montreal',*(k for k in SECTORS if k!='montreal')]:
            path=dest/(key+'.json')
            if resume and path.exists():
                continue
            t=Tour(chrome,url,key,dest,mode,True)
            if key=='montreal':
                t.page.evaluate(FOCUS)
            footing=t.page.evaluate(FOOTING)
            footing['sha256']=digest(footing.pop('paths'))
            poses=[]
            for width,height in ([(320,568),(568,320),(1120,790)] if key=='montreal' else [(568,320)]):
                t.page.set_viewport_size(dict(width=width,height=height))
                photo='frostwheel-'+str(width) if key=='montreal' and mode=='webgl' else None
                shot=t.snap(photo)
                assert shot['pose']==footing['pose']
                row={k:shot[k] for k in ('frame','overflow','missed','hint')}
                row.update(width=width,height=height)
                if tag=='after' and width==568:
                    row['sign']=t.page.evaluate(SIGN)
                if key=='montreal':
                    row['model']=t.page.evaluate('()=>measure(0)')
                    assert row['model'] and row['model']['frame']==shot['frame']
                if photo:
                    row.update(photo=photo+'.jpg',sha256=shot['photo'])
                poses.append(row)
            if key=='montreal':
                t.page.set_viewport_size(dict(width=320,height=568))
                t.tap('inspect-frontline')
                t.page.set_viewport_size(dict(width=568,height=320))
                photo='frostwheel-aid' if mode=='webgl' else None
                a=t.snap(photo)
                model=t.page.evaluate('()=>measure(0)')
                assert model and model['visible']>0
                row={k:a[k] for k in ('frame','overflow','missed','hint','pose','clue')}
                row.update(width=568,height=320,model=model)
                if photo:
                    row.update(photo=photo+'.jpg',sha256=a['photo'])
                poses.append(row)
            t.finish()
            save(path,dict(footing=footing,views=poses))
            print(key,footing['start'],poses[int(key=='montreal')]['overflow'],flush=True)


SIGN="""()=>{
    const host=document.querySelector('#inspect-brief');
    function inside(r,node){
        return r.width>0&&r.left>=0&&r.top>=0&&r.right<=innerWidth&&r.bottom<=innerHeight
            &&node.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2));
    }
    function lines(selector){
        const node=host.querySelector(selector),range=document.createRange();
        range.selectNodeContents(node);
        const lines=Array.from(range.getClientRects());
        return lines.length>0&&lines.every(r=>inside(r,node));
    }
    const icon=host.querySelector('svg');
    return {icon:inside(icon.getBoundingClientRect(),host),title:lines('strong'),line:lines('span'),
        name:host.querySelector('strong').textContent,path:host.querySelector('.sign-outline').getAttribute('d')};
}"""


def quay(root,tag,url):
    from chartfold_clue import Tour
    dest=root/(tag+'-webgl')
    dest.mkdir(exist_ok=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as chrome:
        t=Tour(chrome,url,'stockholm',dest,'webgl',True)
        photos=[]
        for w,h in [(320,568),(568,320)]:
            t.page.set_viewport_size(dict(width=w,height=h))
            name='quay-'+str(w)
            shot=t.snap(name)
            photos.append(dict(pose=shot['pose'],width=w,photo=name+'.jpg',sha256=shot['photo']))
        t.finish()
        save(dest/'quay.json',photos)


def entrance_report(root,load,worlds):
    from chartfold_clue import SECTORS
    changed={'montreal':52,'stockholm':19}
    subjects={}
    shots={}
    for tag in BOTH:
        for mode in ('webgl','canvas'):
            for world in worlds:
                item=load(tag+'-'+mode+'/'+world)
                footing=item['footing']
                pose=footing['pose']
                out=subjects.setdefault(world,{}).setdefault(tag,dict(footing=footing))
                assert out['footing']==footing,(world,mode)
                if footing['landmark']:
                    assert all(pose[k]==v for k,v in footing['landmark'].items())
                views=out[mode]=item['views']
                landscape=views[int(world=='montreal')]
                assert (landscape['width'],landscape['height'])==(568,320)
                runs=footing['runs']
                assert len(runs)==12 and all(t['travel']>0 for t in runs)
                if tag=='after':
                    assert footing['start']['mm']>=0 and all(t['gap']>=0 for t in runs),(world,footing)
                    assert not landscape['missed'] and not any(landscape['overflow']) and landscape['hint'],(world,landscape)
                    sign=landscape['sign']
                    assert sign['name']==SECTORS[world]['name'] and sign['path']
                    assert sign['title'] and sign['line'] and sign['icon'],(world,sign)
                elif world in changed:
                    assert footing['start']['mm']<0 and footing['start']['block']==changed[world]
                else:
                    assert footing['start']['mm']>=0
                if world=='stockholm' and mode=='webgl':
                    for picture in load(tag+'-webgl/quay'):
                        assert picture['pose']==pose
                        shots[tag+'-'+picture['photo']]=picture['sha256']
                if world=='montreal' and mode=='webgl':
                    for v in views:
                        shots[tag+'-'+v['photo']]=v['sha256']
    assert len({subjects[w]['after']['webgl'][int(w=='montreal')]['sign']['path'] for w in worlds})==24
    assert len(shots)==12
    for name,signature in shots.items():
        tag,filename=name.split('-',1)
        path=root/(tag+'-webgl')/filename
        assert sha256(path.read_bytes()).hexdigest()==signature
        copyfile(path,root/'verified'/name)
    for world,details in subjects.items():
        old,new=[details[t] for t in BOTH]
        if world in changed:
            assert old['footing']['pose']!=new['footing']['pose']
            assert new['footing']['landmark']
        else:
            assert old['footing']==new['footing']
        if world=='montreal':
            for mode in ('webgl','canvas'):
                # A lobby camera must not be inside the aid chest. The directed
                # stop must retain the same view of the chest on each renderer.
                assert all(v['model']['count']>0 for v in old[mode][:-1])
                assert all(v['model']['count']==0 for v in new[mode][:-1])
                assert old[mode][-1]['pose']==new[mode][-1]['pose']
                assert old[mode][-1]['clue']==new[mode][-1]['clue']
                assert old[mode][-1]['model']==new[mode][-1]['model']
    totals={}
    for tag in BOTH:
        feet=[details[tag]['footing'] for details in subjects.values()]
        modes={}
        for mode in ('webgl','canvas'):
            samples=[details[tag][mode][int(key=='montreal')] for key,details in subjects.items()]
            modes[mode]=dict(overflow=sum(any(s['overflow']) for s in samples),
                             missed=sum(bool(s['missed']) for s in samples),
                             hints=sum(bool(s['hint']) for s in samples))
        totals[tag]=dict(blocked=sum(f['start']['mm']<0 for f in feet),
                         minClearanceMm=min(f['start']['mm'] for f in feet),
                         runs=sum(len(f['runs']) for f in feet),
                         overlaps=sum(t['gap']<0 for f in feet for t in f['runs']),modes=modes)
    return dict(totals=totals,worlds=subjects,photos=shots)


def verify(root,folders):
    def load(name):
        value=read(root/(name+'.json'))
        if name in ('before-nav','after-nav'):
            # Parallel room checks can finish their sectors in a different order.
            assert {r['world'] for r in value['results']}==set(revisions)
            value['results'].sort(key=lambda row:row['world'])
        return value

    previous=read(PREVIOUS/'checks/regression.json')
    data,assets,served_files=delivery(load,folders)
    versions=data['versions']
    assert versions==read(PREVIOUS/'release.json')['worlds']
    revisions={k:[v,v] for k,v in versions.items()}
    hashes=[sha256((folder/'PrismYard.Server.dll').read_bytes()).hexdigest() for folder in folders]
    assert hashes[0]==previous['assemblies']['after']
    assert digest(data['layout'])==previous['layout']
    meshes=data['meshes']
    for sector in meshes.values():
        sector.pop('details')
    assert meshes==previous['geometry']['unchanged']
    baseline=dict(previous,motion={'after':previous['motion']},chase={'after':previous['chase']})
    result=goldrim.gameplay(root,load,revisions,hashes,baseline)
    for key in ('sightSha256','openingsSha256','moving','worlds','starts','cover','openings'):
        assert result[key]==previous[key],key
    result.update(assets=assets,served=served_files,assemblies=dict(zip(BOTH,hashes)),revisions=revisions,
                  layout=previous['layout'],geometry=previous['geometry'])
    paths=load('paths')
    assert len(paths)==286 and sum(r['matchingFrames'] for r in paths)==196788
    assert load('progress')['total']==98
    for name in ('walks','exit'):
        a,b=[(root/f'{tag}-{name}.txt').read_bytes() for tag in BOTH]
        assert a==b and (name!='walks' or b'22 walks, 76 stops, 9002 matching camera frames' in a)
    fixed=load('static')['sectors']
    lights=load('lighting')['worlds']
    assert len(fixed)==len(lights)==24
    assert {s['revision'] for s in fixed}==set(versions.values())
    assert {s['world']:s['revision'] for s in lights}==versions
    assert all(s['differences']==0 and s['candidate']==s['reference'] for s in fixed)
    assert all(h['culledPixelDifferences']==h['cachedPixelDifferences']==0 for s in lights for h in s['headings'])
    result.update(light=sum(len(r['headings']) for r in lights),static=sum(r['frames'] for r in fixed),
                  floorChecks=sum(r['floorSamples'] for r in fixed),guidedWalks=22,stops=76,guidedFrames=9002,
                  directedPaths=286,pairedFrames=196788,walkProgress=98)
    totals={k:sum(s['candidate'][k] for s in fixed) for k in ('draws','ranges','vertices')}
    result['rendering']=dict(submissions=totals,breakwater=next(s for s in fixed if s['revision']==revisions[WORLD][1]),
                             lighting=next(s for s in lights if s['world']==WORLD))
    result.update(pier.controls(load,revisions[WORLD]))
    assert all(r['waitingRoom']['profileStatus']==200 and r['waitingRoom']['roomAfterClosingExplore']=='silent'
               for r in result['audio'].values())
    with release_names():
        result['breakwater']=prior.local_report(load,folders,hashes,revisions[WORLD])
    (root/'verified').mkdir(exist_ok=True)
    result['mobile']=verify_mobile(root,load,previous['mobile'])
    result['atlas']=bridge.verify_atlas(load)
    result['crossings']=crossing_report(load,previous['crossings'])
    result['entrances']=entrance_report(root,load,versions)
    result['server']=release.method_report(root,folders,hashes)
    result['wire']=release.verify_wire(load,hashes,previous['wire'])
    result['breakwater']['entrySound']={tag:load(tag+'-silent') for tag in BOTH}
    for tag,rows in result['breakwater']['entrySound'].items():
        assert [(item['bed'],item['steps']) for item in rows]==[(False,False),(True,False),(False,True),(True,True)]
        for item in rows:
            assert item['context']==(item['bed'] or item['steps'])
            assert (item['ambient']>0)==item['bed'] and item['requestMs']>=0
    result['rendering']['alternating']=prior.benchmark_report(load)
    assert result['rendering']['submissions']==previous['rendering']['submissions']
    save(root/'verified/regression.json',result)
    print('Passed',result['moving'],result['breakwater']['silhouettes'])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    parser=argparse.ArgumentParser(description=__doc__)
    for arg in ('before','after','scratch'):
        parser.add_argument(arg,type=Path)
    parser.add_argument('--old',default='http://127.0.0.1:5081')
    parser.add_argument('--new',default='http://127.0.0.1:7310')
    parser.add_argument('--suite',choices=('all','native','benchmark','browser','verify'),default='all')
    args=parser.parse_args()
    root=args.scratch.resolve()
    root.mkdir(parents=True,exist_ok=True)
    folders=[args.before.resolve(),args.after.resolve()]
    if args.suite in ('all','native'):
        with release_names():
            for i in range(2):
                prior.captures(root,folders,i)
    if args.suite in ('all','benchmark'):
        benchmark(root,folders)
    if args.suite in ('all','browser'):
        for tag,folder,url in zip(BOTH,folders,[args.old,args.new]):
            extra_file(root,tag,url)
            release.browser(root,folder,tag,url)
            trips(root,tag,url)
            bridge.traverse(root,tag,url)
            quay(root,tag,url)
            for mode in ('webgl','canvas'):
                entrances(root,tag,url,mode)
        tools.run('frontline_static_check',args.new,args.old,root/'static.json')
        tools.run('frontline_lighting_check',args.new,'--output',root/'lighting.json')
    if args.suite in ('all','verify'):
        verify(root,folders)
