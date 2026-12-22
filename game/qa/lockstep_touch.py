"""Verify interrupted scoped AWP reloads and old touch releases in both Depot seats."""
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


REFERENCE = '49f80679db2501881589623b16d8251e50a8dd50'
PHOTOS = ('zoom', 'loading', 'split', 'rescope', 'knife', 'returned', 'reload',
          'disabled', 'enabled', 'primary', 'ready', 'fresh')


# Observe the real hands, lens, trusted contacts, outgoing commands and both
# clients' independent state streams. No player or wire state is written.
WATCH = """async team=>{
  const {ArenaView}=await import('/arena.js');
  const {HeldDeviceView}=await import('/loadout-view.js');
  const {MovementView}=await import('/movement-view.js');
  const q=window.lock={edges:[],events:[],sent:[],sounds:[],frames:0,poses:[],layers:[],clicks:[],keys:[]};
  const get=id=>document.getElementById(id),b=get('reload-device'),scope=get('touch-scope');
  const home=audit.state.players.find(p=>p.team===team),actor=audit.me.team===team;
  const stamp=()=>Math.floor(performance.now());
  const disabled=()=>b.getAttribute('aria-disabled')==='true';
  const ledger=p=>{
    const a=p.longAmmo;
    return [p.activeSlot,p.equipSequence,p.pulseSequence,a?.loaded??null,a?.reserve??null,
            a?.reloadStartedSequence??null,a?.reloadCompletedSequence??null,a?.reloading??false];
  };
  const append=(list,r)=>{if(String(list.at(-1))!==String(r))list.push(r)};
  let state=audit.state;
  const observe=s=>{
    const p=s.players.find(p=>p.team===team),m=p.longAmmo;
    if(s.phase!=='playing'||s.activeCount!==2||s.heldCount||s.scores.cyan||s.scores.amber||
       s.players.some(x=>x.isBot||x.sprinting||x.crouching)||p.id!==home.id||
       p.spawnSequence!==home.spawnSequence||m?.emptySequence||
       (p.activeSlot===27&&(m.reloadDurationMs!==1780||m.cadenceMs!==820||m.automatic)))
        throw Error('unexpected roster, movement or weapon');
    append(q.edges,ledger(p));
  };
  observe(state);
  Object.defineProperty(audit,'state',{get:()=>state,set:s=>{state=s;observe(s)},configurable:true});
  window.endLock=()=>Object.defineProperty(audit,'state',{value:state,writable:true,configurable:true});
  const held=new Map();
  for(const type of ['pointerdown','pointerup','pointercancel'])addEventListener(type,e=>{
    if(e.pointerType!=='touch')return;
    const button=e.target.closest('button'),id=button?.dataset.slot??button?.id;
    const down=type==='pointerdown';
    if(down)held.set(e.pointerId,[id,q.events.length]);
    const [old,key]=held.get(e.pointerId);
    if(!down)held.delete(e.pointerId);
    q.events.push([down,old,id,e.isTrusted,e.isPrimary,held.size,key,disabled(),q.edges.length-1,stamp()]);
    if(type==='pointercancel')throw Error('cancelled touch');
  },true);
  addEventListener('click',e=>{
    if(b.contains(e.target))q.clicks.push([q.events.length,e.isTrusted,e.pointerType,disabled()]);
  },true);
  for(const type of ['keydown','keyup'])addEventListener(type,e=>{
    q.keys.push([type,e.code,e.isTrusted,e.target.id,q.events.length]);
  },true);
  addEventListener('prism:audio-cue',({detail:d})=>{
    if(['pulse','long-reload-complete','long-empty','long-hit'].includes(d.cue))
      q.sounds.push([d.cue,d.slot,d.pulseSequence,d.actorId===d.listenerId]);
  });
  const send=WebSocket.prototype.send;
  WebSocket.prototype.send=function(raw){
    const c=JSON.parse(raw);
    if(['jump','pulse','reload','equip','ping','restart'].includes(c.type)||
        (c.type==='input'&&(c.forward||c.strafe||c.sprint||c.crouch)))
      q.sent.push([c.type,c.slot??c.seenSlot,c.seenEquip??null,q.events.length,q.edges.length-1]);
    return send.call(this,raw);
  };
  if(!actor){
    const peers=MovementView.prototype.peers;
    MovementView.prototype.peers=function(){
      const scene=peers.apply(this,arguments),p=scene.find(o=>o.id===home.id);
      if(p){q.frames++;append(q.poses,ledger(p))}
      return scene;
    };
    return;
  }
  let layers,current;
  const frame=HeldDeviceView.prototype.frame;
  HeldDeviceView.prototype.frame=function(){
    const result=frame.apply(this,arguments);
    if(arguments[0].canvas.id==='arena-view')current=result;
    return result;
  };
  const draw=HeldDeviceView.prototype.draw;
  HeldDeviceView.prototype.draw=function(ctx,p,t,light,motion,f){
    if(ctx.canvas.id!=='arena-view'||p.id!==home.id)return draw.apply(this,arguments);
    const images=[],paint=ctx.drawImage;
    ctx.drawImage=function(src,...a){images.push(src);return paint.call(this,src,...a)};
    try{draw.apply(this,arguments)}finally{ctx.drawImage=paint}
    // The knife computes its hand inside draw, using the default argument.
    f??=current;
    layers=images.length;
    if(layers===3){
      const parts=f.sprite.reloadLayers();
      if(!p.longAmmo?.reloading||images[0]!==parts.magazine||images[1]!==parts.receiver||
         images[2]!==parts.support)throw Error('bad reload layer order');
    }else if(layers!==1||images[0]!==f.sprite.surface)throw Error('bad held layer');
  };
  const render=ArenaView.prototype.render;
  ArenaView.prototype.render=function(p,others,yaw,t,active){
    layers=0;
    const result=render.apply(this,arguments);
    if(!active||p.id!==home.id||this.canvas.id!=='arena-view')return result;
    const {slot,sequence,size:[w,h],focal,cross,draws}=optic.last;
    const scoped=get('stage').hasAttribute('data-scoped');
    const x=w/2,y=h/2,r=Math.min(w,h)*.47;
    const reticle=scoped?[[x-r,y],[x+r,y],[x,y-r],[x,y+r]]:[];
    if(slot!==p.activeSlot||sequence!==p.pulseSequence||this.scoped!==scoped||
       (scoped&&slot!==27)||scope.getAttribute('aria-pressed')!==String(scoped)||
       focal!==Math.min(.77*w,1.25*h)*(scoped?3:1)||draws!==Number(!scoped)||
       JSON.stringify(cross)!==JSON.stringify(reticle)||scoped!==(layers===0))
      throw Error('inconsistent scope, layer or projection');
    q.frames++;
    const row=ledger(p);
    append(q.poses,row);
    append(q.layers,[slot,sequence,scoped,layers]);
    window.view={row,frame:q.frames,scoped,layers,focal,size:[w,h],cross,draws};
    return result;
  };
  window.readLock=()=>({...view,wire:q.edges.at(-1),tick:state.inputTimeMs,
    remaining:audit.me.longAmmo?.reloadRemainingMs??0,status:get('pulse-status').textContent,
    hud:[scope.hidden,b.hidden,disabled(),b.hidden?null:b.textContent.split(' · ').slice(0,3).join(' · ')],
    focused:document.activeElement===get('arena-view')&&get('released').hidden,
    closed:get('loadout').dataset.open==='false',sent:q.sent.length,sounds:q.sounds.length});
}"""


def exercise(browser, url, out, receipt, side):
    from carryover_scope import OBSERVE
    from changeover_tabs import picture
    from coldframe_respawn import PHOTO
    from focusreturn_touch import Touch
    from lastseat_browser import DEFAULT, SETTINGS
    from sidestep_motion import Fingers
    from sidestep_fire import center
    team = TEAMS[side]
    errors, states, images = [], {}, {}
    tabs = setup(Touch(browser), url, errors)
    join(tabs, 'casual', 'LS-' + token_hex(4))
    actor, peer = tabs[side], tabs[1-side]
    assert actor.evaluate('audit.me.team') == team
    focus(actor)
    actor.evaluate(OBSERVE)
    for page in tabs:
        assert page.evaluate('audit.state.mapRevision') == receipt['worlds']['depot']
        page.evaluate(WATCH, team)
    identity = '[audit.state.matchId,audit.state.roundId,audit.id,audit.me.spawnSequence]'
    before = actor.evaluate(identity)
    fingers = Fingers(actor)

    def wait(test):
        actor.wait_for_function('()=>'+test, polling=10)

    def hold(key, index=1, offset=0):
        pt = center(actor, key, index)
        point = (index, pt['x']+offset, pt['y'])
        fingers.event('Start', *point)
        return point

    def up(point):
        fingers.event('End', *point)

    def tap(name, index=2, offset=0):
        up(hold('#'+name, index, offset))

    def equip(slot):
        tap('loadout-toggle', 4)
        selector = f'#loadout-options [data-slot="{slot}"]'
        actor.locator(selector).scroll_into_view_if_needed()
        up(hold(selector, 4))
        wait(f'view.row[0]==={slot}')

    def snap(tag):
        row = actor.evaluate('readLock()')
        row['peer'] = peer.evaluate('[lock.edges.at(-1),lock.sounds.length]')
        states[tag] = row
        if tag in PHOTOS:
            name = f'{team}-{tag}.webp'
            images[name] = picture(out, name, actor.evaluate(PHOTO))
        print(team, tag, row['row'], row['status'], row['sent'], flush=True)

    def stale(tag, point):
        up(point)
        actor.wait_for_timeout(330)
        snap(tag)
        # Always reach the same authoritative ammo for the following case.
        # Only the fixed build should need this new explicit press.
        if not states[tag]['wire'][-1]:
            tap('reload-device')
            wait('view.row[7]')
        wait('!view.row[7]&&audit.me.weaponReady')
        actor.wait_for_timeout(165)

    wait('!!window.view')
    equip(27)
    wait('audit.me.weaponReady')
    tap('touch-scope')
    wait('view.scoped')
    snap('zoom')
    tap('use-device')
    wait('view.row[2]===1')
    tap('reload-device')
    wait('view.row[7]&&audit.me.longAmmo.reloadRemainingMs<1560')
    snap('loading')
    tap('touch-scope')
    wait('view.layers===3')
    snap('split')
    tap('touch-scope')
    wait('view.scoped')
    snap('rescope')
    # A fourth contact changes weapons while Fire, Scope and the disabled
    # Reload remain held. Wait past the first deadline before releasing.
    fire = hold('#use-device')
    scope = hold('#touch-scope', 2)
    reload = hold('#reload-device', 3)
    equip(35)
    actor.wait_for_timeout(175)
    snap('knife')
    equip(27)
    wait('audit.me.weaponReady')
    actor.wait_for_timeout(1800)
    snap('returned')
    up(reload)
    up(scope)
    up(fire)
    actor.wait_for_timeout(230)
    snap('released')
    tap('touch-scope')
    wait('view.scoped')
    tap('reload-device')
    wait('view.row[7]&&audit.me.longAmmo.reloadRemainingMs<1350')
    snap('reload')
    # An inactive Reload contact starts mid-reload and ends after a fresh shot.
    fire = hold('#use-device')
    reload = hold('#reload-device', 3)
    wait('!view.row[7]&&audit.me.weaponReady')
    actor.wait_for_timeout(320)
    snap('complete')
    up(fire)
    tap('use-device', 4)
    wait('view.row[2]===2')
    stale('disabled', reload)
    # Two separate points on Reload. The left contact starts enabled but
    # spans the whole action performed by the right contact.
    fire = hold('#use-device')
    wait('view.row[2]===3')
    reload = hold('#reload-device', 6, -22)
    tap('reload-device', 7, 22)
    wait('view.row[7]&&audit.me.longAmmo.reloadRemainingMs<1450')
    snap('other')
    wait('!view.row[7]&&audit.me.weaponReady')
    up(fire)
    tap('use-device', 4)
    wait('view.row[2]===4')
    stale('enabled', reload)
    # Hybrid input: the first finger touches disabled Reload at full ammo.
    # Space fires once before Chrome dispatches the native primary click.
    reload = hold('#reload-device')
    actor.keyboard.press('Space')
    wait('view.row[2]===5')
    stale('primary', reload)
    snap('ready')
    tap('touch-scope')
    wait('!view.scoped')
    snap('hip')
    tap('touch-scope')
    wait('view.scoped')
    tap('use-device')
    wait('view.row[2]===6')
    actor.wait_for_timeout(420)
    snap('fresh')
    fingers.channel.detach()
    assert before == actor.evaluate(identity)
    for p in tabs:
        assert p.evaluate(SETTINGS) == DEFAULT
        p.evaluate('()=>{endLock()}')
    a, b = [p.evaluate('lock') for p in (actor,peer)]
    print(team, a['sent'], a['layers'], a['clicks'], len(errors), flush=True)
    assert not errors, len(errors)
    for p in tabs:
        p.context.close()
    return dict(team=team, sameSeat=True, actor=a, peer=b, states=states, images=images)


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


def verify_contacts(actor, reference):
    """Reconstruct every contact and bind each packet to its exact touch edge."""
    events = actor['events']
    assert len(events) == (54 if reference else 60)
    held, commands, clicks = [], [], []
    count = 0
    fire, scope, reload = 'use-device', 'touch-scope', 'reload-device'

    def check(is_down, key, edge, disabled):
        nonlocal count
        if is_down:
            start, primary = count, not held
            held.append((key, start, primary))
        else:
            at = max(i for i, item in enumerate(held) if item[0] == key)
            _, start, primary = held.pop(at)
        e = events[count]
        assert len(e) == 10 and e[:7] == [is_down, key, key, True, primary, len(held), start]
        assert e[7] is disabled and e[8] in (edge if isinstance(edge, tuple) else (edge,))
        assert e[9] >= (events[count-1][9] if count else 0)
        count += 1
        if key == reload and not is_down and primary:
            clicks.append([count, True, 'touch', disabled])

    def tap(key, edge, disabled=True):
        check(True, key, edge, disabled)
        check(False, key, edge, disabled)

    def equip(slot, edge):
        tap('loadout-toggle', edge)
        tap(str(slot), edge)
        commands.append(['equip', slot, None, count, edge])

    def command(name, edge):
        commands.append([name, 27, 1 if edge < 3 else 3, count, edge])

    def shoot(edge):
        check(True, fire, edge, True)
        command('pulse', edge)
        check(False, fire, (edge, edge+1), False)

    def after_release(edge):
        # The original package already sent a command on the stale release.
        # Its successor must have waited for a new, enabled press.
        if not reference:
            tap(reload, edge, False)
        command('reload', edge)

    equip(27, 0)
    tap(scope, 1)
    shoot(1)
    tap(reload, 2, False)
    command('reload', 2)
    tap(scope, 3)
    tap(scope, 3)
    for key in (fire, scope, reload):
        check(True, key, 3, True)
    equip(35, 3)
    equip(27, 4)
    for key in (reload, scope, fire):
        check(False, key, 5, False)
    tap(scope, 5, False)
    tap(reload, 5, False)
    command('reload', 5)
    check(True, fire, 6, True)
    check(True, reload, 6, True)
    check(False, fire, 7, True)
    shoot(7)
    check(False, reload, 8, False)
    after_release(8)
    check(True, fire, 10, True)
    command('pulse', 10)
    check(True, reload, 11, False)
    # Two contacts on the same button must end in the right order.
    tap(reload, 11, False)
    command('reload', 11)
    check(False, fire, 13, True)
    shoot(13)
    check(False, reload, 14, False)
    after_release(14)
    check(True, reload, 16, True)
    assert actor['keys'] == [[kind, 'Space', True, 'arena-view', count] for kind in ('keydown', 'keyup')]
    command('pulse', 16)
    check(False, reload, 17, False)
    after_release(17)
    tap(scope, 19)
    tap(scope, 19)
    shoot(19)
    assert not held and count == len(events)
    assert actor['sent'] == commands and actor['clicks'] == clicks


def expected_edges():
    # Slot, equip generation, shot number, clip, spare, reload starts,
    # reload completions and the authoritative reload flag.
    edges = [[19, 0, 0, 12, 24, 0, 0, False], [27, 1, 0, 5, 10, 0, 0, False],
             [27, 1, 1, 4, 10, 0, 0, False], [27, 1, 1, 4, 10, 1, 0, True],
             [35, 2, 1, None, None, None, None, False], [27, 3, 1, 4, 10, 1, 0, False]]
    for shot in range(1, 6):
        edges += [[27, 3, shot, 4, 11-shot, shot+1, shot-1, True],
                  [27, 3, shot, 5, 10-shot, shot+1, shot, False],
                  [27, 3, shot+1, 4, 10-shot, shot+1, shot, False]]
    return edges


def verify_states(row, edges, reference, folder):
    from shiftfire_effects import webp_size
    # For each held release, capture the state before any normalizing tap.
    extra = int(reference)
    samples = {'zoom': (1, 1), 'loading': (3, 3), 'split': (3, 3), 'rescope': (3, 3),
               'knife': (4, 4), 'returned': (5, 5), 'released': (5, 5), 'reload': (6, 6),
               'complete': (7, 6), 'disabled': (8+extra, 7+extra), 'other': (12, 10),
               'enabled': (14+extra, 11+extra), 'primary': (17+extra, 13+extra),
               'ready': (19, 14), 'hip': (19, 14), 'fresh': (20, 15)}
    states = row['states']
    assert set(states) == set(samples)
    assert set(row['images']) == {f"{row['team']}-{tag}.webp" for tag in PHOTOS}
    previous = tick = 0
    for tag, (index, sent) in samples.items():
        v = states[tag]
        edge = edges[index]
        slot, _, shot, loaded, spare, _, completions, busy = edge
        sounds = shot + (completions or 0)
        assert v['row'] == v['wire'] == edge and v['sent'] == sent
        assert v['peer'] == [edge, sounds] and v['sounds'] == sounds
        assert v['focused'] and v['closed']
        assert previous < v['frame'] <= row['actor']['frames'] and tick <= v['tick']
        previous, tick = v['frame'], v['tick']
        assert (0 < v['remaining'] <= 1780) if busy else v['remaining'] == 0
        scoped = tag not in ('split', 'knife', 'returned', 'released', 'hip')
        assert v['scoped'] is scoped and v['draws'] == int(not scoped)
        assert v['layers'] == (3 if tag == 'split' else int(not scoped))
        w, h = v['size']
        x, y, r = w/2, h/2, min(w, h)*.47
        assert v['focal'] == min(.77*w, 1.25*h)*(3 if scoped else 1)
        assert v['cross'] == ([[x-r, y], [x+r, y], [x, y-r], [x, y+r]] if scoped else [])
        if slot == 35:
            assert v['hud'] == [True, True, True, None] and v['status'] == 'Knife ready'
        else:
            label = 'Reloading' if busy else 'Reload'
            assert v['hud'] == [False, False, busy or loaded == 5,
                                f'{label} · {loaded}/5 +{spare} · Single']
            assert v['status'] == ('Reloading' if busy else '3× · Drag' if scoped else 'Tap 3×')
        if tag in PHOTOS:
            file = folder/f"{row['team']}-{tag}.webp"
            assert webp_size(file.read_bytes()) == [600, math.floor(600*h/w+.5)]
            assert row['images'][file.name] == digest(file)
    assert states['returned']['tick'] > states['loading']['tick'] + states['loading']['remaining']


def verify(data, folder, reference=False):
    """Check the two real touch sessions using only the Python standard library."""
    if not __debug__:
        raise RuntimeError('Enable assertions for the evidence check.')
    assert not re.search(r'https?://|wss?://|@|profileId|password|returnProof|resumeProof|cookie|token|LS-[0-9a-f]{8}',
                         json.dumps(data), re.I)
    assert data['reference'] is reference and (data['commit'] == REFERENCE) is reference
    packages = {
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
    edges = expected_edges()
    frames = 0
    for row in data['rows']:
        actor, peer = row['actor'], row['peer']
        assert row['sameSeat']
        assert not any(peer[k] for k in ('events', 'clicks', 'keys', 'sent', 'layers'))
        verify_contacts(actor, reference)
        for client, own in ((actor, True), (peer, False)):
            assert client['edges'] == client['poses'] == edges
            assert client['frames'] >= len(edges)
            frames += client['frames']
            sounds = [[cue, 27, shot, own] for shot in range(1, 7)
                      for cue in ('pulse', 'long-reload-complete')][:-1]
            assert client['sounds'] == sounds
        # The loadout can close the old lens a frame before the knife arrives.
        layers = [[19, 0, False, 1], [27, 0, False, 1], [27, 0, True, 0],
                  [27, 1, True, 0], [27, 1, False, 3], [27, 1, True, 0]]
        tail = [[35, 1, False, 1], [27, 1, False, 1]]
        tail += [[27, n, True, 0] for n in range(1, 6)]
        tail += [[27, 5, False, 1], [27, 5, True, 0], [27, 6, True, 0]]
        assert actor['layers'] in (layers+tail, layers+[[27, 1, False, 3]]+tail)
        verify_states(row, edges, reference, Path(folder))
    return dict(rooms=2, shots=12, interruptions=2, completions=10, staleReleases=6,
                unintendedReloads=6 if reference else 0, images=24, frames=frames)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    for key in ('game', 'receipt', 'out'):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    if not __debug__ or args.out.exists() or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and choose an unused output directory outside the game.')
    report = run(args.game.resolve(), json.loads(args.receipt.read_bytes()), args.out.resolve())
    print(verify(report, args.out, reference=report['reference']))
    save(args.out/'summary.json', report)
