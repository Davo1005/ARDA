"""Release touches before and after delayed round updates in real Chrome rooms."""
from argparse import ArgumentParser
import json
from pathlib import Path
import re
from secrets import token_hex
from tempfile import TemporaryDirectory

from playwright.sync_api import expect, sync_playwright

from carryover_scope import OBSERVE
from lockback_round import SAMPLE, TRACK
from sable_return import PAIR, SEAT, WORLD, digest, join, wait
from lastseat_browser import DEFAULT, SETTINGS
from sidestep_motion import Fingers, point
from verify_web_package import environment, local_game, require
from hinge_check import ACTIONS, DELAY, verify_reset


# Record only the action and whether its spawn matches the actor's old life.
# No command replay, room code or seat proof goes into the result.
OBSERVE_COMMAND="""()=>{
  const send=WebSocket.prototype.send;
  WebSocket.prototype.send=function(raw){
    const packet=JSON.parse(raw),w=qa.watch;
    if(w&&w.attempts){
      let tag=packet.type;
      if(tag==='input')tag=packet.forward||packet.strafe||packet.sprint?'move':'idle';
      if(['move','jump','pulse','reload','equip','ping'].includes(tag))
        w.attempts.push([tag,packet.seenSpawn===w.spawn]);
    }
    return send.call(this,raw);
  };
}"""


def exercise(browser,url,out,record,team):
    size=(568,320) if team=='amber' else (320,568)
    errors=[]
    room='HR-'+token_hex(4)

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

    actor.evaluate(OBSERVE_COMMAND)
    actor.evaluate('ms=>window.qaLag=ms',DELAY)
    wait(actor,'!!optic.last')
    spawn=state()['where']

    def tap(key):
        x,y,_=point(actor,key)
        actor.touchscreen.tap(x,y)

    def test(key,secondary):
        command.fill('new round')
        actor.bring_to_front()
        wait(actor,'qa.me.weaponReady&&qa.me.grounded&&!qa.pressed.size')
        actor.evaluate('qa.watch=null')
        if key=='touch-scope':
            tap('loadout-toggle')
            actor.locator('#loadout-options [data-slot="27"]').tap()
            wait(actor,'qa.me.activeSlot===27&&qa.me.weaponReady')
            tap(key)
            wait(actor,'optic.last?.cross.length===4')
        if key=='reload-device':
            tap('use-device')
            wait(actor,'qa.me.longAmmo.loaded<12&&qa.me.weaponReady')
        seat=actor.evaluate(SEAT)
        seen=host.evaluate(SEAT)
        actor.evaluate('qa.roundCase()')
        if secondary:
            hand.stick(.96)
            wait(host,'qa.peer.sprinting')
        x,y,_=point(actor,key)
        hand.event('Start',3,x,y)
        if key=='use-device':
            wait(host,'qa.peer.longAmmo.loaded<=11')
        before=state()
        assert before['held']==1+int(secondary)
        if key in ('touch-scope','use-device'):
            snap(key+('-second' if secondary else '-first'))
        command.press('Enter')
        host.wait_for_function('r=>qa.state.roundId!==r&&qa.state.phase==="playing"',arg=seen[0])
        assert actor.evaluate(SEAT)[0]==seat[0]
        actor.evaluate('qa.watch.spawn=qa.me.spawnSequence;qa.watch.attempts=[]')
        # Release the second finger in the stale interval. The primary
        # test instead holds the action until the new state has arrived.
        if secondary:
            hand.event('End',3,x,y)
            if key=='use-device':
                # A second real trigger press before the reset is visible.
                hand.tap(key)
        actor.wait_for_function('r=>qa.state.roundId!==r&&qa.state.phase==="playing"',arg=seat[0])
        assert host.evaluate(SEAT)[1:]==seen[1:] and actor.evaluate(SEAT)[1:]==seat[1:]
        assert host.evaluate(SEAT)[0]==actor.evaluate(SEAT)[0]
        actor.wait_for_timeout(155)
        reset=state()
        assert reset['held']==1
        offset=[p.evaluate('qa.cues.length') for p in (actor,host)]
        if secondary:
            hand.event('End')
        else:
            hand.event('End',3,x,y)
        wait(actor,'!qa.pressed.size')
        actor.wait_for_timeout(500)
        released=state()
        quiet=[p.evaluate('n=>qa.cues.slice(n)',n) for p,n in zip((actor,host),offset)]
        assert released['ammo']==host.evaluate('qa.ammo(qa.peer)')
        assert released['where']==host.evaluate('[qa.peer.x,qa.peer.y,qa.peer.z]')
        capture=actor.evaluate('()=>({edges:qa.watch.edges,commands:qa.watch.commands,attempts:qa.watch.attempts,blur:qa.watch.blur})')
        print(team,key,secondary,capture['commands'],capture['attempts'][:3],released['ammo'],released['where'],flush=True)
        if key=='touch-scope':
            snap('reset'+('-second' if secondary else '-first'))
        actor.evaluate('qa.watch=null')
        # Require a fresh touch to work on the new round.
        airborne=False
        refilled=False
        if key=='touch-jump':
            tap(key)
            wait(host,'!qa.peer.grounded')
            wait(actor,'!qa.me.grounded')
            airborne=True
            wait(actor,'qa.me.grounded')
        tap('use-device')
        wait(host,'qa.peer.longAmmo.loaded===11')
        wait(actor,'qa.me.longAmmo.loaded===11&&qa.me.weaponReady')
        shot=state()['ammo']
        assert shot==host.evaluate('qa.ammo(qa.peer)')
        if key=='reload-device':
            tap(key)
            wait(host,'qa.peer.longAmmo.reloading')
            wait(actor,'qa.me.longAmmo.reloading')
            wait(actor,'qa.me.longAmmo.loaded===12&&!qa.me.longAmmo.reloading')
            refilled=True
        return dict(airborne=airborne,refilled=refilled,key=key,secondary=secondary,before=before,reset=reset,released=released,
                    quiet=quiet,freshAmmo=shot,sameSeats=True,**capture)

    rows=[test(key,secondary) for key in ACTIONS for secondary in (False,True)]
    assert actor.evaluate(SETTINGS)==host.evaluate(SETTINGS)==DEFAULT
    assert not errors
    for p in (host,actor):
        p.context.close()
    return dict(team=team,viewport=size,spawn=spawn,rows=rows,images=images)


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
                        world=WORLD,teams=trials,sound=DEFAULT,delayMs=DELAY)
    verify_reset(report)
    raw=json.dumps(report,indent=2)+'\n'
    assert not re.search(r'https?://|@|returnProof|profileId|127[.]0[.]0[.]1|password|localhost|HR-[0-9a-f]{8}',raw,re.I)
    (out/'summary.json').write_text(raw,encoding='utf8')


if __name__=='__main__':
    main()
