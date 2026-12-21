"""Test actual lobby preferences, account returns and room joins on an extracted ARDA game."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0,str(Path(__file__).resolve().parent))
from playwright.sync_api import sync_playwright, expect
import verify_web_package as package
from frontline_load_check import register

MODES=['casual','ranked','zone-control','relay-run','gun-game']
NAMES=['Casual Team PvP','Ranked 5v5','Zone Control','Relay Run','Gun Game']
SIZES=['1','2','3','5','8']
WATCH="""()=>{
  window.WebSocket=class extends WebSocket{
    constructor(...args){
      super(...args);
      this.addEventListener('message',e=>{
        const data=JSON.parse(e.data);
        if(data.type==='welcome')window.side=data.team;
        if(data.type==='state' && data.roomConfig){
          const {mode,teamSize,world}=data.roomConfig;
          window.scene={mode,teamSize,world,phase:data.phase,active:data.activeCount};
        }
      });
    }
  };
}"""


def lobby(p):
    if p.locator('#arda-intro-skip').is_visible():
        p.locator('#arda-intro-skip').click()
    p.wait_for_function("""document.querySelector('#world')?.value &&
        document.querySelector('#arda-mode-options input:checked') &&
        !document.querySelector('#panorama-gear').textContent.includes('Loading finish')""")
    assert p.evaluate("document.documentElement.scrollWidth <= innerWidth")


def activate(loc,touch):
    if touch:
        loc.tap()
    else:
        loc.press('Enter')


def menu(p,touch,opened=True):
    if p.locator('#panorama-mode-menu').evaluate('el=>el.open')!=opened:
        activate(p.locator('#panorama-mode-menu summary'),touch)


def choose(p,touch,mode):
    menu(p,touch)
    radio=p.locator(f'#game-mode input[value="{mode}"]')
    if touch:
        p.locator('#mode-name-'+mode).tap()
    else:
        group=p.locator('#game-mode input')
        for _ in range(len(MODES)):
            current=p.locator('#game-mode input:checked')
            if current.input_value()==mode:
                break
            current.press('ArrowDown')
        assert group.count()==len(MODES)
    expect(radio).to_be_checked()
    expect(p.locator('#fare-mode')).to_have_text(NAMES[MODES.index(mode)])
    assert p.locator('#team-size').is_disabled()==(mode=='ranked')
    assert p.evaluate("document.documentElement.scrollWidth <= innerWidth")


def values(p):
    return p.evaluate("""()=>{
      const val=s=>document.querySelector(s).value;
      const text=s=>document.querySelector(s).textContent;
      return {mode:val('#game-mode input:checked'),world:val('#world'),size:val('#team-size'),
        fare:text('#fare-size'),archive:document.querySelector('#world-archive').ariaExpanded};
    }""")


def shot(p,out,label):
    p.locator('#rail-ticket').scroll_into_view_if_needed()
    p.wait_for_timeout(180)
    path=out/(label+'.jpg')
    p.screenshot(path=path,quality=88)
    return sha256(path.read_bytes()).hexdigest()


def preferences(browser,url,out,width,height,touch,reference):
    errors=[]
    p=browser.new_page(viewport=dict(width=width,height=height),has_touch=touch,is_mobile=touch)
    p.set_default_timeout(8500)
    p.on('pageerror',lambda e:errors.append(str(e)))
    p.goto(url,wait_until="domcontentloaded")
    lobby(p)
    prefix=str(width)
    photos={'entry':shot(p,out,prefix+'-entry')}
    gear=p.locator('#panorama-gear').inner_text()
    if touch and not reference:
        for selector in ['#player-name','#room-code','#team-size','#world','#lobby-signin','#world-archive']:
            assert p.locator(selector).bounding_box()['height']>=44,selector
    if not reference:
        assert 'Base finish' in gear,gear
    p.locator('#player-name').fill('Willow')
    prefs={}
    for i,mode in enumerate(MODES):
        choose(p,touch,'casual')
        menu(p,touch,False)
        # Native select popups are owned by the browser. Select the option with
        # Playwright and verify the app's change handler and submitted value.
        p.locator('#world').select_option('tokyo')
        p.locator('#team-size').select_option(SIZES[i])
        if p.locator('#world-archive').get_attribute('aria-expanded')!='true':
            activate(p.locator('#world-archive'),touch)
        assert p.locator('#world option').count()==24
        preferred=values(p)
        choose(p,touch,mode)
        visible=values(p)
        assert visible['size']==('5' if mode=='ranked' else SIZES[i])
        assert visible['world']==('opal-viaduct' if mode in ['zone-control','relay-run'] else 'tokyo')
        expected={'zone-control':['opal-viaduct','cinder-library'],'relay-run':['opal-viaduct']}
        if mode in expected:
            assert p.locator('#world option').evaluate_all('opts=>opts.map(o=>o.value)')==expected[mode]
        if touch and not reference:
            assert p.locator('.arda-mode label').evaluate_all('nodes=>nodes.every(n=>n.offsetHeight>=44)')
        if mode=='ranked':
            photos['ranked']=shot(p,out,prefix+'-ranked')
        activate(p.locator('#join' if i%2==0 else '#lobby-signin'),touch)
        p.locator('#back-to-game').wait_for(state='visible')
        activate(p.locator('#back-to-game'),touch)
        p.locator('#join').wait_for(state='visible')
        lobby(p)
        assert p.locator('#player-name').input_value()=='Willow'
        restored=values(p)
        assert all(visible[k]==restored[k] for k in ('size','mode','world','fare'))
        choose(p,touch,'casual')
        menu(p,touch,False)
        recovered=values(p)
        if mode=='ranked':
            photos['size']=shot(p,out,prefix+'-size')
        if mode=='relay-run':
            photos['world']=shot(p,out,prefix+'-world')
        if not reference:
            assert preferred==recovered,(mode,preferred,recovered)
        prefs[mode]=dict(preferred=preferred,visible=visible,restored=restored,recovered=recovered)
    assert not errors,errors
    p.close()
    return dict(touch=touch,height=height,gear=gear,pictures=photos,modes=prefs)

def member(browser,url,errors,touch):
    size=dict(width=390,height=844) if touch else dict(width=1280,height=800)
    p=browser.new_page(viewport=size,is_mobile=touch,has_touch=touch)
    p.on('pageerror',lambda e:errors.append(str(e)))
    p.set_default_timeout(9500)
    p.add_init_script('('+WATCH+')()')
    register(p,url)
    return p


def host_return(browser,url,room,mode,host_world):
    # A typed room overlays the host's setup. That overlay must survive an
    # account round trip without replacing the visitor's personal setup.
    p=browser.new_page(viewport=dict(width=390,height=844),is_mobile=True,has_touch=True)
    p.set_default_timeout(8500)
    p.goto(url,wait_until='domcontentloaded')
    lobby(p)
    p.locator('#team-size').select_option('8')
    p.locator('#world').select_option('gyumri')
    choose(p,True,'gun-game')
    menu(p,True,False)
    initial=values(p)
    code=p.locator('#room-code')
    code.fill(room)
    expect(p.locator('#arda-room-settings')).to_be_hidden()
    p.locator('#lobby-signin').tap()
    p.locator('#back-to-game').tap()
    p.locator('#join').wait_for(state='visible')
    lobby(p)
    expect(p.locator('#arda-room-settings')).to_be_hidden()
    expect(p.locator('#fare-mode')).to_have_text(NAMES[MODES.index(mode)])
    assert values(p)['world']==host_world
    code.fill('')
    expect(p.locator('#arda-room-settings')).to_be_visible()
    assert initial==values(p)
    p.close()
    return initial


def matches(browser,url):
    errors=[]
    tabs=[member(browser,url,errors,touch) for touch in [False,True]]
    rooms={}
    for i,mode in enumerate(['casual','zone-control','relay-run','gun-game','ranked']):
        room='FIRST-'+str(i)
        targetSize=5 if mode=='ranked' else 1
        expectedWorld='opal-viaduct' if mode in ['zone-control','relay-run'] else 'tokyo'
        for index in range(2):
            touch=bool((i+index)%2)
            p=tabs[int(touch)]
            p.bring_to_front()
            p.goto(url+'/?world=tokyo',wait_until='domcontentloaded')
            lobby(p)
            p.locator('#player-name').fill('Copper' if index else 'Willow')
            p.locator('#team-size').select_option('3' if index else '1')
            choose(p,touch,'relay-run' if index else mode)
            menu(p,touch,False)
            personal=values(p)
            code=p.locator('#room-code')
            code.fill(room)
            if index:
                # Host choices must be shown, but clearing the code recovers the guest's choices.
                expect(p.locator('#arda-room-settings')).to_be_hidden()
                expect(p.locator('#panorama-mode-menu')).to_be_hidden()
                expect(p.locator('#fare-mode')).to_have_text(NAMES[MODES.index(mode)])
                assert values(p)['world']==expectedWorld
                code.fill('')
                expect(p.locator('#arda-room-settings')).to_be_visible()
                assert values(p)==personal
                code.fill(room)
                expect(p.locator('#arda-room-settings')).to_be_hidden()
            activate(p.locator('#join'),touch)
            p.wait_for_function('m=>window.scene?.mode===m',arg=mode)
            print(mode,'guest' if index else 'host',p.evaluate('scene'),flush=True)
            if not index and mode=='zone-control':
                guest=host_return(browser,url,room,mode,expectedWorld)
        seats=[]
        if mode=='ranked':
            # The other eight verified accounts use the normal session and game socket.
            for n in range(8):
                p=member(browser,url,errors,False)
                p.goto(url+'/health')
                p.evaluate("""async ([room,n])=>{
                  const {ensurePlayerProfile}=await import('/player-profile.js');
                  await ensurePlayerProfile();
                  window.seat=new WebSocket('ws://'+location.host+'/ws/'+room+'?name=Bench'+n+
                    '&world=tokyo&gameMode=ranked&size=5&modelId=fitter&accessMode=open');
                }""",[room,n])
                p.wait_for_function("window.scene?.mode==='ranked'")
                seats.append(p)
        for p in tabs+seats:
            p.wait_for_function("window.scene?.phase==='playing'")
        observed=[p.evaluate('scene') for p in tabs+seats]
        sides=[p.evaluate('side') for p in tabs+seats]
        assert sides.count('cyan')==sides.count('amber')==targetSize
        expected=dict(mode=mode,teamSize=targetSize,world=expectedWorld,phase='playing',active=targetSize*2)
        assert all(row==expected for row in observed),observed
        rooms[mode]=dict(expected,host='touch' if i%2 else 'keyboard',teams=sides)
        if mode=='zone-control':
            rooms[mode]['guestRecovered']=guest
        for p in seats:
            p.close()
        for k,p in enumerate(tabs):
            p.bring_to_front()
            activate(p.locator('#leave'),bool(k))
            expect(p.locator('#join')).to_be_visible()
    for p in tabs:
        p.close()
    assert not errors,errors
    return rooms


def run(app,out,reference):
    out.mkdir(parents=True,exist_ok=False)
    with TemporaryDirectory() as tmp:
        work=Path(tmp)
        with package.local_game(work,app,package.environment(work)) as conn, sync_playwright() as pw:
            url='http://127.0.0.1:'+str(conn.port)
            with pw.chromium.launch(channel="chrome",args=['--mute-audio']) as browser:
                report=dict(chrome=browser.version,reference=reference,devices={})
                for w,h,touch in [(1280,800,False),(390,844,True),(320,640,True)]:
                    report['devices'][str(w)]=preferences(browser,url,out,w,h,touch,reference)
                    print('Account returns',w,flush=True)
                if not reference:
                    report['rooms']=matches(browser,url)
        (out/'results.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('game',type=Path,help='Local extracted player folder')
    parser.add_argument('out',type=Path)
    parser.add_argument('--reference',action='store_true')
    args=parser.parse_args()
    package.require(__debug__,'Enable assertions')
    run(args.game.resolve(),args.out,args.reference)
