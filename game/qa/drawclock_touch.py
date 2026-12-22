"""Touch-switch from a lost M4A4 reload to a fresh Galil AR with split receipts."""
from argparse import ArgumentParser
from pathlib import Path
import json
import re
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
from roundtrip_series import TEAMS, digest, focus, join, save, setup


REFERENCE = 'ea4a13c7266b9e54e49469f329186aecb48e0800'
PHOTOS = ('start', 'fire-1', 'cold', 'fire-2', 'interrupt', 'returned', 'retry',
          'held', 'reload', 'loaded', 'fire-3', 'end')


# Drop the first outgoing M4A4 reload. After the first Galil receipt, hold
# the shooter's next real full-magazine update in flight. Then let the shot
# and accepted reload queue behind it. Keep the other seat live throughout.
WATCH = """team=>{
  const q=window.clock={edges:[],sent:[],events:[],seen:[],holds:[],receipts:[]};
  const ms=()=>Math.floor(performance.now()),held=new Map(),queue=[];
  const b=document.getElementById('reload-device'),disabled=()=>b.getAttribute('aria-disabled')==='true';
  const add=(rows,row)=>{if(String(rows.at(-1))!==String(row))rows.push(row)};
  const view=p=>{
    const a=p.longAmmo;
    return [p.activeSlot,p.equipSequence,p.pulseSequence,a.loaded,a.reserve,
            a.reloadStartedSequence,a.reloadCompletedSequence,a.reloading];
  };
  let sock,stage='live',last,start;
  window.queued=()=>queue.length;
  window.drain=stageEnd=>{
    const before=queue.length;
    while(queue.length&&queue[0].phase<=stageEnd){
      sock.dispatchEvent(new MessageEvent('message',{data:queue.shift().raw}));
    }
    q.holds.push([stage,ms()-start,before-queue.length,queue.length,[...held.values()]]);
    stage=['full','shot','live'][stageEnd];
  };
  window.readClock=()=>({
    raw:q.edges.length-1,seen:q.seen.length-1,draw:q.poses.at(-1),held:[...held.values()],
    sent:q.sent.length,cues:effects.audio.length,stage,age:ms()-last,
    hud:[disabled(),b.textContent.split(' · ').slice(0,3).join(' · '),document.getElementById('pulse-status').textContent],
    playing:document.getElementById('released').hidden&&document.getElementById('loadout').dataset.open==='false'
  });
  for(const type of ['pointerdown','pointerup','pointercancel'])addEventListener(type,e=>{
    if(e.pointerType!=='touch')return;
    const target=e.target.closest('button'),key=target?.dataset.slot??target?.id;
    if(type==='pointerdown')held.set(e.pointerId,key);
    const original=held.get(e.pointerId);
    if(type!=='pointerdown')held.delete(e.pointerId);
    q.events.push([type,original,key,e.isTrusted,e.isPrimary,held.size,disabled(),q.seen.length-1,stage,ms()-last]);
  },true);
  window.WebSocket=class extends WebSocket{
    constructor(...args){
      super(...args);
      sock=this;
      this.addEventListener('message',e=>{
        const s=JSON.parse(e.data);
        if(s.type!=='state'||s.phase==='waiting')return;
        const p=s.players.find(p=>p.team===team),m=p.longAmmo,edge=view(p);
        if(s.phase!=='playing'||s.activeCount!==2||s.heldCount||s.scores.cyan||s.scores.amber||
           s.players.some(v=>v.isBot||v.sprinting||v.crouching)||p.spawnSequence!==(team==='cyan'?2:1)||
           m.emptySequence||!m.automatic||m.reloadDurationMs!==(p.activeSlot===30?1350:1200))
          throw Error('unexpected roster or weapon');
        if(e.isTrusted){
          add(q.edges,edge);
          if(p.pulseSequence>q.receipts.length){
            const u=p.lastLongUse;
            q.receipts.push([u.pulseSequence,u.sourceId===p.id,u.slot,u.weaponId,u.outcome,
              [u.x,u.y,u.z].map(v=>Math.round(v*1000))]);
          }
          if(stage!=='live'){
            queue.push({raw:e.data,phase:m.reloading?2:p.pulseSequence===2?1:0});
            e.stopImmediatePropagation();
            return;
          }
          if(p.id===audit.id&&p.activeSlot===30&&p.equipSequence===1&&q.seen.at(-1)?.[1]===0){
            stage='incoming';start=ms();
          }
        }
        add(q.seen,edge);
        last=ms();
      },true);
    }
    send(raw){
      const c=JSON.parse(raw);
      const lost=c.type==='reload'&&c.seenEquip===0&&!q.sent.some(r=>r[5]==='lost');
      if(['pulse','reload','equip','jump','restart','ping'].includes(c.type)||
          (c.type==='input'&&(c.forward||c.strafe||c.sprint||c.crouch)))
        q.sent.push([c.type,c.slot??c.seenSlot,c.seenEquip??null,q.events.length,
                     q.seen.length-1,lost?'lost':stage,ms()-last,ms(),queue.length]);
      if(!lost)return super.send(raw);
    }
  };
}"""


# Record the real held sprite, its component order and its pose. Save a
# canvas copy in the same render call. Encode after the timed test finishes.
FILM = """async()=>{
  const {ArenaView}=await import('/arena.js');
  const {HeldDeviceView}=await import('/loadout-view.js');
  const q=clock,frames=new Map();
  q.poses=[];q.photos={};q.layers=[];q.frames=0;
  const add=(rows,row)=>{if(String(rows.at(-1))!==String(row))rows.push(row)};
  const paint=HeldDeviceView.prototype.draw;
  let hand;
  HeldDeviceView.prototype.draw=function(ctx,p,t,light,motion,frame){
    if(ctx.canvas.id!=='arena-view')return paint.apply(this,arguments);
    const images=[],draw=ctx.drawImage;
    ctx.drawImage=function(src,...args){images.push(src);return draw.call(this,src,...args)};
    try{paint.apply(this,arguments)}finally{ctx.drawImage=draw}
    const layers=images.length,s=frame.sprite;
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
    dst.width=600;dst.height=Math.round(600*src.height/src.width);
    dst.getContext('2d').drawImage(src,0,0,dst.width,dst.height);
    frames.set(name,dst);
    q.photos[name]=window.handFrame;
  };
  window.hasFrame=name=>frames.has(name);
  window.saveFrame=name=>capture(name);
  window.imageFrame=name=>frames.get(name).toDataURL('image/webp',.86).split(',')[1];
  const render=ArenaView.prototype.render;
  ArenaView.prototype.render=function(p,others,yaw,t,active){
    hand=null;
    const result=render.apply(this,arguments);
    if(!active||this.canvas.id!=='arena-view')return result;
    if(!hand)throw Error('missing hand');
    const m=p.longAmmo,n=p.pulseSequence,g=p.equipSequence;
    const row=[p.activeSlot,g,n,m.loaded,m.reserve,m.reloadStartedSequence,m.reloadCompletedSequence,m.reloading];
    const i=q.seen.length-1;
    q.frames++;add(q.poses,row);add(q.layers,[i,hand[0]]);
    window.handFrame=[q.frames,i,...hand,m.reloadRemainingMs];
    if(i===2)capture('cold');
    if(i===5)capture('returned');
    if(n&&hand[1]>=45&&hand[1]<200&&effects.shots.at(-1)?.drawn>0)capture('fire-'+n);
    if(hand[0]===3&&m.reloadRemainingMs<=m.reloadDurationMs-520)
      capture(g===1?'interrupt':g===2?'retry':'reload');
    return result;
  };
}"""


def exercise(browser, url, out, receipt, side):
    from changeover_tabs import picture
    from focusreturn_touch import Touch
    from lastseat_browser import DEFAULT, SETTINGS
    from shiftfire_effects import MEASURE
    from sidestep_fire import center
    from sidestep_motion import Fingers
    team = TEAMS[side]
    errors, states, images = [], {}, {}
    tabs = setup(Touch(browser), url, errors)
    actor, peer = tabs[side], tabs[1-side]
    for p in tabs:
        p.evaluate(WATCH, team)
        p.evaluate(MEASURE)
    actor.evaluate(FILM)
    join(tabs, 'casual', 'DC-' + token_hex(4))
    for p in tabs:
        assert p.evaluate('audit.state.mapRevision') == receipt['worlds']['depot']
    assert actor.evaluate('audit.me.team') == team
    identity = '[audit.state.matchId,audit.state.roundId,audit.id,audit.me.spawnSequence]'
    before = actor.evaluate(identity)
    focus(actor)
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

    def equip(slot):
        tap('#loadout-toggle', 4)
        selector = f'#loadout-options [data-slot="{slot}"]'
        actor.locator(selector).scroll_into_view_if_needed()
        tap(selector, 4)

    def snap(tag, save_frame=False):
        if save_frame:
            actor.evaluate('saveFrame', tag)
        row = actor.evaluate('readClock()')
        row['peer'] = peer.evaluate('[clock.seen.length-1,effects.audio.length]')
        states[tag] = row
        print(team, tag, row['raw'], row['seen'], row['hud'], row['sent'], flush=True)

    reload, fire = '#reload-device', '#use-device'
    snap('start', True)
    tap(fire)
    wait('clock.poses.at(-1)[2]===1&&audit.me.weaponReady&&readClock().hud[2]==="Ready"')
    snap('spent')
    tap(reload)
    equip(30)
    wait('queued()>0&&hasFrame("cold")&&audit.me.weaponReady')
    trigger = hold(fire)
    tap(reload)
    wait('clock.edges.length===5')
    snap('queued')
    actor.evaluate('drain(0)')
    snap('prior')
    actor.evaluate('drain(1)')
    wait('clock.poses.at(-1)[2]===2')
    tap(reload)
    snap('shot')
    actor.evaluate('drain(2)')
    # Hold the disabled Reload button across the interrupt, along with the
    # original trigger. Use a third contact to restore the M4A4.
    wait('clock.poses.at(-1)[7]')
    stale = hold(reload, 3)
    wait('hasFrame("interrupt")')
    snap('interrupt')
    equip(19)
    wait('hasFrame("returned")&&audit.me.weaponReady')
    actor.wait_for_timeout(180)
    snap('returned')
    up(stale)
    up(trigger)
    actor.wait_for_timeout(310)
    snap('released')
    tap(reload)
    wait('hasFrame("retry")')
    snap('retry')
    wait('clock.poses.at(-1)[6]===1&&audit.me.weaponReady')
    actor.wait_for_timeout(185)
    snap('original')
    equip(30)
    wait('clock.poses.at(-1)[1]===3&&audit.me.weaponReady')
    actor.wait_for_timeout(600)
    snap('held', True)
    tap(reload)
    wait('hasFrame("reload")')
    snap('reload')
    wait('clock.poses.at(-1)[6]===1&&audit.me.weaponReady')
    actor.wait_for_timeout(320)
    snap('loaded', True)
    tap(fire)
    wait('clock.poses.at(-1)[2]===3')
    actor.wait_for_timeout(465)
    snap('end', True)

    fingers.channel.detach()
    assert before == actor.evaluate(identity)
    views = []
    for p in (actor, peer):
        assert p.evaluate(SETTINGS) == DEFAULT
        trace = p.evaluate('clock')
        trace.update(p.evaluate('readSurfaces()'))
        views.append(trace)
    print(team, views[0]['sent'], views[0]['photos'], len(errors), flush=True)
    assert not errors, len(errors)
    for tag in PHOTOS:
        name = f'{team}-{tag}.webp'
        images[name] = picture(out, name, actor.evaluate('imageFrame', tag))
    for p in tabs:
        p.context.close()
    return dict(team=team, sameSeat=True, actor=views[0], peer=views[1], states=states, images=images)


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


def verify_contacts(actor):
    fire, reload = 'use-device', 'reload-device'
    expected, fingers = [], []

    def contact(key, edge, disabled, phase='live', down=True):
        if down:
            primary = not fingers
            fingers.append((key, primary))
        else:
            primary = next(p for k, p in fingers if k == key)
            fingers.remove((key, primary))
        expected.append(['pointerdown' if down else 'pointerup', key, key, True,
                         primary, len(fingers), disabled, edge, phase])

    def tap(key, edge, disabled, phase='live'):
        contact(key, edge, disabled, phase)
        contact(key, edge, disabled, phase, False)

    def equip(slot, edge):
        tap('loadout-toggle', edge, True)
        tap(str(slot), edge, True)

    contact(fire, 0, True)
    contact(fire, (0, 1), False, down=False)
    tap(reload, 1, False)
    equip(30, 1)
    contact(fire, 2, True, 'incoming')
    tap(reload, 2, False, 'incoming')
    tap(reload, 3, True, 'shot')
    contact(reload, 4, True)
    equip(19, 4)
    contact(reload, 5, False, down=False)
    contact(fire, 5, False, down=False)
    tap(reload, 5, False)
    equip(30, 7)
    tap(reload, 8, False)
    contact(fire, 10, True)
    contact(fire, (10, 11), False, down=False)
    assert not fingers and len(actor['events']) == len(expected)
    for e, want in zip(actor['events'], expected):
        assert len(e) == 10 and 0 <= e[9] < 500
        assert e[:7] == want[:7] and e[8] == want[8]
        edge = want[7]
        assert e[7] in (edge if isinstance(edge, tuple) else (edge,))

    sent = actor['sent']
    assert [r[:6] for r in sent] == [
        ['pulse', 19, 0, 1, 0, 'live'], ['reload', 19, 0, 4, 1, 'lost'],
        ['equip', 30, None, 8, 1, 'live'], ['pulse', 30, 1, 9, 2, 'incoming'],
        ['reload', 30, 1, 11, 2, 'incoming'], ['equip', 19, None, 18, 4, 'live'],
        ['reload', 19, 2, 22, 5, 'live'], ['equip', 30, None, 26, 7, 'live'],
        ['reload', 30, 3, 28, 8, 'live'], ['pulse', 30, 3, 29, 10, 'live']]
    for i, c in enumerate(sent):
        assert len(c) == 9 and 0 <= c[6] < 500
        assert c[8] > 0 if i in (3, 4) else c[8] == 0
        if i:
            assert sent[i-1][7] < c[7]
    # The original M4A4 guard would still be live at both Galil commands.
    elapsed = sent[4][7]-sent[1][7]
    assert 0 < elapsed < 500
    assert sent[5][7]-sent[4][7] < 1350
    holds = actor['holds']
    assert [r[0] for r in holds] == ['incoming', 'full', 'shot']
    for i, (_, duration, delivered, queued, held) in enumerate(holds):
        assert held == [fire] and 0 < duration < 500 and delivered > 0
        assert queued >= 2-i if i < 2 else queued == 0
        if i:
            assert duration >= holds[i-1][1] and delivered+queued >= holds[i-1][3]
    assert holds[0][2] >= sent[3][8]
    return elapsed, sent[4][7]-sent[3][7]


def verify_effects(client, own, spawn):
    assert client['misses'] == 0 and len(client['shots']) == len(client['receipts']) == 3
    assert client['audio'] == [['pulse', 1, 19, own], ['pulse', 2, 30, own],
                               ['long-reload-complete', 2, 19, own],
                               ['long-reload-complete', 2, 30, own], ['pulse', 3, 30, own]]
    draws = [[0, 19, 19, 12]]
    for n, shot in enumerate(client['shots'], 1):
        slot, weapon, ammo = (19, 'm4a4', 11) if n == 1 else (30, 'galil-ar', 15)
        draws.append([n, slot, slot if own else 19, ammo if own else 12])
        assert shot['use'] == [n, slot, weapon, 'miss', slot, ammo]
        assert shot['shot'] == [n, slot, False, True, True, not own]
        assert shot['emission'] == shot['source'] == shot['active']
        assert shot['endpoint'] == shot['target']
        assert len(shot['target']) == 3 and all(type(v) is int for v in shot['target'])
        assert client['receipts'][n-1] == [n, True, slot, weapon, 'miss', shot['target']]
        assert shot['drawn'] > 0 and shot['moved'] == 0
        first = shot['initial']
        assert first['age'] < 220 and first['faces'] >= 16 and first['anchor'] is own
        assert first['carrier'] == (first['from'] if own else None)
    assert client['draws'] == draws
    surfaces = client['surfaces']
    assert [s['slot'] for s in surfaces] == ([19, 30, 19, 30] if own else [19])
    for s in surfaces:
        assert s['spawn'] == spawn and s['scale'] == 512 and s['view'] == [638, 256]
        assert s['first'] and not s['paused'] and s['frames'] > 0
        assert re.fullmatch('[0-9a-f]{64}', s['actual']) and s['actual'] == s['expected']
    if own:
        assert surfaces[0]['actual'] == surfaces[2]['actual']
        assert surfaces[1]['actual'] == surfaces[3]['actual'] != surfaces[0]['actual']


def verify_states(row, edges, folder):
    from shiftfire_effects import webp_size
    stages = {'start': (0, 0, 0), 'spent': (1, 1, 1), 'queued': (4, 2, 5), 'prior': (4, 2, 5),
              'shot': (4, 3, 5), 'interrupt': (4, 4, 5), 'returned': (5, 5, 6), 'released': (5, 5, 6),
              'retry': (6, 6, 7), 'original': (7, 7, 7), 'held': (8, 8, 8), 'reload': (9, 9, 9),
              'loaded': (10, 10, 9), 'end': (11, 11, 10)}
    phases = {'queued': 'incoming', 'prior': 'full', 'shot': 'shot'}
    cues = [0, 1, 1, 2, 2, 2, 2, 3, 3, 3, 4, 5]
    assert set(row['states']) == set(stages)
    for tag, (raw, seen, sent) in stages.items():
        v = row['states'][tag]
        assert (v['raw'], v['seen'], v['sent']) == (raw, seen, sent)
        assert v['peer'] == [raw, cues[raw]] and v['cues'] == cues[seen]
        assert v['playing'] and v['draw'] == edges[seen] and 0 <= v['age'] < 500
        assert v['stage'] == phases.get(tag, 'live')
        held = ['use-device'] if tag in phases else []
        if tag in ('interrupt', 'returned'):
            held = ['use-device', 'reload-device']
        assert v['held'] == held
        slot, _, _, loaded, spare, _, _, busy = edges[seen]
        capacity = 12 if slot == 19 else 16
        label = 'Reloading' if busy else 'Reload'
        disabled = loaded == capacity or busy or tag == 'shot'
        assert v['hud'][:2] == [disabled, f'{label} · {loaded}/{capacity} +{spare} · Auto']
        assert v['hud'][2] in (('Fired', 'Ready') if tag == 'shot' else ('Reloading' if busy else 'Ready',))

    a = row['actor']
    assert a['poses'] == edges
    assert sorted(set(k for k, _ in a['layers'])) == list(range(len(edges)))
    for i, edge in enumerate(edges):
        layers = [n for k, n in a['layers'] if k == i]
        if edge[7]:
            assert layers in ([3], [1, 3], [3, 1], [1, 3, 1])
        else:
            assert layers == [1]
    photos = a['photos']
    assert set(photos) == set(PHOTOS)
    assert set(row['images']) == {f"{row['team']}-{tag}.webp" for tag in PHOTOS}
    previous = 0
    for tag, i in zip(PHOTOS, (0, 1, 2, 3, 4, 5, 6, 8, 9, 10, 11, 11)):
        frame, edge, layers, age, remaining = photos[tag]
        assert previous < frame <= a['frames'] and edge == i
        previous = frame
        assert [i, layers] in a['layers'] and layers == (3 if edges[i][7] else 1)
        if edges[i][7]:
            duration = 1350 if edges[i][0] == 30 else 1200
            assert 520 <= duration-remaining <= 700
        else:
            assert not remaining
        if tag.startswith('fire-'):
            assert 45 <= age < 200
        file = folder/f"{row['team']}-{tag}.webp"
        assert webp_size(file.read_bytes()) == [600, 241] and row['images'][file.name] == digest(file)
    assert photos['cold'][0] == a['surfaces'][0]['frames']+1
    assert photos['returned'][0] == sum(s['frames'] for s in a['surfaces'][:2])+1


def verify(data, folder):
    """Check the pinned private build, touch controls, two streams and masked frames offline."""
    if not __debug__:
        raise RuntimeError('Enable assertions for the evidence check.')
    assert not re.search(r'https?://|wss?://|@|profileId|password|returnProof|resumeProof|cookie|token|DC-[0-9a-f]{8}',
                         json.dumps(data), re.I)
    assert data['reference'] is (data['commit'] == REFERENCE)
    packages = {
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
    edges = [[19, 0, 0, 12, 24, 0, 0, False], [19, 0, 1, 11, 24, 0, 0, False],
             [30, 1, 1, 16, 32, 0, 0, False], [30, 1, 2, 15, 32, 0, 0, False],
             [30, 1, 2, 15, 32, 1, 0, True], [19, 2, 2, 11, 24, 0, 0, False],
             [19, 2, 2, 11, 24, 1, 0, True], [19, 2, 2, 12, 23, 1, 1, False],
             [30, 3, 2, 15, 32, 1, 0, False], [30, 3, 2, 15, 32, 2, 0, True],
             [30, 3, 2, 16, 31, 2, 1, False], [30, 3, 3, 15, 31, 2, 1, False]]
    frames, elapsed, early = 0, [], []
    for side, row in enumerate(data['rows']):
        actor, peer = row['actor'], row['peer']
        assert row['sameSeat'] and not any(peer[k] for k in ('events', 'holds', 'sent'))
        assert actor['edges'] == actor['seen'] == peer['edges'] == peer['seen'] == edges
        assert actor['receipts'] == peer['receipts']
        lost, opening = verify_contacts(actor)
        elapsed.append(lost)
        early.append(opening)
        verify_effects(actor, True, 2-side)
        verify_effects(peer, False, 1+side)
        verify_states(row, edges, Path(folder))
        frames += actor['frames']
    return dict(rooms=2, shots=6, traces=12, dropped=2, interruptions=2, reloads=4,
                swaps=6, unintended=0, images=24, frames=frames, lostToReloadMs=elapsed, earlyMs=early)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    for key in ('game', 'receipt', 'out'):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    if not __debug__ or args.out.exists() or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and choose an unused output directory outside the game.')
    report = run(args.game.resolve(), json.loads(args.receipt.read_bytes()), args.out.resolve())
    print(verify(report, args.out))
    save(args.out/'summary.json', report)
