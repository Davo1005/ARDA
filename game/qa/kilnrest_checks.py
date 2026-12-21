"""Wakebend versus Kilnrest, signed playfield traces and real Explore entry controls."""
import argparse
from hashlib import sha256
from pathlib import Path
import sys

from bowline_checks import BOTH, digest, tools, sync_playwright
import claylight_checks as kiln
import goldrim_checks as goldrim
from raincurl_checks import read, save
import seedrise_checks as glaze
from seedrise_checks import native
from raincurl_glaze import STEPS

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / 'verification/arda-worlds/wakebend'
WORLD = 'seoul'
EDITIONS = ('Wakebend','Kilnrest')
SIZES = ((1120,790),(900,700))


# Hold one real response at the browser boundary. The application still has
# to handle the response after a new world is active, including on rejection.
OBSERVE = """() => {
    const original=window.fetch;
    window.probe={mode:'normal',requests:[],rejections:[]};
    addEventListener('unhandledrejection',e=>probe.rejections.push(String(e.reason)));
    // The lobby panorama also requests arenas when selecting another world.
    document.addEventListener('click',e=>{
        if(e.target.closest('#inspect-lobby'))probe.entering=true;
    },true);
    window.fetch=async function(url,...args){
        if(!probe.entering||!String(url).startsWith('/api/arena?world='))return original.apply(this,[url,...args]);
        probe.entering=false;
        const panel=document.querySelector('#inspect-panel');
        const item={world:new URL(url,location.href).searchParams.get('world'),
                    mode:probe.mode,open:panel.open};
        probe.requests.push(item);
        probe.mode='normal';
        if(item.mode==='fail')return new Response('{}',{status:503});
        const reply=await original.apply(this,[url,...args]);
        if(item.mode.startsWith('hold')){
            await new Promise(resolve=>{probe.resume=resolve});
            probe.resume=null;
            probe.delivered=true;
            if(item.mode==='hold-failure')throw Error('Cancelled area response');
        }
        return reply;
    };
}"""

SCREEN = """() => {
    const panel=document.querySelector('#inspect-panel'),hint=document.querySelector('#inspect-hint');
    const canvas=document.querySelector('#inspect-view'),frame=canvas.getBoundingClientRect();
    const box=hint.getBoundingClientRect(),bottom=Math.min(panel.getBoundingClientRect().bottom,innerHeight);
    const choices=[...panel.querySelectorAll('#inspect-story,#inspect-story-other')].filter(n=>n.offsetWidth);
    const buttons=choices.map(n=>{
        const r=n.getBoundingClientRect();
        if(!n.contains(document.elementFromPoint(r.left+r.width/2,r.top+r.height/2)))throw Error('Covered control');
        return n.innerText;
    });
    return {focus:document.activeElement.id,hint:box.bottom<=bottom&&box.top>=0,
            overflow:panel.scrollHeight-panel.clientHeight,scroll:panel.scrollTop,
            size:[frame.width,frame.height],raw:[canvas.width,canvas.height],buttons};
}"""


def ready(page):
    page.evaluate('()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>done())))')


def public_entry(browser,url,folder,mode,width,height):
    page=browser.new_page(viewport=dict(width=width,height=height),reduced_motion='reduce')
    page.set_default_timeout(10000)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.add_init_script('('+OBSERVE+')()')
    page.goto(url+'/?world='+WORLD,wait_until='domcontentloaded')
    page.locator('#arda-intro-skip').press('Enter')
    lobby=page.locator('#inspect-lobby')
    panel=page.locator('#inspect-panel')
    story=page.locator('#inspect-story')
    page.wait_for_function("document.querySelector('#world').value==='seoul' && !document.querySelector('#inspect-lobby').disabled")

    def enter():
        lobby.press('Enter')
        panel.wait_for()
        page.wait_for_function("document.querySelector('#inspect-hint').innerText.includes('WASD')")
        ready(page)
        assert page.evaluate("document.activeElement.id")=='inspect-view'

    def close():
        page.keyboard.press('Escape')
        panel.wait_for(state='hidden')
        assert page.evaluate("document.activeElement.id")=='inspect-lobby'

    def screen(name):
        ready(page)
        info=page.evaluate(SCREEN)
        if mode=='webgl':
            path=folder/f'{width}-{name}.jpg'
            info['photo']=sha256(page.screenshot(path=path,quality=88)).hexdigest()
        return info

    enter()
    assert story.inner_text()=='Mend the bowl'
    entry=screen('entry')
    for label in STEPS[:-1]:
        assert story.inner_text()==label
        story.press('Enter')
    assert story.inner_text()=='Sow seeds'
    joined=screen('tray')
    close()

    page.evaluate("probe.mode='fail'")
    lobby.press('Enter')
    page.wait_for_function("document.querySelector('#inspect-hint').innerText.startsWith('Could not load this area')")
    assert not story.is_visible()
    assert page.evaluate("document.activeElement.id")=='inspect-view'
    close()

    for outcome,world in [('hold-success','tokyo'),('hold-failure',WORLD)]:
        page.locator('#world').select_option(WORLD)
        page.evaluate('mode=>{probe.mode=mode;probe.delivered=false}',outcome)
        lobby.press('Enter')
        page.wait_for_function("probe.resume && document.querySelector('#inspect-panel').open")
        close()
        page.locator('#world').select_option(world)
        enter()
        title=page.locator('#inspect-title').inner_text()
        assert (story.is_visible() and story.inner_text()=='Mend the bowl')==(world==WORLD)
        before=page.evaluate(SCREEN)
        page.evaluate("probe.resume()")
        page.wait_for_function("probe.delivered")
        ready(page)
        assert panel.is_visible() and page.locator('#inspect-title').inner_text()==title
        assert before==page.evaluate(SCREEN) and 'WASD' in page.locator('#inspect-hint').inner_text()
        if world==WORLD:
            story.press('Enter')
            assert story.inner_text()=='Take shard'
        close()

    observed=page.evaluate('({requests:probe.requests,errors:probe.rejections})')
    assert not errors and not observed['errors'],(errors,observed)
    assert [r['mode'] for r in observed['requests']]==['normal','fail','hold-success','normal','hold-failure','normal'], observed
    assert [r['world'] for r in observed['requests']]==[WORLD,WORLD,WORLD,'tokyo',WORLD,WORLD]
    page.close()
    return dict(entry=entry,tray=joined,requests=observed['requests'])


def entries(root,tag,url):
    results={}
    folder=root/(tag+'-screens')
    folder.mkdir(exist_ok=True)
    with sync_playwright() as pw:
        for mode in ('webgl','canvas'):
            args=['--mute-audio']+(['--disable-webgl'] if mode=='canvas' else [])
            with pw.chromium.launch(channel='chrome',args=args) as browser:
                for width,height in SIZES:
                    row=public_entry(browser,url,folder,mode,width,height)
                    print(mode,width,row['entry']['overflow'],row['tray']['overflow'],flush=True)
                    results[f'{mode}-{width}']=row
    save(root/(tag+'-entries.json'),results)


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


def silent_entry(root,tag,url):
    from frontline_audio_check import OBSERVE as audio
    results=[]
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as chrome:
        for bed,steps in ((False,False),(True,False),(False,True),(True,True)):
            page=chrome.new_page(viewport=dict(width=1120,height=790),reduced_motion='reduce')
            page.set_default_timeout(10000)
            if bed or steps:
                page.add_init_script("localStorage.setItem('arda.sector-audio.v1',JSON.stringify({bed:"+
                                     str(bed).lower()+",steps:"+str(steps).lower()+"}))")
            page.goto(url+'/?world='+WORLD,wait_until='domcontentloaded')
            page.locator('#arda-intro-skip').press('Enter')
            page.evaluate(audio)
            page.evaluate("""()=>{
                const button=document.querySelector('#inspect-lobby');
                window.opening={};
                button.addEventListener('click',()=>opening.start=performance.now(),true);
                const request=window.fetch;
                window.fetch=function(path,...args){
                    if(opening.start && path==='/api/arena?world=seoul')opening.request=performance.now();
                    return request.call(this,path,...args);
                };
            }""")
            page.locator('#inspect-lobby').click()
            page.wait_for_function("window.mix && opening.request && document.querySelector('#inspect-hint').innerText.includes('WASD')")
            if bed or steps:
                page.wait_for_function("mix.game.context?.state==='running' && mix.game.cues")
            row=page.evaluate("""()=>({bed:mix.bed,steps:mix.steps,context:!!mix.game.context,
                ambient:mix.sources.length,requestMs:+(opening.request-opening.start).toFixed(3)})""")
            assert row['bed']==bed and row['steps']==steps
            assert (row['ambient']>0)==bed and row['requestMs']>=0
            assert row['context']==(tag=='before' or bed or steps),row
            page.keyboard.press('Escape')
            page.wait_for_function("!mix.sources.length && !mix.nodes.length")
            results.append(row)
            page.close()
    save(root/(tag+'-silent.json'),results)


def entry_report(root,load):
    from shutil import copyfile
    results={}
    for tag in BOTH:
        capture=load(tag+'-entries')
        assert set(capture)=={f'{mode}-{w}' for mode in ('canvas','webgl') for w,h in SIZES}
        data=results[tag]={}
        for key,session in capture.items():
            mode,width=key.split('-')
            requests=session['requests']
            assert [r['mode'] for r in requests]==['normal','fail','hold-success','normal','hold-failure','normal']
            assert [r['world'] for r in requests]==[WORLD,WORLD,WORLD,'tokyo',WORLD,WORLD]
            assert all(r['open']==(tag=='before') for r in requests)
            entry,tray=session['entry'],session['tray']
            assert entry['buttons']==['Mend the bowl'] and tray['buttons']==['Sow seeds']
            assert entry['focus']==tray['focus']=='inspect-view'
            assert entry['scroll']==tray['scroll']==0
            assert entry['raw'][0]==tray['raw'][0]
            if tag=='before':
                assert tray['overflow']>0 and not tray['hint']
            else:
                assert tray['overflow']==0 and tray['hint']
            data[key]=dict(entrySize=entry['raw'],entryOverflow=entry['overflow'],traySize=tray['raw'],
                           trayOverflow=tray['overflow'],hint=tray['hint'])
            if mode=='webgl':
                source=root/(tag+'-screens')/f'{width}-tray.jpg'
                assert tray['photo']==sha256(source.read_bytes()).hexdigest()
                image=tag+'-'+source.name
                copyfile(source,root/'verified'/image)
                data[key].update(photo=image,sha256=tray['photo'])
    for key,previous in results['before'].items():
        current=results['after'][key]
        assert previous['entrySize']==current['entrySize']
        assert previous['traySize'][0]==current['traySize'][0]
    return dict(layouts=results,requestsPerEdition=24,beforeDialog=dict(before=0,after=24),
                delayedSuccess=4,delayedRejection=4,failedRequest=4)



def controls(load,revisions):
    from math import ulp
    # Chrome may emit adjacent doubles for an unchanged restored heading.
    # Record any such pairs before comparing every remaining field exactly.
    adjacent=[]
    def checked(name):
        rows=load(name)
        if name.startswith('after-panels/'):
            original=load(name.replace('after-','before-',1))
            for a,b in zip(original,rows,strict=True):
                for key in (k for k in a if k.startswith('restoredMagnified')):
                    old,new=a[key]['yaw'],b[key]['yaw']
                    if old!=new:
                        assert abs(old-new)<=ulp(old)
                        adjacent.append(dict(stop=name.split('/')[-1],width=a['width'],before=old,after=new))
                        b[key]['yaw']=old
        return rows
    return dict(**glaze.controls(checked,revisions),restoredHeadingRounding=adjacent)


def verify(root,folders):
    def load(name):
        return read(root/(name+'.json'))

    prior=read(PREVIOUS/'checks/regression.json')
    old,new=[load(tag+'-catalog') for tag in BOTH]
    hashes=[sha256((folder/'PrismYard.Server.dll').read_bytes()).hexdigest() for folder in folders]
    assert hashes[0]==prior['assemblies']['after']
    assert old['versions']==new['versions']==read(PREVIOUS/'release.json')['worlds']
    revisions={k:[old['versions'][k],new['versions'][k]] for k in old['versions']}
    assert old['layout']==new['layout'] and digest(new['layout'])==prior['layout']
    for folder,row in zip(folders,(old,new)):
        assert all(sha256((folder/'wwwroot'/path).read_bytes()).hexdigest()==sig
                   for path,sig in row['served'].items())
    assert {k for k in old['served'] if old['served'][k]!=new['served'][k]}=={'client.js','yard.css'}
    def manifest(folder):
        public=folder/'wwwroot'
        return {p.relative_to(public).as_posix():sha256(p.read_bytes()).hexdigest()
                for p in public.rglob('*') if p.is_file()}
    left,right=map(manifest,folders)
    assert left.keys()==right.keys()
    changed=sorted(k for k in left if left[k]!=right[k])
    assert {k.removesuffix('.gz').removesuffix('.br') for k in changed}=={'client.js','yard.css'}
    assert old['meshes']==new['meshes']
    meshes=new['meshes']
    totals={k:sum(s[k] for s in meshes.values()) for k in ('faces','meshes','instances')}
    assert totals==prior['geometry']['totals']
    for sector in meshes.values():
        sector.pop('details')
    assert meshes==prior['geometry']['unchanged']
    # The shared gameplay verifier expects ledgers grouped by edition.
    baseline=dict(prior,motion={'after':prior['motion']},chase={'after':prior['chase']})
    result=goldrim.gameplay(root,load,revisions,hashes,baseline)
    assert result['sightSha256']==prior['sightSha256'] and result['openingsSha256']==prior['openingsSha256']
    result.update(assets=dict(files=len(right),changed=changed),assemblies=dict(zip(BOTH,hashes)),revisions=revisions,layout=digest(new['layout']),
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
    result.update(controls(load,revisions[WORLD]))
    assert all(r['waitingRoom']['profileStatus']==200 and r['waitingRoom']['roomAfterClosingExplore']=='silent'
               for r in result['audio'].values())
    result['dyer'].update(kiln.jar_report(load))
    result['glaze']=kiln.local_report(load,folders,hashes,revisions[WORLD])
    (root/'verified').mkdir(exist_ok=True)
    result['entry']=entry_report(root,load)
    result['entry']['sound']={tag:load(tag+'-silent') for tag in BOTH}
    for tag,rows in result['entry']['sound'].items():
        assert [(item['bed'],item['steps']) for item in rows]==[(False,False),(True,False),(False,True),(True,True)]
        for item in rows:
            assert item['context']==(tag=='before' or item['bed'] or item['steps'])
            assert (item['ambient']>0)==item['bed'] and item['requestMs']>=0
    result['rendering']['nativeTiming']={}
    for tag in BOTH:
        rows=load(tag+'-motion')['times']
        assert len(rows)==24 and {r['world'] for r in rows}==set(revisions)
        assert all(r['wallMs']>0 and r['cpuMs']>=0 for r in rows)
        result['rendering']['nativeTiming'][tag]=dict(
            glaze=next(r for r in rows if r['world']==WORLD),
            allWallMs=round(sum(r['wallMs'] for r in rows),4),allCpuMs=sum(r['cpuMs'] for r in rows))
    save(root/'verified/regression.json',result)
    print('Passed',result['moving'],result['glaze']['silhouettes'])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    parser=argparse.ArgumentParser(description=__doc__)
    for arg in ('before','after','scratch'):
        parser.add_argument(arg,type=Path)
    parser.add_argument('--old',default='http://127.0.0.1:5081')
    parser.add_argument('--new',default='http://127.0.0.1:7303')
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
            kiln.browser(root,folder,tag,url)
            entries(root,tag,url)
            silent_entry(root,tag,url)
        tools.run('frontline_static_check',args.new,args.old,root/'static.json')
        tools.run('frontline_lighting_check',args.new,'--output',root/'lighting.json')
    if args.suite in ('all','verify'):
        verify(root,folders)
