"""Delay both Gun Game promotions across held touch fire and a Chrome tab change."""
from argparse import ArgumentParser
from pathlib import Path
import json
import re
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
from roundtrip_series import TEAMS, center, digest, focus, join, save, setup


# Hold the shooter's first real promotion packets. Keep every state in order
# and leave the peer socket live to observe the actual promotion and respawn.
WATCH = """team=>{
  const pending=[], pointers=new Set();
  window.lastSentToGame=null;
  const q=window.track={edges:[],events:[],sent:[],cues:[],focus:[],gaps:[]};
  const now=()=>Math.floor(performance.now());
  let target,start,socket,fire,recovered;
  window.arm=slot=>target=slot;
  window.ready=()=>pending.length>0;
  window.flush=()=>{
    const s=lastSentToGame;
    q.gaps.push([target,s.activeSlot,s.pulseSequence,now()-start,pending.length,
        pointers.has(fire),document.hasFocus(),document.hidden]);
    target=null;
    for(const msg of pending.splice(0))socket.dispatchEvent(new MessageEvent('message',{data:msg}));
    recovered=now();
  };
  for(const type of ['pointerdown','pointerup','pointercancel'])addEventListener(type,e=>{
    if(e.pointerType!=='touch')return;
    const button=e.target.closest('button,canvas')?.id;
    if(type==='pointerdown'){
      pointers.add(e.pointerId);
      if(button==='use-device')fire=e.pointerId;
    }else{
      pointers.delete(e.pointerId);
      if(e.pointerId===fire&&recovered){
        q.gaps.at(-1).push(now()-recovered);
        recovered=null;
      }
    }
    q.events.push([type,button,e.isTrusted,target??null,pointers.size]);
  },true);
  for(const type of ['blur','focus'])addEventListener(type,e=>{
    if(e.target===window&&pointers.has(fire))q.focus.push([type,e.isTrusted,document.hasFocus(),pointers.has(fire)]);
  },true);
  addEventListener('prism:audio-cue',({detail:d})=>{
    if(['pulse','long-reload-complete','long-empty'].includes(d.cue))
      q.cues.push([d.cue,d.slot,d.pulseSequence]);
  });
  window.WebSocket=class extends WebSocket{
    constructor(...args){
      super(...args);
      socket=this;
      this.addEventListener('message',e=>{
        const state=JSON.parse(e.data);
        if(state.type!=='state'||state.phase!=='playing')return;
        if(state.players.length!==2||state.players.some(p=>p.isBot)||state.heldCount)
          throw Error('unexpected seats');
        const p=state.players.find(p=>p.team===team);
        if(!e.isTrusted){lastSentToGame=p;return}
        const other=state.players.find(p=>p.team!==team);
        const a=p.longAmmo;
        const row=[p.activeSlot,p.pulseSequence,a.loaded,a.reserve,a.reloadStartedSequence,
          a.reloadCompletedSequence,p.spawnSequence,other.spawnSequence,other.pulseSequence];
        if(String(q.edges.at(-1))!==String(row))q.edges.push(row);
        if(target===p.activeSlot||pending.length){
          if(!pending.length)start=now();
          pending.push(e.data);
          e.stopImmediatePropagation();
        }else lastSentToGame=p;
      },true);
    }
    send(raw){
      const c=JSON.parse(raw);
      if(['pulse','reload','equip'].includes(c.type))
        q.sent.push([c.type,c.seenSlot??null,q.edges.at(-1)?.[0],pending.length>0]);
      return super.send(raw);
    }
  };
}"""

STATE = """()=>{
  const p=lastSentToGame,a=p.longAmmo;
  return [p.activeSlot,p.pulseSequence,a.loaded,a.reserve,a.reloading,a.reloadStartedSequence,
          a.reloadCompletedSequence,p.crouching];
}"""


def exercise(browser, url, out, receipt, side):
    from changeover_tabs import picture
    from coldframe_ladder import WATCH as DRAW, WORKERS
    from coldframe_respawn import PHOTO
    from focusreturn_touch import Touch
    from frontline_load_check import register
    from lastseat_browser import DEFAULT, SETTINGS
    from sidestep_fire import center as point
    team = TEAMS[side]
    errors, states, images = [], {}, {}

    def prepare(page, address):
        page.add_init_script('(' + WORKERS + ')()')
        register(page, address)

    tabs = setup(Touch(browser), url, errors, prepare)
    for page in tabs:
        page.evaluate(WATCH, team)
        page.evaluate(DRAW)
    join(tabs, 'gun-game', 'SF-' + token_hex(4))
    for page in tabs:
        assert page.evaluate('audit.state.mapRevision') == receipt['worlds']['depot']
        assert page.evaluate('audit.state.gunGame.slots') == [19, 18, 33]
    actor, peer = tabs[side], tabs[1-side]
    assert actor.evaluate('audit.me.team') == team
    identity = '[audit.state.matchId,audit.state.roundId,audit.id,audit.me.spawnSequence]'
    before = actor.evaluate(identity)
    # Use keyboard positioning only to line up the players. All shots,
    # stance taps, resume and reload actions use Chrome touch input.
    center(actor)
    center(peer)
    focus(actor)
    cdp = actor.context.new_cdp_session(actor)
    cdp.send('Emulation.setFocusEmulationEnabled', {'enabled': False})
    away = actor.context.new_page(background=True)

    def finger(action, pt):
        cdp.send('Input.dispatchTouchEvent', dict(type='touch' + action, touchPoints=[pt]))

    def wait(page, condition):
        page.wait_for_function('team=>audit.state.players.some(p=>p.team===team&&(' +
                               condition + '))', arg=team, polling=8)

    def snap(stage, photo=False):
        rows = [page.evaluate(STATE) for page in (actor, peer)]
        view = actor.evaluate("""()=>[cold.steps.at(-1).slot,document.getElementById('gun-stage').textContent,
            document.querySelector('.loadout-current span').textContent,
            document.getElementById('control-hint').textContent.includes('Connection delayed')]""")
        states[stage] = dict(players=rows, view=view)
        if photo:
            name = f'{team}-{stage}.webp'
            images[name] = picture(out, name, actor.evaluate(PHOTO))
        print(team, stage, rows, view, flush=True)

    def crouch():
        if not actor.evaluate('audit.me.crouching'):
            actor.locator('#touch-crouch').tap()
        for p in tabs:
            wait(p, 'p.crouching&&p.weaponReady')

    def tap(n):
        actor.locator('#use-device').tap()
        for p in tabs:
            wait(p, f'p.pulseSequence==={n}&&p.weaponReady')

    def pause(slot, hide):
        fire = point(actor, '#use-device', 3)
        actor.evaluate('arm', slot)
        finger('Start', fire)
        actor.wait_for_function('ready()', polling=5)
        if hide:
            away.bring_to_front()
        wait(peer, f'p.activeSlot==={slot}&&!p.crouching')
        actor.wait_for_timeout(815)
        snap('gap' + str(slot), True)
        actor.evaluate('flush()')
        if hide:
            actor.bring_to_front()
            actor.wait_for_function("document.hasFocus()&&!document.getElementById('released').hidden")
            target = actor.evaluate("""()=>{
              for(let x=100;x<540;x+=15)for(let y=65;y<260;y+=15)
                if(document.elementFromPoint(x,y)?.id==='arena-view')return {x,y,id:5};
              throw Error('no visible canvas');
            }""")
            finger('Start',target)
            finger('End',target)
            actor.wait_for_function("document.getElementById('released').hidden")
        wait(actor, f'p.activeSlot==={slot}&&p.weaponReady')
        actor.wait_for_function('s=>cold.steps.at(-1).slot===s', arg=slot)
        actor.wait_for_timeout(370)
        snap('held' + str(slot), True)
        finger('End',fire)
        actor.wait_for_timeout(450)
        snap('end' + str(slot))

    crouch()
    tap(1)
    tap(2)
    snap('before',True)
    pause(18,True)
    cdp.send('Emulation.setFocusEmulationEnabled', {'enabled': True})
    center(peer)
    focus(actor)
    crouch()
    for n in (4, 5, 6):
        tap(n)
    pause(33,False)
    tap(8)
    actor.locator('#reload-device').tap()
    for p in tabs:
        wait(p, 'p.longAmmo.reloadCompletedSequence===1')
    actor.wait_for_timeout(250)
    snap('fresh',True)
    assert before == actor.evaluate(identity)
    away.close()
    cdp.detach()
    traces = []
    for p in (actor,peer):
        assert p.evaluate(SETTINGS) == DEFAULT
        row = p.evaluate('track')
        drawn = p.evaluate('cold.read()')
        row['render'] = {k:drawn[k] for k in ('steps','frames','wrong')}
        traces.append(row)
        print(team, row['gaps'], row['focus'], row['cues'], flush=True)
    assert not errors, len(errors)
    for p in tabs:
        p.context.close()
    return dict(team=team, states=states, images=images, sameSeat=True, actor=traces[0], peer=traces[1])


def run(game, receipt, out):
    from playwright.sync_api import sync_playwright
    from lastseat_browser import DEFAULT
    from verify_web_package import environment, hashes, local_game
    inventory = game/'SHA256SUMS'
    assert digest(inventory) == receipt['inventorySha256']
    assert digest(game/'PrismYard.Server.dll') == receipt['serverSha256']
    files = dict({s[66:]: s[:64] for s in inventory.read_text('utf8').splitlines()},
                 SHA256SUMS=receipt['inventorySha256'])
    assert hashes(game) == files
    out.mkdir(parents=True, exist_ok=False)
    with TemporaryDirectory() as tmp, sync_playwright() as pw:
        work = Path(tmp)
        with local_game(work, game, environment(work)) as host, pw.chromium.launch(
                channel='chrome', args=['--mute-audio','--disable-background-networking']) as browser:
            url = f'http://127.0.0.1:{host.port}'
            rows = [exercise(browser, url, out, receipt, side) for side in (0,1)]
            version = browser.version
    assert hashes(game) == files
    return dict(commit=receipt['commit'], archiveSha256=receipt['sha256'], chrome=version,
                inventorySha256=receipt['inventorySha256'], serverSha256=receipt['serverSha256'],
                mode='gun-game', world='depot', revision=receipt['worlds']['depot'],
                loopbackOnly=True, sound=DEFAULT, rows=rows, viewport=[640,320])


def verify_controls(actor, peer):
    """The other hand resumes play while the original Fire contact stays down."""
    assert all(not peer[k] for k in ('events', 'focus', 'sent', 'gaps'))
    assert actor['focus'] == [['blur', True, False, True], ['focus', True, True, True]]

    def tap(control, other=0):
        return [['pointerdown', control, True, None, other + 1],
                ['pointerup', control, True, None, other]]

    fire = tap('use-device')
    crouch = tap('touch-crouch')
    events = crouch + fire * 2 + [['pointerdown', 'use-device', True, 18, 1]]
    events += tap('arena-view', 1) + [fire[1]] + crouch + fire * 3
    events += [['pointerdown', 'use-device', True, 33, 1], fire[1]] + fire
    assert actor['events'] == events + tap('reload-device')
    assert len(actor['gaps']) == 2
    for index, (gap, expected) in enumerate(zip(actor['gaps'], ([18,19,2], [33,18,6]))):
        assert gap[:3] == expected
        assert gap[3] >= 800 and gap[4] >= 2
        # Headless mobile Chrome changes focus without hiding the document.
        assert gap[5:8] == [True, bool(index), False]
        assert gap[8] >= 350
    slots = [19]*3 + [18]*4 + [33]
    assert actor['sent'] == [['pulse', s, s, False] for s in slots] + [['reload', 33, 33, False]]
    cues = [['pulse', s, n] for n, s in enumerate(slots, 1)]
    assert actor['cues'] == peer['cues'] == cues + [['long-reload-complete', 33, 8]]


def verify_render(trace, stages):
    render = trace['render']
    assert render['frames'] > 0 and render['wrong'] == 0 and len(render['steps']) == 3
    for step, (slot, spawn, stage, label, ammo) in zip(render['steps'], stages):
        assert step['slot'] == slot and step['spawn'] == spawn
        assert step['stage'] == stage and step['name'] == label and step['ammo'] == ammo
        assert step['finish'] is None
        assert re.fullmatch('[0-9a-f]{64}', step['actual']) and step['actual'] == step['expected']
    return render['frames']


def verify(data, folder):
    """Recheck the promotion, stale release, reload and canvas evidence offline."""
    if not __debug__:
        raise RuntimeError('Enable assertions for the evidence check.')
    assert not re.search(r'https?://|wss?://|@|profileId|password|returnProof|cookie|token|SF-[0-9a-f]{8}',
                         json.dumps(data), re.I)
    assert re.fullmatch('[0-9a-f]{40}', data['commit'])
    for field in ('archiveSha256', 'inventorySha256', 'serverSha256', 'revision'):
        assert re.fullmatch('[0-9a-f]{64}', data[field])
    assert re.fullmatch(r'\d+(?:\.\d+){3}', data['chrome'])
    assert data['loopbackOnly'] and data['world'] == 'depot' and data['mode'] == 'gun-game'
    assert data['sound'] == [65, False, False, False] and data['viewport'] == [640,320]
    assert [r['team'] for r in data['rows']] == list(TEAMS)
    frames, delays, releases = 0, [], []
    for i, row in enumerate(data['rows']):
        assert row['sameSeat']
        actor, peer = row['actor'], row['peer']
        verify_controls(actor, peer)
        delays.extend(g[3] for g in actor['gaps'])
        releases.extend(g[8] for g in actor['gaps'])
        spawn, victim = 2 - i, 1 + i
        frames += verify_render(actor, [(19, spawn, '1/3', 'M4A4', [12,24,0]),
                                        (18, spawn, '2/3', 'Five-SeveN', [10,20,3]),
                                        (33, spawn, '3/3', 'AK-47', [12,24,7])])
        frames += verify_render(peer, [(19, victim+n, '1/3', 'M4A4', [12,24,0]) for n in range(3)])
        # Match the actual incoming sequences on both sockets, independent
        # of the queued delivery to the actor and independent of the HUD.
        edges = [[19,n,12-n,24,0,0,spawn,victim,0] for n in range(3)]
        edges += [[18,n,13-n,20,0,0,spawn,victim+1,0] for n in range(3,7)]
        edges += [[33,n,19-n,24,0,0,spawn,victim+2,0] for n in (7,8)]
        edges += [[33,8,11,24,1,0,spawn,victim+2,0], [33,8,12,23,1,1,spawn,victim+2,0]]
        assert actor['edges'] == peer['edges'] == edges

        weapons = {19: ['1/3','M4A4'], 18: ['2/3','Five-SeveN'], 33: ['3/3','AK-47']}

        def snap(n, remote=None, delayed=False):
            def state(edge):
                return edge[:4] + [False, *edge[4:6], edge[1] in (2,6)]
            slot = edges[n][0]
            return dict(players=[state(edges[n]), state(edges[n if remote is None else remote])],
                        view=[slot, *weapons[slot], delayed])

        assert row['states'] == dict(before=snap(2), gap18=snap(2,3), held18=snap(3), end18=snap(3),
                                     gap33=snap(6,7,True), held33=snap(7), end33=snap(7), fresh=snap(-1))
        labels = ('before','gap18','held18','gap33','held33','fresh')
        assert set(row['images']) == {f"{row['team']}-{tag}.webp" for tag in labels}
        for name, stamp in row['images'].items():
            file = Path(folder)/name
            assert file.read_bytes()[8:12] == b'WEBP' and digest(file) == stamp
    return dict(rooms=2, promotions=4, respawns=4, shots=16, reloads=2, unintended=0, images=12,
                frames=frames, delaysMs=delays, releaseAfterRecoveryMs=releases)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    for key in ('game','receipt','out'):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    if not __debug__ or args.out.exists() or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and choose an unused output directory outside the game.')
    report = run(args.game.resolve(), json.loads(args.receipt.read_bytes()), args.out.resolve())
    print(verify(report, args.out))
    save(args.out/'summary.json', report)
