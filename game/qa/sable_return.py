"""Hold sprint, fire and a second-finger action across a respawn and a seat return."""
from argparse import ArgumentParser
import json
from pathlib import Path
import re
from secrets import token_hex
from tempfile import TemporaryDirectory

from playwright.sync_api import expect, sync_playwright

from carryover_scope import OBSERVE
from deckview_rotate import INPUT, PAIR, SEAT, WATCH, digest, register, skip, wait
from lastseat_browser import DEFAULT, SETTINGS
from lockback_round import SAMPLE
from roundtrip_series import center, focus
from sidestep_motion import Fingers, point
from verify_web_package import environment, local_game, require
from sable_check import verify_return

WORLD='depot'

# The closed socket keeps its seat. Observe outgoing input without keeping
# room details, account IDs or proofs and without synthesizing game commands.
TRACK="""()=>{
  window.audit=qa;
  const real=WebSocket.prototype.send;
  WebSocket.prototype.send=function(raw){
    qa.socket=this;
    const m=JSON.parse(raw),w=qa.trial;
    if(w&&(qa.me.spawnSequence!==w.spawn||qa.welcomes!==w.welcomes)){
      if(m.type==='input'){
        if(m.crouch||m.sprint||m.strafe||m.forward)w.messages.push(m.crouch?'crouch':'move');
      }else if(['jump','pulse','reload','ping'].includes(m.type))w.messages.push(m.type);
    }
    return real.call(this,raw);
  };
  for(const type of ['pointerdown','pointerup','pointercancel']){
    addEventListener(type,e=>{
      const w=qa.trial;
      if(w&&e.pointerType==='touch'&&e.isTrusted)
        w.touches.push([type,e.target.closest('button,#touch-stick')?.id||'other',e.isPrimary,
                        qa.me.spawnSequence!==w.spawn||qa.welcomes!==w.welcomes]);
    },true)
  }
}"""


# Forward original data once in wire order with a controlled inbound delay.
# Only the actor opts into latency. Neither game commands nor server clocks change.
LAG="""()=>{
  window.WebSocket=class extends WebSocket{
    constructor(...args){
      super(...args);
      this.addEventListener('message',e=>{
        if(!e.isTrusted||!window.qaLag)return;
        e.stopImmediatePropagation();
        const delayed=new MessageEvent('message',{data:e.data,origin:e.origin});
        setTimeout(()=>this.dispatchEvent(delayed),window.qaLag);
      })
    }
  };
}"""


def join(browser,url,room,name,errors,size):
    page=browser.new_page(viewport=dict(width=size[0],height=size[1]),is_mobile=True,has_touch=True)
    page.set_default_timeout(10500)
    page.on('pageerror',lambda _:errors.append('script'))
    page.on('response',lambda r:errors.append('server') if r.status>=500 else None)
    register(page,url)
    page.add_init_script(f'({LAG})();({WATCH})(false);({INPUT})();({TRACK})()')
    page.goto(url+'/?world='+WORLD,wait_until='domcontentloaded')
    skip(page)
    expect(page.locator('#world')).to_have_value(WORLD)
    page.locator('#player-name').fill(name)
    # Lookup of an existing room hides the guest's size control.
    page.locator('#team-size').select_option('1')
    page.locator('#room-code').fill(room)
    page.locator('#join').tap()
    if name=='Cloud':
        expect(page.locator('#inspect-waiting')).to_be_visible()
    return page


def exercise(browser,url,out,record,team,delay):
    errors=[]
    size=(568,320) if team=='amber' else (320,568)
    room='SR-'+token_hex(4)
    pages=[join(browser,url,room,n,errors,size) for n in ('Cloud','Copper')]
    for p in pages:
        wait(p,PAIR+'&&qa.me.weaponReady')
        assert p.evaluate('qa.first.revision')==record['worlds'][WORLD]
    actor,peer=pages if team=='cyan' else pages[::-1]
    assert actor.evaluate('qa.me.team')==team
    spawn_position=actor.evaluate('[qa.me.x,qa.me.y,qa.me.z]')
    actor.evaluate(OBSERVE)
    images={}
    rows=[]
    hand=Fingers(actor)

    def snap(tag):
        file=out/f'{team}-{tag}.png'
        actor.screenshot(path=file,mask=[actor.locator('#room-display')],mask_color='#303e49')
        images[file.name]=digest(file)

    def trigger():
        wait(peer,'qa.me.weaponReady')
        peer.keyboard.press('Space')
        peer.wait_for_timeout(290)

    def check(kind):
        actor.evaluate('qa.trial=null')
        if kind=='respawn':
            center(actor)
            center(peer)
            focus(peer)
            peer.keyboard.down('c')
            wait(peer,'qa.me.crouching')
            for i in range(2):
                trigger()
            wait(actor,'qa.me.hp===50')
            print(team,'primed',actor.evaluate('[qa.me.hp,qa.me.armor]'),flush=True)
        focus(actor)
        wait(actor,'qa.me.weaponReady&&!qa.pressed.size')
        prior=actor.evaluate(SEAT)
        other=peer.evaluate(SEAT)
        seq=actor.evaluate('qa.me.pulseSequence')
        spawn=actor.evaluate('qa.me.spawnSequence')
        actor.evaluate('qa.trial={spawn:qa.me.spawnSequence,welcomes:qa.welcomes,messages:[],touches:[]}')
        actor.evaluate('n=>window.qaLag=n',delay)
        hand.stick(.96)
        wait(peer if delay else actor,'qa.peer.sprinting' if delay else 'qa.me.sprinting')
        x,y,_=point(actor,'touch-crouch')
        hand.event('Start',2,x,y)
        fx,fy,_=point(actor,'use-device')
        hand.event('Start',3,fx,fy)
        if not delay:
            wait(actor,f'qa.me.pulseSequence>{seq}&&qa.me.sprinting')
        wait(peer,f'qa.peer.pulseSequence>{seq}&&qa.peer.sprinting')
        before=actor.evaluate(SAMPLE)
        assert before['held']==3 and (delay or before['running'])
        peer_held=peer.evaluate('({running:qa.peer.sprinting,ammo:qa.ammo(qa.peer)})')
        if kind=='respawn':
            peer.keyboard.press('Space')
            wait(actor,f'qa.me.spawnSequence>{spawn}',3000)
            wait(peer,f'qa.peer.spawnSequence>{spawn}')
            peer.keyboard.up('c')
        else:
            snap('held')
            actor.evaluate('qa.socket.close(1000)')
            wait(peer,'qa.state.heldCount===1&&qa.state.activeCount===1')
            actor.locator('#reconnect-game').press('Enter')
            wait(actor,PAIR+'&&qa.welcomes===2&&qa.welcome.returned')
            wait(peer,PAIR)
        actor.wait_for_timeout(235)
        after=actor.evaluate(SEAT)
        assert prior[:-1]==after[:-1] and peer.evaluate(SEAT)==other
        assert (prior[-1]!=after[-1])==(kind=='return')
        clear=actor.evaluate(SAMPLE)
        print(team,kind,'held across',clear['held'],clear['ammo'],clear['where'],flush=True)
        offset=[p.evaluate('qa.cues.length') for p in (actor,peer)]
        actor.wait_for_timeout(540)
        guard=actor.evaluate(SAMPLE)
        snap(kind+'-held')
        hand.event('End',3,fx,fy)
        hand.event('End',2,x,y)
        hand.event('End')
        wait(actor,'!qa.pressed.size')
        actor.wait_for_timeout(350)
        end=actor.evaluate(SAMPLE)
        snap(kind+'-released')
        audit=actor.evaluate('()=>({touches:qa.trial.touches,messages:qa.trial.messages})')
        quiet=[p.evaluate('n=>qa.cues.slice(n)',n) for p,n in zip((actor,peer),offset)]
        print(team,kind,'end',end['ammo'],end['where'],end['low'],quiet,audit,flush=True)
        assert end['ammo']==peer.evaluate('qa.ammo(qa.peer)')
        peer_position=peer.evaluate('[qa.peer.x,qa.peer.y,qa.peer.z]')
        assert peer_position==end['where']
        wait(actor,'qa.me.weaponReady')
        actor.locator('#use-device').tap()
        wait(actor,f"qa.me.pulseSequence==={end['ammo'][2]+1}")
        wait(peer,f"qa.peer.pulseSequence==={end['ammo'][2]+1}")
        actor.wait_for_timeout(310)
        shot=actor.evaluate('qa.ammo(qa.me)')
        assert shot==peer.evaluate('qa.ammo(qa.peer)')
        rows.append(dict(kind=kind,before=before,clear=clear,guard=guard,released=end,quiet=quiet,
                         freshAmmo=shot,spawn=spawn_position,peerHeld=peer_held,peerPosition=peer_position,sameSeats=True,sameRound=True,rotated=prior[-1]!=after[-1],**audit))
    check('respawn')
    if not delay:
        check('return')
    assert not errors and actor.evaluate(SETTINGS)==peer.evaluate(SETTINGS)==DEFAULT
    for p in pages:
        p.context.close()
    return dict(team=team,viewport=size,rows=rows,images=images)


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('game',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--receipt',required=True,type=Path)
    parser.add_argument('--reference',action='store_true')
    parser.add_argument('--delay-ms',type=int,choices=(0,295),default=0)
    args=parser.parse_args()
    game,out=args.game.resolve(),args.out.resolve()
    require(__debug__ and not out.is_relative_to(game),'Use assertions and a separate output folder')
    record=json.loads(args.receipt.read_bytes())
    assert digest(game/'SHA256SUMS')==record['inventorySha256']
    assert digest(game/'PrismYard.Server.dll')==record['serverSha256']
    for line in (game/'SHA256SUMS').read_text('utf8').splitlines():
        expected,name=line.split('  ',1)
        assert (game/name).resolve().is_relative_to(game) and digest(game/name)==expected
    out.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=out) as tmp,sync_playwright() as pw:
        work=Path(tmp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(
                channel='chrome',args=['--mute-audio','--disable-background-networking']) as browser:
            url=f'http://127.0.0.1:{server.port}'
            trials=[exercise(browser,url,out,record,team,args.delay_ms) for team in ('amber','cyan')]
            report=dict(commit=record['commit'],archiveSha256=record['sha256'],
                        chrome=browser.version,reference=args.reference,
                        world=WORLD,teams=trials,sound=DEFAULT,delayMs=args.delay_ms)
    verify_return(report)
    raw=json.dumps(report,indent=2)+'\n'
    assert not re.search(r'https?://|@|returnProof|profileId|127[.]0[.]0[.]1|password|localhost|SR-[0-9a-f]{8}',raw,re.I)
    (out/'summary.json').write_text(raw,encoding='utf8')


if __name__=='__main__':
    main()
