"""Verify Bridgeview and Wayfinder in two publications of the same 24 sectors."""
import argparse
from contextlib import contextmanager
from hashlib import sha256
from pathlib import Path
from shutil import copyfile

import bridgeview_checks as bridge
from chartfold_checks import trips, verify_mobile
import towline_checks as prior
import moorleaf_checks as release
from towline_checks import (BOTH, HERE, WORLD, benchmark, digest, goldrim, pier, read, save,
                            sync_playwright, tools)

PREVIOUS = HERE.parent / 'verification/arda-worlds/bridgeview'


@contextmanager
def release_names():
    # The original arrival recorder reads these names at capture and verification.
    saved=prior.EDITIONS
    try:
        prior.EDITIONS=('Bridgeview','Wayfinder')
        yield
    finally:
        prior.EDITIONS=saved


def extra_file(root,tag,url):
    from urllib.request import urlopen
    values={}
    for key in ('exhibit-switch.js','field-journal.js'):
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
    expected={'yard.css','field-journal.js'}
    assert set(changed)=={k+s for k in expected for s in ('','.br','.gz')}
    assert all(served['before'][k]!=served['after'][k] for k in expected)
    return scenes[0],dict(files=len(new),changed=changed),served


# Count what this solid contributes to the actual display, even when the older
# toolbar scrolls its canvas below the fold. Freeze and restore that same frame.
FOCUS="""async()=>{
    const {ArenaView}=await import('/arena.js');
    const {showExhibit}=await import('/exhibit-switch.js');
    const render=ArenaView.prototype.render;
    ArenaView.prototype.render=function(...args){
        if(this.canvas.id==='inspect-view')window.still={view:this,args};
        return render.apply(this,args);
    };
    window.measure=index=>{
        const {view,args}=still,scene=view.scene,c=view.canvas,w=c.width,h=c.height;
        const b=scene.frontline.cover[index];
        const target=scene.instances.find(i=>i.position[0]===b.x&&i.position[2]===b.z&&i.scale[1]===b.h);
        if(!target)throw Error('Missing cover model');
        const box=c.getBoundingClientRect(), expand=document.querySelector('#inspect-expand').getBoundingClientRect();
        const panel=document.querySelector('#inspect-panel'),limit=panel.getBoundingClientRect();
        const l=limit.left+panel.clientLeft,t=limit.top+panel.clientTop;
        const right=Math.min(innerWidth,l+panel.clientWidth),bottom=Math.min(innerHeight,t+panel.clientHeight);
        function frame(instance){
            if(instance)showExhibit(view,{...scene,instances:scene.instances.filter(i=>i!==target)});
            else showExhibit(view,scene);
            render.apply(view,args);
            return view.ctx.getImageData(0,0,w,h).data;
        }
        const actual=frame(false),alternate=frame(true),restored=frame(false);
        let count=0,visible=0,left=w,top=h,x1=0,y1=0;
        for(let i=0;i<actual.length;i+=4){
            if(restored[i]!==actual[i]||restored[i+1]!==actual[i+1]||restored[i+2]!==actual[i+2])return null;
            if(alternate[i]===actual[i]&&alternate[i+1]===actual[i+1]&&alternate[i+2]===actual[i+2])continue;
            count++;
            const x=i/4%w,y=Math.floor(i/(4*w));
            const u=box.left+c.clientLeft+(x+.5)*c.clientWidth/w,v=box.top+c.clientTop+(y+.5)*c.clientHeight/h;
            if(u<l||v<t||u>=right||v>=bottom)continue;
            if(u>=expand.left&&u<=expand.right&&v>=expand.top&&v<=expand.bottom)continue;
            visible++;left=Math.min(left,x);top=Math.min(top,y);x1=Math.max(x1,x);y1=Math.max(y1,y);
        }
        return {count,visible,bounds:visible?[x1-left+1,y1-top+1]:[0,0],mesh:target.mesh,frame:[w,h]};
    };
}"""

DETAIL=('harbor','cinder-library','salt-archive','yerevan','cloudbell-conservatory')


def subjects(root,folder,tag,url,mode='webgl',resume=False):
    import json
    from chartfold_clue import SECTORS,Tour,slug
    source=(folder/'wwwroot/frontline-tour.js').read_text(encoding='utf8')
    def table(name):
        code=source.split('const '+name+'=',1)[1].split(';\n',1)[0]
        return json.loads(code)
    visits,cover=table('visits'),table('coverViews')
    assert visits.keys()==cover.keys()==SECTORS.keys()
    dest=root/(tag+'-'+mode)
    dest.mkdir(exist_ok=True)
    args=['--mute-audio']+(['--disable-webgl'] if mode=='canvas' else [])
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=args) as chrome:
        for key in (*DETAIL,*(k for k in SECTORS if k not in DETAIL)):
            path=dest/(key+'.json')
            if resume and path.exists() or mode=='canvas' and key not in DETAIL:
                continue
            t=Tour(chrome,url,key,dest,mode,True)
            t.page.evaluate(FOCUS)
            rows=[]
            near=visits[key][0]
            for kind,controls,block in (
                ('near',['frontline'],near),
                ('cover',['frontline','cover'],cover[key][2]),
                ('far',['district','frontline'],1-near)):
                for control in controls:
                    t.tap('inspect-'+control)
                t.page.set_viewport_size(dict(width=568,height=320))
                for zoom in ([False,True] if key in DETAIL else [False]):
                    if zoom:
                        t.tap('inspect-magnify')
                    photo=slug(SECTORS[key]['name'])+'-'+kind if key in ('harbor','cinder-library') and mode=='webgl' and not zoom else None
                    shot=t.snap(photo)
                    assert shot['pose']['zoom']==zoom
                    for attempt in range(3):
                        seen=t.page.evaluate('i=>measure(i)',block)
                        if seen:
                            break
                    assert seen and seen['frame']==shot['frame'],(key,kind,seen)
                    rows.append(dict(stop=kind,pose=shot['pose'],block=block,view=seen,
                                     hint=shot['hint'],overflow=shot['overflow'],retries=attempt,
                                     clue=shot['clue'],photo=photo,sha256=shot.get('photo')))
                    if zoom:
                        t.tap('inspect-magnify')
                t.page.set_viewport_size(dict(width=320,height=568))
            t.finish()
            save(path,rows)
            print(key,[s['view']['visible'] for s in rows],flush=True)


def crossing_report(load,baseline):
    before,after=[load(tag+'-crossings') for tag in BOTH]
    assert before==after and digest(after)==baseline['sha256']
    paths=[s for row in after for s in row['traversals']]
    assert len(after)==48 and len(paths)==144
    return dict(approaches=len(after),traversals=len(paths),steps=sum(t['frames'] for t in paths),
                sha256=digest(after))


def subject_report(root,load,worlds):
    rows=[]
    for mode in ('webgl','canvas'):
        for key in (worlds if mode=='webgl' else DETAIL):
            old,new=[load(tag+'-'+mode+'/'+key) for tag in BOTH]
            assert len(old)==(6 if key in DETAIL else 3)
            assert {r['stop'] for r in old}=={'near','cover','far'}
            for a,b in zip(old,new,strict=True):
                assert all(a[k]==b[k] for k in ('stop','pose','clue','block','photo'))
                assert a['view']['mesh']==b['view']['mesh']
                assert b['hint'] and not any(b['overflow']),(key,b)
                assert b['view']['visible']>0,(key,mode,b)
                row=dict(world=key,renderer=mode,stop=b['stop'],pose=b['pose'],block=b['block'])
                for tag,rec in zip(BOTH,(a,b)):
                    sample=row[tag]=dict(rec['view'],hint=rec['hint'],overflow=rec['overflow'],retries=rec['retries'])
                    assert 0<=sample['visible']<=sample['count']
                    if rec['photo']:
                        file=rec['photo']+'.jpg'
                        source=root/(tag+'-'+mode)/file
                        assert sha256(source.read_bytes()).hexdigest()==rec['sha256']
                        target=root/'verified'/(tag+'-'+file)
                        copyfile(source,target)
                        sample.update(photo=target.name,sha256=rec['sha256'])
                rows.append(row)
    assert len(rows)==117
    normal=[r for r in rows if r['renderer']=='webgl' and not r['pose']['zoom']]
    assert len(normal)==72
    totals={}
    for tag in BOTH:
        samples=[r[tag] for r in normal]
        totals[tag]=dict(views=len(samples),visible=sum(r['visible']>0 for r in samples),
                         minimum=min(r['visible'] for r in samples),
                         readableHints=sum(bool(r['hint']) for r in samples),
                         overflow=sum(any(r['overflow']) for r in samples))
    return dict(totals=totals,rows=rows)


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
    result['subjects']=subject_report(root,load,versions)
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
    parser.add_argument('--new',default='http://127.0.0.1:7308')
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
                subjects(root,folder,tag,url,mode)
        tools.run('frontline_static_check',args.new,args.old,root/'static.json')
        tools.run('frontline_lighting_check',args.new,'--output',root/'lighting.json')
    if args.suite in ('all','verify'):
        verify(root,folders)
