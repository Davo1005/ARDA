"""Compare Goldrim and Claylight in all 24 worlds and both paths through the kiln."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys
from urllib.request import urlopen

from bowline_checks import BOTH, digest, fields, tools, sync_playwright
from brineglass_checks import GEOMETRY
import goldrim_checks as goldrim
import goldrim_compact as compact
import seedrise_checks as glaze
from giltbarb_checks import view
from raincurl_checks import read, save
from seedrise_checks import native

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / 'verification/arda-worlds/goldrim'
WORLD = glaze.WORLD
GEOMETRY = GEOMETRY.replace('harbor', WORLD)
EDITIONS = ('Goldrim', 'Claylight')


def arena_shapes(root, package, tag, url):
    def get(route):
        with urlopen(url+'/'+route,timeout=12) as response:
            return response.read()

    catalog = json.loads(get('api/worlds'))['worlds']
    assert len(catalog)==24 and json.loads(get('health'))['status']=='ok'
    paths = ('client.js','depot-renderer.js','frontline-tour.js','yard.css','assets/worlds/marrakesh/quill.js','assets/worlds/seoul/seed-trays.js','assets/frontline-art.js',
             'assets/frontlines.json','arena.js','world-renderer.js')
    hashes = {}
    for path in paths:
        raw = get(path)
        assert raw==(package/'wwwroot'/path).read_bytes(), path
        hashes[path] = sha256(raw).hexdigest()
    layouts, meshes = {}, {}
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page = browser.new_page()
        page.goto(url+'/health')
        for entry in catalog:
            world = entry['key']
            scene = page.evaluate(GEOMETRY, world)
            layout = json.loads(get('api/arena?world='+world))
            assert scene.pop('revision') == entry['mapRevision'] == layout.pop('mapRevision')
            layouts[world] = digest(layout)
            meshes[world] = scene
    versions = {c['key']:c['mapRevision'] for c in catalog}
    save(root/(tag+'-catalog.json'), dict(versions=versions,layout=layouts,served=hashes,meshes=meshes))
    print(tag, len(meshes), 'combat scenes', meshes[WORLD]['faces'], 'Glaze Circuit faces')


CAMERAS="""async stations=>{
    const {SoloCamera}=await import('/solo-camera.js');
    const map=await (await fetch('/api/arena?world=seoul')).json();
    await view.setArena(map);
    const result={revision:map.mapRevision};
    for(const {name,pose:{x,z},yaw} of stations){
        const walker=new SoloCamera(map,{x,z,yaw}), y=walker.y;
        walker.setKey('KeyW',true);
        for(let n=0;n<10;n++)walker.step(1/60);
        const distance=Math.hypot(walker.x-x,walker.z-z);
        if(Math.abs(distance-1)>.0001)throw Error(name+' blocked '+distance);
        result[name]={x,y,z,yaw,distance,actor:{x:walker.x,z:walker.z}};
    }
    return result;
}"""


def actors(root, tag, url):
    result = {}
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--mute-audio']) as chrome:
        page=chrome.new_page()
        page.goto(url+'/health')
        page.evaluate(view.OPEN)
        page.evaluate("async()=>{window.cornerEye=(await import('/movement-stance.js')).eyeHeight}")
        trip=read(root/(tag+'-return.json'))['trips'][0]
        stops=trip['views']+[v['step'] for v in trip['kilnViews'] if not v['reverse']]
        scene=page.evaluate(CAMERAS,stops)
        result['revision']=scene['revision']
        samples=result['samples']={}
        for i,key in enumerate(v['name'] for v in stops):
            pose=scene[key]
            camera=dict(id='observer',y=pose['y'],crouching=i%2==1,**fields(pose,'x','z','yaw'))
            config=dict(camera=camera,targets=[dict(**pose['actor'],crouching=c) for c in (False,True)],
                        targetTeam='cyan' if i%2==1 else 'amber',model='fitter',slot=18)
            for zoom in (1,2):
                page.evaluate('''z=>{view.exploreMagnified=z===2;view.depot.stillReady=false;
                                   view.depot.lastView=null;view.movement.reset()}''',zoom)
                masks=page.evaluate(view.DEPTH.replace('337.5,',f'{337.5*zoom},'),config)['samples']
                colour=[page.evaluate(goldrim.COLOUR,dict(config,low=low)) for low in (False,True)]
                samples[f'{key}-{zoom}']=dict(config=config,distance=pose['distance'],masks=masks,colour=colour)
        save(root/(tag+'-actors.json'),result)
        print(tag,len(samples),'Glaze Circuit views')


def narrow(root,tag,url):
    rows={}
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--mute-audio']) as chrome:
        page,_=compact.begin(chrome,url)
        cdp=page.context.new_cdp_session(page)
        for zoom in (1,2):
            if zoom==2:
                page.locator('#inspect-magnify').evaluate('e=>e.click()')
            for inset,edges in enumerate(compact.INSETS):
                cdp.send('Emulation.setSafeAreaInsetsOverride',
                         dict(insets=dict(zip(('left','right','top','bottom'),edges))))
                for width in (468,470):
                    page.set_viewport_size(dict(width=width,height=320))
                    for tab in compact.a.FILTERS:
                        page.locator('#journal-filter').select_option(tab)
                        compact.wait(page)
                        boxes=page.evaluate(compact.READ)
                        assert page.evaluate('visit.zoom')==(zoom==2)
                        key=f'{width}-{inset}-{zoom}-{tab}'
                        rows[key]=dict(panel=boxes['inspect-panel'],canvas=boxes['inspect-view'],
                                       filters=boxes['journal-filter'],book=boxes['field-journal'])
        page.close()
    save(root/(tag+'-narrow.json'),rows)


def tray(root,tag,url):
    import quaymark_glaze as scenes
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page,revision=scenes.open_scene(browser,url)
        meshes=page.evaluate(scenes.CHECK)
        page.evaluate(scenes.SETUP,dict(mode='webgl',w=800,h=450))
        configs={key:v for key,v in scenes.frames() if key.endswith('-centre')}
        rows=page.evaluate("""async configs=>{
            const snap="""+scenes.SNAP.replace('({actor,zoom,mode,w,h})=>','async ({actor,zoom,mode,w,h})=>').replace(
            "return view.canvas.toDataURL('image/png').split(',')[1];",
            """const bytes=view.ctx.getImageData(0,0,w,h).data;
            const digest=await crypto.subtle.digest('SHA-256',bytes);
            return Array.from(new Uint8Array(digest),n=>n.toString(16).padStart(2,'0')).join('');""")+""";
            const rows=[];
            for(const bare of [false,true,false,true]){
                exhibit(view,bare?ordinary.joinedTrayScene():ordinary);
                const checks={};
                for(const [key,config] of Object.entries(configs))checks[key]=await snap(config);
                rows.push(checks);
            }
            view.releaseTray();
            if(view.trayMeshes||view.tray||view.software||view.depot.tray||view.ready)
                throw Error('Tray buffers retained');
            return rows;
        }""",configs)
        assert rows[0]==rows[2] and rows[1]==rows[3] and rows[0]!=rows[1]
        save(root/(tag+'-tray.json'),dict(revision=revision,meshes=meshes,states=rows[:2],frames=len(rows)*len(configs)))


def captures(root,folders,i):
    native(root,folders,i)
    tag=BOTH[i]
    bot=root/(tag+'-bot/BotNavigationChecks.dll')
    receipt=root/(tag+'-return.json')
    tools.invoke('dotnet',bot,'--glaze-return',folders[i],receipt)
    tools.invoke(sys.executable,'-B',HERE/'GlazeArrivals/run.py',tag,folders[i],root/'arrivals',
                 EDITIONS[i],'--return-control',receipt)
    tools.invoke('dotnet',bot,'--glaze-encounters',folders[i],root/(tag+'-rooms.json'))
    if i:
        for key,name in [('room','damage'),('west','west-damage')]:
            tools.invoke('dotnet',bot,'--glaze-'+key+'-damage',*folders,root/(name+'.json'))
        glaze.room_clocks(root,folders)


def browser(root,package,tag,url):
    prefix=str(root/tag)
    arena_shapes(root,package,tag,url)
    actors(root,tag,url)
    tray(root,tag,url)
    tools.run('frontline_audio_check',url,'--output',prefix+'-audio.json','--waiting-room')
    tools.run('station_walk_check',url,'--world',WORLD,'--channel','chrome','--evidence',prefix+'-walk')
    tools.run('ferry_banks_check',url,prefix+'-panels','--world',WORLD)
    tools.run('quill_tour_check',url,prefix+'-quill')
    narrow(root,tag,url)


def jar_report(load):
    reports={}
    for tag in BOTH:
        checks=load(tag+'-narrow')
        assert len(checks)==48
        summary=reports[tag]={}
        for width in (468,470):
            subset=[checks[f'{width}-{n}-{zoom}-{tab}'] for n in (0,1) for zoom in (1,2) for tab in compact.a.FILTERS]
            summary[width]=dict(tests=len(subset),maxPanelOverflow=max(r['panel'][5] for r in subset),
                                minimumFilterHeight=min(r['filters'][3] for r in subset),
                                minimumCanvasHeight=min(r['canvas'][3] for r in subset),digest=digest(subset))
            if tag=='after':
                for index,row in enumerate(subset):
                    left,right,top,bottom=compact.INSETS[index//12]
                    assert row['panel'][4:]==[0,0] and row['book'][4]==0
                    for key in ('canvas','book','filters'):
                        x,y,w,h=row[key][:4]
                        assert x>=left and x+w<=width-right and y>=top and y+h<=320-bottom
                        assert h>=(44 if key=='filters' else 64)
    assert reports['before'][470]==reports['after'][470]
    a,b=[load(tag+'-quill/quill') for tag in BOTH]
    assert a==b and [r['width'] for r in a]==[1120,320]
    assert all(not r['errors'] and len(r['visits'])==18 for r in a)
    return dict(landscape=reports,story=digest(a),visits=36)


def inspection(load,revs):
    a,b=[load(tag+'-tray') for tag in BOTH]
    assert [a.pop('revision'),b.pop('revision')]==revs and a==b and a['frames']==48
    assert len(b['meshes'])==2 and b['states'][0]!=b['states'][1]
    return dict(frames=b['frames'],meshes=b['meshes'],sha256=digest(b['states']))


def local_report(load,folders,hashes,revisions):
    visits=[v for v in load('after-motion')['visits'] if v['world']==WORLD]
    searches=[v for v in load('after-chase')['runs'] if v['world']==WORLD]
    cover=next(w for w in load('after-routes')['worlds'] if w['world']==WORLD)
    assert len(visits)==96 and len(searches)==16 and cover['coverCount']==11
    assert all(not v['contacts'] for v in visits+searches)
    from base64 import b64decode
    bits=[b64decode(rec['rays']) for rec in load('after-directions')['recordings'] if rec['Key']==WORLD]
    assert len(bits)==2
    return dict(cover=cover,visits=tools.summarise(visits),pursuits=tools.pursuit(searches),
                circuits=glaze.circuits(load,revisions,hashes),combat=glaze.combat(load,revisions,hashes),
                encounters=glaze.rooms(load,revisions,hashes),clocks=glaze.clock_report(load,folders,hashes,revisions),
                movingSight=dict(samples=sum(len(v)*2 for v in bits),visible=sum(k.bit_count() for v in bits for k in v)),
                inspection=inspection(load,revisions),silhouettes=actor_report(load,revisions))


def actor_report(load,revs):
    previous,current=[load(tag+'-actors') for tag in BOTH]
    assert [p['revision'] for p in (previous,current)]==revs
    a,b=previous['samples'],current['samples']
    assert len(a)==len(b)==20 and a.keys()==b.keys()
    assert {r['config']['targetTeam'] for r in b.values()}=={'amber','cyan'}
    counts=Counter()
    for key,row in b.items():
        assert a[key]==row, key
        assert len(row['masks'])==6
        for mask in row['masks']:
            assert mask['visible']==mask['silhouette']>0 and mask['visibleHash']==mask['fullHash']
            counts['masks']+=1
        assert len(row['colour'])==2
        for stance in row['colour']:
            for mode in ('WebGL','Canvas'):
                empty,occupied=stance['frames'][mode]
                assert empty!=occupied
                counts[mode]+=1
    return dict(views=len(b),sha256=digest(b),**counts)


def verify(root,folders):
    def load(name):
        return read(root/(name+'.json'))

    prior=read(PREVIOUS/'checks/regression.json')
    old,new=[load(tag+'-catalog') for tag in BOTH]
    hashes=[sha256((folder/'PrismYard.Server.dll').read_bytes()).hexdigest() for folder in folders]
    assert hashes[0]==prior['assemblies']['after']
    assert old['versions']==read(PREVIOUS/'release.json')['worlds']
    revisions={k:[old['versions'][k],new['versions'][k]] for k in old['versions']}
    assert old['layout']==new['layout'] and digest(new['layout'])==prior['layout']
    for folder,row in zip(folders,(old,new)):
        assert all(sha256((folder/'wwwroot'/path).read_bytes()).hexdigest()==sig
                   for path,sig in row['served'].items())
    assert {k for k in old['served'] if old['served'][k]!=new['served'][k]}=={'arena.js','depot-renderer.js','world-renderer.js','yard.css'}
    assert old['meshes']==new['meshes']
    meshes=new['meshes']
    totals={k:sum(s[k] for s in meshes.values()) for k in ('faces','meshes','instances')}
    assert totals==prior['geometry']['totals']
    for sector in meshes.values():
        sector.pop('details')
    assert meshes==prior['geometry']['unchanged']
    # Goldrim used the two-stage Amberfold baseline. Supply its current motion
    # and pursuit ledgers under the same release slot.
    baseline=dict(prior,motion={'after':prior['motion']},chase={'after':prior['chase']})
    result=goldrim.gameplay(root,load,revisions,hashes,baseline)
    assert result['sightSha256']==prior['sightSha256'] and result['openingsSha256']==prior['openingsSha256']
    result.update(assemblies=dict(zip(BOTH,hashes)),revisions=revisions,layout=digest(new['layout']),
                  served=dict(before=old['served'],after=new['served']),
                  geometry=dict(totals=totals,unchanged=meshes))
    paths=load('paths')
    assert len(paths)==286 and sum(r['matchingFrames'] for r in paths)==196788
    assert load('progress')['total']==98
    for name in ('walks','exit'):
        a,b=[(root/f'{tag}-{name}.txt').read_bytes() for tag in BOTH]
        assert a==b and (name!='walks' or b'22 walks, 76 stops, 9002 matching camera frames' in a)
    fixed=load('static')['sectors']
    lights=load('lighting')['worlds']
    assert len(fixed)==len(lights)==24
    assert {s['revision'] for s in fixed}==set(new['versions'].values())
    assert {s['world']:s['revision'] for s in lights}==new['versions']
    assert all(s['differences']==0 and s['candidate']==s['reference'] for s in fixed)
    assert all(h['culledPixelDifferences']==h['cachedPixelDifferences']==0 for s in lights for h in s['headings'])
    result.update(light=sum(len(r['headings']) for r in lights),static=sum(r['frames'] for r in fixed),
                  floorChecks=sum(r['floorSamples'] for r in fixed),guidedWalks=22,stops=76,guidedFrames=9002,
                  directedPaths=286,pairedFrames=196788,walkProgress=98)
    totals={k:sum(s['candidate'][k] for s in fixed) for k in ('draws','ranges','vertices')}
    result['rendering']=dict(submissions=totals,glaze=next(s for s in fixed if s['revision']==revisions[WORLD][1]),
                             lighting=next(s for s in lights if s['world']==WORLD))
    result.update(glaze.controls(load,revisions[WORLD]))
    result['dyer'].update(jar_report(load))
    result['glaze']=local_report(load,folders,hashes,revisions[WORLD])
    (root/'verified').mkdir(exist_ok=True)
    save(root/'verified/regression.json',result)
    print('Passed',result['moving'],result['glaze']['silhouettes'])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    parser=argparse.ArgumentParser(description=__doc__)
    for arg in ('before','after','scratch'):
        parser.add_argument(arg,type=Path)
    parser.add_argument('--old',default='http://127.0.0.1:5081')
    parser.add_argument('--new',default='http://127.0.0.1:7298')
    parser.add_argument('--suite',choices=('all','native','browser','verify'),default='all')
    args=parser.parse_args()
    root=args.scratch.resolve()
    root.mkdir(parents=True,exist_ok=True)
    folders=[args.before.resolve(),args.after.resolve()]
    if args.suite in ('all','native'):
        for i in range(2):
            captures(root,folders,i)
    if args.suite in ('all','browser'):
        for tag,folder,url in zip(BOTH,folders,[args.old,args.new]):
            browser(root,folder,tag,url)
        tools.run('frontline_static_check',args.new,args.old,root/'static.json')
        tools.run('frontline_lighting_check',args.new,'--output',root/'lighting.json')
    if args.suite in ('all','verify'):
        verify(root,folders)
