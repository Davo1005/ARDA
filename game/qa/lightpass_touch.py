"""Check three-contact UMP-45 and MP7 swaps across rotation, interrupted reloads and late releases."""
from argparse import ArgumentParser
from pathlib import Path
import json
import math
import re
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
from roundtrip_series import TEAMS, digest, join, save, setup


REFERENCE = '07f96022763a20d69c7c50718adfe0cff4a9165f'
PROFILES = {
    'ump-45': dict(slot=26, capacity=16, duration=1160, cadence=195),
    'mp7': dict(slot=28, capacity=18, duration=1140, cadence=170),
}
PHOTOS = ('cold', 'held', 'stale', 'knife', 'returned', 'interrupt', 'cut', 'resumed',
          'reload', 'loaded', 'late', 'fire-2', 'live', 'closed', 'fire-3', 'end')


# The older split-receipt observer owns the single inbound queue. This one
# independently records the first live state, control availability and
# unmodified authoritative projectile endpoints on both sockets.
START = """({team,slot,capacity,duration,cadence})=>{
  const el=id=>document.getElementById(id),ms=()=>Math.floor(performance.now());
  const q=window.entry={turns:[],receipts:[]};
  const landscape=matchMedia('(orientation:landscape)');
  landscape.addEventListener('change',e=>{
    if(q.started!=null)q.turns.push([e.matches,e.isTrusted,first.events.length,innerWidth,innerHeight]);
  });
  window.WebSocket=class extends WebSocket{
    constructor(...args){
      super(...args);
      this.addEventListener('message',e=>{
        const s=JSON.parse(e.data);
        if(!e.isTrusted||s.type!=='state'||s.phase!=='playing')return;
        q.started??=ms();
        const p=s.players.find(x=>x.team===team),m=p.longAmmo;
        if(p.activeSlot===slot&&(!m.automatic||m.capacity!==capacity||m.reloadDurationMs!==duration||m.cadenceMs!==cadence))
          throw Error('unexpected weapon profile');
        if(p.pulseSequence>q.receipts.length){
          const u=p.lastLongUse;
          q.receipts.push([u.pulseSequence,u.sourceId===p.id,u.slot,u.weaponId,u.outcome,
            [u.x,u.y,u.z].map(v=>Math.round(v*1000))]);
        }
      },true);
    }
  };
  window.readEntry=()=>({
    ...readFirst(),viewport:[innerWidth,innerHeight],landscape:landscape.matches,
    size:[el('arena-view').width,el('arena-view').height],
    open:el('loadout').dataset.open==='true',active:el('released').hidden
  });
}"""


# Snapshot the game canvas without DOM overlays. The frame and layer indices
# come from the same render call as the pixels, before asynchronous encoding.
FILM = """async({slot,duration})=>{
  const {ArenaView}=await import('/arena.js');
  const {HeldDeviceView}=await import('/loadout-view.js');
  const frames=new Map(),q=entry;
  q.photos={};q.layers=[];
  const paint=HeldDeviceView.prototype.draw;
  const {selectedProp,skinForPlayerDevice}=await import('/loadout-model.js');
  const {heldFirearm}=await import('/assets/arda/devices/held-firearm.js');
  let hand,current;
  const make=HeldDeviceView.prototype.frame,sources=[];
  HeldDeviceView.prototype.frame=function(ctx){
    const f=make.apply(this,arguments);
    if(ctx.canvas.id==='arena-view')current=f;
    return f;
  };
  window.readHands=async()=>{
    async function digest(canvas){
      const bytes=canvas.getContext('2d').getImageData(0,0,canvas.width,canvas.height).data;
      const hash=await crypto.subtle.digest('SHA-256',bytes);
      return [...new Uint8Array(hash)].map(v=>v.toString(16).padStart(2,'0')).join('');
    }
    const rows=[];
    for(const [equip,surface,scale,skin,team] of sources){
      const expected=heldFirearm(selectedProp(slot,skin),slot,team,scale).surface;
      rows.push([equip,scale,await digest(surface),await digest(expected)]);
    }
    return rows;
  };
  HeldDeviceView.prototype.draw=function(ctx,p,t,light,motion,frame){
    if(ctx.canvas.id!=='arena-view')return paint.apply(this,arguments);
    const images=[],draw=ctx.drawImage;
    ctx.drawImage=function(src,...a){images.push(src);return draw.call(this,src,...a)};
    try{paint.apply(this,arguments)}finally{ctx.drawImage=draw}
    // Knife draw uses a default argument, so read the frame it just made.
    frame??=current;
    const layers=images.length,s=frame.sprite;
    if(p.activeSlot===slot&&(sources.at(-1)?.[0]!==p.equipSequence||sources.at(-1)?.[1]!==s.surface))
      sources.push([p.equipSequence,s.surface,s.scale,skinForPlayerDevice(p),p.team]);
    if(layers===3){
      const parts=s.reloadLayers();
      if(!p.longAmmo.reloading||images[0]!==parts.magazine||images[1]!==parts.receiver||
         images[2]!==parts.support)throw Error('wrong reload layer order');
    }else if(layers!==1||images[0]!==s.surface)throw Error('wrong held surface');
    hand=[layers,Number.isFinite(frame.age)?Math.round(frame.age*350):null];
  };
  const capture=name=>{
    if(frames.has(name))return;
    const dst=document.createElement('canvas'),src=document.getElementById('arena-view');
    dst.width=Math.min(600,src.width);
    dst.height=Math.round(dst.width*src.height/src.width);
    dst.getContext('2d').drawImage(src,0,0,dst.width,dst.height);
    frames.set(name,dst);
    q.photos[name]=window.entryFrame;
  };
  window.hasFrame=name=>frames.has(name);
  window.saveFrame=name=>capture(name);
  window.imageFrame=name=>frames.get(name).toDataURL('image/webp',.86).split(',')[1];
  const render=ArenaView.prototype.render;
  ArenaView.prototype.render=function(p,others,yaw,t,active){
    hand=current=null;
    const result=render.apply(this,arguments);
    if(!active||this.canvas.id!=='arena-view')return result;
    if(!hand)throw Error('missing hand');
    const m=p.longAmmo,n=p.pulseSequence,i=first.delivered.length-1;
    const layer=[i,hand[0]];
    if(String(q.layers.at(-1))!==String(layer))q.layers.push(layer);
    window.entryFrame=[first.frames,i,...hand,m?.reloadRemainingMs??0,this.canvas.width,this.canvas.height];
    if(i===1)capture('cold');
    if(n>=2&&hand[1]>=45&&hand[1]<200)capture('fire-'+n);
    if(hand[0]===3&&duration-m.reloadRemainingMs>=520)capture(i===5?'interrupt':'reload');
    return result;
  };
}"""


def exercise(browser, url, out, receipt, side, profile):
    from changeover_tabs import picture
    from deckview_rotate import rotate
    from firstdraw_touch import WATCH
    from focusreturn_touch import Touch
    from lastseat_browser import DEFAULT, SETTINGS
    from sidestep_fire import center
    from sidestep_motion import Fingers
    team = TEAMS[side]
    errors, states, images = [], {}, {}
    tabs = setup(Touch(browser), url, errors)
    actor, peer = tabs[side], tabs[1-side]
    for p in tabs:
        p.evaluate(START, dict(team=team, **profile))
        p.evaluate(WATCH, team)
    actor.evaluate(FILM, profile)
    fingers = Fingers(actor)

    def wait(test):
        actor.wait_for_function('()=>'+test, polling=6)

    def hold(key, index=1):
        pt = center(actor, key, index)
        point = (index, pt['x'], pt['y'])
        fingers.event('Start', *point)
        return point

    def up(point):
        fingers.event('End', *point)

    def tap(key, index=2):
        up(hold(key, index))

    def snap(tag):
        if tag in PHOTOS:
            actor.evaluate('saveFrame', tag)
        row = actor.evaluate('readEntry()')
        row['peer'] = peer.evaluate('[first.delivered.length-1,first.sounds.length]')
        states[tag] = row
        print(team, tag, row['raw'], row['seen'], row['hud'], row['age'], flush=True)

    def select(slot):
        tap('#loadout-toggle', 4)
        selector = f'#loadout-options [data-slot="{slot}"]'
        actor.locator(selector).scroll_into_view_if_needed()
        return hold(selector, 4)

    def equip(slot):
        up(select(slot))
        wait(f'first.poses.at(-1)[0]==={slot}')

    def attempt(early):
        trigger = hold('#use-device')
        pending = hold('#reload-device', 2)
        choice = select(35)
        if not early:
            actor.wait_for_timeout(630)
        up(choice)
        detail = actor.evaluate('[first.events.slice(-2),first.sent.at(-1),readFirst().age]')
        print(team, 'early' if early else 'late', detail, flush=True)
        assert (detail[1][:2] == ['equip', 35]) is early, detail
        return trigger, pending

    join(tabs, 'casual', 'LP-' + token_hex(4), settle_ms=0)
    actor.bring_to_front()
    equip(profile['slot'])
    for p in tabs:
        assert p.evaluate('audit.state.mapRevision') == receipt['worlds']['depot']
    assert actor.evaluate('audit.me.team') == team
    identity = '[audit.state.matchId,audit.state.roundId,audit.id,audit.me.spawnSequence]'
    before = actor.evaluate(identity)
    actor.wait_for_timeout(530)
    snap('held')

    # Fire freezes local delivery. Request a knife on a third contact
    # while the state is still fresh, then rotate with two fingers down.
    actor.evaluate("arm('switch')")
    trigger, pending = attempt(True)
    wait('first.edges.at(-1)[0]===35')
    rotate(actor, (320, 640))
    actor.wait_for_timeout(800)
    snap('stale')
    actor.evaluate("drain('live')")
    actor.wait_for_timeout(350)
    snap('knife')
    rotate(actor, (640, 320))
    equip(profile['slot'])
    actor.wait_for_timeout(240)
    up(pending)
    up(trigger)
    actor.wait_for_timeout(215)
    snap('returned')

    # Interrupt a confirmed reload. Only the next one can debit reserve.
    tap('#reload-device')
    wait('hasFrame("interrupt")')
    snap('interrupt')
    equip(35)
    actor.wait_for_timeout(320)
    snap('cut')
    equip(profile['slot'])
    actor.wait_for_timeout(540)
    snap('resumed')
    tap('#reload-device')
    wait('hasFrame("reload")')
    snap('reload')
    wait('first.poses.at(-1)[6]===1')
    actor.wait_for_timeout(260)
    snap('loaded')

    # Same three-contact gesture, but release the knife past the stale
    # deadline. Neither recovery nor closing the panel may replay it.
    actor.evaluate("arm('late')")
    trigger, pending = attempt(False)
    snap('late')
    actor.evaluate("drain('live')")
    actor.wait_for_timeout(340)
    snap('live')
    up(pending)
    up(trigger)
    tap('#loadout-toggle')
    actor.wait_for_timeout(280)
    snap('closed')
    tap('#use-device')
    wait('first.poses.at(-1)[2]===3')
    actor.wait_for_timeout(360)
    snap('end')

    fingers.channel.detach()
    assert before == actor.evaluate(identity)
    logs = []
    for p in (actor, peer):
        assert p.evaluate(SETTINGS) == DEFAULT
        trace = p.evaluate('({...first,...entry})')
        if p is actor:
            trace['hands'] = p.evaluate('readHands()')
        logs.append(trace)
    a, b = logs
    print(team, a['sent'][0][7]-a['started'], a['photos'], a['turns'], len(errors), flush=True)
    assert not errors, len(errors)
    for tag in PHOTOS:
        name = f'{team}-{tag}.webp'
        images[name] = picture(out, name, actor.evaluate('imageFrame', tag))
    for p in tabs:
        p.context.close()
    return dict(team=team, sameSeat=True, actor=a, peer=b, states=states, images=images)


def run(game, receipt, out, weapon='ump-45'):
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
            rows = [exercise(browser, url, out, receipt, side, PROFILES[weapon]) for side in (0,1)]
            version = browser.version
    assert hashes(game) == files
    return dict(weapon=weapon, commit=receipt['commit'], archiveSha256=receipt['sha256'], chrome=version,
                reference=receipt['commit'] == REFERENCE,
                inventorySha256=receipt['inventorySha256'], serverSha256=receipt['serverSha256'],
                mode='casual', world='depot', revision=receipt['worlds']['depot'],
                loopbackOnly=True, sound=DEFAULT, rows=rows, viewport=[640,320])


def verify_contacts(actor, slot):
    fire, reload, panel = 'use-device', 'reload-device', 'loadout-toggle'
    expected = []

    def contact(key, edge, disabled, down, held, primary=True, phase='live'):
        expected.append(['pointerdown' if down else 'pointerup', key, key, True,
                         primary, held, disabled, edge, phase])

    def tap(key, edge, disabled, other=0, phase='live'):
        contact(key, edge, disabled, True, other+1, not other, phase)
        contact(key, edge, disabled, False, other, not other, phase)

    def attempt(edge, phase):
        contact(fire, edge, True, True, 1)
        contact(reload, edge, False, True, 2, False, phase)
        tap(panel, edge, False, 2, phase)
        tap('35', edge, True, 2, phase)

    def release(edge):
        contact(reload, edge, False, False, 1, False)
        contact(fire, edge, False, False, 0)

    tap(panel, 0, True)
    tap(str(slot), 0, True)
    attempt(1, 'switch')
    tap(panel, 3, False, 2)
    tap(str(slot), 3, False, 2)
    release(4)
    tap(reload, 4, False)
    tap(panel, 5, True)
    tap('35', 5, True)
    tap(panel, 6, True)
    tap(str(slot), 6, True)
    tap(reload, 7, False)
    attempt(9, 'late')
    release(10)
    tap(panel, 10, False)
    contact(fire, 10, False, True, 1)
    contact(fire, (10, 11), False, False, 0)

    events = actor['events']
    assert len(events) == len(expected)
    for n, (actual, want) in enumerate(zip(events, expected), 1):
        assert len(actual) == 10 and actual[:7] == want[:7] and actual[8] == want[8]
        edge = want[7]
        assert actual[7] in (edge if isinstance(edge, tuple) else (edge,))
        # In both gestures the knife goes down before the stale threshold.
        assert actual[9] >= 630 if n == 34 else 0 <= actual[9] < 500
    assert events[33][9]-events[32][9] >= 630
    sent = actor['sent']
    assert [c[:6] for c in sent] == [
        ['equip', slot, None, 4, 0, 'live'], ['pulse', slot, 1, 5, 1, 'switch'],
        ['equip', 35, None, 10, 1, 'switch'], ['equip', slot, None, 14, 3, 'live'],
        ['reload', slot, 3, 18, 4, 'live'], ['equip', 35, None, 22, 5, 'live'],
        ['equip', slot, None, 26, 6, 'live'], ['reload', slot, 5, 28, 7, 'live'],
        ['pulse', slot, 5, 29, 9, 'late'], ['pulse', slot, 5, 39, 10, 'live']]
    assert all(len(c) == 8 and events[c[3]-1][9] <= c[6] < 500 for c in sent)
    assert all(a[7] < b[7] for a, b in zip(sent, sent[1:]))
    assert 0 < actor['started'] <= sent[0][7]
    assert actor['turns'] == [[False, True, 10, 320, 640], [True, True, 10, 640, 320]]
    assert len(actor['holds']) == 2
    for hold, phase, minimum in zip(actor['holds'], ('switch', 'late'), (800, 630)):
        name, elapsed, delivered, queued, held = hold
        assert name == phase and elapsed >= minimum and delivered >= 2 and queued == 0
        assert held == [fire, reload]
    return [sent[2][6], events[33][9]]


def verify_states(row, edges, folder, profile):
    from shiftfire_effects import webp_size
    capacity = profile['capacity']
    stages = {'held': (1, 1, 1), 'stale': (3, 1, 3), 'knife': (3, 3, 3),
              'returned': (4, 4, 4), 'interrupt': (5, 5, 5), 'cut': (6, 6, 6),
              'resumed': (7, 7, 7), 'reload': (8, 8, 8), 'loaded': (9, 9, 8),
              'late': (10, 9, 9), 'live': (10, 10, 9), 'closed': (10, 10, 9),
              'end': (11, 11, 10)}
    cues = [0, 0, 1, 1, 1, 1, 1, 1, 1, 2, 3, 4]
    assert set(row['states']) == set(stages)
    for tag, (raw, seen, sent) in stages.items():
        v = row['states'][tag]
        delayed = tag in ('stale', 'late')
        landscape = tag not in ('stale', 'knife')
        assert v['landscape'] is landscape
        assert v['viewport'] == ([640, 320] if landscape else [320, 640])
        assert v['size'] == ([638, 256] if landscape else [318, 576])
        assert (v['raw'], v['seen'], v['sent']) == (raw, seen, sent)
        assert v['peer'] == [raw, cues[raw]] and v['cues'] == cues[seen]
        assert v['active'] and v['open'] is (tag in ('late', 'live'))
        assert v['playing'] is (not v['open']) and v['pose'] == edges[seen]
        assert v['age'] >= 630 if delayed else 0 <= v['age'] < 500
        assert v['phase'] == {'stale': 'switch', 'late': 'late'}.get(tag, 'live')
        held = ['use-device', 'reload-device'] if tag in ('stale', 'knife', 'late', 'live') else []
        assert v['held'] == held
        slot, _, _, loaded, spare, _, _, busy = edges[seen]
        if slot == 35:
            assert v['hud'] == [True, tag == 'cut', None, False, 'Knife ready']
        else:
            label = 'Reloading' if busy else 'Reload'
            status = 'Connection delayed' if delayed else 'Reloading' if busy else 'Ready'
            assert v['hud'] == [False, busy or loaded == capacity, f'{label} · {loaded}/{capacity} +{spare} · Auto',
                                delayed, status]

    actor = row['actor']
    hands = actor['hands']
    assert [r[0] for r in hands] == [1, 3, 5]
    for _, scale, actual, expected in hands:
        assert scale == 512 and re.fullmatch('[a-f0-9]{64}', actual)
        assert actual == expected == hands[0][2]
    layers = actor['layers']
    assert [i for i, _ in layers if i not in (5, 8)] == [0, 1, 3, 4, 6, 7, 9, 10, 11]
    assert all(i in (5, 8) or n == 1 for i, n in layers)
    assert [i for i, _ in layers] == sorted(i for i, _ in layers)
    assert [n for i, n in layers if i == 5] in ([3], [1, 3])
    assert [n for i, n in layers if i == 8] in ([3], [1, 3], [3, 1], [1, 3, 1])

    photos = actor['photos']
    assert set(photos) == set(PHOTOS)
    assert set(row['images']) == {f"{row['team']}-{tag}.webp" for tag in PHOTOS}
    previous = 0
    for tag, i in zip(PHOTOS, (1, 1, 1, 3, 4, 5, 6, 7, 8, 9, 9, 10, 10, 10, 11, 11)):
        frame, edge, count, age, remaining, w, h = photos[tag]
        assert previous < frame <= actor['frames'] and edge == i
        previous = frame
        assert count == (3 if i in (5, 8) else 1)
        assert 520 <= profile['duration']-remaining <= 720 if i in (5, 8) else remaining == 0
        if tag.startswith('fire-'):
            assert 45 <= age < 200
        if i < 10:
            assert age is None
        portrait = tag in ('stale', 'knife')
        assert (w, h) == ((318, 576) if portrait else (638, 256))
        name = f"{row['team']}-{tag}.webp"
        file = folder/name
        width = min(600, w)
        assert webp_size(file.read_bytes()) == [width, math.floor(width*h/w+.5)]
        assert row['images'][name] == digest(file)


def verify(data, folder):
    """Validate trusted input, rotation, weapon changes and both views without Chrome."""
    if not __debug__:
        raise RuntimeError('Enable assertions for the evidence check.')
    assert not re.search(r'https?://|wss?://|@|profileId|password|returnProof|resumeProof|cookie|token|LP-[0-9a-f]{8}',
                         json.dumps(data), re.I)
    assert data['reference'] is (data['commit'] == REFERENCE)
    packages = {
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
    # Earlier receipts predate the weapon field and cover only UMP-45.
    weapon = data.get('weapon', 'ump-45')
    assert weapon in PROFILES
    profile = PROFILES[weapon]
    slot, capacity = profile['slot'], profile['capacity']
    spare = 2*capacity

    def gun(equip, pulse, spent, reloads, completed, busy=False):
        return [slot, equip, pulse, capacity-spent, spare-completed, reloads, completed, busy]

    edges = [[19, 0, 0, 12, 24, 0, 0, False], gun(1, 0, 0, 0, 0),
             gun(1, 1, 1, 0, 0), [35, 2, 1, None, None, None, None, False],
             gun(3, 1, 1, 0, 0), gun(3, 1, 1, 1, 0, True),
             [35, 4, 1, None, None, None, None, False], gun(5, 1, 1, 1, 0),
             gun(5, 1, 1, 2, 0, True), gun(5, 1, 0, 2, 1),
             gun(5, 2, 1, 2, 1), gun(5, 3, 2, 2, 1)]
    frames, timings = 0, []
    for side, row in enumerate(data['rows']):
        actor, peer = row['actor'], row['peer']
        assert row['sameSeat'] and not any(peer[k] for k in ('events', 'holds', 'sent', 'turns', 'poses', 'frames'))
        assert actor['edges'] == actor['delivered'] == peer['edges'] == peer['delivered'] == edges
        # The held shot and equip receipts are drained in the same tick.
        # The first frame must show the knife without a UMP recoil pose.
        assert actor['poses'] == edges[:2]+edges[3:]
        endpoint = [2150, 1210, 6075 if side else -3375]
        assert actor['receipts'] == peer['receipts'] == [
            [n, True, slot, weapon, 'miss', endpoint] for n in (1, 2, 3)]
        for client, own in ((actor, True), (peer, False)):
            assert client['sounds'] == [['pulse', slot, 1, own], ['long-reload-complete', slot, 1, own],
                                        ['pulse', slot, 2, own], ['pulse', slot, 3, own]]
        timings.append(verify_contacts(actor, slot))
        verify_states(row, edges, Path(folder), profile)
        frames += actor['frames']
    return dict(rooms=2, shots=6, rotations=4, interrupted=2, completed=2, unintended=0,
                images=2*len(PHOTOS), frames=frames, knifeAgesMs=timings)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    for key in ('game', 'receipt', 'out'):
        parser.add_argument(key, type=Path)
    parser.add_argument('--weapon', choices=tuple(PROFILES), default='ump-45')
    args = parser.parse_args()
    if not __debug__ or args.out.exists() or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and choose an unused output directory outside the game.')
    report = run(args.game.resolve(), json.loads(args.receipt.read_bytes()), args.out.resolve(), args.weapon)
    print(verify(report, args.out))
    save(args.out/'summary.json', report)
