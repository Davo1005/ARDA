"""Compare Kilnrest and Waypane, including Explore entry, first movement and recovery."""
import argparse
from hashlib import sha256
from pathlib import Path
import sys

from bowline_checks import BOTH, digest, tools, sync_playwright
import claylight_checks as kiln
import goldrim_checks as goldrim
from kilnrest_checks import WORLD, SIZES, SCREEN, STEPS, ready, entries, controls
from raincurl_checks import read, save
import seedrise_checks as glaze
from seedrise_checks import native

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / 'verification/arda-worlds/kilnrest'
EDITIONS = ('Kilnrest','Waypane')


def first_movement(browser,url,width,height,mode):
    from platform_tour_check import OBSERVE
    from world_scenic_check import observe
    page=browser.new_page(viewport=dict(width=width,height=height),reduced_motion='reduce')
    page.set_default_timeout(10000)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(url+'/?world='+WORLD,wait_until='domcontentloaded')
    page.locator('#arda-intro-skip').press('Enter')
    observe(page)
    page.evaluate(OBSERVE)
    open_button=page.locator('#inspect-lobby')
    panel=page.locator('#inspect-panel')
    story=page.locator('#inspect-story')
    page.wait_for_function("document.querySelector('#world').value==='seoul' && !document.querySelector('#inspect-lobby').disabled")

    def enter():
        page.evaluate('window.visit=null')
        open_button.press('Enter')
        page.wait_for_function("window.visit && window.arena?.world==='seoul' && !visit.zoom")
        ready(page)
        assert story.inner_text()=='Mend the bowl'
        assert page.evaluate('scenicFrame.software')==(mode=='canvas')
        assert page.evaluate("document.activeElement.id")=='inspect-view'
        return page.evaluate("visit")

    def exit_view():
        page.keyboard.press('Escape')
        panel.wait_for(state='hidden')
        assert page.evaluate("document.activeElement.id")=='inspect-lobby'

    def projection():
        ready(page)
        view=page.evaluate(SCREEN)
        assert view['focus']=='inspect-view' and not view['scroll']
        return dict(view=view,pose=page.evaluate('visit'))

    def step(position,close_held):
        page.keyboard.down('w')
        try:
            page.wait_for_function('old=>Math.hypot(visit.x-old.x,visit.z-old.z)>.12',arg=position)
            distance=page.evaluate('old=>Math.hypot(visit.x-old.x,visit.z-old.z)',position)
            if close_held:
                exit_view()
            return distance
        finally:
            page.keyboard.up('w')

    # Close while walking and check that the next entry does not inherit input.
    start=enter()
    entry=projection()
    first=step(start,True)
    assert enter()==start
    page.wait_for_timeout(240)
    assert projection()==entry
    page.keyboard.press('z')
    page.wait_for_function('visit.zoom')
    zoomed=projection()
    page.keyboard.press('z')
    page.wait_for_function('!visit.zoom')
    assert projection()==entry
    for label in STEPS[:-1]:
        assert story.inner_text()==label
        story.press('Enter')
    assert story.inner_text()=='Sow seeds'
    tray=projection()
    pixels=page.locator('#inspect-view').evaluate("canvas=>canvas.toDataURL('image/png')")
    page.locator('#inspect-frontline').press('Enter')
    assert story.inner_text()=='Mend the bowl'
    returned=projection()
    assert returned==entry,(entry,returned)
    second=step(start,False)
    exit_view()
    assert enter()==start
    assert projection()==entry
    exit_view()
    assert not errors,errors
    page.close()
    return dict(entry=entry,zoomed=zoomed,returned=returned,tray=tray,firstStepMetres=first,
                afterReturnMetres=second,reopenings=2,trayFrame=sha256(pixels.encode()).hexdigest())


def movement(root,tag,url):
    rows={}
    with sync_playwright() as pw:
        for mode in ('webgl','canvas'):
            args=['--mute-audio']+(['--disable-webgl'] if mode=='canvas' else [])
            with pw.chromium.launch(channel='chrome',args=args) as browser:
                for width,height in SIZES:
                    row=first_movement(browser,url,width,height,mode)
                    rows[f'{mode}-{width}']=row
                    print(mode,width,row['entry']['view']['overflow'],row['tray']['view']['overflow'],flush=True)
    save(root/(tag+'-movement.json'),rows)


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
            assert row['context']==(bed or steps),row
            page.keyboard.press('Escape')
            page.wait_for_function("!mix.sources.length && !mix.nodes.length")
            results.append(row)
            page.close()
    save(root/(tag+'-silent.json'),results)


def snapshots(root,package,tag):
    from reedwax_rooms import build
    binary=build(root/(tag+'-snapshots'),package,[HERE/'waypane_checks_snapshots.cs'])
    tools.invoke('dotnet',binary,package,root/(tag+'-wire.json'))


def captures(root,folders,i):
    native(root,folders,i)
    tag=BOTH[i]
    snapshots(root,folders[i],tag)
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


def wire_report(load,hashes,revisions):
    before,after=[load(tag+'-wire') for tag in BOTH]
    assert [before['assembly'],after['assembly']]==hashes
    expected={(world,mode) for world in revisions for mode in ('classic','gun-game')}
    counters={'frames':0,'projected':0,'aiming':0,'marked':0}
    pier=[]
    for a,b in zip(before['samples'],after['samples'],strict=True):
        world=a['key']
        expected.remove((world,a['mode']))
        assert a['mapRevision']==b['mapRevision']==revisions[world][0]
        assert a['projected']==4*a['frames']>0
        assert a.pop('fields')==a.pop('marked')==0
        marked=b.pop('marked')
        assert b.pop('fields')==b['projected']
        assert a==b,(world,b['mode'])
        assert len(a['names'])==35
        if world=='harbor':
            assert marked==a['aiming']>0
            pier.append(dict(mode=a['mode'],players=a['projected'],aiming=marked))
        else:
            assert marked==0
        counters['marked']+=marked
        for key in ('frames','projected','aiming'):
            counters[key]+=a[key]
    assert not expected
    return dict(rooms=len(after['samples']),**counters,breakwater=pier,priorFields=a['names'],
                matches=digest(after['samples']))


def entry_report(root,load):
    from shutil import copyfile
    results={}
    for tag in BOTH:
        capture=load(tag+'-entries')
        visits=load(tag+'-movement')
        assert set(capture)==set(visits)=={f'{mode}-{w}' for mode in ('canvas','webgl') for w,h in SIZES}
        data=results[tag]={}
        for key,session in capture.items():
            mode,width=key.split('-')
            requests=session['requests']
            assert [r['mode'] for r in requests]==['normal','fail','hold-success','normal','hold-failure','normal']
            assert [r['world'] for r in requests]==[WORLD,WORLD,WORLD,'tokyo',WORLD,WORLD]
            assert all(not r['open'] for r in requests)
            entry,tray=session['entry'],session['tray']
            assert entry['buttons']==['Mend the bowl'] and tray['buttons']==['Sow seeds']
            assert entry['focus']==tray['focus']=='inspect-view'
            assert entry['scroll']==tray['scroll']==0
            assert tray['overflow']==0 and tray['hint']
            visit=visits[key]
            assert visit['reopenings']==2 and min(visit['firstStepMetres'],visit['afterReturnMetres'])>.12
            assert visit['entry']==visit['returned']
            assert visit['zoomed']['pose']==dict(visit['entry']['pose'],zoom=True)
            assert not visit['entry']['pose']['zoom']
            for current in (entry,visit['entry']['view'],visit['zoomed']['view'],visit['returned']['view']):
                assert current['hint']==(tag=='after') and current['scroll']==0
                assert current['overflow']==(0 if tag=='after' else (57 if width=='1120' else 51))
                assert current['raw']==entry['raw']
            assert visit['tray']['view']['raw']==tray['raw']
            data[key]=dict(entrySize=entry['raw'],entryOverflow=entry['overflow'],entryHint=entry['hint'],
                           traySize=tray['raw'],trayOverflow=tray['overflow'],trayFrame=visit['trayFrame'],
                           start=visit['entry']['pose'],tray=visit['tray']['pose'],
                           firstStepMetres=visit['firstStepMetres'],afterReturnMetres=visit['afterReturnMetres'])
            if mode=='webgl':
                source=root/(tag+'-screens')/f'{width}-entry.jpg'
                assert entry['photo']==sha256(source.read_bytes()).hexdigest()
                image=tag+'-'+source.name
                copyfile(source,root/'verified'/image)
                data[key].update(photo=image,sha256=entry['photo'])
    for key,previous in results['before'].items():
        current=results['after'][key]
        assert all(previous[k]==current[k] for k in ('start','tray','trayFrame','traySize','trayOverflow')),key
    return dict(layouts=results,requestsPerEdition=24,beforeDialog=dict(before=24,after=24),
                movementStarts=8,reopenings=8,delayedSuccess=4,delayedRejection=4,failedRequest=4)


def resources(root,package,tag,url):
    from urllib.request import urlopen
    values={}
    for key in ('index.html','rival-motion.js','sector-brief.js'):
        file=package/'wwwroot'/key
        if tag=='before' and key=='sector-brief.js':
            assert not file.exists()
            continue
        with urlopen(url+'/'+key,timeout=12) as response:
            data=response.read()
        assert data==file.read_bytes(),key
        values[key]=sha256(data).hexdigest()
    save(root/(tag+'-resources.json'),values)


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
    for folder,row,tag in zip(folders,(old,new),BOTH):
        row['served'].update(load(tag+'-resources'))
        assert all(sha256((folder/'wwwroot'/path).read_bytes()).hexdigest()==sig
                   for path,sig in row['served'].items())
    changed_web={'client.js','yard.css','rival-motion.js','index.html'}
    assert {k for k in old['served'] if old['served'][k]!=new['served'][k]}==changed_web
    assert new['served'].keys()-old['served'].keys()=={'sector-brief.js'}
    def manifest(folder):
        public=folder/'wwwroot'
        return {p.relative_to(public).as_posix():sha256(p.read_bytes()).hexdigest()
                for p in public.rglob('*') if p.is_file()}
    left,right=map(manifest,folders)
    assert left.keys()<=right.keys()
    added=sorted(right.keys()-left.keys())
    changed=sorted(k for k in left if left[k]!=right[k])
    def assets(files):
        return {k.removesuffix('.gz').removesuffix('.br') for k in files}
    assert assets(changed)==changed_web
    assert assets(added)=={'sector-brief.js'}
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
    result.update(assets=dict(files=len(right),changed=changed,added=added),assemblies=dict(zip(BOTH,hashes)),revisions=revisions,layout=digest(new['layout']),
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
    result['wire']=wire_report(load,hashes,revisions)
    result['entry']['sound']={tag:load(tag+'-silent') for tag in BOTH}
    for tag,rows in result['entry']['sound'].items():
        assert [(item['bed'],item['steps']) for item in rows]==[(False,False),(True,False),(False,True),(True,True)]
        for item in rows:
            assert item['context']==(item['bed'] or item['steps'])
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
    parser.add_argument('--new',default='http://127.0.0.1:7304')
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
            resources(root,folder,tag,url)
            kiln.browser(root,folder,tag,url)
            movement(root,tag,url)
            entries(root,tag,url)
            silent_entry(root,tag,url)
        tools.run('frontline_static_check',args.new,args.old,root/'static.json')
        tools.run('frontline_lighting_check',args.new,'--output',root/'lighting.json')
    if args.suite in ('all','verify'):
        verify(root,folders)
