"""Hold touch Fire across a delayed Gun Game victory, tab change, release and replay."""
from argparse import ArgumentParser
from pathlib import Path
import json
import re
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
from roundtrip_series import TEAMS, center, digest, focus, join, save, setup


# Only the shooter queues the result. The opponent sees the live socket,
# and all original packets are delivered to the shooter in order.
WATCH = """team=>{
  const pending=[], fingers=new Set();
  const q=window.track={edges:[],events:[],sent:[],cues:[],focus:[]};
  const now=()=>Math.floor(performance.now());
  let armed,start,socket,fire,recovered,quiet=false;
  window.quiet=()=>quiet=true;
  window.delivered=null;
  window.arm=()=>armed=true;
  window.ready=()=>pending.length>0;
  window.flush=()=>{
    q.gap=[now()-start,pending.length,fingers.has(fire),document.hasFocus(),document.hidden];
    armed=false;
    for(const msg of pending.splice(0))socket.dispatchEvent(new MessageEvent('message',{data:msg}));
    recovered=now();
  };
  for(const type of ['pointerdown','pointerup','pointercancel'])addEventListener(type,e=>{
    if(e.pointerType!=='touch')return;
    const button=e.target.closest('button,canvas')?.id;
    if(type==='pointerdown'){
      fingers.add(e.pointerId);
      if(button==='use-device')fire=e.pointerId;
    }else{
      fingers.delete(e.pointerId);
      if(e.pointerId===fire&&recovered){
        q.released=[now()-recovered,delivered.phase];
        recovered=null;
      }
    }
    q.events.push([type,button,e.isTrusted,delivered?.phase,fingers.size]);
  },true);
  for(const type of ['blur','focus'])addEventListener(type,e=>{
    if(e.target!==window||!fingers.has(fire))return;
    if(type==='blur')quiet=true;
    q.focus.push([type,e.isTrusted,document.hasFocus(),pending.length>0]);
  },true);
  addEventListener('prism:audio-cue',({detail:d})=>{
    if(['pulse','long-hit','long-reload-complete','long-empty'].includes(d.cue))
      q.cues.push([d.cue,d.slot,d.pulseSequence,delivered?.phase]);
  });
  window.WebSocket=class extends WebSocket{
    constructor(...args){
      super(...args);
      socket=this;
      this.addEventListener('message',e=>{
        const s=JSON.parse(e.data);
        if(s.type!=='state'||s.phase==='waiting')return;
        if(!e.isTrusted){window.delivered=s;return}
        if(s.players.length!==2||s.players.some(p=>p.isBot)||s.heldCount)
          throw Error('unexpected seats');
        const p=s.players.find(p=>p.team===team),other=s.players.find(p=>p.team!==team);
        const a=p.longAmmo;
        const row=[s.phase,s.winner,s.scores[team],s.scores[other.team],p.activeSlot,p.pulseSequence,
          a.loaded,a.reserve,a.reloadStartedSequence,a.reloadCompletedSequence,p.spawnSequence,
          other.spawnSequence,other.pulseSequence];
        if(String(q.edges.at(-1))!==String(row))q.edges.push(row);
        if(armed&&(s.phase==='finished'||pending.length)){
          if(!pending.length)start=now();
          pending.push(e.data);
          e.stopImmediatePropagation();
        }else window.delivered=s;
      },true);
    }
    send(raw){
      const c=JSON.parse(raw);
      if(['pulse','restart','jump','reload','equip','ping'].includes(c.type)||
        (quiet&&c.type==='input'&&(c.forward||c.strafe||c.sprint||c.crouch)))
        q.sent.push([c.type,c.seenSlot??null,delivered?.phase,pending.length>0,q.events.length]);
      return super.send(raw);
    }
  };
}"""

STATE = """team=>{
  const s=delivered,p=s.players.find(p=>p.team===team),a=p.longAmmo;
  const el=id=>document.getElementById(id);
  const visible=id=>el(id).getClientRects().length>0;
  const rounds=el('reload-device').textContent.match(/(\\d+)\\/\\d+ \\+(\\d+)/);
  return {displayAmmo:visible('reload-device')&&rounds?rounds.slice(1).map(Number):null,
    cues:track.cues.filter(c=>c[0]==='pulse').length,
    title:visible('restart')?el('phase-title').textContent:null,
    result:[s.phase,s.winner,s.matchCompleted,s.scores.cyan,s.scores.amber],
    weapon:[p.activeSlot,p.pulseSequence,a.loaded,a.reserve,a.reloading],
    pose:s.players.map(r=>[r.x,r.z,r.crouching,r.sprinting]),
    hud:[el('cyan-score').textContent,el('amber-score').textContent,el('gun-stage').textContent,
      visible('restart')?el('restart-label').textContent:null,visible('use-device'),
      el('released').hidden,el('control-hint').textContent.includes('Connection delayed')]};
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
    join(tabs, 'gun-game', 'LT-' + token_hex(4))
    for page in tabs:
        assert page.evaluate('audit.state.mapRevision') == receipt['worlds']['depot']
        assert page.evaluate('audit.state.gunGame.slots') == [19, 18, 33]
    actor, peer = tabs[side], tabs[1-side]
    assert actor.evaluate('audit.me.team') == team
    identity = '[audit.state.matchId,audit.state.roundId,audit.id,audit.me.spawnSequence]'
    before = actor.evaluate(identity)
    # Use keyboard positioning only to line up the players. All shots,
    # stance taps, resume and replay actions use Chrome touch input.
    center(actor)
    cdp = actor.context.new_cdp_session(actor)
    cdp.send('Emulation.setFocusEmulationEnabled', {'enabled': False})
    away = actor.context.new_page(background=True)

    def finger(action, pt):
        cdp.send('Input.dispatchTouchEvent', dict(type='touch' + action, touchPoints=[pt]))

    def wait(page, condition):
        page.wait_for_function('team=>audit.state.players.some(p=>p.team===team&&(' +
                               condition + '))', arg=team, polling=8)

    def snap(stage, photo=False):
        rows = [page.evaluate(STATE, team) for page in (actor, peer)]
        states[stage] = rows
        if photo:
            name = f'{team}-{stage}.webp'
            images[name] = picture(out, name, actor.evaluate(PHOTO))
        print(team, stage, rows[0]['result'], rows[1]['result'], rows[0]['weapon'], flush=True)

    def crouch():
        if not actor.evaluate('audit.me.crouching'):
            actor.locator('#touch-crouch').tap()
        for p in tabs:
            wait(p, 'p.crouching&&p.weaponReady')

    def tap(n):
        actor.locator('#use-device').tap()
        for p in tabs:
            wait(p, f'p.pulseSequence==={n}&&p.weaponReady')

    for shots in ((1, 2, 3), (4, 5, 6, 7), (8, 9)):
        center(peer)
        focus(actor)
        crouch()
        for n in shots:
            tap(n)
    snap('before', True)
    fire = point(actor, '#use-device', 3)
    actor.evaluate('arm()')
    finger('Start', fire)
    actor.wait_for_function('ready()', polling=5)
    away.bring_to_front()
    peer.wait_for_function("audit.state.phase==='finished'")
    actor.wait_for_function('!document.hasFocus()', polling=5)
    peer.evaluate('quiet()')
    actor.bring_to_front()
    actor.wait_for_function("document.hasFocus()&&!document.getElementById('released').hidden")
    # Resume by touching the arena with another finger before updates
    # time out. Leave Fire held while the delayed-connection warning appears.
    target = actor.evaluate("""()=>{
      for(let x=100;x<540;x+=15)for(let y=65;y<260;y+=15)
        if(document.elementFromPoint(x,y)?.id==='arena-view')return {x,y,id:5};
      throw Error('no visible canvas');
    }""")
    finger('Start',target)
    finger('End',target)
    actor.wait_for_function("document.getElementById('released').hidden")
    actor.wait_for_timeout(820)
    actor.wait_for_function("document.getElementById('control-hint').textContent.includes('Connection delayed')")
    snap('gap', True)
    actor.evaluate('flush()')
    actor.wait_for_function("delivered.phase==='finished'")
    actor.wait_for_timeout(400)
    snap('held')
    finger('End',fire)
    actor.wait_for_timeout(450)
    snap('released')
    assert before == actor.evaluate(identity)
    actor.locator('#restart').tap()
    for p in tabs:
        p.wait_for_function("audit.state.phase==='playing'")
    actor.wait_for_timeout(610)
    snap('replay', True)
    after = actor.evaluate(identity)
    assert after[0] != before[0] and after[1] != before[1]
    assert after[2] == before[2] and after[3] == before[3]+1
    tap(11)
    actor.wait_for_timeout(460)
    snap('fresh', True)
    away.close()
    cdp.detach()
    traces = []
    for p in (actor,peer):
        assert p.evaluate(SETTINGS) == DEFAULT
        row = p.evaluate('track')
        drawn = p.evaluate('cold.read()')
        row['render'] = {k:drawn[k] for k in ('steps','frames','wrong')}
        traces.append(row)
        print(team, row.get('gap'), row.get('released'), drawn['frames'], 'frames', flush=True)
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
    assert all(not peer[k] for k in ('events', 'focus', 'sent'))
    assert 'gap' not in peer and 'released' not in peer
    # Headless mobile Chrome loses focus but the document stays visible.
    assert actor['focus'] == [['blur', True, False, True], ['focus', True, True, True]]
    gap = actor['gap']
    assert gap[0] >= 800 and gap[1] >= 2 and gap[2:] == [True, True, False]
    age, phase = actor['released']
    assert age >= 380 and phase == 'finished'

    def tap(button, phase='playing', held=0):
        return [['pointerdown', button, True, phase, held+1],
                ['pointerup', button, True, phase, held]]

    fire = tap('use-device')
    events = tap('touch-crouch') + fire * 9 + [fire[0]]
    events += tap('arena-view', held=1) + [tap('use-device', 'finished')[1]]
    assert actor['events'] == events + tap('restart', 'finished') + fire
    # The last field counts trusted pointer edges at command time. Only
    # releasing the separate Play again tap may send a restart request.
    slots = [19]*3 + [18]*4 + [33]*3
    sent = [['pulse', slot, 'playing', False, 2*n+1] for n, slot in enumerate(slots, 1)]
    sent += [['restart', None, 'finished', False, 26], ['pulse', 19, 'playing', False, 27]]
    assert actor['sent'] == sent
    cues = [[kind, slot, n, 'finished' if n == 10 else 'playing']
            for n, slot in enumerate(slots, 1) for kind in ('pulse', 'long-hit')]
    assert actor['cues'] == peer['cues'] == cues + [['pulse', 19, 11, 'playing']]


def verify_edges(row, spawn, victim):
    # Incoming states, collected before the shooter's delivery queue.
    edges = []
    for n in range(11):
        score = int(n >= 3) + int(n >= 7) + int(n == 10)
        slot, loaded, reserve = ((19, 12-n, 24) if n < 3 else
                                 (18, 13-n, 20) if n < 7 else (33, 19-n, 24))
        phase = ['finished', row['team']] if n == 10 else ['playing', None]
        edges.append([*phase, score, 0, slot, n, loaded, reserve, 0, 0, spawn, victim+score, 0])
    for n in (10, 11):
        edges.append(['playing', None, 0, 0, 19, n, 22-n, 24, 0, 0, spawn+1, victim+4, 0])
    assert row['actor']['edges'] == row['peer']['edges'] == edges


def verify_states(row, side):
    team, states = row['team'], row['states']
    assert set(states) == {'before', 'gap', 'held', 'released', 'replay', 'fresh'}
    assert states['held'] == states['released']
    assert states['gap'][1] == states['held'][1]
    spawns = [[2.15, -8, False, False], [2.15, 8, False, False]]
    for stage, pair in states.items():
        assert len(pair) == 2
        for peer, view in enumerate(pair):
            delayed = stage == 'gap' and not peer
            finished = stage in ('held', 'released') or (stage == 'gap' and peer == 1)
            new = stage in ('replay', 'fresh')
            score = [0, 0]
            score[side] = 0 if new else 3 if finished else 2
            assert view['result'] == ['finished' if finished else 'playing',
                                      team if finished else None, finished, *score]
            assert view['title'] == (team.capitalize() + ' wins!' if finished else None)
            weapon = {'replay': [19,10,12], 'fresh': [19,11,11]}.get(
                stage, [33,10,9] if finished else [33,9,10])
            assert view['weapon'] == [*weapon, 24, False] and view['cues'] == weapon[1]
            display = [12 if peer else weapon[2], 24]
            assert view['displayAmmo'] == (None if finished else display)
            assert view['hud'] == [str(score[0]), str(score[1]), '1/3' if new or peer else '3/3',
                                   'Play again' if finished else None, not finished, True, delayed]
            pose = view['pose']
            if stage == 'replay':
                assert pose == spawns
            if stage == 'fresh':
                # Only the new M4A4 shot can produce recoil at the new spawn.
                assert pose[1-side] == spawns[1-side]
                x, z, crouch, sprint = pose[side]
                assert abs(x-2.15) < .001 and abs(z-spawns[side][1]*8.175/8) < .002
                assert not crouch and not sprint
            if finished:
                assert pose == states['held'][0]['pose'] and pose[1-side] == spawns[1-side]


def verify_render(trace, stages):
    render = trace['render']
    assert render['frames'] > 0 and render['wrong'] == 0 and len(render['steps']) == len(stages)
    for step, (slot, spawn, stage, label, ammo) in zip(render['steps'], stages):
        assert step['slot'] == slot and step['spawn'] == spawn
        assert step['stage'] == stage and step['name'] == label and step['ammo'] == ammo
        assert step['finish'] is None
        assert re.fullmatch('[0-9a-f]{64}', step['actual']) and step['actual'] == step['expected']
    return render['frames']


def verify(data, folder):
    """Recheck the delayed win, release, replay and canvas evidence offline."""
    if not __debug__:
        raise RuntimeError('Enable assertions for the evidence check.')
    assert not re.search(r'https?://|wss?://|@|profileId|password|returnProof|cookie|token|LT-[0-9a-f]{8}',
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
        delays.append(actor['gap'][0])
        releases.append(actor['released'][0])
        spawn, victim = 2 - i, 1 + i
        verify_edges(row, spawn, victim)
        verify_states(row, i)
        frames += verify_render(actor, [(19, spawn, '1/3', 'M4A4', [12,24,0]),
                                        (18, spawn, '2/3', 'Five-SeveN', [10,20,3]),
                                        (33, spawn, '3/3', 'AK-47', [12,24,7]),
                                        (19, spawn+1, '1/3', 'M4A4', [12,24,10])])
        frames += verify_render(peer, [(19, victim+n, '1/3', 'M4A4', [12,24,0])
                                       for n in (0,1,2,4)])
        labels = ('before', 'gap', 'replay', 'fresh')
        assert set(row['images']) == {f"{row['team']}-{tag}.webp" for tag in labels}
        for name, stamp in row['images'].items():
            file = Path(folder)/name
            assert file.read_bytes()[8:12] == b'WEBP' and digest(file) == stamp
    return dict(rooms=2, wins=2, replays=2, shots=22, unintended=0, images=8,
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
