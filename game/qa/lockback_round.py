"""Hold real Chrome touch inputs across a host's new-round command on both teams."""
from argparse import ArgumentParser
import json
from pathlib import Path
import re
from secrets import token_hex
from tempfile import TemporaryDirectory

from playwright.sync_api import expect, sync_playwright

from carryover_scope import OBSERVE
from lockback_check import verify_round
from deckview_rotate import PAIR, SEAT, WORLD, digest, join, wait
from lastseat_browser import DEFAULT, SETTINGS
from sidestep_motion import Fingers, point
from verify_web_package import environment, local_game, require

# Store no identity, command text, room code, or authentication material.
# Track native edges and the client's actual messages after the round changes.
TRACK="""()=>{
  const q=qa;
  q.roundCase=()=>{
    q.watch={old:q.state.roundId,edges:[],commands:[],blur:0};
  };
  const original=WebSocket.prototype.send;
  WebSocket.prototype.send=function(s){
    const w=q.watch;
    if(w&&q.state.roundId!==w.old){
      const m=JSON.parse(s);
      if(m.type==='input'){
        if(m.forward||m.strafe||m.crouch||m.sprint)w.commands.push(m.crouch?'crouch':'move');
      }else if(['pulse','reload','jump','ping'].includes(m.type))w.commands.push(m.type);
    }
    return original.call(this,s);
  };
  for(const type of ['pointerdown','pointerup','pointercancel']){
    addEventListener(type,e=>{
      if(!q.watch||e.pointerType!=='touch')return;
      const el=e.target.closest('button,#touch-stick');
      if(!e.isTrusted)throw Error('Native touches required');
      q.watch.edges.push([type,el?.id||'other',e.isPrimary,q.state.roundId!==q.watch.old]);
    },true);
  }
  addEventListener('blur',()=>{if(q.watch)q.watch.blur++});
}"""

SAMPLE="""()=>{
  const p=qa.me;
  const stage=document.getElementById('stage');
  return {
    slot:p.activeSlot,ammo:qa.ammo(p),reloading:p.longAmmo.reloading,
    held:qa.pressed.size,zoom:stage.hasAttribute('data-scoped'),
    reticle:!!optic.last.cross.length,fireReady:p.weaponReady,
    running:p.sprinting,low:p.crouching,grounded:p.grounded,
    where:[p.x,p.y,p.z],fresh:p.lastLongUse==null,
    pad:!!stage.querySelector('#touch-stick[data-moving]'),
    lowButton:stage.querySelector('#touch-crouch').getAttribute('aria-pressed')==='true'
  };
}"""


def exercise(browser,url,out,record,team):
    size=(568,320) if team=='amber' else (320,568)
    errors=[]
    room='LB-'+token_hex(4)

    def enter(name):
        return join(browser,url,room,name,errors,size)

    host,actor=enter('Cloud'),enter('Copper')
    for p in (host,actor):
        wait(p,PAIR)
    if team=='cyan':
        # The second seat becomes host when the first voluntarily leaves.
        # A real replacement then takes Cyan and can hold the same inputs.
        host.locator('#leave').tap()
        expect(host.locator('#match')).to_be_hidden()
        host.context.close()
        host=actor
        wait(host,'qa.state.phase==="waiting"&&qa.state.hostId===qa.me.id')
        actor=enter('Brook')
    for p in (host,actor):
        wait(p,PAIR+'&&qa.me.weaponReady')
        assert p.evaluate('qa.first.revision')==record['worlds'][WORLD]
    assert actor.evaluate('qa.me.team')==team
    assert host.evaluate('qa.me.id===qa.state.hostId')
    host.locator('#match-help').tap()
    command=host.locator('#room-command')
    expect(command).to_be_visible()
    actor.bring_to_front()
    actor.evaluate(OBSERVE)
    actor.evaluate(TRACK)
    hand=Fingers(actor)
    images={}

    def snap(tag):
        name=f'{team}-{tag}.png'
        actor.screenshot(path=out/name,mask=[actor.locator('#room-display')],mask_color='#303e49')
        images[name]=digest(out/name)

    def state():
        return actor.evaluate(SAMPLE)

    def start_case():
        command.fill('new round')
        actor.bring_to_front()
        wait(actor,'qa.me.weaponReady&&qa.me.grounded&&qa.pressed.size===0')
        actor.evaluate('qa.roundCase()')

    def reset():
        seat=actor.evaluate(SEAT)
        seen=host.evaluate(SEAT)
        command.press('Enter')
        for p,old in ((actor,seat),(host,seen)):
            p.wait_for_function('r=>qa.state.roundId!==r&&qa.state.phase==="playing"',arg=old[0])
            assert p.evaluate(SEAT)[1:]==old[1:]
        assert host.evaluate(SEAT)[0]==actor.evaluate(SEAT)[0]
        actor.wait_for_timeout(145)
        current=state()
        assert current['slot']==19 and current['ammo'][:2]==[12,24] and current['fresh']
        assert not any(current[k] for k in ('reloading','running','low','zoom','reticle','pad','lowButton'))
        assert current['grounded']
        assert current['ammo']==host.evaluate('qa.ammo(qa.peer)')
        return current

    def tap(key):
        x,y,_=point(actor,key)
        actor.touchscreen.tap(x,y)

    def shots():
        return [actor.evaluate('qa.cues.length'),host.evaluate('qa.cues.length')]

    def cues(offsets):
        return [p.evaluate('n=>qa.cues.slice(n)',n) for p,n in zip((actor,host),offsets)]

    def fresh():
        prior=state()['ammo']
        origin=shots()
        tap('use-device')
        seq=prior[2]+1
        wait(actor,f'qa.me.pulseSequence==={seq}')
        wait(host,f'qa.peer.pulseSequence==={seq}')
        actor.wait_for_timeout(310)
        expected=[prior[0]-1,prior[1],seq]
        assert state()['ammo']==host.evaluate('qa.ammo(qa.peer)')==expected
        assert cues(origin)==[['pulse'],['pulse']]
        return expected

    def observation():
        return actor.evaluate('()=>({edges:qa.watch.edges,commands:qa.watch.commands,blur:qa.watch.blur})')

    rows=[]
    for kind in ('auto','reload','crouch-primary','crouch-secondary','jump-primary','jump-secondary'):
        start_case()
        if kind=='auto':
            hand.stick(.96)
            wait(actor,'qa.me.sprinting')
            x,y,_=point(actor,'use-device')
            hand.event('Start',3,x,y)
            wait(actor,'qa.me.pulseSequence>=2&&qa.me.sprinting')
            wait(host,'qa.peer.pulseSequence>=2&&qa.peer.sprinting')
        elif kind=='reload':
            tap('loadout-toggle')
            expect(actor.locator('#loadout-options')).to_be_visible()
            actor.locator('#loadout-options [data-slot="27"]').tap()
            wait(actor,'qa.me.activeSlot===27&&qa.me.weaponReady')
            tap('touch-scope')
            wait(actor,'optic.last?.cross.length===4')
            tap('use-device')
            wait(actor,'qa.me.longAmmo.loaded===4&&qa.me.weaponReady')
            tap('reload-device')
            wait(actor,'qa.me.longAmmo.reloading')
            wait(host,'qa.peer.longAmmo.reloading')
        else:
            action,edge=kind.split('-')
            if edge=='secondary':
                hand.stick(.96)
                wait(actor,'qa.me.sprinting')
            x,y,_=point(actor,'touch-'+action)
            hand.event('Start',3,x,y)
            assert actor.evaluate('qa.pressed.size')==(1 if edge=='primary' else 2)
        if kind in ('reload','crouch-secondary'):
            snap(kind+'-held')
        before=state()
        current=reset()
        assert current['held']==before['held']
        offset=shots()
        if kind=='auto':
            actor.wait_for_timeout(640)
            assert state()['ammo']==current['ammo']
        if kind!='reload':
            hand.event('End',3,x,y)
            if before['held']==2:
                hand.event('End')
        wait(actor,'!qa.pressed.size')
        actor.wait_for_timeout(1650 if kind=='reload' else 205)
        released=state()
        captured=observation()
        assert not captured['blur']
        assert cues(offset)==[[],[]]
        assert released['ammo']==current['ammo']==host.evaluate('qa.ammo(qa.peer)')
        assert released['low']==host.evaluate('qa.peer.crouching')
        if kind in ('reload','crouch-secondary'):
            snap(kind+'-released')
        row=dict(kind=kind,before=before,reset=current,released=released,quiet=cues(offset),**captured)
        if released['low']:
            tap('touch-crouch')
            wait(actor,'!qa.me.crouching')
        if not released['grounded']:
            wait(actor,'qa.me.grounded')
        row['freshAmmo']=fresh()
        rows.append(row)
        print(team,kind,before['held'],current['ammo'],released['low'],released['grounded'],
              captured['commands'][:3],row['freshAmmo'],flush=True)
    assert actor.evaluate(SETTINGS)==host.evaluate(SETTINGS)==DEFAULT
    assert not errors
    for p in (host,actor):
        p.context.close()
    return dict(team=team,viewport=size,rows=rows,images=images)


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('game',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--receipt',required=True,type=Path)
    parser.add_argument('--reference',action='store_true')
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
            trials=[exercise(browser,url,out,record,team) for team in ('amber','cyan')]
            report=dict(commit=record['commit'],archiveSha256=record['sha256'],
                        chrome=browser.version,reference=args.reference,
                        world=WORLD,teams=trials,sound=DEFAULT)
    verify_round(report)
    raw=json.dumps(report,indent=2)+'\n'
    assert not re.search(r'https?://|@|returnProof|profileId|127[.]0[.]0[.]1|password|localhost|LB-[0-9a-f]{8}',raw,re.I)
    (out/'summary.json').write_text(raw,encoding='utf8')


if __name__=='__main__':
    main()
