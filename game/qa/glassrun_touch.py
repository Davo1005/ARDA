"""Check held scope and Fire touches across delayed AWP, knife and AWP updates."""
from argparse import ArgumentParser
from pathlib import Path
import json
import math
import re
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
from roundtrip_series import TEAMS, digest, focus, join, save, setup


REFERENCE = 'a52b0945287a5b5097368ffa0b180135204a23a9'
STATUS_PHOTOS = ('knife-gap', 'knife', 'fire-gap', 'unblocked', 'fresh-zoom')
CANVAS_PHOTOS = ('hip', 'zoom', 'aim', 'fired', 'knife-gap', 'knife', 'returned',
                 'fire-gap', 'unblocked', 'fresh-zoom', 'fresh')


# Queue only the shooter's inbound snapshots, with the opponent socket
# remaining live. Release the original payloads in order without rewriting.
WATCH = """team=>{
  const q=window.glass={edges:[],events:[],sent:[],sounds:[],gaps:[],scopes:[]};
  const queue=[], held=new Map();
  let socket,arm,start;
  window.visibleState=null;
  q.drags=[];
  let drag;
  const canvas=document.getElementById('arena-view');
  canvas.addEventListener('pointerdown',e=>drag=e.clientX);
  canvas.addEventListener('pointerup',e=>q.drags.push(e.clientX-drag));
  const ms=()=>Math.floor(performance.now());
  window.armGlass=key=>arm=key;
  window.blocked=()=>queue.length>0;
  window.flushGlass=()=>{
    q.gaps.push([arm,ms()-start,queue.length,[...held.values()]]);
    arm=null;
    for(const data of queue.splice(0))socket.dispatchEvent(new MessageEvent('message',{data}));
  };
  const stage=document.getElementById('stage');
  new MutationObserver(()=>{
    const scoped=stage.hasAttribute('data-scoped');
    if(q.scopes.at(-1)!==scoped)q.scopes.push(scoped);
  }).observe(stage,{attributes:true,attributeFilter:['data-scoped']});
  for(const kind of ['pointerdown','pointerup','pointercancel'])addEventListener(kind,e=>{
    if(e.pointerType!=='touch')return;
    const button=e.target.closest('button,canvas');
    const id=button?.dataset.slot??button?.id;
    if(kind==='pointerdown')held.set(e.pointerId,id);
    const original=held.get(e.pointerId);
    if(kind!=='pointerdown')held.delete(e.pointerId);
    q.events.push([kind,original,id,e.isTrusted,e.isPrimary,held.size,visibleState?.[0],queue.length>0]);
  },true);
  addEventListener('prism:audio-cue',({detail:d})=>{
    if(['pulse','long-hit','long-empty','long-reload-complete'].includes(d.cue))
      q.sounds.push([d.cue,d.slot,d.pulseSequence,d.actorId===d.listenerId]);
  });
  window.WebSocket=class extends WebSocket{
    constructor(...args){
      super(...args);
      socket=this;
      this.addEventListener('message',e=>{
        const s=JSON.parse(e.data);
        if(s.type!=='state'||s.phase!=='playing')return;
        const p=s.players.find(p=>p.team===team),a=p.longAmmo;
        const row=[p.activeSlot,p.equipSequence,p.pulseSequence,a?.loaded??null,a?.reserve??null];
        if(!e.isTrusted){window.visibleState=row;return}
        if(s.players.length!==2||s.heldCount||s.players.some(v=>v.isBot||v.sprinting||v.crouching)||
          s.scores.cyan||s.scores.amber||a?.reloadStartedSequence||a?.emptySequence)
          throw Error('unexpected roster or action');
        if(String(q.edges.at(-1))!==String(row))q.edges.push(row);
        const target=arm==='knife'?p.activeSlot===35:arm==='fire'&&p.pulseSequence===2;
        if(target||queue.length){
          if(!queue.length)start=ms();
          queue.push(e.data);
          e.stopImmediatePropagation();
        }else window.visibleState=row;
      },true);
    }
    send(raw){
      const c=JSON.parse(raw);
      if(['pulse','reload','equip','jump','ping'].includes(c.type)||
         (c.type==='input'&&(c.forward||c.strafe||c.sprint||c.crouch)))
        q.sent.push([c.type,c.slot??c.seenSlot,c.seenEquip??null,queue.length>0,q.events.length]);
      return super.send(raw);
    }
  };
}"""

READ = """()=>{
  const get=id=>document.getElementById(id),button=get('touch-scope');
  const {slot,sequence,draws,cross,focal,size,yaw}=optic.last;
  const pulse=get('pulse-status'),r=pulse.getBoundingClientRect();
  return {visible:visibleState,wire:glass.edges.at(-1),slot,sequence,draws,cross,focal,size,yaw,
    scope:[get('stage').hasAttribute('data-scoped'),button.getAttribute('aria-pressed')==='true',!button.hidden],
    status:pulse.textContent,bounds:[r.left,r.top,r.width,r.height],delayed:get('control-hint').textContent.includes('Connection delayed'),
    resumed:get('released').hidden,closed:get('loadout').dataset.open==='false',cues:glass.sounds.length};
}"""


def exercise(browser, url, out, receipt, side):
    from carryover_scope import OBSERVE
    from changeover_tabs import picture
    from coldframe_respawn import PHOTO
    from focusreturn_touch import Touch
    from lastseat_browser import DEFAULT, SETTINGS
    from sidestep_motion import Fingers
    from sidestep_fire import center as point
    team = TEAMS[side]
    errors, states, images, turns = [], {}, {}, []
    tabs = setup(Touch(browser), url, errors)
    actor, peer = tabs[side], tabs[1-side]
    for p in tabs:
        p.evaluate(WATCH, team)
    actor.evaluate(OBSERVE)
    join(tabs, 'casual', 'GT-' + token_hex(4))
    for p in tabs:
        assert p.evaluate('audit.state.mapRevision') == receipt['worlds']['depot']
    assert actor.evaluate('audit.me.team') == team
    identity = '[audit.state.matchId,audit.state.roundId,audit.id,audit.me.spawnSequence]'
    before = actor.evaluate(identity)
    focus(actor)
    finger = Fingers(actor)

    def wait(test):
        actor.wait_for_function('()=>'+test, polling=9)

    def hold(selector, code):
        p = point(actor, selector, code)
        key = (code, p['x'], p['y'])
        finger.event('Start', *key)
        return key

    def tap(selector):
        finger.event('End', *hold(selector, 3))

    def equip(slot):
        tap('#loadout-toggle')
        selector = f'#loadout-options [data-slot="{slot}"]'
        actor.locator(selector).scroll_into_view_if_needed()
        tap(selector)

    def snap(label):
        row = actor.evaluate(READ)
        row['peer'] = peer.evaluate('[visibleState,glass.sounds.length]')
        states[label] = row
        print(team, label, row['visible'], row['wire'], row['scope'], row['status'], row['delayed'], row['resumed'], flush=True)
        if label in CANVAS_PHOTOS:
            name = f'{team}-{label}.webp'
            images[name] = picture(out, name, actor.evaluate(PHOTO))
        if label in STATUS_PHOTOS:
            name = f'{team}-{label}-status.png'
            actor.locator('#pulse-status').screenshot(path=out/name)
            images[name] = digest(out/name)

    def aim():
        tap('#touch-scope')
        wait('optic.last.cross.length===4')

    def swipe(dx):
        pt = point(actor, '#arena-view', 4)
        start = actor.evaluate('optic.last.yaw')
        for i in range(7):
            finger.event('Move' if i else 'Start', 4, pt['x']+dx*i//6, pt['y'])
        finger.event('End', 4, pt['x']+dx, pt['y'])
        actor.wait_for_timeout(160)
        end = actor.evaluate('optic.last.yaw')
        peer.wait_for_function("""([team,yaw])=>{
          const d=audit.state.players.find(p=>p.team===team).yaw-yaw;
          return Math.abs(Math.atan2(Math.sin(d),Math.cos(d)))<.001;
        }""", arg=[team,end])
        remote = peer.evaluate('team=>audit.state.players.find(p=>p.team===team).yaw', team)
        turns.append([dx,start,end,remote,actor.evaluate('optic.last.focal')])

    def pause():
        wait('blocked()')
        actor.wait_for_timeout(810)
        wait("document.getElementById('control-hint').textContent.includes('Connection delayed')")

    equip(27)
    wait('optic.last.slot===27&&audit.me.weaponReady')
    actor.wait_for_timeout(360)
    snap('hip')
    aim()
    snap('zoom')
    swipe(72)
    snap('aim')
    swipe(-72)
    fire = hold('#use-device', 1)
    wait('optic.last.sequence===1')
    scope = hold('#touch-scope', 2)
    peer.wait_for_function('visibleState[2]===1')
    snap('fired')
    actor.wait_for_timeout(240)
    # Keep Fire and Scope contacts down. Use a third finger to select
    # the knife and then restore the AWP before releasing either contact.
    actor.evaluate("armGlass('knife')")
    equip(35)
    pause()
    snap('knife-gap')
    actor.evaluate('flushGlass()')
    wait('optic.last.slot===35')
    actor.wait_for_timeout(320)
    snap('knife')
    equip(27)
    wait('optic.last.slot===27&&audit.me.weaponReady')
    actor.wait_for_timeout(295)
    snap('returned')
    finger.event('End', *scope)
    finger.event('End', *fire)
    actor.wait_for_timeout(430)
    snap('released')
    aim()
    # A second Scope contact starts after the shot has reached the peer
    # and the local client has already entered its stale-input guard.
    actor.evaluate("armGlass('fire')")
    fire = hold('#use-device', 1)
    pause()
    scope = hold('#touch-scope', 2)
    snap('fire-gap')
    actor.evaluate('flushGlass()')
    wait('optic.last.sequence===2')
    actor.wait_for_timeout(380)
    snap('unblocked')
    finger.event('End', *scope)
    finger.event('End', *fire)
    actor.wait_for_timeout(430)
    snap('stale-up')
    wait('audit.me.weaponReady')
    aim()
    snap('fresh-zoom')
    tap('#use-device')
    wait('optic.last.sequence===3')
    actor.wait_for_timeout(440)
    snap('fresh')
    assert before == actor.evaluate(identity)
    finger.channel.detach()
    for p in tabs:
        assert p.evaluate(SETTINGS) == DEFAULT
    a, b = [p.evaluate('glass') for p in (actor, peer)]
    print(team, a['gaps'], a['scopes'], turns, flush=True)
    assert not errors, len(errors)
    for p in tabs:
        p.context.close()
    return dict(team=team, sameSeat=True, actor=a, peer=b, images=images, states=states, turns=turns)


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
                reference=receipt['commit'] == REFERENCE,
                inventorySha256=receipt['inventorySha256'], serverSha256=receipt['serverSha256'],
                mode='casual', world='depot', revision=receipt['worlds']['depot'],
                loopbackOnly=True, sound=DEFAULT, rows=rows, viewport=[640,320])


def verify_controls(actor, peer):
    assert not any(peer[k] for k in ('events', 'drags', 'sent', 'scopes', 'gaps'))
    assert actor['scopes'] == [True, False, True, False, True]
    assert actor['drags'] == [72, -72]

    def tap(control, held=0, slot=27):
        return [['pointerdown', control, control, True, held == 0, held+1, slot, False],
                ['pointerup', control, control, True, held == 0, held, slot, False]]

    def select(old, new, held):
        return tap('loadout-toggle', held, old) + tap(str(new), held, old)

    fire = tap('use-device')
    scope = tap('touch-scope')
    down, up = tap('touch-scope', 1)
    events = select(19, 27, 0) + scope + tap('arena-view') * 2 + [fire[0], down]
    events += select(27, 35, 2) + select(35, 27, 2) + [up, fire[1]] + scope
    events += [fire[0], [*down[:-1], True], up, fire[1]] + scope + fire
    assert actor['events'] == events
    # Count actual trusted edges at each outgoing command. Neither the old
    # releases nor the press during the gap may issue a command on recovery.
    assert actor['sent'] == [['equip', 27, None, False, 4], ['pulse', 27, 1, False, 11],
                             ['equip', 35, None, False, 16], ['equip', 27, None, False, 20],
                             ['pulse', 27, 3, False, 25], ['pulse', 27, 3, False, 31]]
    assert [gap[0] for gap in actor['gaps']] == ['knife', 'fire']
    for _, elapsed, count, held in actor['gaps']:
        assert elapsed >= 800 and count >= 2 and held == ['use-device', 'touch-scope']
    for client, own in ((actor, True), (peer, False)):
        assert client['sounds'] == [['pulse', 27, n, own] for n in range(1, 4)]


def verify_aim(turns, states):
    assert [t[0] for t in turns] == [72, -72]
    begin = states['zoom']['yaw']
    for dx, start, end, remote, focal in turns:
        assert abs(math.remainder(start-begin, math.tau)) < .0001
        assert focal == states['zoom']['focal']
        assert abs(math.remainder(end-start, math.tau)-dx/focal) < .0001
        assert abs(math.remainder(end-remote, math.tau)) < .001
        begin = end
    for tag, view in states.items():
        expected = turns[0][2] if tag == 'aim' else turns[0][1]
        assert abs(math.remainder(view['yaw']-expected, math.tau)) < .0001


def verify_states(row, reference):
    edges = [[19, 0, 0, 12, 24], [27, 1, 0, 5, 10], [27, 1, 1, 4, 10],
             [35, 2, 1, None, None], [27, 3, 1, 4, 10], [27, 3, 2, 3, 10], [27, 3, 3, 2, 10]]
    assert row['actor']['edges'] == row['peer']['edges'] == edges
    states = row['states']
    order = {'hip': 1, 'zoom': 1, 'aim': 1, 'fired': 2, 'knife-gap': 3, 'knife': 3,
             'returned': 4, 'released': 4, 'fire-gap': 5, 'unblocked': 5, 'stale-up': 5,
             'fresh-zoom': 5, 'fresh': 6}
    assert set(states) == set(order)
    verify_aim(row['turns'], states)
    for tag, i in order.items():
        v = states[tag]
        delayed = tag.endswith('-gap')
        scoped = tag in ('zoom', 'aim', 'fired', 'fresh-zoom', 'fresh')
        edge = edges[i-int(delayed)]
        assert v['peer'] == [edges[i], edges[i][2]] and v['wire'] == edges[i]
        assert v['visible'] == edge and v['sequence'] == v['cues'] == edge[2]
        assert v['slot'] == edge[0] and v['scope'] == [scoped, scoped, tag != 'knife']
        assert v['delayed'] is delayed and v['resumed'] and v['closed']
        assert v['draws'] == int(not scoped)
        w, h = v['size']
        x, y, r = w/2, h/2, min(w, h)*.47
        assert v['focal'] == min(.77*w, 1.25*h)*(3 if scoped else 1)
        assert v['cross'] == ([[x-r, y], [x+r, y], [x, y-r], [x, y+r]] if scoped else [])
        left, top, width, height = v['bounds']
        assert 0 <= left < left+width <= 640 and 0 <= top < top+height <= 320
        if delayed:
            # The original build left the previous action label visible even
            # after the lens and touch state had been reset by the timeout.
            old = '3× · Drag' if tag == 'fire-gap' else 'Tap 3×'
            assert v['status'] == (old if reference else 'Connection delayed')
        elif tag == 'fired':
            assert v['status'] in ('Fired', '3× · Drag')
        else:
            assert v['status'] == ('Knife ready' if tag == 'knife' else '3× · Drag' if scoped else 'Tap 3×')


def verify_images(row, folder):
    from shiftfire_effects import webp_size
    team, images = row['team'], row['images']
    assert len(images) == len(STATUS_PHOTOS) + len(CANVAS_PHOTOS)
    for tag in CANVAS_PHOTOS:
        file = folder/f'{team}-{tag}.webp'
        w, h = row['states'][tag]['size']
        assert webp_size(file.read_bytes()) == [600, math.floor(600*h/w+.5)]
        assert images[file.name] == digest(file)
    for tag in STATUS_PHOTOS:
        file = folder/f'{team}-{tag}-status.png'
        raw = file.read_bytes()
        assert raw[:8] == b'\x89PNG\r\n\x1a\n' and images[file.name] == digest(file)
        left, top, width, height = row['states'][tag]['bounds']
        dims = [int.from_bytes(raw[i:i+4], 'big') for i in (16, 20)]
        assert dims == [math.ceil(left+width)-math.floor(left), math.ceil(top+height)-math.floor(top)]


def verify(data, folder, reference=False):
    """Check all trusted controls, actual projections, stale hints and captures offline."""
    if not __debug__:
        raise RuntimeError('Enable assertions for the evidence check.')
    assert not re.search(r'https?://|wss?://|@|profileId|password|returnProof|resumeProof|cookie|token|GT-[0-9a-f]{8}',
                         json.dumps(data), re.I)
    assert re.fullmatch('[0-9a-f]{40}', data['commit'])
    assert data['reference'] is reference and (data['commit'] == REFERENCE) is reference
    # Keep each release bound to its archive, inventory and server.
    packages = {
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
    assert data['world'] == 'depot' and data['mode'] == 'casual' and data['loopbackOnly']
    assert data['sound'] == [65, False, False, False] and data['viewport'] == [640, 320]
    assert re.fullmatch(r'\d+(?:\.\d+){3}', data['chrome'])
    assert [row['team'] for row in data['rows']] == list(TEAMS)
    delays = []
    for row in data['rows']:
        assert row['sameSeat']
        verify_controls(row['actor'], row['peer'])
        verify_states(row, reference)
        verify_images(row, Path(folder))
        delays.extend(g[1] for g in row['actor']['gaps'])
    return dict(rooms=2, shots=6, swipes=4, swaps=4, staleActions=0, staleLabels=4 if reference else 0,
                images=32, statusCrops=10, delaysMs=delays)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    for key in ('game','receipt','out'):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    if not __debug__ or args.out.exists() or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and choose an unused output directory outside the game.')
    report = run(args.game.resolve(), json.loads(args.receipt.read_bytes()), args.out.resolve())
    print(verify(report, args.out, reference=report['reference']))
    save(args.out/'summary.json', report)
