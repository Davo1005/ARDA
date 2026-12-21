"""Exercise the public Rime Ferry crane, wrong choices, unloading and reply lamps."""
from argparse import ArgumentParser
from pathlib import Path
from shutil import copyfile
from math import exp, hypot, sin
from waystitch_story import DETAIL, TourPage, MODES, STAGES, read, write, digest
from seedrise_story import pixels

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/quaymark/story'
SCRATCH=Path('.local-check/quaymark-story')
WORLD='stockholm'
WIDTHS=(320,1120)
PHOTOS=('sunPick','sunMiss','firPick','firFull','sunBoth','done')
OLD_CLUE='Bow crane · Watch the white marks above the frames. Which tray goes aboard first?'
NEW_CLUE='Bow crane · Read the white marks beside the frames. Which tray goes aboard first?'
APPROACH=[('Load ferry','nursery'),('Read seals','banks'),('Find call','call'),
          ('Trace call','lock'),('Find lever','lever'),('Check ferry','deck'),('Use crane','first')]

# Pass through actual calls to the ferry scene. Sample the visible geometry
# emitted to the renderer for each load without changing a face or timestamp.
TRACE="""async () => {
  const {ArenaView}=await import('/arena.js');
  const render=ArenaView.prototype.render;
  window.traces=[];
  window.serial=0;
  document.addEventListener('click',event=>{
    if(event.target.closest('#inspect-story,#inspect-story-other')) window.traces=[];
  },true);
  const watched=new WeakSet();
  ArenaView.prototype.render=function(player,...args){
    const scene=this.scene;
    if(this.canvas.id==='inspect-view' && scene && !watched.has(scene)){
      watched.add(scene);
      const faces=scene.viewFaces;
      scene.viewFaces=function(camera,eye,context){
        const result=faces.call(this,camera,eye,context);
        const state=context.player.nurseryLoad;
        if(state && result){
          const at=z=>result.filter(f=>f.points.every(p=>Math.abs(p[2]-z)<.00001));
          const trays={};
          for(const f of at(-41.454)){
            const x=f.points.reduce((sum,p)=>sum+p[0],0)/f.points.length;
            trays[x>0?'sun':'fir']=[+x.toFixed(4),+Math.min(...f.points.map(p=>p[1])).toFixed(4)];
          }
          const lamps=at(-42.98);
          const red=at(-41.34);
          traces.push({stage:state.stage,ms:Math.round(state.elapsed),trays,
            lamps:lamps.length,green:lamps.filter(f=>f.color[0]===66).length,
            cross:red.length?red[0].points[0][0]>0?'left':'right':null});
        }
        return result;
      };
    }
    const result=render.call(this,player,...args);
    if(this.canvas.id==='inspect-view'){
      window.cargo=player.nurseryLoad??null;
      window.serial++;
    }
    return result;
  };
}"""

# The game's existing click handler updates the camera before this listener
# saves its first frame. No animation frame can intervene between handlers.
INSTANT="""key=>{
  document.getElementById(key).addEventListener('click',()=>{
    window.instant={pose:visit,focused:document.activeElement.id,stage:cargo.stage,
      badge:document.getElementById('inspect-seed').dataset.stage,trace:traces.at(-1)};
    document.getElementById('inspect-postcard').click();
  },{once:true});
}"""


def collect(browser,url,touch,mode,folder):
    from playwright.sync_api import expect
    from platform_tour_check import OBSERVE, WALK
    from world_scenic_check import observe
    from seedwake_tour_check import STOPS
    from place_postcard_check import download
    from waystitch_story import motion
    width,height=(320,568) if touch else (1120,790)
    folder.mkdir(exist_ok=True,parents=True)
    prefix=f'{mode}-{width}-'
    page=browser.new_page(viewport=dict(width=width,height=height),is_mobile=touch,has_touch=touch,
                          reduced_motion='no-preference')
    page.set_default_timeout(12000)
    TourPage(page,mode,folder)
    errors,visits,cards,photos,origins,returns=[],[],[],{},[],[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(url.rstrip('/')+'/?world='+WORLD,wait_until='domcontentloaded')
    badge=page.locator('#inspect-seed')

    def press(key):
        button=page.locator('#'+key)
        expect(button).to_be_in_viewport()
        if touch:
            button.tap()
        else:
            button.press('Enter')

    def open_view():
        press('inspect-lobby')
        page.wait_for_function("window.arena?.world==='stockholm' && window.visit?.zoom===false && !window.cargo")
        expect(page.locator('#inspect-story')).to_have_text('Load ferry')
        expect(badge).to_be_hidden()
        return page.evaluate('visit')

    def choose(label,step,second=False,save=False):
        name,x,z,phrase=STOPS[step]
        key='inspect-story-other' if second else 'inspect-story'
        expect(page.locator('#'+key)).to_have_text(label)
        if save:
            page.evaluate(INSTANT,key)
            path=folder/(prefix+step+('-1' if reduced else '-2')+'.png')
            card=download(page,WORLD,name,path,trigger=lambda:press(key))
            cards.append(dict(card,index=len(visits),instant=page.evaluate('instant')))
        else:
            press(key)
        expect(badge).to_have_attribute('data-stage',step)
        expect(page.locator('#inspect-frontline')).to_have_text('Return to start')
        screen=page.evaluate(DETAIL)
        pose=screen['pose']
        assert hypot(pose['x']-x,pose['z']-z)<1e-5 and screen['engine']==mode
        assert screen['clue'].startswith(name+' · ') and phrase in screen['clue']
        assert pose['crouch']==(pose['zoom'] and name in ('Winter ferry','Sluice lock','Hand release'))
        assert pose['y']==(.4 if name=='Bow crane' and pose['zoom'] else 0)
        cargo=page.evaluate('cargo')
        if cargo:
            assert cargo['stage']==step and cargo['still']==reduced
            if not reduced and (cargo.get('lower') or cargo.get('reply')):
                page.wait_for_function('ms=>cargo.elapsed>=ms',arg=920 if cargo.get('lower') else 520)
        traces=page.evaluate('traces')
        visits.append(dict(label=label,step=step,screen=screen,cargo=cargo,traces=traces))
        if mode=='webgl' and step=='first' and save:
            page.screenshot(path=folder/f'cue-{width}.jpg',quality=92)
        photo=folder/(prefix+step+'.jpg')
        if not reduced and step in PHOTOS and photo.name not in photos:
            page.screenshot(path=photo,quality=91)
            photos[photo.name]=digest(photo)

    def load(kind,last):
        right=kind=='fir'
        choose('Spruces' if right else 'Sunflowers',kind+('Last' if last else 'Pick'),
               right and not last,save=not last)
        choose('Left frame' if right else 'Right frame',kind+('Full' if last else 'Miss'),not right)
        choose('Right frame' if right else 'Left frame',kind+('Both' if last else 'Set'),right)

    def home():
        press('inspect-frontline')
        page.wait_for_function('o=>!cargo && o.zoom===visit.zoom && visit.x===o.x && visit.z===o.z',arg=origins[-1])
        expect(page.locator('#inspect-story')).to_have_text('Load ferry')
        expect(badge).to_be_hidden()
        returns.append(page.evaluate('visit'))

    press('arda-intro-skip')
    observe(page)
    page.evaluate(OBSERVE)
    page.evaluate(TRACE)
    initial=open_view()
    revision=page.evaluate('arena.mapRevision')
    for reduced in (False,True):
        if reduced:
            page.emulate_media(reduced_motion='reduce')
            press('inspect-magnify')
            page.wait_for_function('visit.zoom')
        origins.append(page.evaluate('visit'))
        for label,step in APPROACH:
            choose(label,step,save=step=='first' and not reduced)
        if reduced:
            press('inspect-magnify')
            page.wait_for_function('!visit.zoom && visit.y===0')
        for kind in ('sun','fir'):
            load(kind,False)
            load('sun' if kind=='fir' else 'fir',True)
            if kind=='sun':
                choose('Unload','first',True)
        choose('Signal crew','done',save=not reduced)
        choose('Replay lights','done',True)
        choose('See nursery','home')
        choose('New cargo' if reduced else 'Check ferry','nursery' if reduced else 'done',not reduced)
        home()
    for label,step in APPROACH:
        choose(label,step)
    choose('Sunflowers','sunPick')
    press('inspect-magnify')
    page.wait_for_function('!visit.zoom && visit.y===0')
    probe=page.evaluate(WALK)
    walk=motion(page,touch)
    walk['probe']=probe
    walk['cargo']=page.evaluate('cargo')
    home()
    for label,step in APPROACH:
        choose(label,step)
    choose('Spruces','firPick',True)
    press('inspect-close')
    reopened=open_view()
    press('inspect-frontline')
    expect(page.locator('#inspect-story')).to_be_hidden()
    expect(page.locator('#inspect-arrival-text')).to_contain_text('Rime Ferry · ')
    press('inspect-machine')
    expect(page.locator('#inspect-arrival-text')).to_contain_text('Sluice lock · ')
    press('inspect-platform')
    expect(page.locator('#inspect-arrival-text')).to_contain_text('Hand release · ')
    page.wait_for_function('!cargo')
    press('inspect-close')
    page.close()
    assert not errors,errors
    return dict(mode=mode,width=width,height=height,touchEmulation=touch,revision=revision,
                initial=initial,origins=origins,visits=visits,walk=walk,cards=cards,photos=photos,
                restored=returns,reopened=reopened,errors=errors)


def record(url,folder):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for mode in MODES:
            for w in WIDTHS:
                row=collect(browser,url,w==320,mode,folder)
                write(folder/f'{mode}-{w}.json',row)
                print(mode,w,len(row['visits']),len(row['cards']),flush=True)


ROUTE=('nursery banks call lock lever deck first sunPick sunMiss sunSet firLast firFull firBoth '
       'first firPick firMiss firSet sunLast sunFull sunBoth done done home').split()
STEPS=ROUTE+['done']+ROUTE+['nursery']+ROUTE[:8]+ROUTE[:7]+['firPick']


def check_trace(step,cargo,traces,reduced):
    if step in ('nursery','banks','call','lock','lever','deck','home'):
        assert not traces and cargo is None
        return
    assert cargo['stage']==step and cargo['still']==reduced and traces
    held=step.endswith(('Pick','Miss','Last','Full'))
    miss=step.endswith(('Miss','Full'))
    lowered=step.endswith(('Set','Both'))
    assert cargo.get('held')==(step[:3] if held else None)
    assert bool(cargo.get('miss'))==miss
    assert cargo.get('lower')==(step[:3] if lowered else None)
    assert bool(cargo.get('reply'))==(step=='done')
    cross=('right' if step.startswith('sun') else 'left') if miss else None
    for t in traces:
        assert t['stage']==step and t['cross']==cross and t['lamps']==3
        if step=='done':
            # Times in the archive round to milliseconds. A sample rounded
            # onto a switching instant can legitimately show either count.
            ms=2000 if reduced else t['ms']
            assert 1+(ms>230)+(ms>460)<=t['green']<=1+(ms>=230)+(ms>=460)
        else:
            assert t['green']==0
    for kind,x in [('sun',.84),('fir',-1.54)]:
        onboard=(step=='done' or step.endswith('Both') or step==kind+'Set'
                 or (step.endswith(('Full','Last')) and not step.startswith(kind)))
        assert bool(cargo.get(kind))==onboard
        for t in traces:
            assert (kind in t['trays'])==(onboard or kind==cargo.get('held'))
            if kind not in t['trays']:
                continue
            centre,height=t['trays'][kind]
            # Check each observed frame against the original crane trajectory.
            # Rounding contributes at most 0.5 ms and 0.05 mm of uncertainty.
            seconds=2 if reduced else max(0,min(2,t['ms']/1000))
            swaying=not reduced and kind in (cargo.get('held'),cargo.get('lower'))
            offset=.047*sin(5.85*seconds)*exp(-3*seconds) if swaying else 0
            progress=min(1,seconds/.88) if kind==cargo.get('lower') else 1
            if kind==cargo.get('held'):
                progress=0
            expected=1.194+.93*(1-progress*progress*(3-2*progress))
            assert abs(centre-x-offset)<=.0002 and abs(height-expected)<=.0009
        if kind==cargo.get('lower'):
            ys=[t['trays'][kind][1] for t in traces]
            assert ys[-1]==1.194
            if not reduced:
                assert ys[0]>2 and any(1.2<y<2.1 for y in ys)
    if step=='done':
        assert {t['green'] for t in traces}==({3} if reduced else {1,2,3})


def check_row(row):
    assert not row['errors'] and row['touchEmulation']==(row['width']==320)
    assert row['initial']==row['origins'][0]==row['reopened']
    assert row['origins'][1]==dict(row['initial'],zoom=True)
    assert row['restored']==row['origins']+[row['origins'][1]]
    assert set(row['photos'])=={f"{row['mode']}-{row['width']}-{step}.jpg" for step in PHOTOS}
    for i,(step,entry) in enumerate(zip(STEPS,row['visits'],strict=True)):
        screen=entry['screen']
        reduced=i>=24
        assert entry['step']==step and screen['engine']==row['mode']
        assert screen['revision']==row['revision'] and screen['reduced']==reduced
        assert screen['pose']['zoom']==(not 31<=i<=47)
        assert screen['readable'] and screen['frame'][3]>=120 and not screen['overflow'][0]
        assert all(b['hit'] for b in screen['buttons'])
        if row['touchEmulation']:
            assert not screen['overflow'][1]
            assert all(min(b['box'][2:])>=44 for b in screen['buttons'])
        if step.endswith(('Pick','Last','Miss','Full')):
            assert [button['name'] for button in screen['buttons']]==['Left frame','Right frame']
        check_trace(step,entry['cargo'],entry['traces'],reduced)
    walk=row['walk']
    start,end=walk['start'],walk['stopped']
    assert walk['cargo']['held']=='sun' and walk['cargo']['stage']=='sunPick'
    assert end==walk['settled'] and end==dict(start,x=end['x'],z=end['z'])
    assert hypot(end['x']-start['x'],end['z']-start['z'])>=1
    assert walk['probe']['clearance']>=2 and abs(walk['probe']['metres']-1)<1e-5
    assert [card['index'] for card in row['cards']]==[6,7,14,20,31,38]
    for card in row['cards']:
        assert card['world']==WORLD and card['caption']=='Bow crane' and card['exactFrame']
        target=row['visits'][card['index']]
        first=card['instant']
        assert first['stage']==target['step']==first['badge']
        assert first['focused']=='inspect-view' and first['trace']==target['traces'][0]
        assert first['pose']['zoom']==target['screen']['pose']['zoom']
        assert [first['pose'][k] for k in ('x','y','z','yaw')]==card['pose']
        assert card['frame']==target['screen']['raw']


def compare(old,new):
    check_row(old)
    check_row(new)
    assert old['revision']!=new['revision']
    for field in ('width','height','mode','origins','restored','reopened'):
        assert old[field]==new[field]
    assert old['walk']['probe']==new['walk']['probe']
    for a,b in zip(old['visits'],new['visits'],strict=True):
        assert a['label']==b['label']
        x,y=a['screen'],b['screen']
        if a['step']=='first':
            assert x['clue']==OLD_CLUE and y['clue']==NEW_CLUE
            x=dict(x,clue=NEW_CLUE)
        assert dict(x,pose=y['pose'],revision=y['revision'])==y
        assert dict(x['pose'],yaw=y['pose']['yaw'])==y['pose']
        assert abs(x['pose']['yaw']-y['pose']['yaw'])<1e-10
        if a['cargo']:
            assert dict(a['cargo'],elapsed=b['cargo']['elapsed'])==b['cargo']
    for a,b in zip(old['cards'],new['cards'],strict=True):
        assert a['file']==b['file'] and a['frame']==b['frame']
    return dict(width=new['width'],mode=new['mode'],visits=len(STEPS),returns=3,restored=True,
                postcards=len(new['cards']),immediate=len(new['cards']),walks=1,
                retries=sum(step.endswith(('Miss','Full')) for step in STEPS),
                unloading=2,signals=STEPS.count('done'),deliveries=sum(step.endswith('Both') for step in STEPS),
                photos=len(new['photos'])+len(new['cards']))


def archive(source=None):
    path=ROOT/'tour.json'
    if source:
        ROOT.mkdir(exist_ok=True,parents=True)
        builds={stage:[read(source/stage/f'{mode}-{width}.json') for mode in MODES for width in WIDTHS]
                for stage in STAGES}
    else:
        builds=read(path)['builds']
    photos,changes,matches={},{},[]
    for stage,rows in builds.items():
        assert len(rows)==4 and len({row['revision'] for row in rows})==1
        for row in rows:
            images={**row['photos'],**{card['file']:card['sha256'] for card in row['cards']}}
            for name,sha in images.items():
                target=ROOT/(stage+'-'+name)
                if source:
                    copyfile(source/stage/name,target)
                assert digest(target)==sha
                photos.setdefault(name,{})[stage]=sha
    for a,b in zip(builds['before'],builds['after'],strict=True):
        matches.append(compare(a,b))
        for card in a['cards']:
            name=card['file']
            changes[name]=pixels([ROOT/(stage+'-'+name) for stage in STAGES],card['frame'])
            assert changes[name]['strong']>0
    assert len(photos)==48 and len(changes)==24
    cues={}
    for width in WIDTHS:
        for stage in STAGES:
            key=f'{stage}-cue-{width}.jpg'
            if source:
                copyfile(source/stage/f'cue-{width}.jpg',ROOT/key)
            cues[key]=digest(ROOT/key)
    report=dict(builds=builds,matches=matches,photos=photos,differences=changes,cues=cues)
    if source:
        write(path,report)
    assert read(path)==report
    print(sum(m['visits'] for m in matches),'paired stops,',len(photos),'photo pairs,',
          len(changes),'first-frame postcard pairs.')


def live(url,touch,folder):
    from playwright.sync_api import sync_playwright
    folder=Path(folder)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        row=collect(browser,url,touch,'webgl',folder)
    write(folder/'tour.json',row)
    builds=read(ROOT/'tour.json')['builds']
    index=0 if touch else 1
    assert row['revision']==builds['after'][index]['revision']
    match=compare(builds['before'][index],row)
    return dict(match,input='touch' if touch else 'keyboard',revision=row['revision'],browserErrors=row['errors'])


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=(*STAGES,'seal','verify','live'))
    parser.add_argument('--folder',type=Path,default=SCRATCH)
    parser.add_argument('--url',default='http://127.0.0.1:5081')
    args=parser.parse_args()
    if args.action in STAGES:
        record(args.url,args.folder/args.action)
    elif args.action=='live':
        for touch in (True,False):
            print(live(args.url,touch,args.folder/('touch' if touch else 'keyboard')))
    else:
        archive(args.folder if args.action=='seal' else None)
