"""Verify Gatefold and Storyglass in two publications of the same 24 sectors."""
import argparse
from contextlib import contextmanager
from hashlib import sha256
from pathlib import Path
from gatefold_checks import FOOTING, SIGN

import bridgeview_checks as bridge
from wayfinder_checks import crossing_report
from chartfold_checks import trips
import towline_checks as prior
import moorleaf_checks as release
from towline_checks import (BOTH, HERE, WORLD, benchmark, digest, goldrim, pier, read, save,
                            sync_playwright, tools)

PREVIOUS = HERE.parent / 'verification/arda-worlds/gatefold'


@contextmanager
def release_names():
    # The original arrival recorder reads these names at capture and verification.
    saved=prior.EDITIONS
    try:
        prior.EDITIONS=('Gatefold','Storyglass')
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
    expected={'yard.css','client.js','assets/lobby-look/landmark-poses.js'}
    assert set(changed)=={k+s for k in expected for s in ('','.br','.gz')}
    assert all(served['before'][k]!=served['after'][k] for k in expected)
    return scenes[0],dict(files=len(new),changed=changed),served


# Draw two colours on the same rectangle outside the jambs and compare the
# live viewport. No diagnostic scene enters the application or the saved photos.
DOOR="""async()=>{
    const {SoloCamera}=await import('/solo-camera.js');
    const {showExhibit}=await import('/exhibit-switch.js');
    const {box,instance,mesh}=await import('/assets/depot/geometry.js');
    const {ArenaView}=await import('/arena.js');
    const render=ArenaView.prototype.render;
    ArenaView.prototype.render=function(...args){
        if(this.canvas.id==='inspect-view')window.entrance={view:this,args};
        return render.apply(this,args);
    };
    window.portal=()=>{
        const {view,args}=entrance,scene=view.scene,c=view.canvas,w=c.width,h=c.height,gl=!!view.depot;
        const east=arena.world==='salt-archive',index=east?3:2,side=east?1:-1;
        const [a,b]=arena.blocks.slice(index,index+2);
        if(a.x!==b.x||a.w!==b.w)throw Error('Mismatched jambs');
        const x=a.x,lo=a.z+a.d/2,hi=b.z-b.d/2,z=(lo+hi)/2,outer=x+side*a.w/2;
        const px=outer+side*.05;
        const ux=Math.sin(visit.yaw),uz=Math.cos(visit.yaw);
        const expectedYaw=Math.atan2(x-visit.x,z-visit.z);
        const delta=visit.yaw-expectedYaw;
        const error=Math.abs(Math.atan2(Math.sin(delta),Math.cos(delta)))*180/Math.PI;
        const ray=ux*side>1e-9?(x-visit.x)/ux:null;
        const atZ=ray===null?null:visit.z+ray*uz;
        const target=ux*side>1e-9?(px-visit.x)/ux:null;
        const onAxis=ray!==null&&atZ>lo&&atZ<hi;
        const obstacles=[];
        if(onAxis)arena.blocks.forEach((block,i)=>{
            if(block.h<=visit.y+1.33)return;
            let start=0,end=target;
            for(const [offset,velocity,span] of [[block.x-visit.x,ux,block.w],[block.z-visit.z,uz,block.d]]){
                if(Math.abs(velocity)<1e-9){if(Math.abs(offset)>span/2)return;continue}
                const p=(offset-span/2)/velocity,q=(offset+span/2)/velocity;
                start=Math.max(start,Math.min(p,q));end=Math.min(end,Math.max(p,q));
            }
            if(start<=end)obstacles.push(i);
        });
        const paths=[];
        for(const [pace,modifier] of [['walk',null],['run','ShiftLeft'],['crouch','ControlLeft']]){
            const kb=new SoloCamera(arena,visit),touch=new SoloCamera(arena,visit);
            kb.setKey('KeyW',true);
            if(modifier)kb.setKey(modifier,true);
            let crossed=false,stopped=false,ticks=0;
            for(let i=0;i<360;i++){
                const bx=kb.x,bz=kb.z;
                kb.step(1/60);
                touch.step(1/60,{pace,has:k=>k==='ArrowUp'});
                if(kb.x!==touch.x||kb.z!==touch.z||kb.y!==touch.y)throw Error('Walk mismatch');
                ticks++;
                if((kb.x-outer)*side>=.45){crossed=true;break}
                if(Math.hypot(kb.x-bx,kb.z-bz)<1e-8){stopped=true;break}
            }
            paths.push({pace,crossed,stopped,ticks,x:kb.x,z:kb.z});
        }
        function marker(id,color){
            const m=mesh(id);
            box(m,id,px,1.2,z,.01,2.4,hi-lo);
            return {...scene,meshes:[...scene.meshes,m],materials:{...scene.materials,[id]:{color}},
                    instances:[...scene.instances,instance(id,0,0,0)]};
        }
        function frame(s){
            showExhibit(view,s);
            render.apply(view,args);
            if(gl!==!!view.depot)throw Error('Renderer switched');
            return view.ctx.getImageData(0,0,w,h).data;
        }
        const original=frame(scene),one=frame(marker('qaGateA','#ed1473')),
              two=frame(marker('qaGateB','#08dc31')),restored=frame(scene);
        const expand=document.querySelector('#inspect-expand').getBoundingClientRect(),rect=c.getBoundingClientRect();
        const panel=document.querySelector('#inspect-panel'),area=panel.getBoundingClientRect();
        let count=0,left=w,right=0,top=h,bottom=0;
        for(let i=0;i<original.length;i+=4){
            if(restored[i]!==original[i]||restored[i+1]!==original[i+1]||restored[i+2]!==original[i+2])return null;
            if(one[i]===two[i]&&one[i+1]===two[i+1]&&one[i+2]===two[i+2])continue;
            const u=i/4%w,v=Math.floor(i/(4*w));
            const sx=rect.left+c.clientLeft+(u+.5)*c.clientWidth/w,sy=rect.top+c.clientTop+(v+.5)*c.clientHeight/h;
            if(sx<0||sx>=innerWidth||sy<0||sy>=innerHeight||sx<area.left||sx>=area.right||sy<area.top||sy>=area.bottom)continue;
            if(sx>=expand.left&&sx<expand.right&&sy>=expand.top&&sy<expand.bottom)continue;
            count++;left=Math.min(left,u);right=Math.max(right,u);top=Math.min(top,v);bottom=Math.max(bottom,v);
        }
        return {jambs:[index,index+1],centre:[x,z],span:hi-lo,x: px,error,atZ,obstacles,onAxis,
                frame:[w,h],pixels:count,bounds:count?[right-left+1,bottom-top+1]:[0,0],paths};
    };
}"""


DOORS=('salt-archive','reedline-conservatory')


def entrances(root,tag,url,mode,resume=False,doors_only=False):
    from chartfold_clue import SECTORS,Tour
    dest=root/(tag+'-'+mode)
    dest.mkdir(exist_ok=True)
    args=['--mute-audio']+(['--disable-webgl'] if mode=='canvas' else [])
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=args) as chrome:
        for key in [*DOORS,*(k for k in SECTORS if k not in DOORS)]:
            if doors_only and key not in DOORS:
                continue
            path=dest/(key+'.json')
            if resume and path.exists():
                continue
            t=Tour(chrome,url,key,dest,mode,True)
            if key in DOORS:
                t.page.evaluate(DOOR)
            footing=t.page.evaluate(FOOTING)
            footing['sha256']=digest(footing.pop('paths'))
            views=[]
            for width,height in ([(320,568),(568,320),(1120,790)] if key in DOORS else [(568,320)]):
                t.page.set_viewport_size(dict(width=width,height=height))
                shot=t.snap()
                assert shot['pose']==footing['pose']
                row={k:shot[k] for k in ('frame','overflow','missed','hint')}
                row.update(width=width,height=height)
                if width==568:
                    row['sign']=t.page.evaluate(SIGN)
                if key in DOORS:
                    for attempt in range(3):
                        sample=t.page.evaluate('()=>portal()')
                        if sample:
                            break
                    assert sample and sample['frame']==shot['frame']
                    row.update(door=sample,retries=attempt)
                views.append(row)
            t.finish()
            save(path,dict(footing=footing,views=views))
            print(key,footing['start'],[s['door']['pixels'] for s in views if 'door' in s],flush=True)


def entrance_report(load,worlds,previous):
    from chartfold_clue import SECTORS
    subjects={}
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
                if tag=='before':
                    assert footing==previous['worlds'][world]['after']['footing']
                runs=footing['runs']
                assert footing['start']['mm']>=0 and len(runs)==12
                assert all(t['gap']>=0 and t['travel']>0 for t in runs),(world,footing)
                views=out[mode]=item['views']
                landscape=next(v for v in views if v['width']==568)
                assert landscape['height']==320 and not landscape['missed']
                assert not any(landscape['overflow']) and landscape['hint'],(world,landscape)
                sign=landscape['sign']
                assert sign['name']==SECTORS[world]['name'] and sign['path']
                assert sign['title'] and sign['line'] and sign['icon'],(world,sign)
                if world not in DOORS:
                    continue
                assert [v['width'] for v in views]==[320,568,1120]
                for v in views:
                    door=v['door']
                    assert not v['missed'] and not any(v['overflow']) and v['hint'],(world,v)
                    assert [p['pace'] for p in door['paths']]==['walk','run','crouch']
                    assert all(p['crossed']==(tag=='after') and p['stopped']==(tag=='before') for p in door['paths'])
                    if tag=='before':
                        assert not door['onAxis'] and door['pixels']==0
                    else:
                        assert not door['obstacles'] and door['pixels']>0
                        assert door['onAxis'] and door['error']<1e-6
                        assert abs(door['atZ']-door['centre'][1])<1e-6
                    assert door['paths']==views[0]['door']['paths']
                    assert door['paths']==out['webgl'][0]['door']['paths']
        assert len({next(v for v in subjects[w][tag]['webgl'] if v['width']==568)['sign']['path']
                    for w in worlds})==24
    for world,details in subjects.items():
        old,new=[details[tag] for tag in BOTH]
        if world in DOORS:
            a,b=old['footing'],new['footing']
            assert a['start']==b['start']
            assert a['pose']['yaw']!=b['pose']['yaw']
            assert all(a['pose'][k]==b['pose'][k] for k in a['pose'] if k!='yaw')
            for mode in ('webgl','canvas'):
                for left,right in zip(old[mode],new[mode],strict=True):
                    assert left['frame']==right['frame']
                    assert left['door']['centre']==right['door']['centre']
        else:
            assert old==new,world
    totals={}
    for tag in BOTH:
        feet=[details[tag]['footing'] for details in subjects.values()]
        modes={}
        for mode in ('webgl','canvas'):
            samples=[next(v for v in details[tag][mode] if v['width']==568) for details in subjects.values()]
            modes[mode]=dict(overflow=sum(any(s['overflow']) for s in samples),
                             missed=sum(bool(s['missed']) for s in samples),
                             hints=sum(bool(s['hint']) for s in samples))
        totals[tag]=dict(blocked=sum(f['start']['mm']<0 for f in feet),
                         minClearanceMm=min(f['start']['mm'] for f in feet),
                         runs=sum(len(f['runs']) for f in feet),
                         overlaps=sum(t['gap']<0 for f in feet for t in f['runs']),modes=modes)
    return dict(totals=totals,worlds=subjects)


def postcard(path,signature):
    from PIL import Image
    assert sha256(path.read_bytes()).hexdigest()==signature
    with Image.open(path) as im:
        assert im.format=='PNG' and im.width==288
        im.load()
        return list(im.size)


def verify_mobile(root,load,baseline):
    views={}
    pins={}
    for tag in BOTH:
        modes=load(tag+'-mobile')
        cards=load(tag+'-pins')
        rows=views[tag]={}
        assert set(cards)==set(modes)=={'canvas','webgl'}
        for mode,trials in modes.items():
            assert [t['zoom'] for t in trials]==[False,True]
            for t in trials:
                key=f"{mode}-{1+int(t['zoom'])}"
                tug=t['tug']
                assert tug['choices']==['Transfer hose','Signal tug'] and tug['readable']
                assert t['entry']['pose']==t['returned']['pose']
                assert t['story']['pose']['zoom']!=t['magnified']['pose']['zoom']
                assert min(t['entryStep'],t['tugStep'])>.12
                for shot in ('entry','story','magnified','tug','returned'):
                    s=t[shot]
                    assert s['hint'] and not s['missed'] and not s['scroll'] and s['overflow']==[0,0]
                    assert s['renderer']==mode and len(s['touch'])==5 and all(min(w,h)>=44 for _,w,h in s['touch'])
                view=dict(entry=t['entry']['frame'],tug=tug['frame'],pose=tug['pose'],buttons=tug['touch'])
                expected=baseline['views']['after'][key]
                assert all(expected[k]==v for k,v in view.items() if k!='tug')
                assert view['tug']==[288,173 if tag=='before' else 211]
                assert view['tug']==t['story']['frame']==t['magnified']['frame']
                rows[key]=dict(view,stepMetres=[t['entryStep'],t['tugStep']])
            card=cards[mode]
            card.pop('photos')
            old=baseline['pins']['after'][mode]
            assert all(old[k]==v for k,v in card.items() if k not in ('original','frame','geometry'))
            assert card['frame']==view['tug']
            area=card['geometry']
            assert area['centre'] and area['corners'] and min(area['width'],area['height'])>=44
            assert area['scroll']==area['scrollAfter']==0
            if tag=='before':
                assert old==card
            file=root/(tag+'-pins')/(mode+'-original.png')
            card['size']=postcard(file,card['original'])
        pins[tag]=cards
    for mode,old in pins['before'].items():
        new=pins['after'][mode]
        assert new['size'][1]-old['size'][1]==new['frame'][1]-old['frame'][1]
    return dict(views=views,pins=pins,movements=8,cancellations=4,releases=4,returns=4,reopens=4)


def atlas_report(root,load):
    matched={}
    for mode in ('webgl','canvas'):
        cases=matched[mode]={}
        for case in ('open','dismiss','offline','revised','late'):
            records=[]
            metrics={}
            for tag in BOTH:
                name=tag+'-atlas/'+mode+'-'+case
                run=load(name)
                run.pop('photos')
                start,end=run['start'],run['back']
                expected=run['entry'] if case=='revised' else start
                assert all(expected[key]==end[key] for key in ('pose','choices','clue'))
                # A changed map returns to the start with the atlas return
                # controls present. Preserve its shorter viewport separately.
                if case=='revised':
                    assert end['frame']==[288,149]
                else:
                    assert expected['frame']==end['frame']
                assert end['hint'] and not end['missed'] and end['focus']=='inspect-view'
                assert not any(end['overflow']) and run['quiet']
                signature=run.pop('postcard')
                size=postcard(root/(name+'.png'),signature)
                buttons={}
                if run['arrival']:
                    for key in ('pin','recent','filter','atlas'):
                        target=run['arrival'][key]
                        assert target['visible']==9 and target['edge']>=0 and target['fit'] and target['hit']
                        buttons[key]={k:target.pop(k) for k in ('xy','size')}
                        assert min(buttons[key]['size'])>=44
                metrics[tag]=dict(start=start.pop('frame'),back=end.pop('frame'),buttons=buttons,
                                  postcard=signature,size=size)
                records.append(run)
            assert records[0]==records[1],(mode,case)
            for key in ('start','back','size'):
                a,b=[metrics[t][key] for t in BOTH]
                assert a[0]==b[0] and b[1]>=a[1],(case,a,b)
            cases[case]=dict(clue=bool(end['clue']),worldReset=case=='revised',issued=run['issued'],
                             sound=run['sound'],digest=digest(run),layout=metrics)
    return matched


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
    result['atlas']=atlas_report(root,load)
    result['crossings']=crossing_report(load,previous['crossings'])
    result['entrances']=entrance_report(load,versions,previous['entrances'])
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
    parser.add_argument('--new',default='http://127.0.0.1:7312')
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
            for mode in ('webgl','canvas'):
                entrances(root,tag,url,mode)
        tools.run('frontline_static_check',args.new,args.old,root/'static.json')
        tools.run('frontline_lighting_check',args.new,'--output',root/'lighting.json')
    if args.suite in ('all','verify'):
        verify(root,folders)
