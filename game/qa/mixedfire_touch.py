"""Hold touch Fire across a delayed last round, dry press and fresh M4A4 magazine."""
from argparse import ArgumentParser
from pathlib import Path
import json
import re
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
from roundtrip_series import TEAMS, digest, focus, join, save, setup
from mixedfire_reload import HINT_ONLY_BUILDS


# Observe authoritative receipts before the gate. Only the shooter receives
# delayed packets. The other browser remains live throughout the test.
WATCH = """async team=>{
  const pending=[], fingers=new Set();
  const q=window.track={edges:[],events:[],sent:[],focus:[],gaps:[],receipts:[]};
  const now=()=>Math.floor(performance.now());
  let target,start,socket,fire,recovered;
  window.delivered=null;
  window.arm=stage=>target=stage;
  window.ready=()=>pending.length>0;
  window.flush=()=>{
    const sample=[target,now()-start,pending.length,fingers.has(fire),document.hasFocus(),document.hidden];
    q.gaps.push(sample);
    target=null;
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
        q.gaps.at(-1).push(now()-recovered);
        recovered=null;
      }
    }
    q.events.push([type,button,e.isTrusted,fingers.size]);
  },true);
  for(const type of ['blur','focus'])addEventListener(type,e=>{
    if(e.target===window&&fingers.has(fire))q.focus.push([type,e.isTrusted,document.hasFocus(),pending.length>0]);
  },true);
  // Keep an independent ledger of actual drawn frames, including the
  // dry press and reload, which change ammo without advancing a shot ID.
  const {ArenaView}=await import('/arena.js');
  const render=ArenaView.prototype.render;
  q.painted=[];
  window.pictures={};
  ArenaView.prototype.render=function(p,others,yaw,t,active){
    const result=render.apply(this,arguments);
    if(!active||this.canvas.id!=='arena-view'||audit.state?.phase!=='playing')return result;
    const n=p.pulseSequence,a=p.longAmmo;
    const row=[p.activeSlot,n,a.loaded,a.reserve,a.emptySequence,a.reloading];
    if(String(row)!==String(q.painted.at(-1)))q.painted.push(row);
    // The first frame may have a zero-age tracer. Capture the next draw.
    if((n===12||n===13)&&!pictures[n]&&effects.shots.at(-1)?.drawn===2)
      pictures[n]=captureCanvas();
    return result;
  };
  window.WebSocket=class extends WebSocket{
    constructor(...args){
      super(...args);
      socket=this;
      this.addEventListener('message',e=>{
        const s=JSON.parse(e.data);
        if(s.type!=='state'||s.phase==='waiting')return;
        const p=s.players.find(p=>p.team===team),other=s.players.find(p=>p.team!==team);
        const a=p.longAmmo;
        const row=[p.activeSlot,p.spawnSequence,p.pulseSequence,a.loaded,a.reserve,a.emptySequence,
          a.reloadStartedSequence,a.reloadCompletedSequence,a.reloading,p.lastLongUse?.outcome??null];
        if(!e.isTrusted){window.delivered=row;return}
        if(s.phase!=='playing'||s.players.length!==2||s.players.some(r=>r.isBot||r.crouching||r.sprinting)||
          s.heldCount||s.scores.cyan||s.scores.amber||other.pulseSequence||other.longAmmo.loaded!==12)
          throw Error('unexpected room or movement');
        if(JSON.stringify(q.edges.at(-1))!==JSON.stringify(row))q.edges.push(row);
        if(p.pulseSequence>q.receipts.length){
          const u=p.lastLongUse;
          q.receipts.push([u.pulseSequence,u.sourceId===p.id,u.slot,u.weaponId,u.outcome,
            [u.x,u.y,u.z].map(v=>Math.round(v*1000))]);
        }
        const stage=p.pulseSequence===13?'fresh':a.reloadCompletedSequence?'loaded':p.pulseSequence===12?'last':null;
        if(target&&(stage===target||pending.length)){
          if(!pending.length)start=now();
          pending.push(e.data);
          e.stopImmediatePropagation();
        }else window.delivered=row;
      },true);
    }
    send(raw){
      const c=JSON.parse(raw);
      if(['pulse','restart','jump','reload','equip','ping'].includes(c.type)||
        (c.type==='input'&&(c.forward||c.strafe||c.sprint||c.crouch)))
        q.sent.push([c.type,c.seenSlot??null,delivered?.[2],pending.length>0,q.events.length]);
      return super.send(raw);
    }
  };
}"""

STATE = """()=>{
  const el=id=>document.getElementById(id),button=el('reload-device');
  return {wire:track.edges.at(-1),visible:delivered,draw:track.painted.at(-1),sounds:effects.audio.length,
    hud:[button.textContent.split(' · ').slice(0,3).join(' · '),button.hasAttribute('data-empty'),
      button.getAttribute('aria-disabled'),el('pulse-status').textContent,el('released').hidden,
      el('control-hint').textContent.includes('Connection delayed')]};
}"""


def exercise(browser, url, out, receipt, side):
    from changeover_tabs import picture
    from coldframe_respawn import PHOTO
    from focusreturn_touch import Touch
    from lastseat_browser import DEFAULT, SETTINGS
    from shiftfire_effects import MEASURE
    from sidestep_fire import center as point
    team = TEAMS[side]
    errors, states, images = [], {}, {}
    tabs = setup(Touch(browser), url, errors)
    for page in tabs:
        page.evaluate('window.captureCanvas=(' + PHOTO + ')')
        page.evaluate(WATCH, team)
        page.evaluate(MEASURE)
    join(tabs, 'casual', 'MF-' + token_hex(4))
    actor, peer = tabs[side], tabs[1-side]
    assert actor.evaluate('audit.me.team') == team
    for page in tabs:
        assert page.evaluate('audit.state.mapRevision') == receipt['worlds']['depot']
    identity = '[audit.state.matchId,audit.state.roundId,audit.id,audit.me.spawnSequence]'
    before = actor.evaluate(identity)
    focus(actor)
    cdp = actor.context.new_cdp_session(actor)
    cdp.send('Emulation.setFocusEmulationEnabled', {'enabled': False})
    away = actor.context.new_page(background=True)

    def finger(action, pt):
        cdp.send('Input.dispatchTouchEvent', dict(type='touch' + action, touchPoints=[pt]))

    def snap(stage, photo=False):
        rows = [page.evaluate(STATE) for page in (actor, peer)]
        states[stage] = rows
        if photo:
            name = f'{team}-{stage}.webp'
            images[name] = picture(out, name, actor.evaluate(PHOTO))
        print(team, stage, rows[0]['wire'][2:5], rows[0]['draw'], rows[0]['sounds'], rows[1]['sounds'], flush=True)

    def away_and_back():
        away.bring_to_front()
        actor.wait_for_function('!document.hasFocus()', polling=5)
        actor.bring_to_front()
        actor.wait_for_function("document.hasFocus()&&!document.getElementById('released').hidden")
        target = actor.evaluate("""()=>{
          for(let x=100;x<540;x+=15)for(let y=65;y<260;y+=15)
            if(document.elementFromPoint(x,y)?.id==='arena-view')return {x,y,id:5};
          throw Error('no visible canvas');
        }""")
        finger('Start', target)
        finger('End', target)
        actor.wait_for_function("document.getElementById('released').hidden")

    # Use a single hand for a complete automatic magazine, then a fresh
    # empty press, then one fresh shot. Hold each through a separate delay.
    def hold(stage):
        pt = point(actor, '#use-device', 3)
        actor.evaluate('arm', stage)
        finger('Start', pt)
        if stage == 'loaded':
            actor.wait_for_function('delivered[8]')
            peer.wait_for_function('delivered[8]')
            # The dry press already requested reload. Probe the disabled
            # Reload button with a second contact before the server finishes.
            reload_button = point(actor, '#reload-device', 5)
            finger('Start', reload_button)
            finger('End', reload_button)
            actor.wait_for_function('track.painted.at(-1)[5]')
            actor.wait_for_timeout(420)
            snap('dry', True)
        actor.wait_for_function('ready()', polling=5)
        if stage == 'last':
            away_and_back()
        actor.wait_for_timeout(820)
        actor.wait_for_function("document.getElementById('control-hint').textContent.includes('Connection delayed')")
        snap(stage + '-gap', stage == 'last')
        actor.evaluate('flush()')
        actor.wait_for_timeout(480)
        snap(stage, stage == 'loaded')
        finger('End', pt)
        actor.wait_for_timeout(380)
        snap(stage + '-up')

    snap('before', True)
    for stage in ('last', 'loaded', 'fresh'):
        hold(stage)
    for n in (12, 13):
        name = f'{team}-shot-{n}.webp'
        images[name] = picture(out, name, actor.evaluate(f'pictures[{n}]'))
    assert before == actor.evaluate(identity)
    away.close()
    cdp.detach()
    traces = []
    for p in (actor, peer):
        assert p.evaluate(SETTINGS) == DEFAULT
        row = p.evaluate('track')
        drawn = p.evaluate('readSurfaces()')
        row.update(drawn)
        traces.append(row)
        print(team, row['gaps'], len(row['shots']), 'traces', row['painted'][-4:], flush=True)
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
                mode='casual', world='depot', revision=receipt['worlds']['depot'],
                loopbackOnly=True, sound=DEFAULT, rows=rows, viewport=[640,320])


def verify_controls(actor, peer):
    assert all(not peer[k] for k in ('gaps', 'events', 'focus', 'sent'))
    assert actor['focus'] == [['blur', True, False, True], ['focus', True, True, True]]

    def tap(button, held=0):
        return [['pointerdown', button, True, held+1], ['pointerup', button, True, held]]

    down, up = tap('use-device')
    expected = [down] + tap('arena-view', 1) + [up, down] + tap('reload-device', 1) + [up, down, up]
    assert actor['events'] == expected
    # The event count distinguishes the original hold, dry press and fresh shot.
    sent = [['pulse', 19, n, False, 1] for n in range(12)]
    assert actor['sent'] == sent + [['pulse', 19, 12, False, n] for n in (5, 9)]
    assert [g[0] for g in actor['gaps']] == ['last', 'loaded', 'fresh']
    for _, ms, count, held, focused, hidden, release in actor['gaps']:
        assert ms >= 800 and count >= 2 and release >= 450
        assert held and focused and not hidden


def magazine(spawn):
    edges = [[19, spawn, n, 12-n, 24, 0, 0, 0, False, 'miss' if n else None] for n in range(13)]
    edges += [[19, spawn, 12, 0, 24, 1, 1, 0, True, 'miss'],
              [19, spawn, 12, 12, 12, 1, 1, 1, False, 'miss'],
              [19, spawn, 13, 11, 12, 1, 1, 1, False, 'miss']]
    return edges


def view(edge):
    return [edge[0], *edge[2:6], edge[8]]


def verify_states(states, edges, delayed_hint):
    # Wire, delivered and rendered receipts can disagree only on the
    # deliberately delayed shooter's three pre-delivery samples.
    stages = {'before': 0, 'dry': 13}
    for name, index in (('last', 12), ('loaded', 14), ('fresh', 15)):
        stages.update({name: index, name+'-gap': index, name+'-up': index})
    assert set(states) == set(stages)
    for stage, index in stages.items():
        assert len(states[stage]) == 2
        for peer, sample in enumerate(states[stage]):
            waiting = not peer and stage.endswith('-gap')
            applied = index - int(waiting)
            assert sample['wire'] == edges[index] and sample['visible'] == edges[applied]
            assert sample['sounds'] == applied
            rendered = edges[0 if peer else applied]
            assert sample['draw'] == view(rendered)
            loaded, reserve = rendered[3:5]
            loading = rendered[8]
            action = 'Reloading' if loading else 'Reload'
            empty = not loading and loaded == 0
            disabled = waiting or loading or loaded == 12
            hint = 'Reloading' if loading else 'Tap reload' if empty else 'Ready'
            if waiting and delayed_hint:
                hint = 'Connection delayed'
            assert sample['hud'] == [f'{action} · {loaded}/12 +{reserve} · Auto', empty,
                                     str(disabled).lower(), hint, True, waiting]


def verify_visual(trace, peer, edges, spawn):
    shots = trace['shots']
    assert trace['misses'] == 0 and len(shots) == len(trace['receipts']) == 13
    assert trace['painted'] == [view(e) for e in (edges[:1] if peer else edges)]
    audio = [['pulse', n, 19, not peer] for n in range(1, 13)]
    audio += [['long-empty', 12, 19, not peer], ['long-reload-complete', 12, 19, not peer],
              ['pulse', 13, 19, not peer]]
    assert trace['audio'] == audio
    # The shared effects observer records a draw only when pulseSequence
    # changes. The separate paint ledger also includes the two reload edges.
    expected = [[0, 19, 19, 12]]
    for n, shot in enumerate(shots, 1):
        ammo = 12-n if n <= 12 else 11
        expected.append([n, 19, 19, 12 if peer else ammo])
        assert shot['use'] == [n, 19, 'm4a4', 'miss', 19, ammo]
        assert shot['shot'] == [n, 19, False, True, True, peer]
        assert shot['emission'] == shot['source'] == shot['active']
        assert shot['endpoint'] == shot['target']
        assert len(shot['target']) == 3 and all(type(v) is int for v in shot['target'])
        assert trace['receipts'][n-1] == [n, True, 19, 'm4a4', 'miss', shot['target']]
        assert shot['drawn'] > 0 and shot['moved'] == 0
        first = shot['initial']
        assert first['age'] < 220 and first['faces'] >= 16
        assert first['anchor'] is (not peer)
        assert first['carrier'] == (None if peer else first['from'])
    assert trace['draws'] == expected
    assert len(trace['surfaces']) == 1
    surface = trace['surfaces'][0]
    assert surface['slot'] == 19 and surface['spawn'] == spawn and surface['scale'] == 512
    assert re.fullmatch('[0-9a-f]{64}', surface['actual']) and surface['actual'] == surface['expected']
    assert surface['frames'] >= len(shots)
    return surface['frames']


def verify(data, folder):
    """Check both Chrome clients and the gameplay-only WebP files offline."""
    from shiftfire_effects import webp_size
    if not __debug__:
        raise RuntimeError('Enable assertions for the evidence check.')
    assert not re.search(r'https?://|wss?://|@|profileId|password|returnProof|resumeProof|cookie|token|MF-[0-9a-f]{8}',
                         json.dumps(data), re.I)
    # Pin each tested build as one unit. Reject mixing archives, manifests
    # or server binaries across releases.
    packages = {
        'ffaa6249d13665f2de6cb28a7a40541199222574': (
            '632fc4df6f03bc902c47ab08688fb99fcca6f427972b5d8e7756b40e117847ef',
            '53ae58fb1ad1e91d79d540bfaeb562b5bc3c7d0a214843ca2c604545676f6bf2',
            '23af58a0e20469a2eb638ccd189bf6ac0b02e736f78387eb57c94a7d6b63ab5c',
        ),
        '165bee1ceda50acd537d8c7cf4f780adf42c00d3': (
            '7c7eb99b81a4f8a823d1f1f07d964796c9204d7edd8f57832b9acdfae31d72f6',
            '6a4e15d301bbf685938c5f7607b6dc679afd535a290392acebd108e754d5eb0f',
            '155d43bfdf1c05250ed258be6368b7497d34d8f07196d342b329db57403f6c68',
        ),
        'a52b0945287a5b5097368ffa0b180135204a23a9': (
            '8355f5b0704631f08688913fe6dff1c1a683ce4fc3cc1c34046d7be8ca6042f0',
            '96c1a979822375f86fea27d14c06ffcf797c9d210076c9c4d9bbba4be3b4114d',
            '69efc14eab7d39c0889dda16b33e9c788ecb94358a0acdf082cfb13493c294d7',
        ),
        '49f80679db2501881589623b16d8251e50a8dd50': (
            '6ace6e56afa505f9c68d56ec15452900927ee569f78a3c4c23deef5ddefde5b1',
            'da0b791b8ff9fb59d0ac1786c4149cc35909b31436d81b75d53d1c70b16c0dc4',
            '6c873a7080b87a119f035bb8e46979dd2cd8b48b711ab9f9478fba388d889f7a',
        ),
        'a31ef522edcc3dce70f9e5b118ad591fdccd3930': (
            'd24e91bb00ea0dda6b55cc1d3e0bafedf40d3addb09017413b38048bef0fcdde',
            '70a5ff17882eec5352fd5fe80f598fe677e5ee3a63075ca1f56e9270cfeb74ed',
            '76dd1b32a97e1aef973c01b8903c41514d963228c4304f49fd00fc07d6e9ca0c',
        ),
        'ea4a13c7266b9e54e49469f329186aecb48e0800': (
            '32a39ae0c35c97ffb2e53b26b4b5db12ae953822626c1552d0c7c1094824167b',
            '5585a9c0e11ba7cfa9f97f6c6cf9b4e4cd08a772c26dfc53e6f0f074602bbd8a',
            'da6504cda9ad102f325cc620098ac1c0d98f020623e9d9a735e5b69cd01be1e0',
        ),
        'b795192420ac6d4b48e8f691b1d636451e4521ad': (
            '500ef0025ad3226fd06ad2c8822c031aed5dbfce0da98d0f5fc054073406eb5b',
            'b33f7f0d1b7ed9d180da6d305f51c21836eb1d9c5470e64a7a3c8b57103f7e4c',
            '97b181e013a1ecf14b9c0c262f8b0d5cb591cfe4f234aeff2ae7e5d6d56a608e',
        ),
        '07f96022763a20d69c7c50718adfe0cff4a9165f': (
            'e092693453dea27ebb9dfce123a71ee1298702da6e951254c464ae8966a354b5',
            '67036c600f67987740b4e507c493051f00e7868828fba8d43f7380096d79534c',
            'e9851c2832aad6cc35460b8f9de9b2e6509229a293b579308e66acb65abf7b37',
        ),
        '16d06c8c4d63620dbd191f007eea4e48d88cd9d4': (
            'e4b484db368545aadad0dfdfc18e633ff9fa7b3898e59a1e082f0d5b9ac04a1e',
            'a74dfc560e7ff689806c7e2f142fd670bc38348561dd23b620e7f61199dee942',
            'b3498d357b443faa07c1e4e45e34e9eb6f2c233991845f24d1aab77f168cbce2',
        ),
        'a84a0ad0c4851a9746dcb7ad4c092466a4b28d26': (
            'f3c204d209ae7e0f07ca9b26afd2132d77fd85413fdac1719ed2cef47fc4b231',
            '7c1e61b551917a4c04fd5140e38d1811e064129b5033ce698945f6e8182eda7c',
            'c11f68a723067057ce9afd81e226002d256d2e35c2e33f1fc4fc930d201bd981',
        ),
    }
    assert data['commit'] in packages
    assert (data['archiveSha256'], data['inventorySha256'], data['serverSha256']) == packages[data['commit']]
    previous = 'ad3a45e9f20b6009027ae29d170af78ce1c79f7640579e78ce3a1f2de8a5de2d'
    revisions = {
        '16d06c8c4d63620dbd191f007eea4e48d88cd9d4':
            'f55a1d7d9b47936f36b781c166b4a7159316c138bcdf2f2bde003289ab66015c',
        'a84a0ad0c4851a9746dcb7ad4c092466a4b28d26':
            'f55a1d7d9b47936f36b781c166b4a7159316c138bcdf2f2bde003289ab66015c',
    }
    assert data['revision'] == revisions.get(data['commit'], previous)
    assert re.fullmatch(r'\d+(?:\.\d+){3}', data['chrome'])
    assert data['loopbackOnly'] and data['world'] == 'depot' and data['mode'] == 'casual'
    assert data['sound'] == [65, False, False, False] and data['viewport'] == [640, 320]
    assert [r['team'] for r in data['rows']] == list(TEAMS)
    frames, delays, releases = 0, [], []
    for side, row in enumerate(data['rows']):
        actor, peer = row['actor'], row['peer']
        assert row['sameSeat']
        verify_controls(actor, peer)
        delays.extend(g[1] for g in actor['gaps'])
        releases.extend(g[6] for g in actor['gaps'])
        edges = magazine(2-side)
        assert actor['edges'] == peer['edges'] == edges
        verify_states(row['states'], edges, data['commit'] not in HINT_ONLY_BUILDS)
        frames += verify_visual(actor, False, edges, 2-side)
        frames += verify_visual(peer, True, edges, 1+side)
        assert actor['receipts'] == peer['receipts']
        labels = ('before', 'last-gap', 'shot-12', 'dry', 'loaded', 'shot-13')
        assert set(row['images']) == {f"{row['team']}-{tag}.webp" for tag in labels}
        for name, stamp in row['images'].items():
            file = Path(folder)/name
            assert webp_size(file.read_bytes()) == [600, 241] and digest(file) == stamp
    return dict(rooms=2, shots=26, dry=2, reloads=2, unintended=0, images=12, traces=52,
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
