"""Hold the AWP with Pointer Lock through knife selection, delayed fire and a real tab change."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from time import sleep

sys.path.insert(0, str(Path(__file__).resolve().parent))

# Observe native events and real optical projection. Only buffer genuine
# state packets on the shooter's socket, in arrival order.
WATCH = """()=>{
  let q,id,hold,pending,start,applied;
  const now=()=>Math.round(performance.now()-start);
  const canvas=document.getElementById('arena-view');
  const locked=()=>document.pointerLockElement===canvas;
  const scoped=()=>document.getElementById('stage').hasAttribute('data-scoped');
  const active=()=>document.getElementById('released').hidden;
  const status=()=>[locked(),scoped(),active(),document.activeElement.id,document.hidden];
  const pack=p=>[p.activeSlot,p.pulseSequence,p.longAmmo?.loaded??null,p.longAmmo?.reserve??null,p.crouching];
  window.startGlass=local=>{
    start=performance.now();
    id=local?mine.id:rival.id;
    pending=[];
    hold=false;
    q=window.glass={states:[],keys:[],buttons:[],locks:[],changes:[],cues:[],gaps:[],wrong:0};
  };
  for(const type of ['mousedown','mouseup','keydown','keyup','wheel']){
    addEventListener(type,e=>{
      if(!q)return;
      if(!e.isTrusted)q.wrong++;
      if(type.startsWith('key'))q.keys.push([type,e.code,e.repeat,locked(),scoped()]);
      else q.buttons.push([type,e.button,e.buttons,locked(),scoped()]);
    },true);
  }
  document.addEventListener('pointerlockchange',e=>{
    if(q)q.locks.push([locked(),e.isTrusted,now()]);
  });
  document.addEventListener('pointerlockerror',()=>{if(q)q.wrong++});
  document.addEventListener('visibilitychange',e=>{
    if(q)q.changes.push([document.hidden,e.isTrusted,now(),Math.round(100*qaAudio.master.gain.value)]);
  });
  addEventListener('prism:audio-cue',({detail:d})=>{
    if(q)q.cues.push([d.cue,d.pulseSequence,d.slot,d.actorId===id,document.hidden,now()]);
  });
  window.WebSocket=class extends WebSocket{
    constructor(...args){
      super(...args);
      this.addEventListener('message',e=>{
        if(!q||!e.isTrusted)return;
        const packet=JSON.parse(e.data);
        if(packet.type!=='state')return;
        const p=packet.players.find(p=>p.id===id),a=p.longAmmo;
        if(packet.phase!=='playing'||packet.activeCount!==2||packet.heldCount||packet.players.some(v=>v.isBot))q.wrong++;
        if(p.activeSlot===27&&(a.capacity!==5||a.cadenceMs!==820||a.reloadDurationMs!==1780||a.automatic))q.wrong++;
        if(hold){
          e.stopImmediatePropagation();
          pending.push(e.data);
          if(p.pulseSequence===q.gaps.length)q.gaps.at(-1).arrival??=now();
        }
      },true);
      this.addEventListener('message',e=>{
        if(!q)return;
        const packet=JSON.parse(e.data);
        if(packet.type!=='state')return;
        const p=packet.players.find(p=>p.id===id);
        const row=pack(p);
        applied={actor:row,pos:position(p),tick:packet.inputTimeMs};
        if(String(q.states.at(-1)?.[1])!==String(row))q.states.push([packet.inputTimeMs,row,now()]);
      });
    }
  };
  window.holdShot=()=>{
    hold=true;
    q.gaps.push({start:now()});
  };
  window.flushShot=()=>{
    hold=false;
    const step=q.gaps.at(-1);
    step.count=pending.length;
    step.flush=now();
    step.hidden=document.hidden;
    for(const data of pending.splice(0))ws.dispatchEvent(new MessageEvent('message',{data}));
  };
  window.glassSample=()=>{
    const p=state.players.find(p=>p.id===id);
    const shot=inspectTab();
    return {ui:status(),lens:shot.lens,...applied,arrived:pack(p),label:shot.status,
      audio:shot.audio,delayed:document.getElementById('control-hint').textContent.includes('Connection delayed'),
      pending:pending.length,commands:actions.length};
  };
  window.endGlass=()=>{
    const data={...q,actions,visibility,leaks,errors:trialErrors,sound:cues};
    q=null;
    return data;
  };
}"""


def exercise(game, away, peer, out):
    from anchor_tabs import key, mouse
    from lastseat_browser import DEFAULT, IDENTITY, SETTINGS
    seats = [p.read(IDENTITY) for p in (game, peer)]
    team = game.read('mine.team')
    views, images = {}, {}
    for p in (game, peer):
        if p.read("!document.getElementById('released').hidden"):
            p.click('resume')
        p.read("document.getElementById('arena-view').focus()")
        p.wait("!document.hidden&&document.activeElement.id==='arena-view'&&mine.weaponReady")
    game.click('loadout-toggle')
    for down in (True, False):
        mouse(game, '#loadout-options [data-slot="27"]', 'left', down)
    game.wait("mine.activeSlot===27&&mine.weaponReady&&optic.last.slot===27")
    peer.wait("rival.activeSlot===27&&rival.weaponReady")
    for p in (game, peer):
        p.read('resetChecks()')
        p.read('startGlass(' + ('true' if p is game else 'false') + ')')
        p.wait('glass.states.length>0')
    x, y = game.read("""(()=>{
      const c=document.getElementById('arena-view');
      c.scrollIntoView({block:'center',behavior:'instant'});
      const r=c.getBoundingClientRect();
      return [Math.round(r.x+r.width*.64),Math.round(r.y+r.height*.4)];
    })()""")
    buttons = 0

    def button(name, down):
        nonlocal buttons
        bit = 2 if name == 'right' else 1
        buttons = buttons | bit if down else buttons & ~bit
        game.send('Input.dispatchMouseEvent', type='mousePressed' if down else 'mouseReleased',
                  button=name, buttons=buttons, x=x, y=y, clickCount=1)

    def tap(code, name, vk):
        for kind in ('keyDown', 'keyUp'):
            game.send('Input.dispatchKeyEvent', type=kind, code=code, key=name, windowsVirtualKeyCode=vk)

    def lock():
        button('left', True)
        button('left', False)
        game.wait("document.pointerLockElement?.id==='arena-view'&&document.activeElement.id==='arena-view'&&glass.locks.at(-1)?.[0]")

    def lens(slot, zoom=False):
        game.wait(f"optic.last.slot==={slot}&&optic.last.cross.length==={4 if zoom else 0}")
        peer.wait(f"rival.activeSlot==={slot}")

    def snap(name, photo=False):
        record = views[name] = game.read('glassSample()')
        record['peer'] = peer.read('[rival.activeSlot,rival.pulseSequence,rival.longAmmo?.loaded??null,rival.longAmmo?.reserve??null,rival.crouching]')
        if name in ('stalled', 'blocked', 'fired', 'blur'):
            print(team, name, record['ui'], record['actor'], ascii(record['label']), flush=True)
        if photo:
            path = out / f'{team}-{name}.webp'
            # The mask keeps room and player identifiers out of the frame.
            clip = game.read("""(()=>{
              const style=document.createElement('style');
              style.id='qa-mask';
              style.textContent='#stage :is(.hud-room,.player-tag,#score-feedback,#waiting-teams,#ranked-match) {visibility:hidden!important}';
              document.head.append(style);
              const stage=document.getElementById('stage');
              const rect=stage.getBoundingClientRect();
              if(/SA-[0-9a-f]{8}|Copper|Willow/i.test(stage.innerText))return null;
              return {x:rect.x+scrollX,y:rect.y+scrollY,width:rect.width,height:rect.height,scale:1};
            })()""")
            try:
                assert clip and not game.read('document.hidden')
                raw = game.send('Page.captureScreenshot', format='webp', quality=88, clip=clip,
                                captureBeyondViewport=True)['data']
            finally:
                game.read("document.getElementById('qa-mask').remove()")
            path.write_bytes(b64decode(raw, validate=True))
            images[path.name] = sha256(path.read_bytes()).hexdigest()

    lock()
    snap('locked', True)
    button('right', True)
    lens(27, True)
    snap('scope', True)
    tap('KeyK', 'k', 75)
    lens(35)
    snap('knife', True)
    # Reach the AWP from quick slot 9 (26) with one real wheel step.
    tap('Digit9', '9', 57)
    lens(26)
    game.send('Input.dispatchMouseEvent', type='mouseWheel', x=x, y=y, buttons=buttons, deltaX=0, deltaY=120)
    lens(27)
    game.wait('mine.weaponReady')
    snap('returned', True)
    button('right', False)
    button('right', True)
    lens(27, True)
    game.read('holdShot()')
    button('left', True)
    game.wait('glass.gaps[0].arrival>0')
    peer.wait('rival.pulseSequence===1')
    snap('inflight')
    # Stay foreground through the 500 ms timeout first. Neither the zoom
    # nor an old HUD status should survive a stalled connection.
    game.wait("glassSample().delayed&&optic.last.cross.length===0")
    tap('KeyK', 'k', 75)
    key(game, 'Space')
    key(game, 'Space', False)
    snap('stalled', True)
    away.send('Page.bringToFront')
    game.wait("document.hidden&&!document.pointerLockElement&&!document.getElementById('released').hidden&&glass.locks.at(-1)?.[0]===false")
    sleep(1.08)
    snap('hidden')
    game.send('Page.bringToFront')
    game.wait("!document.hidden&&document.activeElement.id==='resume'&&glassSample().delayed")
    lens(27)
    snap('back', True)
    button('left', False)
    button('right', False)
    key(game, 'Enter')
    key(game, 'Enter', False)
    game.wait("document.activeElement.id==='arena-view'")
    tap('KeyK', 'k', 75)
    key(game, 'Space')
    key(game, 'Space', False)
    button('right', True)
    button('right', False)
    snap('blocked')
    game.read('flushShot()')
    game.wait("optic.last.sequence===1&&mine.weaponReady")
    sleep(.2)
    snap('resumed')
    lock()
    key(game, 'KeyC')
    game.wait('mine.crouching')
    peer.wait('rival.crouching')
    button('right', True)
    lens(27, True)
    snap('fresh', True)
    game.read('holdShot()')
    button('left', True)
    button('left', False)
    game.wait('glass.gaps[1].arrival>0')
    peer.wait('rival.pulseSequence===2')
    sleep(.13)
    snap('delayed')
    game.read('flushShot()')
    game.wait('optic.last.sequence===2')
    lens(27, True)
    snap('fired', True)
    button('right', False)
    lens(27)
    key(game, 'KeyC', False)
    game.wait('!mine.crouching&&mine.weaponReady')
    peer.wait('!rival.crouching&&rival.weaponReady')
    snap('ready', True)
    # Exercise focus loss independently of the socket timeout. This time
    # the optical view is still live when Chrome releases the lock.
    button('right', True)
    lens(27, True)
    snap('liveScope')
    away.send('Page.bringToFront')
    game.wait("document.hidden&&!document.pointerLockElement&&!document.getElementById('released').hidden&&glass.locks.at(-1)?.[0]===false")
    snap('blur')
    game.send('Page.bringToFront')
    game.wait("!document.hidden&&document.activeElement.id==='resume'")
    lens(27)
    button('right', False)
    snap('liveBack')
    key(game, 'Enter')
    key(game, 'Enter', False)
    game.wait("document.activeElement.id==='arena-view'")
    lock()
    snap('relocked')
    key(game, 'Escape')
    key(game, 'Escape', False)
    game.wait("!document.pointerLockElement&&document.activeElement.id==='resume'")
    game.wait('glass.locks.length===6')
    snap('exit')
    assert [p.read(IDENTITY) for p in (game, peer)] == seats
    assert all(p.read('(' + SETTINGS + ')()') == DEFAULT for p in (game, peer))
    reports = [p.read('endGlass()') for p in (game, peer)]
    print(team, reports[0]['locks'], reports[0]['gaps'], reports[0]['cues'], flush=True)
    return dict(team=team, sameSeats=True, actor=reports[0], peer=reports[1], images=images, views=views)


PRIOR = 'a52b0945287a5b5097368ffa0b180135204a23a9'
SCOPED = 'AWP \u00b7 3\u00d7'
IDLE = 'AWP \u00b7 Hold right mouse to scope'
RIFLE = [27, 0, 5, 10, False]
KNIFE = [35, 0, None, None, False]
FIRST = [27, 1, 4, 10, False]
LOW = [27, 1, 4, 10, True]
SECOND = [27, 2, 3, 10, True]
END = [27, 2, 3, 10, False]


def verify_inputs(actor, peer):
    for field in ('keys', 'buttons', 'locks', 'changes', 'gaps', 'actions', 'visibility'):
        assert not peer[field]
    assert actor['visibility'] == [True, False, True, False]
    assert [e[:2] for e in actor['locks']] == [[True, True], [False, True]] * 3
    assert [[e[0], e[1], e[3]] for e in actor['changes']] == [[True, True, 0], [False, True, 65]] * 2
    lock, lost, again, blur, last, escape = [e[2] for e in actor['locks']]
    hidden, back, hidden2, back2 = [e[2] for e in actor['changes']]
    old, fresh = actor['gaps']
    assert lock < old['start'] <= old['arrival'] < min(hidden, lost)
    assert back - hidden >= 1000 and lost < back < old['flush'] < again
    assert again < fresh['start'] <= fresh['arrival'] < fresh['flush'] < min(blur, hidden2)
    assert blur <= back2 and hidden2 <= back2 < last < escape
    assert all(g['count'] >= 2 and not g['hidden'] for g in (old, fresh))
    delays = [g['flush'] - g['arrival'] for g in (old, fresh)]
    assert delays[0] > 1450 and 120 <= delays[1] < 500

    # A lock acquisition click must not fire. Only a left press while
    # the right button is held in a captured, scoped arena fires.
    grab = [['mousedown', 0, 1, False, False], ['mouseup', 0, 0, False, False]]
    zoom = ['mousedown', 2, 2, True, False]
    fire = ['mousedown', 0, 3, True, True]
    release = ['mouseup', 2, 0, False, False]
    buttons = grab + [zoom, ['wheel', 0, 2, True, False], ['mouseup', 2, 0, True, False]]
    buttons += [zoom, fire, ['mouseup', 0, 2, False, False], release, ['mousedown', 2, 2, False, False], release]
    buttons += grab + [zoom, fire, ['mouseup', 0, 2, True, True], ['mouseup', 2, 0, True, True]]
    buttons += [zoom, release] + grab
    assert actor['buttons'] == buttons

    keys = ['KeyK', 'Digit9', 'KeyK', 'Space', 'Enter', 'KeyK', 'Space', 'KeyC', 'Enter', 'Escape']
    assert [k[:3] for k in actor['keys']] == [[action, code, False] for code in keys for action in ('keydown', 'keyup')]
    assert [k[3:] for k in actor['keys'][::2]] == [
        [True, True], [True, False], [True, False], [True, False], [False, False],
        [False, False], [False, False], [True, False], [False, False], [True, False]]
    assert actor['actions'] == [['equip', 35], ['equip', 26], ['equip', 27]] + [['pulse', 27]] * 2
    return delays


def verify_network(actor, peer):
    for local, report in ((True, actor), (False, peer)):
        assert not report['errors'] and not report['wrong'] and not report['leaks']
        assert [entry[1] for entry in report['states']] == [
            RIFLE, KNIFE, [26, 0, 16, 32, False], RIFLE, FIRST, LOW, SECOND, END]
        events = [('swap', 0, slot) for slot in (35, 26, 27)]
        events += [('pulse', n, 27) for n in ([2] if local else [1, 2])]
        assert [c[:-1] for c in report['cues']] == [[*e, True, False] for e in events]
        assert report['sound'] == [[kind, local, .65] for kind, _, _ in events]
        for k in (0, 2):
            times = [s[k] for s in report['states']]
            assert times == sorted(times)
    assert [s[0] for s in actor['states'][1:]] == [s[0] for s in peer['states'][1:]]
    assert actor['states'][6][0] - actor['states'][4][0] >= 820
    for index, gap in zip((4, 6), actor['gaps']):
        assert actor['states'][index][2] >= gap['flush']
    assert actor['cues'][-1][-1] >= actor['gaps'][1]['flush']


def verify_views(row, prior):
    views = row['views']
    names = ['locked', 'scope', 'knife', 'returned', 'inflight', 'stalled', 'hidden', 'back',
             'blocked', 'resumed', 'fresh', 'delayed', 'fired', 'ready', 'liveScope', 'blur',
             'liveBack', 'relocked', 'exit']
    assert set(views) == set(names)
    commands = [0, 0, 1, 3, 4, 4, 4, 4, 4, 4, 4, 5, 5, 5, 5, 5, 5, 5, 5]
    applied = [RIFLE, RIFLE, KNIFE] + [RIFLE]*6 + [FIRST, LOW, LOW, SECOND] + [END]*6
    ticks = [views[name]['tick'] for name in names]
    assert ticks == sorted(ticks)
    assert len(set(ticks[4:9])) == 1
    assert views['fresh']['pos'] == views['resumed']['pos']
    assert views['locked']['pos'] == views['blocked']['pos'] != views['resumed']['pos']
    assert views['ready']['pos'] == views['exit']['pos'] != views['fresh']['pos']
    for name, count, player in zip(names, commands, applied, strict=True):
        v = views[name]
        hidden = name in ('hidden', 'blur')
        released = name in ('hidden', 'back', 'blur', 'liveBack', 'exit')
        captured = not released and name not in ('blocked', 'resumed')
        scoped = name in ('scope', 'inflight', 'fresh', 'delayed', 'fired', 'liveScope')
        stalled = name in ('stalled', 'hidden', 'back', 'blocked')
        waiting = stalled or name in ('inflight', 'delayed')
        assert v['commands'] == count and v['delayed'] is stalled
        assert (v['pending'] > 0) is waiting
        assert v['ui'] == [captured, scoped, not released, 'resume' if released else 'arena-view', hidden]
        assert v['audio'] == [0 if hidden else 65, 0]
        assert v['actor'] == player
        assert v['arrived'] == v['peer'] == (SECOND if name == 'delayed' else FIRST if waiting else player)
        if hidden:
            assert v['lens'] is None
            continue
        assert v['lens'] == [player[0], player[1], int(not scoped), True, True]
        if stalled:
            label = SCOPED if prior else 'Connection delayed'
        elif name == 'knife':
            label = 'Knife ready'
        elif name == 'fired':
            label = 'Fired'
        else:
            label = SCOPED if scoped else IDLE
        assert v['label'] == label, (name, v['label'], label)


def verify(data, folder):
    """Check both browsers, native mouse edges and the actual projected lens offline."""
    if not __debug__:
        raise RuntimeError('Enable assertions')
    private = (r'https?://|wss?://|@|returnProof|resumeProof|profileId|127[.]0[.]0[.]1|'
               r'password|localhost|cookie|token|Copper|Willow|SA-[0-9a-f]{8}')
    assert not re.search(private, json.dumps(data), re.I)
    assert data['world'] == 'yerevan' and data['loopbackOnly']
    assert data['settings'] == [65, False, False, False]
    assert re.fullmatch('[a-f0-9]{40}', data['commit']) and re.fullmatch(r'\d+(?:\.\d+){3}', data['chrome'])
    for key in ('archiveSha256', 'serverSha256', 'inventorySha256', 'revision'):
        assert re.fullmatch('[a-f0-9]{64}', data[key])
    prior = data['commit'] == PRIOR
    assert data['reference'] is prior
    assert [r['team'] for r in data['rows']] == ['cyan', 'amber']
    delays = []
    images = 0
    for row in data['rows']:
        assert row['sameSeats']
        delays.append(verify_inputs(row['actor'], row['peer']))
        verify_network(row['actor'], row['peer'])
        verify_views(row, prior)
        names = ('locked', 'scope', 'knife', 'returned', 'stalled', 'back', 'fresh', 'fired', 'ready')
        assert set(row['images']) == {f"{row['team']}-{n}.webp" for n in names}
        for name, stamp in row['images'].items():
            raw = (Path(folder)/name).read_bytes()
            assert sha256(raw).hexdigest() == stamp and raw[:4] == b'RIFF' and raw[8:12] == b'WEBP'
            images += 1
    assert data['rows'][0]['views']['locked']['pos'] != data['rows'][1]['views']['locked']['pos']
    return dict(teams=2, locks=6, tabSwitches=4, knifeSwaps=2, shots=4, oldMs=[t[0] for t in delays],
                recentMs=[t[1] for t in delays], staleLabels=2*int(prior), lateCues=0, extraShots=0, images=images)


if __name__ == '__main__':
    from shiftfire_sound import run
    parser = ArgumentParser(description=__doc__)
    for field in ('game', 'receipt', 'out'):
        parser.add_argument(field, type=Path)
    args = parser.parse_args()
    if not __debug__ or args.out.exists() or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Use a new directory outside the game with assertions enabled.')
    receipt = json.loads(args.receipt.read_bytes())
    args.out.mkdir(parents=True)
    data = run(args.game.resolve(), receipt, receipt['commit'] == PRIOR, observe=WATCH, exercise=lambda *p: exercise(*p, args.out))
    data.update(world='yerevan', loopbackOnly=True, inventorySha256=receipt['inventorySha256'],
                serverSha256=receipt['serverSha256'], settings=[65, False, False, False])
    print(verify(data, args.out))
    (args.out/'summary.json').write_bytes((json.dumps(data, separators=(',', ':'))+'\n').encode())
