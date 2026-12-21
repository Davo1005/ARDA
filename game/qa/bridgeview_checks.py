"""Verify Chartfold and Bridgeview in two publications of the same 24 sectors."""
import argparse
from contextlib import contextmanager
from hashlib import sha256
from pathlib import Path
from shutil import copyfile

import chartfold_checks as atlas
from chartfold_checks import trips, extra_file, verify_mobile
import towline_checks as prior
import moorleaf_checks as release
from towline_checks import (BOTH, HERE, WORLD, benchmark, digest, goldrim, pier, read, save,
                            sync_playwright, tools)

PREVIOUS = HERE.parent / 'verification/arda-worlds/chartfold'


@contextmanager
def release_names():
    # The original arrival recorder reads these names at capture and verification.
    saved=prior.EDITIONS
    try:
        prior.EDITIONS=('Chartfold','Bridgeview')
        yield
    finally:
        prior.EDITIONS=saved


def traverse(root,tag,url):
    from frontline_crossings_check import TRAVERSE, OPEN
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as chrome:
        page=chrome.new_page()
        page.goto(url+'/health')
        page.evaluate(OPEN)
        keys=page.evaluate("async()=>Object.keys((await import('/assets/sector-profiles.js')).approaches)")
        assert len(keys)==24
        rows=[]
        for key in keys:
            for reverse in (False,True):
                row=page.evaluate(TRAVERSE,[key,reverse])
                assert row['key']==key
                rows.append(dict(world=key,reverse=reverse,approach=row['stops'][1],
                                 traversals=row['trips'],floor=row['lowestSurface'],underside=row['bottom']))
        save(root/(tag+'-crossings.json'),rows)
        print(len(rows),'bridge approaches with walk, run and crouch',flush=True)


def measured_sizes(url,root):
    # Repeat the compact layout at each camera with a live tour. The original
    # comparison used equivalent pose and size records from bridgeview_touch.
    from chartfold_clue import Tour, SECTORS
    sizes=[]
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome') as chrome:
        for key in SECTORS:
            t=Tour(chrome,url,key,root,'webgl',True)
            t.tap('inspect-frontline')
            t.tap('inspect-frontline')
            views=[]
            for reverse in (False,True):
                if reverse:
                    t.tap('inspect-reverse')
                for zoom in (False,True):
                    if zoom:
                        t.tap('inspect-magnify')
                    row=t.snap()
                    assert row['pose']['zoom']==zoom
                    views.append([*row['frame'],row['pose']])
                t.tap('inspect-magnify')
            t.finish()
            sizes.append([key,views])
    return sizes


def survey(root,tag,url):
    sizes=measured_sizes(url,root)
    save(root/('previous-sizes.json' if tag=='before' else 'sizes.json'),sizes)
    from frontline_crossings_check import OPEN
    rows=[]
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as chrome:
        page=chrome.new_page()
        page.goto(url+'/health')
        page.evaluate(OPEN)
        page.evaluate(SNAP)
        page.evaluate("""()=>{
          view.canvas.id='inspect-view';
          const button=document.createElement('button');
          button.id='inspect-expand';
          button.style.cssText='position:absolute;left:246px;top:14px;width:44px;height:44px';
          document.body.append(button)
        }""")
        for item in sizes:
            data=page.evaluate("""async ([key,shots])=>{
                const arena=await (await fetch('/api/arena?world='+key)).json();
                await view.setArena(arena,true);
                return shots.map(([width,height,pose])=>{
                    view.canvas.style.width=width+'px';
                    view.canvas.style.height=height+'px';
                    view.exploreMagnified=pose.zoom;
                    view.render({...pose,id:'field-camera',crouching:pose.crouch},[],pose.yaw,4500,false);
                    let row=measure();
                    if(row.restored)row=measure();
                    return row;
                })
            }""",item)
            rows.append(dict(key=item[0],frames=data))
            save(root/('previous-crossings.json' if tag=='before' else 'all-crossings.json'),rows)


def broad_report(load):
    results={}
    for prefix in ('previous','all'):
        shots=load(prefix+'-crossings')
        dimensions=load('previous-sizes' if prefix=='previous' else 'sizes')
        assert len(shots)==len(dimensions)==24
        for block,(key,sizes) in zip(shots,dimensions):
            assert block['key']==key and len(sizes)==len(block['frames'])==4
            series=[]
            for i,(row,(w,h,pose)) in enumerate(zip(block['frames'],sizes)):
                assert row['renderer']=='webgl' and not row['restored'] and row['bridge']['count']>0
                assert (w,h)==(row['width'],row['height']) and w==288 and pose['zoom']==bool(i%2)
                series.append([h,row['bridge']['count'],row['shelter']['count']])
            results.setdefault(key,{})['before' if prefix=='previous' else 'after']=series
    return results


# Replay the same live frame without a selected set of instances to measure
# pixels contributed by those surfaces. Restore the complete scene before input.
SNAP="""async()=>{
    const {ArenaView}=await import('/arena.js');
    const {showExhibit}=await import('/exhibit-switch.js');
    const render=ArenaView.prototype.render;
    ArenaView.prototype.render=function(...args){
        if(this.canvas.id==='inspect-view')window.still={view:this,args};
        return render.apply(this,args);
    };
    window.measure=()=>{
        const {view,args}=still,scene=view.scene,c=view.canvas,w=c.width,h=c.height;
        const box=c.getBoundingClientRect(),action=document.querySelector('#inspect-expand').getBoundingClientRect();
        const deck=scene.instances.filter(i=>i.mesh==='frontline-crossing');
        const cover=scene.frontline.cover.map(b=>scene.instances.find(i=>
          i.position[0]===b.x && i.position[2]===b.z && i.scale[1]===b.h));
        if(deck.length!==1 || cover.includes(undefined))throw Error('Unmatched crossing or cover');
        function frame(hidden){
            if(hidden)showExhibit(view,{...scene,instances:scene.instances.filter(i=>!hidden.includes(i))});
            else showExhibit(view,scene);
            render.apply(view,args);
            return view.ctx.getImageData(0,0,w,h).data;
        }
        const actual=frame(null);
        function delta(frame){
            let count=0,pixels=0,top=h,bottom=-1,left=w,right=-1;
            for(let i=0;i<actual.length;i+=4){
                if(frame[i]===actual[i]&&frame[i+1]===actual[i+1]&&frame[i+2]===actual[i+2])continue;
                count++;
                const x=i/4%w,y=Math.floor(i/(4*w));
                const u=box.left+(x+.5)*box.width/w,v=box.top+(y+.5)*box.height/h;
                if(u<0||v<0||u>=innerWidth||v>=innerHeight)continue;
                if(u>=action.left&&u<=action.right&&v>=action.top&&v<=action.bottom)continue;
                pixels++;top=Math.min(y,top);bottom=Math.max(y,bottom);
                left=Math.min(left,x);right=Math.max(right,x);
            }
            return {count,pixels,width:right<0?0:right-left+1,height:bottom<0?0:bottom-top+1};
        }
        const bridge=delta(frame(deck)),shelter=delta(frame(cover));
        const restored=delta(frame(null));
        return {width:w,height:h,bridge,shelter,restored:restored.count,blocks:cover.length,
            renderer:view.depot?'webgl':'canvas'};
    };
}"""


def observe(root,tag,url,only_missing=False):
    from chartfold_clue import Tour
    folder=root/(tag+'-images')
    folder.mkdir(exist_ok=True)
    with sync_playwright() as pw:
        for mode in ('webgl','canvas'):
            args=['--mute-audio']+(['--disable-webgl'] if mode=='canvas' else [])
            with pw.chromium.launch(channel='chrome',args=args) as chrome:
                for world in ('harbor','yerevan'):
                    path=folder/(world+'-'+mode+'.json')
                    if only_missing and path.exists():
                        continue
                    rows=[]
                    t=Tour(chrome,url,world,folder,mode,True)
                    t.page.evaluate(SNAP)
                    t.tap('inspect-frontline')
                    t.tap('inspect-frontline')
                    for side in ('raised','return'):
                        if side=='return':
                            t.tap('inspect-reverse')
                        for zoom in (False,True):
                            if zoom:
                                t.tap('inspect-magnify')
                            stem=world+'-'+side if mode=='webgl' and not zoom else None
                            shot=t.snap(stem)
                            seen=t.page.evaluate('measure()')
                            assert seen['restored']==0 and seen['renderer']==mode,seen
                            assert shot['pose']['zoom']==zoom and shot['frame']==[seen['width'],seen['height']]
                            rows.append(dict(side=side,pose=shot['pose'],clue=shot['clue'],view=seen,photo=shot.get('photo')))
                            print(tag,mode,world,side,zoom,seen['height'],seen['bridge']['pixels'],seen['shelter']['pixels'],flush=True)
                            if zoom:
                                t.tap('inspect-magnify')
                    t.finish()
                    save(path,rows)


def height_trial(root,url):
    from chartfold_clue import Tour
    with sync_playwright() as pw:
        for mode in ('webgl','canvas'):
            args=['--mute-audio']+(['--disable-webgl'] if mode=='canvas' else [])
            with pw.chromium.launch(channel='chrome',args=args) as browser:
                t=Tour(browser,url,'yerevan',root,mode,True)
                t.page.evaluate(SNAP)
                for key in ('frontline','frontline','reverse','magnify'):
                    t.tap('inspect-'+key)
                start=t.snap()
                rows=[]
                for height in (120,135,150,160,170,180,192,203):
                    t.page.evaluate("""h=>{
                      const c=document.querySelector('#inspect-view');
                      for(const k of ['height','max-height','min-height'])
                        c.style.setProperty(k,h+'px','important');
                      c.style.setProperty('flex','0 0 '+h+'px','important');
                    }""",height+2)
                    assert t.snap()['pose']==start['pose']
                    rows.append(t.page.evaluate('measure()'))
                t.finish()
                save(root/('exact-yerevan-'+mode+'.json'),rows)


def height_report(load):
    rows={}
    for mode in ('webgl','canvas'):
        frames=load('exact-yerevan-'+mode)
        assert [f['height'] for f in frames]==[120,135,150,160,170,180,192,203]
        assert all(f['width']==288 and not f['restored'] for f in frames)
        rows[mode]=[[f['height'],f['bridge']['pixels'],f['shelter']['pixels']] for f in frames]
    return rows


def verify_delivery(load,folders):
    scenes=[]
    files=[]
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
    expected={'yard.css'}
    assert set(changed)=={k+s for k in expected for s in ('','.br','.gz')}
    assert all(served['before'][k]!=served['after'][k] for k in expected)
    return scenes[0],dict(files=len(new),changed=changed),served


def verify_atlas(load):
    matched={}
    for mode in ('webgl','canvas'):
        cases=matched[mode]={}
        for case in ('open','dismiss','offline','revised','late'):
            a,b=[load(tag+'-atlas/'+mode+'-'+case) for tag in BOTH]
            for run in (a,b):
                run.pop('photos')
            assert a==b,(mode,case)
            start,end=b['start'],b['back']
            expected=b['entry'] if case=='revised' else start
            assert all(expected[key]==end[key] for key in ('pose','choices','clue'))
            assert end['hint'] and not end['missed'] and end['focus']=='inspect-view'
            assert not any(end['overflow']) and b['quiet']
            if b['arrival']:
                for key in ('pin','recent','filter','atlas'):
                    target=b['arrival'][key]
                    assert target['visible']==9 and target['edge']>=0 and target['fit']
            cases[case]=dict(clue=bool(end['clue']),worldReset=case=='revised',issued=b['issued'],
                             sound=b['sound'],postcard=b['postcard'],digest=digest(b))
    return matched


def verify_crossings(root,load):
    old,new=[load(tag+'-crossings') for tag in BOTH]
    assert old==new and len(new)==48 and len({(r['world'],r['reverse']) for r in new})==48
    paths=[p for row in new for p in row['traversals']]
    assert len(paths)==144 and all(p['peakM']>0 and p['levelFrames']>0 for p in paths)
    speeds={}
    for mode in ('walk','run','crouch'):
        frames=[p['frames'] for p in paths if p['mode']==mode]
        assert len(frames)==48
        speeds[mode]=dict(steps=sum(frames),shortest=min(frames),longest=max(frames))
    counts=[]
    for world,title in (('harbor','breakwater'),('yerevan','rosevault')):
        for mode in ('webgl','canvas'):
            rows=[load(tag+'-images/'+world+'-'+mode) for tag in BOTH]
            assert len(rows[0])==len(rows[1])==4
            for a,b in zip(*rows,strict=True):
                assert all(a[k]==b[k] for k in ('pose','clue','side'))
                side=a['side']
                route=next(row for row in new if row['world']==world and row['reverse']==(side=='return'))
                assert all(route['approach'][k]==a['pose'][k] for k in ('x','z','yaw'))
                assert a['clue']==route['approach']['arrivalClue']
                pair=dict(world=world,side=side,mode=mode,pose=a['pose'])
                for tag,obs in zip(BOTH,(a,b)):
                    view=pair[tag]=obs['view']
                    assert view['renderer']==mode and view['restored']==0
                    assert view['bridge']['pixels']>0
                    if not a['pose']['zoom']:
                        assert view['shelter']['pixels']>0
                    if obs['photo']:
                        source=root/(tag+'-images')/(world+'-'+side+'.jpg')
                        assert sha256(source.read_bytes()).hexdigest()==obs['photo']
                        image=tag+'-'+title+'-'+side+'.jpg'
                        copyfile(source,root/'verified'/image)
                        pair.setdefault('images',{})[image]=obs['photo']
                assert a['view']['blocks']==b['view']['blocks']
                assert b['view']['height']>a['view']['height']
                counts.append(pair)
    return dict(approaches=len(new),traversals=len(paths),sha256=digest(new),speeds=speeds,
                peakHeights=sorted({round(r['peakM'],3) for r in paths}),rendered=counts,survey=broad_report(load))


def verify(root,folders):
    def load(name):
        value=read(root/(name+'.json'))
        if name in ('before-nav','after-nav'):
            # Parallel room checks can finish their sectors in a different order.
            assert {r['world'] for r in value['results']}==set(revisions)
            value['results'].sort(key=lambda row:row['world'])
        return value

    previous=read(PREVIOUS/'checks/regression.json')
    data,assets,served_files=verify_delivery(load,folders)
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
    result['atlas']=verify_atlas(load)
    result['crossings']=verify_crossings(root,load)
    result['crossings']['heightTrial']=height_report(load)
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
    parser.add_argument('--new',default='http://127.0.0.1:7306')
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
            traverse(root,tag,url)
            survey(root,tag,url)
            observe(root,tag,url)
        height_trial(root,args.new)
        tools.run('frontline_static_check',args.new,args.old,root/'static.json')
        tools.run('frontline_lighting_check',args.new,'--output',root/'lighting.json')
    if args.suite in ('all','verify'):
        verify(root,folders)
