"""Verify Moorleaf and Chartfold in two publications of the same 24 sectors."""
import argparse
from contextlib import contextmanager
from hashlib import sha256
from pathlib import Path
from shutil import copyfile

import towline_checks as prior
import moorleaf_checks as release
from towline_checks import (BOTH, HERE, WORLD, benchmark, digest, goldrim, pier, read, save,
                            sync_playwright, tools)

PREVIOUS = HERE.parent / 'verification/arda-worlds/moorleaf'


@contextmanager
def release_names():
    # The original arrival recorder reads these names at capture and verification.
    saved=prior.EDITIONS
    try:
        prior.EDITIONS=('Moorleaf','Chartfold')
        yield
    finally:
        prior.EDITIONS=saved


def trip(browser,url,folder,mode,case):
    from frontline_audio_check import OBSERVE
    from moorleaf_pin import Journal, expect

    t=Journal(browser,url,WORLD,folder,mode)
    p=t.page
    p.evaluate(OBSERVE)
    bed,steps={'open':(False,False),'dismiss':(True,False),'offline':(False,True),'revised':(True,True),
               'late':(True,True)}[case]
    if bed or steps:
        t.tap('inspect-close')
        p.locator('button[data-pane=settings]').tap()
        if bed:
            t.tap('sector-bed')
        if steps:
            t.tap('sector-steps')
        p.locator('button[data-pane=play]').tap()
        t.tap('inspect-lobby')
        expect(p.locator('#inspect-postcard')).to_be_enabled()

    def audio():
        p.wait_for_function("b=>window.mix && (mix.sources.length>0)===b",arg=bed)
        row=p.evaluate("""()=>({bed:mix.bed,steps:mix.steps,ambient:mix.sources.length,
                                  context:!!mix.game.context})""")
        assert (row['bed'],row['steps'])==(bed,steps)
        assert row['context']==(bed or steps)
        return row

    def sample(step):
        row=t.sample(step)
        assert row['renderer']==mode and row['readable'] is not False
        assert p.locator('#inspect-arrival').is_visible()==bool(row['readable'])
        return dict(pose=row['pose'],choices=row['choices'],clue=row['clue'] if row['readable'] else '',
                    frame=row['frame'],focus=row['focus'],overflow=row['overflow'],hint=row['hint'],
                    missed=row['missed'],badge=row['badge'])

    def photo(key):
        if mode=='webgl' and case=='open':
            t.photo(key+'.jpg')

    original=sample('entrance')
    t.tap('inspect-story')
    if case in ('dismiss','offline'):
        t.tap('inspect-magnify')
    card=t.save(mode+'-'+case+'.png','Water tug')
    if case=='dismiss':
        t.tap('inspect-arrival-dismiss')
    start=sample('start')
    assert bool(start['clue'])==(case!='dismiss')
    sound=[audio()]
    current=t.show_card('Water tug')
    if case in ('offline','late'):
        t.pin(current)
    t.choose('all')
    t.tap('journal-atlas-open')
    p.locator('#atlas-world').select_option('depot')
    t.tap('atlas-front')
    p.locator('#atlas-new').evaluate('el=>el.decode()')
    issued=[]
    def unavailable(route):
        issued.append(503)
        route.fulfill(status=503,json={'error':'Temporary QA outage'})

    def revised(route):
        response=route.fetch()
        data=response.json()
        assert data['mapRevision']==t.revision
        issued.append(data['mapRevision'])
        data['mapRevision']='e'*64
        route.fulfill(response=response,json=data)

    if case=='offline':
        p.route('**/api/arena?world=depot',unavailable,times=1)
    if case=='late':
        # Delay only the destination's real response until the user returns.
        p.evaluate("""()=>{
          const actual=window.fetch;
          window.fetch=async function(path,...rest){
            const response=await actual.call(this,path,...rest);
            if(path==='/api/arena?world=depot'){
                await new Promise(resolve=>window.deliver=resolve);
                window.delivered=response.status;
            }
            return response;
          };
        }""")
    t.tap('atlas-visit')
    arrival=None
    if case=='late':
        p.wait_for_function('typeof window.deliver === "function"')
        expect(p.locator('#inspect-postcard')).to_be_disabled()
    elif case=='offline':
        expect(p.locator('#inspect-hint')).to_contain_text('Could not load this area.')
        expect(p.locator('#inspect-postcard')).to_be_disabled()
        assert issued==[503]
    else:
        p.wait_for_function("window.arena?.world==='depot'")
        expect(p.locator('#inspect-postcard')).to_be_enabled()
        sound.append(audio())
        t.tap('journal-toggle')
        t.choose('postcard')
        state=t.probe()
        arrival={k:state[k] for k in ('pin','recent','filter','atlas','label','scroll','overflow','readable')}
        assert state['label']=='Breakwater · Water tug'
        photo('arrived')
        t.pin(state)
        t.export(card)
    if case=='revised':
        p.route('**/api/arena?world=harbor',revised,times=1)
    p.evaluate('window.visit=null')
    t.tap('journal-city-return')
    p.wait_for_function("window.visit && window.arena?.world==='harbor'")
    expect(p.locator('#inspect-postcard')).to_be_enabled()
    expect(p.locator('#journal-city-return')).to_be_hidden()
    back=sample('back')
    photo('back')
    if case=='late':
        p.evaluate('window.deliver()')
        p.wait_for_function('window.delivered===200')
        issued.append(200)
        p.wait_for_timeout(250)
        assert p.evaluate('arena.world')==WORLD and sample('settled')==back
        expect(p.locator('#inspect-postcard')).to_be_enabled()
    sound.append(audio())
    if case=='revised':
        assert issued==[t.revision] and p.evaluate('arena.mapRevision')=='e'*64
        assert original['pose']==back['pose'] and not back['clue']
        expect(p.locator('#journal-status')).to_contain_text('back at the entrance')
    else:
        assert back['pose']==start['pose'] and back['choices']==start['choices']
    t.tap('journal-toggle')
    t.choose('postcard')
    expect(p.locator('#journal-pins li')).to_have_count(1)
    t.export(card)
    t.tap('journal-toggle')
    if case!='revised':
        t.tap('inspect-frontline')
        assert sample('home')['pose']==original['pose']
    t.tap('inspect-close')
    p.wait_for_function("!mix.sources.length && !mix.nodes.length")
    expect(p.locator('#inspect-lobby')).to_be_focused()
    p.close()
    assert not t.errors,t.errors
    return dict(photos=t.photos,entry=original,start=start,arrival=arrival,back=back,
                sound=sound,issued=issued,postcard=card['sha256'],quiet=True)


def trips(root,tag,url,only=None):
    folder=root/(tag+'-atlas')
    folder.mkdir(exist_ok=True)
    with sync_playwright() as pw:
        for mode in ('webgl','canvas'):
            args=['--mute-audio']+(['--disable-webgl'] if mode=='canvas' else [])
            with pw.chromium.launch(channel='chrome',args=args) as browser:
                for case in ('open','dismiss','offline','revised','late'):
                    filename=folder/(mode+'-'+case+'.json')
                    if only=='missing' and filename.exists():
                        continue
                    if only not in (None,'missing',case):
                        continue
                    row=trip(browser,url,folder,mode,case)
                    save(filename,row)
                    print(mode,case,bool(row['back']['clue']),flush=True)


def extra_file(root,tag,url):
    from urllib.request import urlopen
    with urlopen(url+'/exhibit-switch.js',timeout=12) as response:
        save(root/(tag+'-extra.json'),{'exhibit-switch.js':sha256(response.read()).hexdigest()})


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
    expected={'client.js','yard.css','exhibit-switch.js'}
    assert set(changed)=={k+s for k in expected for s in ('','.br','.gz')}
    assert all(served['before'][k]!=served['after'][k] for k in expected)
    return scenes[0],dict(files=len(new),changed=changed),served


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
                assert all(baseline['views']['after'][key][k]==v for k,v in view.items())
                rows[key]=dict(view,stepMetres=[t['entryStep'],t['tugStep']])
            card=cards[mode]
            card.pop('photos')
            assert all(baseline['pins']['after'][mode][k]==v for k,v in card.items() if k!='original')
            file=root/(tag+'-pins')/(mode+'-original.png')
            assert sha256(file.read_bytes()).hexdigest()==card['original']
        pins[tag]=cards
    assert pins['before']==pins['after']
    return dict(views=views,pins=pins,movements=8,cancellations=4,releases=4,returns=4,reopens=4)


def verify_atlas(root,load):
    evidence={}
    for mode in ('webgl','canvas'):
        cases=evidence[mode]={}
        for case in ('open','dismiss','offline','revised','late'):
            runs=[load(tag+'-atlas/'+mode+'-'+case) for tag in BOTH]
            first,second=runs
            for key in ('entry','start','sound','issued','postcard','quiet'):
                assert first[key]==second[key],(mode,case,key)
            assert not first['back']['clue'] and second['quiet']
            start,end=second['start'],second['back']
            expected=second['entry'] if case=='revised' else start
            for key in ('pose','choices','clue'):
                assert end[key]==expected[key],(mode,case,key)
            assert end['hint'] and not end['missed'] and end['overflow']==[0,0]
            assert end['focus']=='inspect-view'
            if case in ('offline','late'):
                assert second['issued']==[503 if case=='offline' else 200] and not second['arrival']
            else:
                old,new=first['arrival'],second['arrival']
                assert old['label']==new['label']=='Breakwater · Water tug' and new['readable']
                assert not any(new['scroll']+new['overflow'])
                for key in ('pin','recent'):
                    assert old[key]['edge']<0 and old[key]['visible']<9
                for key in ('pin','recent','filter','atlas'):
                    target=new[key]
                    assert target['edge']>=0 and target['visible']==9 and target['hit'] and target['fit'],target
            row=cases[case]=dict(start=start,back=end,oldFrame=first['back']['frame'],oldClue=False,
                                 sound=second['sound'],issued=second['issued'],postcard=second['postcard'])
            for tag,run in zip(BOTH,runs):
                if run['arrival']:
                    panel=run['arrival']
                    row[tag]={k:{field:panel[k][field] for field in ('size','edge','visible')}
                              for k in ('pin','recent','filter','atlas')}
                for name,signature in run['photos'].items():
                    source=root/(tag+'-atlas')/name
                    dest=root/'verified'/(tag+'-'+name)
                    assert sha256(source.read_bytes()).hexdigest()==signature
                    copyfile(source,dest)
                    row.setdefault('images',{})[dest.name]=signature
    return evidence


def verify(root,folders):
    def load(name):
        return read(root/(name+'.json'))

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
    result['atlas']=verify_atlas(root,load)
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
    parser.add_argument('--new',default='http://127.0.0.1:7305')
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
        tools.run('frontline_static_check',args.new,args.old,root/'static.json')
        tools.run('frontline_lighting_check',args.new,'--output',root/'lighting.json')
    if args.suite in ('all','verify'):
        verify(root,folders)
