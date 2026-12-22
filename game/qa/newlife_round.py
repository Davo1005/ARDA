"""Keep native sprint, fire and AWP aim held across a live host-initiated round change."""
from argparse import ArgumentParser
import json
from pathlib import Path
import re
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory
import traceback

QA=Path(__file__).resolve().parent
sys.path.insert(0,str(QA))
from changeover_tabs import picture
from remainder_scope import DEFAULT,WORLD,digest
from verify_web_package import environment,hashes,local_game

# The current round ID remains in memory. Only transitions, native control
# edges and game counters are exported. No commands or states are synthesized.
WATCH="""local=>{
  let old;
  qa.startCase=()=>{
    old=qa.state.roundId;
    qa.probe={edges:[],commands:[],cues:[],blur:0,sprints:0,oldFire:0};
  };
  const send=WebSocket.prototype.send;
  WebSocket.prototype.send=function(raw){
    const m=JSON.parse(raw),q=qa.probe;
    if(q&&qa.state.roundId===old){
      if(m.type==='pulse')q.oldFire++;
      if(m.type==='input'&&m.sprint&&(m.forward||m.strafe))q.sprints++;
    }else if(q){
      if(m.type==='input'&&(m.forward||m.strafe||m.sprint||m.crouch))q.commands.push(['move']);
      if(['pulse','reload','equip','ping','jump'].includes(m.type))
        q.commands.push([m.type,m.seenSlot??m.slot]);
    }
    return send.call(this,raw);
  };
  addEventListener('prism:audio-cue',({detail:d})=>{
    if(qa.probe&&qa.state.roundId!==old&&['pulse','long-reload-complete','long-empty'].includes(d.cue))
      qa.probe.cues.push([d.cue,d.slot,d.pulseSequence,d.actorId===qa.me.id]);
  });
  if(!local)return;
  addEventListener('blur',()=>{if(qa.probe)qa.probe.blur++});
  for(const t of ['pointerdown','pointerup','pointercancel','keydown','keyup']){
    addEventListener(t,e=>{
      if(!qa.probe)return;
      const key=e.code||(e.pointerType==='mouse'&&e.button===2?'aim':
                      e.target.closest('button,#touch-stick')?.id);
      if(['ShiftLeft','KeyD','Space','aim','touch-stick','use-device','touch-scope'].includes(key))
        qa.probe.edges.push([t,key,qa.state.roundId!==old,e.isTrusted]);
    },true);
  }
}"""


def exercise(browser,url,out,receipt,team):
    from carryover_scope import OBSERVE
    from eyepiece_touch import READ
    from gapreset_scope import PHOTO
    from lastseat_browser import SETTINGS
    from lockback_round import SAMPLE
    from sable_return import PAIR,SEAT,join,wait
    from sidestep_motion import Fingers,point
    errors=[]
    size=(568,320) if team=='amber' else (320,568)
    room='NR-'+token_hex(4)
    def enter(name):
        return join(browser,url,room,name,errors,size)

    host,actor=enter('Cloud'),enter('Copper')
    for p in (host,actor):
        wait(p,PAIR)
    if team=='cyan':
        # Transfer the host role using Leave, then take the open Cyan seat.
        host.locator('#leave').tap()
        host.locator('#match').wait_for(state='hidden')
        host.context.close()
        host=actor
        wait(host,'qa.state.phase==="waiting"&&qa.state.hostId===qa.me.id')
        actor=enter('Brook')
    for p in (host,actor):
        wait(p,PAIR+'&&qa.me.weaponReady')
        assert p.evaluate('qa.first.revision')==receipt['worlds'][WORLD]
        assert p.evaluate(SETTINGS)==DEFAULT
        p.evaluate(WATCH,p==actor)
    assert actor.evaluate('qa.me.team')==team and host.evaluate('qa.state.hostId===qa.me.id')
    host.locator('#match-help').tap()
    command=host.locator('#room-command')
    command.wait_for(state='visible')
    actor.bring_to_front()
    actor.evaluate(OBSERVE)
    hand=Fingers(actor)
    images={}
    spawn=actor.evaluate('[qa.me.x,qa.me.y,qa.me.z]')

    def case(mode,slot):
        keyboard=mode=='keyboard'
        name=f'{team}-{mode}-{slot}'
        command.fill('new round')
        actor.bring_to_front()
        if actor.locator('#resume').is_visible():
            actor.locator('#resume').tap()
        if slot==27:
            hand.tap('loadout-toggle')
            actor.locator('#loadout-options [data-slot="27"]').tap()
        actor.locator('#arena-view').focus()
        wait(actor,f'qa.me.activeSlot==={slot}&&qa.me.weaponReady&&optic.last?.slot==={slot}')
        wait(host,f'qa.peer.activeSlot==={slot}')
        initial=actor.evaluate('qa.ammo(qa.me)')
        seats=[]
        for p in (actor,host):
            seats.append(p.evaluate(SEAT))
            p.evaluate('qa.startCase()')

        def sample(label=None):
            state=actor.evaluate(SAMPLE)
            f=actor.evaluate(READ)
            state['lens']=[f[k] for k in ('mag','projection','reticle','draws')]
            if label:
                path=f'{name}-{label}.webp'
                images[path]=picture(out,path,actor.evaluate(PHOTO))
            return state

        if slot==27:
            if keyboard:
                x,y,_=point(actor,'arena-view')
                actor.mouse.move(x,y)
                actor.mouse.down(button='right')
            else:
                hand.tap('touch-scope')
            wait(actor,'optic.last?.cross.length===4')
        if keyboard:
            actor.keyboard.down('Shift')
            actor.keyboard.down('d')
        else:
            hand.stick(.96)
        wait(actor,'qa.me.sprinting')
        wait(host,'qa.peer.sprinting')
        if keyboard:
            actor.keyboard.down('Space')
        else:
            fx,fy,_=point(actor,'use-device')
            hand.event('Start',3,fx,fy)
        want=initial[2]+(1 if slot==27 else 2)
        wait(actor,f'qa.me.pulseSequence>={want}&&qa.me.sprinting')
        wait(host,f'qa.peer.pulseSequence>={want}&&qa.peer.sprinting')
        before=sample('before')
        command.press('Enter')
        for p,seat in zip((actor,host),seats):
            p.wait_for_function('r=>qa.state.roundId!==r&&qa.state.phase==="playing"',arg=seat[0])
            assert p.evaluate(SEAT)[1:]==seat[1:]
        assert actor.evaluate(SEAT)[0]==host.evaluate(SEAT)[0]
        wait(actor,'qa.me.activeSlot===19&&optic.last?.slot===19')
        actor.wait_for_timeout(145)
        reset=sample('after')
        actor.wait_for_timeout(740)
        held=sample()
        if keyboard:
            actor.keyboard.up('Space')
            actor.keyboard.up('d')
            actor.keyboard.up('Shift')
            if slot==27:
                actor.mouse.up(button='right')
        else:
            hand.event('End',3,fx,fy)
            hand.event('End')
        wait(actor,'!qa.pressed.size')
        actor.wait_for_timeout(330)
        released=sample()
        print(name,before['ammo'],reset['ammo'],held['ammo'],released['ammo'],
              actor.evaluate('qa.probe'),host.evaluate('qa.probe.cues'),flush=True)
        for p in (actor,host):
            assert p.evaluate('!qa.probe.commands.length&&!qa.probe.cues.length')
        assert released['ammo']==host.evaluate('qa.ammo(qa.peer)')
        assert released['where']==host.evaluate('[qa.peer.x,qa.peer.y,qa.peer.z]')
        if keyboard:
            actor.keyboard.press('Space')
        else:
            hand.tap('use-device')
        seq=reset['ammo'][2]+1
        wait(actor,f'qa.me.pulseSequence==={seq}&&qa.me.weaponReady')
        wait(host,f'qa.peer.pulseSequence==={seq}')
        actor.wait_for_timeout(240)
        fresh=sample('fresh')
        assert fresh['ammo']==host.evaluate('qa.ammo(qa.peer)')
        client,observer=[p.evaluate('qa.probe') for p in (actor,host)]
        for p in (actor,host):
            p.evaluate('qa.probe=null')
        return dict(mode=mode,slot=slot,initial=initial,before=before,reset=reset,held=held,
                    released=released,fresh=fresh,actor=client,observer=observer,
                    roundChanged=True,sameSeats=True,quietUntilPress=True)

    cases=[case(mode,slot) for mode,slot in [('keyboard',27),('touch',19),('touch',27),('keyboard',19)]]
    for p in (host,actor):
        assert p.evaluate(SETTINGS)==DEFAULT
        p.context.close()
    assert not errors
    return dict(team=team,viewport=list(size),spawn=spawn,cases=cases,images=images)


def expected_edges(touch,aim):
    if touch:
        edges=[['pointerdown','touch-scope',False],['pointerup','touch-scope',False]] if aim else []
        edges.extend([['pointerdown','touch-stick',False],['pointerdown','use-device',False],
                      ['pointerup','use-device',True],['pointerup','touch-stick',True],
                      ['pointerdown','use-device',True],['pointerup','use-device',True]])
    else:
        keys=['ShiftLeft','KeyD','Space']
        edges=[['pointerdown','aim',False]] if aim else []
        edges.extend(['keydown',k,False] for k in keys)
        edges.extend(['keyup',k,True] for k in reversed(keys))
        if aim:
            edges.append(['pointerup','aim',True])
        edges.extend([['keydown','Space',True],['keyup','Space',True]])
    return [e+[True] for e in edges]


def verify(data,folder):
    """Replay normalized commands, ammo, optics and all gameplay-only images offline."""
    if not __debug__:
        raise RuntimeError('Enable assertions')
    folder=Path(folder)
    assert not re.search(r'https?://|wss?://|@|returnProof|resumeProof|profileId|127[.]0[.]0[.]1|password|localhost|cookie|token|NR-[0-9a-f]{8}',json.dumps(data),re.I)
    assert re.fullmatch('[0-9a-f]{40}',data['commit'])
    assert re.fullmatch(r'\d+(?:\.\d+){3}',data['chrome'])
    for key in ('serverSha256','archiveSha256','inventorySha256','revision'):
        assert re.fullmatch('[0-9a-f]{64}',data[key])
    assert data['sound']==DEFAULT and data['world']==WORLD=='depot'
    assert [(t['team'],t['viewport']) for t in data['rows']]==[('amber',[568,320]),('cyan',[320,568])]
    for t in data['rows']:
        names=set()
        assert [(c['mode'],c['slot']) for c in t['cases']]==[
            ('keyboard',27),('touch',19),('touch',27),('keyboard',19)]
        prior=0
        for c in t['cases']:
            mode,slot=c['mode'],c['slot']
            touch=mode=='touch'
            aim=slot==27
            b,r,f=c['before'],c['reset'],c['fresh']
            actor,peer=c['actor'],c['observer']
            assert c['roundChanged'] and c['sameSeats'] and c['quietUntilPress']
            assert actor['edges']==expected_edges(touch,aim)
            assert not actor['blur'] and actor['sprints']>0
            assert c['initial']==([5,10,prior] if aim else [11,24,prior])
            shots=b['ammo'][2]-prior
            assert (shots==1 if aim else shots>=2)
            assert b['ammo']==[c['initial'][0]-shots,c['initial'][1],prior+shots]
            # During automatic fire another old-round pulse may reach the
            # server between the photo and the host's Enter key.
            seq=r['ammo'][2]
            assert shots<=seq-prior<=actor['oldFire']
            if aim:
                assert actor['oldFire']==1
            assert b['running'] and b['pad']==touch and b['where']!=t['spawn']
            assert b['slot']==slot and b['zoom']==b['reticle']==aim and not b['fresh']
            assert b['lens']==([3,True,True,0] if aim else [1,True,True,1])
            pointers=2 if touch else int(aim)
            assert b['held']==pointers
            assert r==dict(slot=19,ammo=[12,24,seq],reloading=False,held=pointers,zoom=False,
                           reticle=False,fireReady=True,running=False,low=False,grounded=True,
                           where=t['spawn'],fresh=True,pad=False,lowButton=False,lens=[1,True,True,1])
            assert c['held']==r and c['released']==dict(r,held=0)
            # A new shot can move the player a little through recoil.
            assert f==dict(r,held=0,fresh=False,where=f['where'],ammo=[11,24,seq+1])
            assert actor['commands']==[['pulse',19]] and not peer['commands']
            assert actor['cues']==[['pulse',19,seq+1,True]]
            assert peer['cues']==[['pulse',19,seq+1,False]]
            prior=seq+1
            names.update(f"{t['team']}-{mode}-{slot}-{tag}.webp" for tag in ('before','after','fresh'))
        assert set(t['images'])==names
        for name,stamp in t['images'].items():
            path=folder/name
            assert digest(path)==stamp and path.read_bytes()[8:12]==b'WEBP'
    return dict(restarts=8,scoped=4,automatic=4,staleCommands=0,staleCues=0,shots=8,cues=16,images=24)


def run(game,receipt,out):
    from playwright.sync_api import sync_playwright
    inventory=game/'SHA256SUMS'
    assert digest(inventory)==receipt['inventorySha256']
    assert digest(game/'PrismYard.Server.dll')==receipt['serverSha256']
    assert hashes(game)==dict({s[66:]:s[:64] for s in inventory.read_text('utf8').splitlines()},
                              SHA256SUMS=receipt['inventorySha256'])
    out.mkdir(exist_ok=False,parents=True)
    with TemporaryDirectory(prefix='arda-round-') as tmp,sync_playwright() as pw:
        work=Path(tmp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(
                channel='chrome',args=['--mute-audio','--disable-background-networking']) as browser:
            url=f'http://127.0.0.1:{server.port}'
            rows=[exercise(browser,url,out,receipt,team) for team in ('amber','cyan')]
            return dict(commit=receipt['commit'],archiveSha256=receipt['sha256'],chrome=browser.version,
                        serverSha256=receipt['serverSha256'],inventorySha256=receipt['inventorySha256'],
                        sound=DEFAULT,world=WORLD,revision=receipt['worlds'][WORLD],rows=rows)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for arg in ('game','receipt','out'):
        parser.add_argument(arg,type=Path)
    args=parser.parse_args()
    if not __debug__ or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and use an unused output directory.')
    try:
        report=run(args.game.resolve(),json.loads(args.receipt.read_bytes()),args.out.resolve())
        print(verify(report,args.out))
        (args.out/'summary.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
    except Exception as error:
        frames=[f'{Path(f.filename).name}:{f.lineno}' for f in traceback.extract_tb(error.__traceback__)
                if Path(f.filename).parent==QA]
        sys.exit(f'Round check failed ({type(error).__name__}) at {" > ".join(frames)}')
