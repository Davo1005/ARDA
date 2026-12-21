"""Verify Storyglass and Turnleaf in two publications of the same 24 sectors."""
import argparse
from contextlib import contextmanager
from hashlib import sha256
from pathlib import Path
from storyglass_checks import entrances, atlas_report, postcard, DOORS

import bridgeview_checks as bridge
from wayfinder_checks import crossing_report
from chartfold_checks import trips
import towline_checks as prior
import moorleaf_checks as release
from towline_checks import (BOTH, HERE, WORLD, benchmark, digest, goldrim, pier, read, save,
                            sync_playwright, tools)

PREVIOUS = HERE.parent / 'verification/arda-worlds/storyglass'


@contextmanager
def release_names():
    # The original arrival recorder reads these names at capture and verification.
    saved=prior.EDITIONS
    try:
        prior.EDITIONS=('Storyglass','Turnleaf')
        yield
    finally:
        prior.EDITIONS=saved


def extra_file(root,tag,url):
    from urllib.request import urlopen
    values={}
    files=['exhibit-switch.js','assets/lobby-look/landmark-poses.js','field-journal.js']
    if tag=='after':
        files.append('crew-log.js')
    for key in files:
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
    assert scenes[0]==scenes[1] and old.keys()<=new.keys()
    added=sorted(new.keys()-old.keys())
    changed=sorted(k for k in old if old[k]!=new[k])
    expected={'yard.css','client.js'}
    assert set(added)=={'crew-log.js'+s for s in ('','.br','.gz')}
    assert set(changed)=={k+s for k in expected for s in ('','.br','.gz')}
    assert all(served['before'][k]!=served['after'][k] for k in expected)
    return scenes[0],dict(files=len(new),changed=changed,added=added),served


def entrance_report(load,worlds,previous):
    records={}
    counts={}
    for tag in BOTH:
        for world in worlds:
            before=previous['worlds'][world]['after']
            rows=records.setdefault(world,{}).setdefault(tag,{})
            for mode in ('webgl','canvas'):
                trial=load(tag+'-'+mode+'/'+world)
                footing=trial['footing']
                assert footing==before['footing'],(tag,world,mode)
                rows['footing']=footing
                assert footing['start']['mm']>=0 and len(footing['runs'])==12
                assert all(t['gap']>=0 and t['travel']>0 for t in footing['runs'])
                views=rows[mode]=trial['views']
                for shot,reference in zip(views,before[mode],strict=True):
                    assert not shot['missed'] and not any(shot['overflow']) and shot['hint'],(world,shot)
                    if world in DOORS:
                        d=shot['door']
                        assert d['onAxis'] and not d['obstacles'] and d['pixels']>0
                        assert all(p['crossed'] and not p['stopped'] for p in d['paths'])
                    assert all(v==shot[k] for k,v in reference.items() if k!='retries'),(world,mode,shot)
        feet=[row[tag]['footing'] for row in records.values()]
        modes={}
        for mode in ('webgl','canvas'):
            trials=[next(s for s in row[tag][mode] if s['width']==568) for row in records.values()]
            assert len({s['sign']['path'] for s in trials})==24
            modes[mode]=dict(overflow=sum(any(s['overflow']) for s in trials),
                             missed=sum(bool(s['missed']) for s in trials),
                             hints=sum(bool(s['hint']) for s in trials))
        counts[tag]=dict(blocked=sum(f['start']['mm']<0 for f in feet),
                         minClearanceMm=min(f['start']['mm'] for f in feet),
                         runs=sum(len(f['runs']) for f in feet),
                         overlaps=sum(t['gap']<0 for f in feet for t in f['runs']),modes=modes)
        assert counts[tag]==previous['totals']['after']
    return dict(totals=counts,worlds=records)


def verify_atlas(root,load,previous):
    rows=atlas_report(root,load)
    for mode,cases in rows.items():
        for case,trip in cases.items():
            old=previous[mode][case]
            assert trip['digest']==old['digest']
            assert trip['layout']['before']==trip['layout']['after']==old['layout']['after']
    return rows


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
                assert all(expected[k]==v for k,v in view.items())
                assert view['tug']==t['story']['frame']==t['magnified']['frame']
                rows[key]=dict(view,stepMetres=[t['entryStep'],t['tugStep']])
            card=cards[mode]
            card.pop('photos')
            old=baseline['pins']['after'][mode]
            assert card['frame']==view['tug']
            area=card['geometry']
            assert area['centre'] and area['corners'] and min(area['width'],area['height'])>=44
            assert area['scroll']==area['scrollAfter']==0
            file=root/(tag+'-pins')/(mode+'-original.png')
            card['size']=postcard(file,card['original'])
            assert card==old
        pins[tag]=cards
    return dict(views=views,pins=pins,movements=8,cancellations=4,releases=4,returns=4,reopens=4)


def log_trip(browser,url,folder,mode,case,has_log):
    from chartfold_clue import Tour
    from playwright.sync_api import expect
    world='salt-archive' if case=='history' else WORLD
    delayed=case in ('late','history')
    t=Tour(browser,url,world,folder,mode,True)
    actions=['Left','Retry','Right','Replay','Seeds','Pear','Retry','Plum','Retry','Cherry']
    p=t.page

    def journal(opened):
        if p.locator('#field-journal').is_visible()!=opened:
            t.tap('journal-toggle')
        if opened:
            p.locator('#journal-filter').select_option('all')

    def log(active):
        journal(True)
        a=t.snap()
        row=p.evaluate(LOG)
        assert row['story']==active and row['visible']==int(active and has_log),(case,row)
        if has_log:
            assert row['instructions']==1 and row['inside']==active
            assert active or not row['entries']
        if active and has_log:
            expected=[[1,'Follow the sand','Water tug']]
            if case in ('return','late'):
                expected.insert(0,[2,'Transfer hose','Transfer hose'])
            assert row['label'] and row['art']
            if case=='history':
                kept=list(enumerate(actions,start=2))[-6:]
                assert [tuple(v[:2]) for v in row['entries']]==kept[::-1],row['entries']
            else:
                assert row['entries']==expected,(case,row['entries'])
            row['art']=sha256(row['art'].encode()).hexdigest()
        return dict(pose=a['pose'],clue=a['clue'] if a['visible'] else '',actions=a['choices'],**row)

    home=log(False)
    journal(False)
    if case=='history':
        t.tap('inspect-thread')
        for action in actions:
            options=p.evaluate("""()=>[...document.querySelectorAll('.story-actions button')]
                .filter(b=>b.offsetWidth>0).map(b=>[b.id,b.innerText])""")
            button,=[key for key,label in options if label==action]
            t.tap(button)
    else:
        t.tap('inspect-story')
        if case in ('return','late'):
            t.tap('inspect-story')
    t.tap('inspect-magnify')
    start=log(True)
    checkpoints=[start]
    if case=='exit':
        journal(False)
        t.tap('inspect-frontline')
        end=log(False)
        assert end['pose']==home['pose']
    else:
        t.tap('journal-atlas-open')
        p.locator('#atlas-world').select_option('depot')
        t.tap('atlas-front')
        p.locator('#atlas-new').evaluate('el=>el.decode()')
        if delayed:
            p.evaluate("""()=>{
                const load=window.fetch;
                window.fetch=async function(path,...rest){
                    const response=await load.call(this,path,...rest);
                    if(path==='/api/arena?world=depot'){
                        await new Promise(resolve=>window.resumeTrip=resolve);
                        window.finishedTrip=response.status;
                    }
                    return response;
                };
            }""")
        if case=='offline':
            p.route('**/api/arena?world=depot',lambda route:route.fulfill(status=503,json={'error':'QA'}),times=1)
        t.tap('atlas-visit')
        if delayed:
            p.wait_for_function("typeof window.resumeTrip==='function'")
        elif case=='offline':
            expect(p.locator('#inspect-hint')).to_contain_text('Could not load this area.')
        else:
            t.ready('depot')
            checkpoints.append(log(False))
        if case=='revised':
            def changed(route):
                response=route.fetch()
                data=response.json()
                data['mapRevision']='e'*64
                route.fulfill(response=response,json=data)
            p.route('**/api/arena?world=harbor',changed,times=1)
        p.evaluate('window.visit=null')
        t.tap('journal-city-return')
        p.wait_for_function("key=>window.visit && arena.world===key",arg=world)
        t.ready(world)
        end=log(case!='revised')
        if delayed:
            p.evaluate('window.resumeTrip()')
            p.wait_for_function('window.finishedTrip===200')
            p.wait_for_timeout(250)
            assert p.evaluate('arena.world')==world and log(True)==end
        if case=='revised':
            assert end['pose']==home['pose'] and not end['clue']
        else:
            assert end==start,(case,start,end)
    checkpoints.append(end)
    journal(False)
    t.tap('inspect-close')
    t.tap('inspect-lobby')
    t.ready(world)
    assert log(False)['pose']==home['pose']
    journal(False)
    t.finish()
    return dict(start=start,visible=[r['visible'] for r in checkpoints],restored=end==start,reopened=True)


LOG="""()=>{
    const story=document.querySelector('#inspect-panel').hasAttribute('data-story');
    const all=[...document.querySelectorAll('#crew-log')].filter(e=>e.getClientRects().length);
    const entries=[...document.querySelectorAll('#crew-log li')].map(e=>
        [e.value,e.querySelector('b').textContent,e.querySelector('span').textContent]);
    return {story,visible:all.length,label:all[0]?.innerText??'',art:all[0]?.querySelector('svg')?.outerHTML??'',
        entries,instructions:document.querySelectorAll('#field-journal #journal-instruction').length,
        inside:!!document.querySelector('#crew-log #journal-instruction')};
}"""


def itinerary(root,tag,url,resume=False):
    folder=root/(tag+'-crew')
    folder.mkdir(exist_ok=True)
    with sync_playwright() as pw:
        for mode in ('webgl','canvas'):
            args=['--mute-audio']+(['--disable-webgl'] if mode=='canvas' else [])
            with pw.chromium.launch(channel='chrome',args=args) as chrome:
                for case in ('exit','return','late','offline','revised','history'):
                    path=folder/(mode+'-'+case+'.json')
                    if resume and path.exists():
                        continue
                    result=log_trip(chrome,url,folder,mode,case,tag=='after')
                    save(path,result)
                    print(mode,case,result['visible'],flush=True)


def itinerary_report(load):
    result={}
    for mode in ('webgl','canvas'):
        trials=result[mode]={}
        for case in ('exit','return','late','offline','revised','history'):
            old,new=[load(tag+'-crew/'+mode+'-'+case) for tag in BOTH]
            restored=case in ('return','late','offline','history')
            length=3 if case in ('return','revised') else 2
            assert old['visible']==[0]*length
            assert new['visible']==[1]+[0]*(length-2)+[int(restored)]
            assert old['reopened'] and new['reopened']
            assert old['restored']==new['restored']==restored
            assert all(old['start'][k]==new['start'][k] for k in ('pose','actions','clue','story'))
            assert new['start']['art'] and new['start']['label']
            trials[case]=dict(before=old['visible'],after=new['visible'],reopened=True,
                              restored=restored,start=new['start'])
    assert result['webgl']==result['canvas']
    return result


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
    result['atlas']=verify_atlas(root,load,previous['atlas'])
    result['itineraries']=itinerary_report(load)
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
    rose=load('rose-repeat')['sectors'][0]
    cross=load('rose-poses')['sectors'][0]
    assert rose['differences']==0 and rose['frames']==20 and rose['reference']==rose['candidate']
    assert cross['before']==cross['after']==rose['revision']==versions['yerevan']
    assert cross['beforeCameras']==cross['afterCameras']
    assert cross['previousAtPrevious']==cross['finalAtFinal']==cross['previousAtFinal']==cross['finalAtPrevious']
    assert cross['previousAtPrevious']==rose['candidate']
    result['rendering']['rosevault']=dict(repeat=rose,cross=cross)
    # The first publication is optional when repeating from the two released builds.
    if (root/'journal-r2.json').exists():
        stamp=load('journal-r2')
        assert stamp['server']==hashes[1] and stamp['assets']==assets['files']
        assert set(stamp['changed'])=={'yard.css'+suffix for suffix in ('','.br','.gz')}
        final=load('journal-r3')
        assert final['server']==hashes[1] and final['assets']==assets['files']
        assert set(final['changed'])==set(stamp['changed'])
        for key,row in final['changed'].items():
            assert row['r2']==stamp['changed'][key]['r2']
            assert sha256((folders[1]/'wwwroot'/key).read_bytes()).hexdigest()==row['r3']
            stamp['changed'][key]['r3']=row['r3']
        assert stamp['changed']['yard.css']['r3']==served_files['after']['yard.css']
        result['assets']['intermediate']=stamp
        if (root/'r1-static.json').exists():
            first=load('r1-static')
            row=next(s for s in first['sectors'] if s['revision']==rose['revision'])
            assert row['differences']==0 and row['reference']==row['candidate']
            assert row['candidate']['vertices']==rose['candidate']['vertices']
            result['rendering']['rosevault']['earlierPair']=row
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
    parser.add_argument('--new',default='http://127.0.0.1:7323')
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
            itinerary(root,tag,url)
            bridge.traverse(root,tag,url)
            for mode in ('webgl','canvas'):
                entrances(root,tag,url,mode)
        tools.run('frontline_static_check',args.new,args.old,root/'static.json')
        tools.run('frontline_lighting_check',args.new,'--output',root/'lighting.json')
        tools.run('frontline_static_check',args.new,args.old,root/'rose-repeat.json',
                  '--only','yerevan','--compare-poses',root/'rose-poses.json')
    if args.suite in ('all','verify'):
        verify(root,folders)
