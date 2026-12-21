"""Test the Water tug close-up by changing two scripts in an isolated Chrome page."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import gzip
import json
import math

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/cobaltshift/framing'
LENS=0.026
SIZES=[(320,568),(390,844),(412,915),(768,1024),(844,390),(1120,790),(1366,768),(1920,1080)]
PATCH={
    'frontline-tour.js':('    const pump=flag(crew,"ready",',
        '    crew={...crew,detailHeight:-.34,detailYaw:.026};\n    const pump=flag(crew,"ready",'),
    'client.js':('          view={...pose,crouching:true};',
        '          view={...pose,crouching:true};\n        if(detail.detailYaw!=null)view={...view,yaw:pose.yaw+(detail.detailYaw-detail.yaw)};')
}


OUTPUT=('''      inspectionArena.render(view,[own],pose.yaw,now,false);
      renderedPose=pose;
      renderedAt=now;
      updateInspectionHeading(pose.yaw);''','''      const heading=detail?.detailYaw!=null?view.yaw:pose.yaw;
      inspectionArena.render(view,[own],heading,now,false);
      renderedPose=pose;
      renderedAt=now;
      updateInspectionHeading(heading);''')


def digest(data):
    return sha256(data).hexdigest()


def capture(browser,url,size,trial,out,*,route_scripts=True):
    from playwright.sync_api import expect
    from brineglass_frames import BOUNDS
    from platform_tour_check import OBSERVE
    from sounding_tour_check import STOPS
    w,h=size
    touch=min(w,h)<=390 or w<=768
    page=browser.new_page(viewport=dict(width=w,height=h),is_mobile=touch,has_touch=touch,
                          reduced_motion='no-preference',service_workers='block')
    page.set_default_timeout(7000)
    errors=[]
    scripts={}
    records=[]
    page.on('pageerror',lambda e:errors.append(str(e)))

    def script(route):
        name=route.request.url.split('?')[0].split('/')[-1]
        response=route.fetch()
        original=response.text()
        old,new=PATCH[name]
        assert original.count(old)==1,name
        actual=original.replace(old,new) if trial else original
        if name=='client.js':
            assert original.count(OUTPUT[0])==1
            if trial:
                actual=actual.replace(*OUTPUT)
        scripts[name]=dict(original=digest(original.encode()),served=digest(actual.encode()))
        route.fulfill(response=response,body=actual)

    if route_scripts:
        for script_name in PATCH:
            page.route('**/'+script_name+'*',script)
    page.goto(url.rstrip('/')+'/?world=harbor',wait_until='domcontentloaded')
    badge=page.locator('#inspect-signal')
    clue=page.locator('#inspect-arrival-text')
    controls=page.locator('#inspect-story')
    expand=page.locator('#inspect-expand')

    def press(name,label=None):
        button=page.locator('#'+name)
        if label:
            expect(button).to_have_text(label)
        if touch:
            button.tap()
        else:
            button.press('Enter')

    def click(key,label=None):
        press('inspect-'+key,label)

    def camera(zoom,x=None,z=None):
        page.wait_for_function("""([zoom,x,z])=>window.visit && visit.zoom===zoom &&
           (x===null || Math.hypot(visit.x-x,visit.z-z)<.00001)""",arg=[zoom,x,z])
        return page.evaluate('visit')

    def zoom_to(value):
        if page.evaluate('visit.zoom')!=value:
            click('magnify')
        return camera(value)

    # Also check the grid control when the player expands the canvas.
    project=BOUNDS.replace('const result={zoom,',
        '''const grid=document.querySelector('#inspect-grid').getBoundingClientRect();
        const result={zoom,rect:[box.left,box.top,box.width,box.height],''').replace(
        'result.parts[name]={vertices:', '''const underGrid=grid.width>0 && grid.left<right && grid.right>left &&
            grid.top<bottom && grid.bottom>top;
        result.parts[name]={underGrid,vertices:''').replace('    return result;', '''    result.button=[action.left,action.top,action.width,action.height];
    result.front=document.elementFromPoint(action.left+action.width/2,action.top+action.height/2)
        ?.closest('button')?.id==='inspect-expand';
    return result;''')
    def lens(name,zoom,photo=False,expanded=False):
        v=camera(zoom,-3.529,-7.99)
        page.evaluate('()=>new Promise(ok=>requestAnimationFrame(()=>requestAnimationFrame(ok)))')
        state=page.evaluate(project)
        row=dict(name=name,pose=v,expanded=expanded,projection=state)
        if photo:
            fn=('lens' if trial else 'shipped')+f'-{w}-{name}.jpg'
            row['photo']=fn
            row['sha256']=digest(page.screenshot(path=out/fn,quality=93))
        records.append(row)
        return v

    def enter(name,photo=False):
        click('story','Follow the sand')
        expect(clue).to_contain_text('Water tug · ')
        expect(badge).to_be_hidden()
        expect(controls).to_have_text('Transfer hose')
        lens(name,True,photo)

    def exit_story(saved):
        click('frontline','Return to start')
        expect(badge).to_be_hidden()
        expect(controls).to_have_text('Follow the sand')
        restored=camera(saved['zoom'],saved['x'],saved['z'])
        assert all(math.isclose(v,restored[k],abs_tol=1e-10) for k,v in saved.items()),(saved,restored)
        return restored

    def choose(step,label,zoom,other=False):
        click('story-other' if other else 'story',label)
        name,x,z,word,stage=STOPS[step]
        expect(clue).to_contain_text(name+' · ')
        expect(clue).to_contain_text(word)
        expect(badge).to_have_attribute('data-stage',stage)
        expect(badge).to_be_in_viewport()
        pose=camera(zoom,x,z)
        assert pose['crouch']==(zoom and step=='snare'),(step,pose)
        assert abs(pose['y']-((3.13 if step=='trap' else -.34 if step=='pump' else 0) if zoom else 0))<1e-5
        for icon,shown in {'hook':('hook','divert'),'fish':('fish','ready','water'),
                           'water':('water',),'clear':('clear',)}.items():
            assert badge.locator('.pilot-'+icon).is_visible()==(stage in shown)
        return dict(action=label,stage=stage,other=other,pose=pose)

    def itinerary(reduced):
        key='tank' if reduced else 'direct'
        if reduced:
            page.emulate_media(reduced_motion='reduce')
        assert page.evaluate('matchMedia("(prefers-reduced-motion: reduce)").matches')==reduced
        saved=zoom_to(reduced)
        enter(key+'-start',not reduced and w in (320,844,1120))
        # Initially choose the full view on the short route. Keep it through
        # the first attempt, then change to 2x at the pump.
        if not reduced:
            zoom_to(False)
            lens(key+'-wide',False)
        else:
            for label in ('Transfer hose','Life ring locker','Tug reserve','Battery feed'):
                click('story',label)
                expect(clue).to_contain_text(label+' · ')
                expect(badge).to_be_hidden()
            expect(controls).to_be_hidden()
        steps=[]
        def stop(*args):
            steps.append(choose(*args))
        stop('locker','Signal tug',reduced,True)
        stop('snare','Hook',reduced)
        stop('locker','Check locker',reduced)
        stop('hoist','Fish',reduced,True)
        stop('trap','Tank glass',reduced,True)
        stop('hoist','Check timers',reduced)
        stop('pump','Tug glass',reduced)
        lens(key+'-ready',reduced,reduced and w in (320,844,1120))
        if not reduced:
            zoom_to(True)
            lens(key+'-close',True)
        else:
            click('expand')
            expect(expand).to_have_attribute('aria-label','Restore view')
            lens(key+'-expanded',True,w in (320,844),True)
            click('expand')
            expect(expand).to_have_attribute('aria-label','Expand view')
            lens(key+'-restored',True)
        stop('hoist','Check timers',True,True)
        stop('trap','Tank glass',True,True)
        stop('pump','Tug glass',True,True)
        lens(key+'-retry',True)
        stop('water','Raise flag',True)
        stop('clear','Lower flag',True)
        stop('locker','Replay',True)
        stop('hoist','Fish',True,True)
        stop('pump','Tug glass',True)
        lens(key+'-replay',True)
        zoom_to(False)
        lens(key+'-replay-wide',False)
        stop('water','Raise flag',False)
        stop('clear','Lower flag',False)
        click('story-other','See timers')
        expect(clue).to_contain_text('Water tug · ')
        expect(badge).to_be_hidden()
        lens(key+'-timers-wide',False)
        zoom_to(True)
        lens(key+'-timers',True)
        return dict(key=key,saved=saved,returned=exit_story(saved),reduced=reduced,steps=steps)

    press('arda-intro-skip')
    # The third render argument sets the real view direction. An earlier
    # pilot changed the player object only, leaving the pixels unchanged.
    page.evaluate(OBSERVE.replace('window.visit =',
        '''if(p.yaw!==args[1])throw Error("Player and rendered heading differ");
        window.tugScene=this.scene; window.visit =''').replace('yaw:p.yaw','yaw:args[1]'))
    expect(page.locator('#inspect-lobby')).to_have_attribute('data-world-key','harbor',timeout=18000)
    click('lobby')
    page.wait_for_function("window.arena?.world==='harbor' && window.visit?.zoom===false")
    revision=page.evaluate('arena.mapRevision')
    paths=[]
    if trial:
        paths=[itinerary(False),itinerary(True)]
        page.emulate_media(reduced_motion='no-preference')
        zoom_to(False)
    else:
        origin=camera(False)
        enter('direct-start',w in (320,844,1120))
        zoom_to(False)
        lens('direct-wide',False)
        exit_story(origin)

    regular={}
    for _ in range(3):
        click('frontline')
        if page.locator('#inspect-crew').is_visible():
            break
    click('crew')
    expect(clue).to_contain_text('Water tug · ')
    regular['crew']=camera(False,-3.529,-7.99)
    regular['crew2']=zoom_to(True)
    press('journal-toggle')
    press('journal-atlas-open')
    press('atlas-crew')
    expect(page.locator('#atlas-note')).to_contain_text('Water tug')
    press('atlas-visit')
    expect(page.locator('#sector-atlas')).to_be_hidden()
    regular['atlas']=camera(False,-3.529,-7.99)
    regular['atlas2']=zoom_to(True)
    click('close')
    expect(page.locator('#inspect-panel')).to_be_hidden()
    page.close()
    assert not errors and (not route_scripts or set(scripts)==set(PATCH)),(errors,scripts)
    return dict(revision=revision,input='touch' if touch else 'keyboard',scripts=scripts,regular=regular,
                paths=paths,records=records,errors=errors)

STEPS=[('Signal tug','choose',True),('Hook','hook',False),('Check locker','choose',False),
       ('Fish','fish',True),('Tank glass','divert',True),('Check timers','fish',False),
       ('Tug glass','ready',False),('Check timers','fish',True),('Tank glass','divert',True),
       ('Tug glass','ready',True),('Raise flag','water',False),('Lower flag','clear',False),
       ('Replay','choose',False),('Fish','fish',True),('Tug glass','ready',False),
       ('Raise flag','water',False),('Lower flag','clear',False)]
CLOSE={'direct-start','direct-close','direct-retry','direct-replay','direct-timers','tank-start',
       'tank-ready','tank-expanded','tank-restored','tank-retry','tank-replay','tank-timers'}
WIDE={'direct-wide','direct-ready','direct-replay-wide','direct-timers-wide','tank-replay-wide','tank-timers-wide'}


def report(data):
    previous=json.loads((ROOT.parents[1]/'brineglass/framing/comparison.json').read_bytes())
    assert [tuple(row['screen']) for row in data]==SIZES
    poses=visits=expanded=regular=photos=0
    per_size=[]
    for row,reference in zip(data,previous['rows'],strict=True):
        assert row['screen']==reference['screen']
        width,height=row['screen']
        original,trial=row['before'],row['trial']
        assert original['revision']==trial['revision']==data[0]['before']['revision']
        assert original['input']==trial['input']
        assert not original['errors'] and not trial['errors']
        assert original['regular']==trial['regular']
        regular+=len(trial['regular'])
        base=original['regular']['crew']
        assert original['regular']['atlas']==base
        assert original['regular']['crew2']==dict(base,zoom=True,crouch=True)
        assert original['regular']['atlas2']==dict(base,zoom=True)
        assert trial['scripts']==data[0]['trial']['scripts']
        for filename in PATCH:
            earlier=original['scripts'][filename]
            changed=trial['scripts'][filename]
            assert earlier['original']==earlier['served']==changed['original']!=changed['served']
        prior=original['records']
        samples={z['name']:z for z in trial['records']}
        assert set(samples)==CLOSE|WIDE and len(samples)==len(trial['records'])
        assert prior[0]['pose']==original['regular']['crew2']
        assert prior[1]==samples['direct-wide']
        assert prior[0]['projection']['parts']['gauge']['margin']<0
        for record,group,key in [(prior[0],'player','start'),(prior[1],'player','startWide'),
                                 (samples['direct-start'],'trial','start'),(samples['tank-ready'],'trial','ready')]:
            recorded=reference[group][key]
            actual=record['projection']
            assert all(recorded[k]==actual[k] for k in ('canvas','eye','zoom','yaw'))
            for name,part in recorded['parts'].items():
                assert all(actual['parts'][name][k]==v for k,v in part.items())
        for item in prior+trial['records']:
            if 'photo' in item:
                assert digest((ROOT/item['photo']).read_bytes())==item['sha256']
                photos+=1
        lowest=width
        for name,sample in samples.items():
            v=sample['pose']
            screen=sample['projection']
            assert screen['zoom']==v['zoom']==(name in CLOSE)
            assert screen['yaw']==round(v['yaw'],8) and screen['front']
            if name in CLOSE:
                assert math.isclose(v['yaw'],LENS) and screen['eye']==.99
                assert v==dict(base,zoom=True,y=-.34,yaw=v['yaw'])
            else:
                assert v==base and screen['eye']==1.33
            assert sample['expanded']==(name=='tank-expanded')
            expanded+=int(sample['expanded'])
            x,y,w,h=screen['button']
            assert w==h==44 and x>=0 and y>=0 and x+w<=width and y+h<=height
            parts=screen['parts']
            assert set(parts)=={'gauge','paint','high','low','fish'}
            for part in parts.values():
                assert part['vertices']>0 and part['margin']>=0 and not part['overlap'] and not part['underGrid']
                lowest=min(lowest,part['margin'])
            poses+=1
        assert samples['tank-ready']['projection']==samples['tank-restored']['projection']
        for i,path in enumerate(trial['paths']):
            assert path['reduced']==bool(i) and path['key']==('tank' if i else 'direct')
            assert path['saved']==path['returned'] and path['saved']['zoom']==bool(i)
            for j,(event,wanted) in enumerate(zip(path['steps'],STEPS,strict=True)):
                assert (event['action'],event['stage'],event['other'])==wanted
                zoom=(i==1 if j<7 else j<15)
                assert event['pose']['zoom']==zoom
                if event['stage']=='ready':
                    assert event['pose']==samples['tank-ready' if zoom else 'direct-wide']['pose']
                visits+=1
        per_size.append(dict(screen=row['screen'],input=trial['input'],beforeGaugeMargin=
            prior[0]['projection']['parts']['gauge']['margin'],minimum=lowest,
            startHeight=samples['direct-start']['projection']['rect'][3],
            startGaugeWidth=samples['direct-start']['projection']['parts']['gauge']['width'],
            expandedMargin=min(p['margin'] for p in samples['tank-expanded']['projection']['parts'].values())))
    assert (poses,visits,regular,expanded)==(144,272,32,8)
    return dict(browser=data[0]['browser'],mapRevision=data[0]['before']['revision'],scripts=data[0]['trial']['scripts'],
                screens=per_size,storyViews=poses,twoTimes=len(CLOSE)*8,oneTime=len(WIDE)*8,
                minimumMargin=min(s['minimum'] for s in per_size),expanded=expanded,regularControls=regular,
                choices=visits,entrances=16,photos=photos)


def seal(scratch):
    import shutil
    ROOT.mkdir(parents=True,exist_ok=True)
    data=[json.loads((scratch/f'{i}.json').read_bytes()) for i in range(len(SIZES))]
    for row in data:
        for key in ('before','trial'):
            for record in row[key]['records']:
                if 'photo' in record:
                    name=record['photo']
                    assert Path(name).name==name
                    shutil.copyfile(scratch/name,ROOT/name)
    result=report(data)
    archive=gzip.compress(json.dumps(data,separators=(',',':')).encode(),mtime=0)
    (ROOT/'visits.json.gz').write_bytes(archive)
    (ROOT/'comparison.json').write_bytes((json.dumps(dict(result,sha256=digest(archive)),indent=2)+'\n').encode())


def verify():
    archive=(ROOT/'visits.json.gz').read_bytes()
    result=report(json.loads(gzip.decompress(archive)))
    assert dict(result,sha256=digest(archive))==json.loads((ROOT/'comparison.json').read_bytes())
    print('Verified',result['storyViews'],'story frames,',result['choices'],'flag choices,',
          result['regularControls'],'regular poses, minimum',result['minimumMargin'],'CSS px.')


def compare_visit(size,data,saved):
    for key in ('input','errors','regular','paths'):
        assert data[key]==saved[key],(size,key)
    for visit,old in zip(data['records'],saved['records'],strict=True):
        for key in ('name','pose','projection','expanded'):
            assert visit[key]==old[key],(size,visit['name'],key)


def check_candidate(url,out):
    """Run against a future publication with all scripts coming directly from that server."""
    from playwright.sync_api import sync_playwright
    out.mkdir(exist_ok=True,parents=True)
    expected=json.loads(gzip.decompress((ROOT/'visits.json.gz').read_bytes()))
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for size,reference in zip(SIZES,expected,strict=True):
            data=capture(browser,url,size,True,out,route_scripts=False)
            compare_visit(size,data,reference['trial'])
            (out/f'candidate-{size[0]}.json').write_text(json.dumps(data),encoding='utf8')
            print('Publication matches',size,data['revision'],flush=True)


def run(url,out):
    from playwright.sync_api import sync_playwright
    out.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for i,size in enumerate(SIZES):
            data=dict(screen=size,browser=browser.version)
            for name,trial in [('before',False),('trial',True)]:
                data[name]=capture(browser,url,size,trial,out)
            (out/f'{i}.json').write_text(json.dumps(data),encoding='utf8')
            print('Recorded',size,flush=True)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument('--url',help='Rebuild the browser-only pilot on Brineglass')
    mode.add_argument('--candidate',help='Compare a later release directly, with no script overrides')
    parser.add_argument('--scratch',type=Path,default=Path('.local-check/cobaltshift-frame/paired'))
    mode.add_argument('--seal',action='store_true',help='Archive an existing capture')
    args=parser.parse_args()
    if not __debug__:
        parser.error('Enable assertions')
    if args.url:
        run(args.url,args.scratch)
    if args.url or args.seal:
        seal(args.scratch)
    verify()
    if args.candidate:
        check_candidate(args.candidate,args.scratch)
