"""Measure an AK-47 sprint, crouched reload and fresh fire from both Depot spawns."""
from argparse import ArgumentParser
from pathlib import Path
import json
import re
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
from roundtrip_series import TEAMS, digest, focus, join, save, setup


# Compare actual room time and position on both sockets. No artificial
# frames, input timestamps, motion or player state are injected.
WATCH = """async team=>{
  const {ArenaView}=await import('/arena.js');
  const {MovementView}=await import('/movement-view.js');
  const {HeldDeviceView}=await import('/loadout-view.js');
  const q=window.pace={trail:[],sent:[],events:[],sounds:[],frames:0,views:{},split:0};
  const actor=audit.me.team===team;
  const home=audit.state.players.find(p=>p.team===team);
  const xyz=p=>[Math.round(p.x*1e5),Math.round(p.z*1e5)];
  let state=audit.state,lastMove;
  const observe=s=>{
    const p=s.players.find(p=>p.team===team),a=p.longAmmo;
    if(s.phase!=='playing'||s.activeCount!==2||s.heldCount||s.players.some(v=>v.isBot)||
       p.id!==home.id||p.spawnSequence!==home.spawnSequence||p.y!==home.y||!p.grounded||
       p.activeSlot!==33||p.moveScale!==1||p.wallContactSequence||a.emptySequence||
       a.reloadDurationMs!==1350||Math.abs(p.yaw-home.yaw)>.0001)
       throw Error('unexpected movement or seat');
    q.trail.push([s.inputTimeMs,...xyz(p),p.sprinting,p.crouching,a.accuracy,p.pulseSequence,a.loaded,
      a.reserve,a.reloadStartedSequence,a.reloadCompletedSequence,a.reloading,a.reloadRemainingMs]);
  };
  observe(state);
  Object.defineProperty(audit,'state',{get:()=>state,set:s=>{state=s;observe(s)},configurable:true});
  // Restore the shared observer before closing either seat. The remaining
  // page can otherwise see a legitimate roster change during teardown.
  window.endPace=()=>Object.defineProperty(audit,'state',{value:state,writable:true,configurable:true});
  const send=WebSocket.prototype.send;
  WebSocket.prototype.send=function(raw){
    const c=JSON.parse(raw);
    if(c.type==='input'){
      const move=[c.forward,c.strafe,!!c.sprint,!!c.crouch];
      if(String(lastMove)!==String(move)){q.sent.push(move);lastMove=move}
    }else if(['jump','pulse','reload','equip','ping'].includes(c.type))q.sent.push([c.type,c.seenSlot]);
    return send.call(this,raw);
  };
  addEventListener('prism:audio-cue',({detail:d})=>{
    if(['pulse','long-reload-complete','long-empty'].includes(d.cue))
      q.sounds.push([d.cue,d.slot,d.pulseSequence,d.actorId===d.listenerId]);
  });
  for(const type of ['pointerdown','pointerup','pointercancel'])addEventListener(type,e=>{
    if(e.pointerType==='touch')q.events.push([type,e.target.closest('button,#touch-stick')?.id,e.isTrusted,e.isPrimary]);
  },true);
  if(!actor){
    // Use the remote player's interpolated pose actually submitted to
    // the peer renderer. The world geometry may still occlude this pose.
    const peers=MovementView.prototype.peers;
    q.remote=[];
    MovementView.prototype.peers=function(){
      const scene=peers.apply(this,arguments);
      const other=scene.find(p=>p.id===home.id);
      if(other){
        const pose=[other.activeSlot,other.sprinting,other.crouching,other.pulseSequence,other.longAmmo.reloading];
        if(String(q.remote.at(-1))!==String(pose))q.remote.push(pose);
        q.frames++;
      }
      return scene;
    };
    return;
  }
  let cam,hand;
  const sample=MovementView.prototype.sample;
  MovementView.prototype.sample=function(p,t,active){
    const v=sample.apply(this,arguments);
    if(active&&p.id===home.id)cam=v;
    return v;
  };
  const draw=HeldDeviceView.prototype.draw;
  HeldDeviceView.prototype.draw=function(ctx,p,t,light,motion,f){
    if(ctx.canvas.id!=='arena-view'||p.id!==home.id)return draw.apply(this,arguments);
    if(!f?.sprite?.gun||p.activeSlot!==33)throw Error('unexpected held firearm');
    const layers=[];
    const paint=ctx.drawImage;
    ctx.drawImage=function(source,...args){
      layers.push(source);
      return paint.call(this,source,...args);
    };
    try{draw.apply(this,arguments)}finally{ctx.drawImage=paint}
    const split=layers.length===3;
    if(split){
      const parts=f.sprite.reloadLayers();
      if(!p.longAmmo.reloading||layers[0]!==parts.magazine||layers[1]!==parts.receiver||
         layers[2]!==parts.support)throw Error('incorrect hand layers');
      q.split++;
    }else if(layers.length!==1||layers[0]!==f.sprite.surface)throw Error('incorrect held surface');
    hand=[Math.round(f.carryAngle*1000),split,p.pulseSequence,p.longAmmo.loaded];
  };
  const images={};
  window.capture=name=>{
    const canvas=document.createElement('canvas'),src=document.getElementById('arena-view');
    canvas.width=600;
    canvas.height=Math.round(canvas.width*src.height/src.width);
    canvas.getContext('2d').drawImage(src,0,0,canvas.width,canvas.height);
    images[name]=canvas;
    return q.views[name]=window.view;
  };
  window.picture=name=>images[name].toDataURL('image/webp',.86).split(',')[1];
  const render=ArenaView.prototype.render;
  ArenaView.prototype.render=function(p,others,yaw,t,active){
    cam=hand=null;
    const result=render.apply(this,arguments);
    if(!active||p.id!==home.id||this.canvas.id!=='arena-view')return result;
    q.frames++;
    if(!cam||!hand)throw Error('missing camera or hand');
    const el=id=>document.getElementById(id),stick=el('touch-stick');
    window.view={tick:q.trail.at(-1),frame:q.frames,hand,
      camera:[...xyz(cam),Math.round(cam.crouchFraction*1000)],
      pad:[stick.hasAttribute('data-moving'),stick.hasAttribute('data-running'),
           el('touch-crouch').getAttribute('aria-pressed')==='true',el('released').hidden],
      label:el('reload-device').textContent};
    return result;
  };
}"""


def exercise(browser, url, out, receipt, side):
    from changeover_tabs import picture
    from focusreturn_touch import Touch
    from lastseat_browser import DEFAULT, SETTINGS
    from sidestep_motion import Fingers
    team = TEAMS[side]
    errors, images = [], {}
    tabs = setup(Touch(browser), url, errors)
    join(tabs, 'casual', 'MP-' + token_hex(4))
    actor, peer = tabs[side], tabs[1-side]
    assert actor.evaluate('audit.me.team') == team
    focus(actor)
    actor.locator('#loadout-toggle').tap()
    actor.locator('#loadout-options [data-slot="33"]').tap()
    for page in tabs:
        assert page.evaluate('audit.state.mapRevision') == receipt['worlds']['depot']
        page.wait_for_function("team=>audit.state.players.some(p=>p.team===team&&p.activeSlot===33&&p.weaponReady)", arg=team)
    actor.locator('#round-start').wait_for(state='hidden')
    focus(actor)
    actor.wait_for_timeout(420)
    for page in tabs:
        page.evaluate(WATCH, team)
    fingers = Fingers(actor)
    direction = 1 if side == 0 else -1

    def move(extent):
        x, y, r = actor.locator('#touch-stick').evaluate("""el=>{
          const b=el.getBoundingClientRect();
          return [b.left+b.width/2,b.top+b.height/2,b.width/2];
        }""")
        fingers.event('Start', 1, x, y)
        fingers.event('Move', 1, x+direction*extent*r, y)

    def snap(stage):
        v = actor.evaluate('capture', stage)
        print(team, stage, v['tick'], v['camera'], v['hand'], flush=True)

    def wait(test):
        actor.wait_for_function('()=>'+test, polling=8)

    wait('!!window.view')
    snap('ready')
    move(.55)
    wait('view.tick[1]>560000')
    snap('walk')
    fingers.event('End')
    wait("audit.me.longAmmo.accuracy==='steady'")
    fingers.tap('use-device')
    wait('audit.me.pulseSequence===1&&audit.me.weaponReady')
    actor.wait_for_timeout(360)
    move(-.98)
    wait('audit.me.sprinting')
    actor.wait_for_timeout(670)
    snap('sprint')
    fingers.tap('touch-crouch')
    wait('audit.me.crouching')
    actor.wait_for_timeout(470)
    snap('low')
    fingers.tap('reload-device')
    wait('view.hand[1]&&view.tick[12]>0&&view.tick[12]<740')
    snap('reload')
    wait('audit.me.longAmmo.reloadCompletedSequence===1&&view.hand[3]===12')
    snap('loaded')
    fingers.tap('use-device')
    wait('audit.me.pulseSequence===2&&view.hand[2]===2')
    snap('shot')
    fingers.event('End')
    wait("audit.me.longAmmo.accuracy==='braced'")
    actor.wait_for_timeout(425)
    snap('braced')
    fingers.tap('touch-crouch')
    actor.wait_for_timeout(490)
    snap('rest')
    fingers.channel.detach()
    for p in tabs:
        assert p.evaluate(SETTINGS) == DEFAULT
    a, b = [p.evaluate('pace') for p in (actor, peer)]
    print(team, a['frames'], b['frames'], 'reload layers', a['split'], flush=True)
    assert not errors, len(errors)
    for tag in a['views']:
        name = f'{team}-{tag}.webp'
        images[name] = picture(out, name, actor.evaluate('picture', tag))
    for p in tabs:
        p.evaluate('()=>{endPace()}')
    for p in tabs:
        p.context.close()
    assert not errors, len(errors)
    return dict(team=team, actor=a, peer=b, images=images, errors=len(errors))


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
                mode='casual', world='depot', revision=receipt['worlds']['depot'],
                loopbackOnly=True, sound=DEFAULT, rows=rows, viewport=[640,320])


STAGES = ('ready', 'walk', 'sprint', 'low', 'reload', 'loaded', 'shot', 'braced', 'rest')


def controls(actor, peer, direction):
    def tap(name, primary=True):
        return [['pointerdown', name, True, primary], ['pointerup', name, True, primary]]

    stick = tap('touch-stick')
    assert actor['events'] == (stick + tap('use-device') + [stick[0]] + tap('touch-crouch', False)
                               + tap('reload-device', False) + tap('use-device', False) + [stick[1]]
                               + tap('touch-crouch'))
    stop = [0, 0, False, False]
    assert actor['sent'] == [[0, direction, False, False], stop, ['pulse', 33],
                             [0, -direction, True, False], [0, -direction, False, True],
                             ['reload', 33], ['pulse', 33], [0, 0, False, True], stop]
    assert not peer['sent'] and not peer['events']
    for seat, own in ((actor, True), (peer, False)):
        assert seat['sounds'] == [['pulse', 33, 1, own], ['long-reload-complete', 33, 1, own],
                                  ['pulse', 33, 2, own]]


def verify_trail(actor, peer, direction):
    # One page can start observing one update earlier or finish later.
    # Match every common receipt, including all intermediate reload ticks.
    a, b = actor['trail'], peer['trail']
    start, end = max(a[0][0], b[0][0]), min(a[-1][0], b[-1][0])
    trail = [t for t in a if start <= t[0] <= end]
    assert trail == [t for t in b if start <= t[0] <= end]
    assert trail[0][1:3] == [215000, -800000*direction]
    assert abs(trail[-1][2]+835000*direction) < 30  # Two 0.175 recoil impulses.
    assert all(x[0] <= y[0] for x, y in zip(trail, trail[1:]))
    phases = []
    for sample in trail:
        # Group by ammo, stance and server accuracy. Counters must show
        # exactly one reload, with no movement pause or second equip.
        phase = sample[3:12]
        if phases and phases[-1] == phase:
            continue
        phases.append(phase)
    ready = [False, False, 'steady']
    low = [False, True, 'moving']
    full = [0, 12, 24, 0, 0, False]
    spent = [1, 11, 24, 0, 0, False]
    fresh = [2, 11, 23, 1, 1, False]
    expected = [ready + full, [False, False, 'moving'] + full, ready + full, ready + spent,
                [True, False, 'sprinting'] + spent, low + spent, low + [1, 11, 24, 1, 0, True],
                low + [1, 12, 23, 1, 1, False], low + fresh, [False, True, 'braced'] + fresh,
                ready + fresh]
    assert phases == expected
    pose = [[33, p[0], p[1], p[3], p[8]] for p in expected]
    assert peer['remote'] == [v for i, v in enumerate(pose) if not i or v != pose[i-1]]
    loading = [s for s in trail if s[11]]
    assert len(loading) >= 8 and all(x[12] >= y[12] > 0 for x, y in zip(loading, loading[1:]))
    completed = next(s for s in trail if s[10])
    elapsed = completed[0]-loading[0][0]
    offset = (loading[0][1]-completed[1])/100000
    assert loading[0][12] == 1350 and 1349 <= elapsed <= 1600
    assert abs(offset - elapsed*.003) < .02
    return round(offset, 3)


def verify_views(actor):
    views, trail = actor['views'], actor['trail']
    assert set(views) == set(STAGES)
    frames = [views[k]['frame'] for k in STAGES]
    assert frames == sorted(set(frames)) and 0 < frames[0] < frames[-1] <= actor['frames']
    assert 0 < actor['split'] < actor['frames']
    for i, tag in enumerate(STAGES):
        v = views[tag]
        row = v['tick']
        assert row in trail
        _, x, z, sprint, low, accuracy, shots, loaded, reserve, _, _, reload, remaining = row
        assert (sprint, low, reload) == (tag == 'sprint', 3 <= i <= 7, tag == 'reload')
        assert shots == (0 if i < 2 else 1 if i < 6 else 2)
        assert (loaded, reserve) == ((12-shots, 24) if i < 5 else (13-shots, 23))
        assert accuracy == ('moving' if i in (1, 3, 4, 5, 6) else 'braced' if i == 7
                            else 'sprinting' if i == 2 else 'steady')
        assert v['hand'] == [-135 if sprint else 0, reload, shots, loaded]
        assert v['pad'] == [1 <= i <= 6, sprint, low, True]
        action = 'Reloading' if reload else 'Reload'
        assert v['label'] == f'{action} · {loaded}/12 +{reserve} · Auto · {accuracy}'
        if reload:
            assert 280 <= remaining < 740
        cx, cz, fraction = v['camera']
        assert fraction == (1000 if low else 0)
        if i in (0, 7, 8):
            assert [cx, cz] == [x, z]
        else:
            assert abs(cx-x) < 150000 and abs(cz-z) < 25000
    assert views['rest']['tick'][1:3] == views['braced']['tick'][1:3]

    # Measure the steady portion after acceleration and before the next
    # gesture. World positions are recorded at 1e-5 units, time in ms.
    speeds = {}
    for tag, target in (('walk', 6), ('sprint', -8.4), ('low', -3), ('reload', -3), ('loaded', -3)):
        end = views[tag]['tick']
        start = next(t for t in trail if t[0] >= end[0]-280)
        elapsed = end[0]-start[0]
        assert elapsed >= 130 and start[3:6] == end[3:6]
        speed = (end[1]-start[1])/(100*elapsed)
        assert abs(speed-target) < .1, (tag, speed)
        speeds[tag] = round(abs(speed), 3)
    return speeds


def verify(data, folder):
    """Reconcile raw player movement, rendered poses, ammo and camera photos offline."""
    from shiftfire_effects import webp_size
    if not __debug__:
        raise RuntimeError('Enable assertions for the evidence check.')
    assert not re.search(r'https?://|wss?://|@|profileId|password|returnProof|resumeProof|cookie|token|MP-[0-9a-f]{8}',
                         json.dumps(data), re.I)
    assert re.fullmatch('[0-9a-f]{40}', data['commit'])
    for name in ('serverSha256', 'archiveSha256', 'inventorySha256', 'revision'):
        assert re.fullmatch('[0-9a-f]{64}', data[name])
    assert re.fullmatch(r'\d+(?:\.\d+){3}', data['chrome'])
    assert data['world'] == 'depot' and data['mode'] == 'casual' and data['loopbackOnly']
    assert data['sound'] == [65, False, False, False] and data['viewport'] == [640, 320]
    assert [r['team'] for r in data['rows']] == list(TEAMS)
    frames = layers = 0
    speeds, distances = [], []
    for i, row in enumerate(data['rows']):
        assert not row['errors']
        actor, peer = row['actor'], row['peer']
        direction = 1-2*i
        controls(actor, peer, direction)
        distances.append(verify_trail(actor, peer, direction))
        speeds.append(verify_views(actor))
        assert peer['frames'] >= len(peer['remote'])
        frames += actor['frames'] + peer['frames']
        layers += actor['split']
        assert set(row['images']) == {f"{row['team']}-{tag}.webp" for tag in STAGES}
        for name, stamp in row['images'].items():
            file = Path(folder)/name
            assert webp_size(file.read_bytes()) == [600, 241] and digest(file) == stamp
    return dict(rooms=2, shots=4, reloads=2, images=18, frames=frames, splitFrames=layers,
                speeds=speeds, reloadTravel=distances)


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
