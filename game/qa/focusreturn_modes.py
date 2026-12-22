"""Observe held Fire across tab switches and seat returns in all five lobby modes."""
from argparse import ArgumentParser
import json
from pathlib import Path
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0,str(Path(__file__).resolve().parent))
from changeover_tabs import EQUIP,FINISH,STARTER,picture
from coldframe_respawn import PHOTO
from lastseat_browser import DEFAULT,SETTINGS
from roundtrip_series import TEAMS,digest,focus
from safestop_audio import settings
from transit_return import CHOICES
from verify_web_package import local_game,environment,hashes

MODES=['casual','zone-control','relay-run','gun-game','ranked']
WATCH="""()=>{
 const notes=window.notes={clicks:0,inputs:[],presses:[],returns:[],active:false,blur:0};
 const observe=event=>{
   if(!event.isTrusted||!notes.active)return;
   if(event.type==='blur'){notes.blur++;return}
   if(event.target.id!=='reconnect-game')return;
   if(event.type==='click')notes.clicks++;
   else if(event.code==='Space')notes.presses.push(event.repeat);
 };
 for(const type of ['click','keydown','blur'])addEventListener(type,observe,type!=='blur');
 window.WebSocket=class extends WebSocket{
   constructor(...args){
     super(...args);
     this.addEventListener('message',event=>{
       const data=JSON.parse(event.data);
       if(data.type==='welcome'){
         window.ws=this;
         window.seat=data.id;
         notes.returns.push(!!data.returned);
       }
       if(data.type==='state'&&this===window.ws){
         window.state=data;
         window.me=data.players.find(p=>p.id===seat);
       }
     });
   }
   send(raw){
     const m=JSON.parse(raw);
     if(notes.active && (m.type==='pulse'||(m.type==='input'&&(m.forward||m.strafe||m.sprint||m.crouch))))
       notes.inputs.push(m.type);
     super.send(raw);
   }
 };
}"""
SNAP="""id=>{
 const p=state.players.find(p=>p.id===id);
 return [p.activeSlot,p.activeSkinId,p.pulseSequence,p.longAmmo.loaded,p.longAmmo.reserve,
         p.sprinting,Math.round(p.x*1000),Math.round(p.z*1000)];
}"""
READY="""n=>window.me?.weaponReady && state.phase==='playing' && state.activeCount===n &&
          !state.heldCount && state.players.every(p=>!p.isBot)"""
IDENTITY='[state.matchId,state.roundId,me.id,me.team,state.mapRevision]'


def seat(browser,url,errors):
    from frontline_load_check import register
    p=browser.new_context(viewport=dict(width=1200,height=780)).new_page()
    p.set_default_timeout(14000)
    p.on('pageerror',lambda _:errors.append('script'))
    p.add_init_script('('+WATCH+')()')
    register(p,url)
    return p


def enter(browser,url,mode,errors):
    from frontdoor_lobby import choose,menu,lobby
    code='FR-'+token_hex(4).upper()
    tabs=[]
    for i,alias in enumerate(('Copper','Willow')):
        p=seat(browser,url,errors)
        p.evaluate(EQUIP,[[19,STARTER]])
        p.goto(url+'/?world=tokyo',wait_until='domcontentloaded')
        lobby(p)
        assert p.evaluate(SETTINGS)==DEFAULT
        gain,_,bed,steps=CHOICES[i]
        settings(p,bed,steps,gain=gain)
        p.locator('[data-pane="play"]').click()
        p.locator('#player-name').fill(alias)
        if not i:
            p.locator('#team-size').select_option('1')
            choose(p,False,mode)
            menu(p,False,False)
        p.locator('#room-code').fill(code)
        if i:
            p.locator('#arda-room-settings').wait_for(state='hidden')
        p.locator('#join').click()
        p.wait_for_function('mode=>window.state?.roomConfig.mode===mode',arg=mode)
        tabs.append(p)
    if mode=='ranked':
        # Two browser clients play through the lobby. Eight authenticated
        # clients fill the remaining ranked seats without rendering the match.
        for i in range(8):
            p=seat(browser,url,errors)
            p.goto(url+'/health')
            p.evaluate("""async ([code,i])=>{
              const {ensurePlayerProfile}=await import('/player-profile.js');
              await ensurePlayerProfile();
              window.bench=new WebSocket('ws://'+location.host+'/ws/'+code+'?name=Bench'+i+
                '&world=tokyo&gameMode=ranked&size=5&modelId=fitter&accessMode=open');
            }""",[code,i])
            p.wait_for_function("window.state?.roomConfig.mode==='ranked'")
            tabs.append(p)
    for p in tabs:
        p.wait_for_function(READY,arg=len(tabs))
    assert [p.evaluate('me.team') for p in tabs[:2]]==list(TEAMS)
    assert all(sum(p.evaluate('me.team')==team for p in tabs)==len(tabs)//2 for team in TEAMS)
    return tabs


def exercise(actor,peer,mode,n,out):
    focus(actor)
    identity=actor.evaluate(IDENTITY)
    seat_id,team=identity[2:4]
    keys=actor.keyboard
    print(mode,team,flush=True)
    actor.wait_for_function(READY,arg=n)
    assert actor.evaluate(FINISH,STARTER)
    before=actor.evaluate(SNAP,seat_id)
    assert before[:6]==[19,STARTER,0,12,24,False],before[:6]
    images={}
    def snap(stage):
        name=mode+'-'+team+'-'+stage+'.webp'
        images[name]=picture(out,name,actor.evaluate(PHOTO))
    snap('before')
    # Real Chromium focus transition. The browser sends trusted keyboard
    # repeats after switching back while the same controls are still down.
    cdp=actor.context.new_cdp_session(actor)
    cdp.send('Emulation.setFocusEmulationEnabled',{'enabled':False})
    away=actor.context.new_page(background=True)
    focus(actor)
    actor.evaluate('notes.active=true')
    keys.down('Shift')
    keys.down('d')
    actor.wait_for_function('me.sprinting')
    keys.down('Space')
    actor.wait_for_function('me.pulseSequence>=1',polling=5)
    away.bring_to_front()
    away.wait_for_timeout(350)
    actor.bring_to_front()
    actor.wait_for_function("document.hasFocus()&&document.activeElement.id==='resume'&&notes.blur>0")
    actor.wait_for_function('!me.sprinting&&me.weaponReady')
    keys.down('Space')
    assert actor.evaluate("document.activeElement.id==='resume'")
    keys.press('Enter')
    actor.wait_for_function("document.activeElement.id==='arena-view'")
    actor.evaluate('notes.inputs=[]')
    keys.down('d')
    keys.down('Space')
    actor.wait_for_timeout(270)
    assert actor.evaluate('notes.inputs.length===0')
    parked=actor.evaluate(SNAP,seat_id)
    actor.evaluate('ws.close()')
    actor.wait_for_function("document.activeElement.id==='reconnect-game'")
    peer.wait_for_function("n=>state.activeCount===n-1&&state.heldCount===1",arg=n)
    keys.down('Space')
    keys.up('Space')
    keys.up('d')
    keys.up('Shift')
    # The old build activated Return on keyup. Wait for the browser's default
    # action, then use a new press only if the seat is still reserved.
    actor.wait_for_timeout(260)
    clicks=actor.evaluate('notes.clicks')
    if not clicks:
        assert actor.evaluate("document.activeElement.id==='reconnect-game'")
        assert peer.evaluate('[state.activeCount,state.heldCount]')==[n-1,1]
        keys.press('Space')
    actor.wait_for_function('notes.returns.length===2')
    for p in (actor,peer):
        p.wait_for_function(READY,arg=n)
    away.close()
    cdp.detach()
    focus(actor)
    actor.wait_for_timeout(350)
    assert actor.evaluate(IDENTITY)==identity
    assert actor.evaluate(FINISH,STARTER)
    assert actor.evaluate(SNAP,seat_id)==peer.evaluate(SNAP,seat_id)==parked
    notes=actor.evaluate('notes')
    assert notes['inputs']==[]
    keys.down('a')
    actor.wait_for_function('([x,z])=>Math.hypot(me.x*1000-x,me.z*1000-z)>30',arg=parked[-2:])
    keys.up('a')
    keys.press('Space')
    actor.wait_for_function('s=>me.pulseSequence>s&&me.weaponReady',arg=parked[2])
    peer.wait_for_function('([id,s])=>state.players.find(p=>p.id===id)?.pulseSequence===s+1',arg=[seat_id,parked[2]])
    actor.wait_for_timeout(180)
    snap('after')
    after=actor.evaluate(SNAP,seat_id)
    assert after==peer.evaluate(SNAP,seat_id)
    actor.evaluate('notes.active=false')
    return dict(mode=mode,team=team,players=n,world=actor.evaluate('state.roomConfig.world'),revision=identity[4],
                before=before,parked=parked,after=after,identity=True,finish=True,settings=actor.evaluate(SETTINGS),
                repeatedClicks=clicks,events=notes,images=images)

def verify(data,out,receipt,client,reference):
    mode=data['mode']
    assert mode in MODES and data['reference'] is reference
    assert data['inventory']==receipt['inventorySha256'] and data['client']==client
    assert [r['team'] for r in data['rows']]==list(TEAMS)
    world='opal-viaduct' if mode in ('zone-control','relay-run') else 'tokyo'
    for i,r in enumerate(data['rows']):
        assert r['mode']==mode and r['players']==(10 if mode=='ranked' else 2)
        assert r['world']==world and r['revision']==receipt['worlds'][world]
        assert r['finish'] and r['identity'] and r['settings']==CHOICES[i]
        assert r['events']==dict(clicks=1,inputs=[],presses=[True] if reference else [True,False],
                                 returns=[False,True],active=True,blur=1)
        assert r['repeatedClicks']==int(reference)
        before,parked,after=r['before'],r['parked'],r['after']
        assert before[:6]==[19,STARTER,0,12,24,False]
        assert parked[:6]==[19,STARTER,1,11,24,False] and parked[-2:]!=before[-2:]
        assert after[:6]==[19,STARTER,2,10,24,False] and after[-2:]!=parked[-2:]
        assert set(r['images'])=={f'{mode}-{TEAMS[i]}-{stage}.webp' for stage in ('before','after')}
        for name,stamp in r['images'].items():
            assert (out/name).read_bytes()[8:12]==b'WEBP' and digest(out/name)==stamp
    return sum(row['repeatedClicks'] for row in data['rows'])


def play(game,out,mode,reference):
    from playwright.sync_api import sync_playwright
    out.mkdir(parents=True,exist_ok=False)
    with TemporaryDirectory() as tmp,sync_playwright() as pw:
        work=Path(tmp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(
                channel='chrome',args=['--mute-audio','--disable-background-networking']) as browser:
            errors=[]
            tabs=enter(browser,f'http://127.0.0.1:{server.port}',mode,errors)
            rows=[exercise(tabs[i],tabs[1-i],mode,len(tabs),out) for i in range(2)]
            assert not errors
            result=dict(chrome=browser.version,mode=mode,reference=reference,rows=rows,
                        inventory=digest(game/'SHA256SUMS'),client=digest(game/'wwwroot/client.js'))
            (out/'summary.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
            return result


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('game',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--reference',action='store_true')
    parser.add_argument('--mode',choices=MODES)
    args=parser.parse_args()
    if not __debug__ or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and choose a new folder outside the extracted game.')
    game=args.game.resolve()
    initial=hashes(game)
    for mode in ([args.mode] if args.mode else MODES):
        play(game,args.out/mode,mode,args.reference)
        assert hashes(game)==initial
