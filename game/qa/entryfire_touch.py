"""Check opening Fire and held MP5-SD controls across a live touch rotation."""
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


REFERENCE = 'b795192420ac6d4b48e8f691b1d636451e4521ad'
PHOTOS = ('entry', 'fire-1', 'cold', 'held', 'delayed', 'fire-2', 'portrait',
          'returned', 'reload', 'loaded', 'fire-3', 'end')


# The older split-receipt observer owns the single inbound queue. This one
# independently records the first live state, control availability and
# unmodified authoritative projectile endpoints on both sockets.
START = """team=>{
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
        if(p.activeSlot===24&&(!m.automatic||m.reloadDurationMs!==1100||m.cadenceMs!==165))
          throw Error('unexpected MP5-SD clock');
        if(p.pulseSequence>q.receipts.length){
          const u=p.lastLongUse;
          q.receipts.push([u.pulseSequence,u.sourceId===p.id,u.slot,u.weaponId,u.outcome,
            [u.x,u.y,u.z].map(v=>Math.round(v*1000))]);
        }
      },true);
    }
  };
  addEventListener('pointerdown',e=>{
    if(e.pointerType!=='touch'||q.started==null||q.firstTap)return;
    const fire=el('use-device');
    q.firstTap=[ms(),e.isTrusted,e.isPrimary,document.hasFocus(),!el('round-actions').hidden,
      el('released').hidden,fire.contains(document.elementFromPoint(e.clientX,e.clientY)),first.frames];
  },true);
  window.readEntry=()=>({
    ...readFirst(),viewport:[innerWidth,innerHeight],landscape:landscape.matches,
    size:[el('arena-view').width,el('arena-view').height],
    targets:['use-device','reload-device','loadout-toggle'].map(id=>{
      const target=el(id),r=target.getBoundingClientRect(),x=r.x+r.width/2,y=r.y+r.height/2;
      return [r.width,r.height,target.contains(document.elementFromPoint(x,y))];
    })
  });
}"""


# Snapshot the game canvas without DOM overlays. The frame and layer indices
# come from the same render call as the pixels, before asynchronous encoding.
FILM = """async()=>{
  const {ArenaView}=await import('/arena.js');
  const {HeldDeviceView}=await import('/loadout-view.js');
  const frames=new Map(),q=entry;
  q.photos={};q.layers=[];
  const paint=HeldDeviceView.prototype.draw;
  let hand;
  HeldDeviceView.prototype.draw=function(ctx,p,t,light,motion,frame){
    if(ctx.canvas.id!=='arena-view')return paint.apply(this,arguments);
    const images=[],draw=ctx.drawImage;
    ctx.drawImage=function(src,...a){images.push(src);return draw.call(this,src,...a)};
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
    hand=null;
    const result=render.apply(this,arguments);
    if(!active||this.canvas.id!=='arena-view')return result;
    if(!hand)throw Error('missing hand');
    const m=p.longAmmo,n=p.pulseSequence,i=first.delivered.length-1;
    const layer=[i,hand[0]];
    if(String(q.layers.at(-1))!==String(layer))q.layers.push(layer);
    window.entryFrame=[first.frames,i,...hand,m.reloadRemainingMs,this.canvas.width,this.canvas.height];
    if(i===0)capture('entry');
    if(i===2)capture('cold');
    if(n&&hand[1]>=45&&hand[1]<200&&effects.shots.at(-1)?.drawn>0)capture('fire-'+n);
    if(hand[0]===3&&m.reloadRemainingMs<=580)capture('reload');
    return result;
  };
}"""


def exercise(browser, url, out, receipt, side):
    from changeover_tabs import picture
    from deckview_rotate import rotate
    from firstdraw_touch import WATCH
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
        p.evaluate(START, team)
        p.evaluate(MEASURE)
    actor.evaluate(FILM)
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
        row['peer'] = peer.evaluate('[first.delivered.length-1,effects.audio.length]')
        states[tag] = row
        print(team, tag, row['raw'], row['seen'], row['hud'], row['targets'], flush=True)

    # No settle delay or programmatic canvas focus. Fire on the first
    # available control immediately after both pages enter the live phase.
    fire, reload = '#use-device', '#reload-device'
    join(tabs, 'casual', 'EF-' + token_hex(4), settle_ms=0)
    actor.bring_to_front()
    tap(fire)
    wait('first.poses.at(-1)[2]===1&&audit.me.weaponReady')
    for p in tabs:
        assert p.evaluate('audit.state.mapRevision') == receipt['worlds']['depot']
    assert actor.evaluate('audit.me.team') == team
    identity = '[audit.state.matchId,audit.state.roundId,audit.id,audit.me.spawnSequence]'
    before = actor.evaluate(identity)
    snap('opening')
    tap('#loadout-toggle')
    selector = '#loadout-options [data-slot="24"]'
    actor.locator(selector).scroll_into_view_if_needed()
    tap(selector)
    wait('hasFrame("cold")&&audit.me.weaponReady')
    actor.wait_for_timeout(530)
    snap('held')

    # The actual MP5 shot reaches the peer. Hold both contacts through
    # landscape to portrait, delayed delivery and the turn back.
    actor.evaluate("arm('early')")
    trigger = hold(fire)
    pending = hold(reload, 2)
    rotate(actor, (320, 640))
    actor.wait_for_timeout(825)
    wait("document.getElementById('pulse-status').textContent==='Connection delayed'")
    snap('delayed')
    actor.evaluate("drain('live')")
    wait('first.poses.at(-1)[2]===2')
    actor.wait_for_timeout(410)
    snap('portrait')
    rotate(actor, (640, 320))
    actor.wait_for_timeout(220)
    snap('returned')
    up(pending)
    up(trigger)
    actor.wait_for_timeout(255)
    snap('released')
    tap(reload)
    wait('hasFrame("reload")')
    snap('reload')
    wait('first.poses.at(-1)[6]===1&&audit.me.weaponReady')
    actor.wait_for_timeout(225)
    snap('loaded')
    tap(fire)
    wait('first.poses.at(-1)[2]===3')
    actor.wait_for_timeout(420)
    snap('end')

    fingers.channel.detach()
    assert before == actor.evaluate(identity)
    logs = []
    for p in (actor, peer):
        assert p.evaluate(SETTINGS) == DEFAULT
        trace = p.evaluate('({...first,...entry})')
        trace.update(p.evaluate('readSurfaces()'))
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
    expected = []

    def contact(key, edge, disabled, down, held, primary=True, phase='live'):
        expected.append(['pointerdown' if down else 'pointerup', key, key, True,
                         primary, held, disabled, edge, phase])

    def tap(key, edge):
        contact(key, edge, False, True, 1)
        contact(key, edge, False, False, 0)

    contact(fire, 0, True, True, 1)
    contact(fire, (0, 1), False, False, 0)
    tap('loadout-toggle', 1)
    tap('24', 1)
    contact(fire, 2, True, True, 1)
    contact(reload, 2, False, True, 2, False, 'early')
    contact(reload, 3, False, False, 1, False)
    contact(fire, 3, False, False, 0)
    tap(reload, 3)
    contact(fire, 5, True, True, 1)
    contact(fire, (5, 6), False, False, 0)
    assert len(actor['events']) == len(expected)
    for actual, want in zip(actor['events'], expected):
        assert len(actual) == 10 and 0 <= actual[9] < 500
        assert actual[:7] == want[:7] and actual[8] == want[8]
        edge = want[7]
        assert actual[7] in (edge if isinstance(edge, tuple) else (edge,))
    sent = actor['sent']
    assert [c[:6] for c in sent] == [
        ['pulse', 19, 0, 1, 0, 'live'], ['equip', 24, None, 6, 1, 'live'],
        ['pulse', 24, 1, 7, 2, 'early'], ['reload', 24, 1, 12, 3, 'live'],
        ['pulse', 24, 1, 13, 5, 'live']]
    assert all(len(c) == 8 and 0 <= c[6] < 500 for c in sent)
    assert all(a[7] < b[7] for a, b in zip(sent, sent[1:]))
    first = actor['firstTap']
    assert first[1:7] == [True]*6 and len(first) == 8
    assert 0 < first[7] < actor['photos']['fire-1'][0]
    assert 0 <= sent[0][7]-first[0] < 100
    assert 0 < actor['started'] <= first[0]
    elapsed = sent[0][7]-actor['started']
    assert 0 <= elapsed < 500
    assert actor['turns'] == [[False, True, 8, 320, 640], [True, True, 8, 640, 320]]
    assert len(actor['holds']) == 1
    phase, pause, delivered, queued, held = actor['holds'][0]
    assert phase == 'early' and pause >= 825 and delivered >= 2 and queued == 0
    assert held == [fire, reload]
    return elapsed, pause


def verify_effects(client, own, spawn):
    assert client['misses'] == 0 and len(client['shots']) == len(client['receipts']) == 3
    assert client['audio'] == [['pulse', 1, 19, own], ['pulse', 2, 24, own],
                               ['long-reload-complete', 2, 24, own], ['pulse', 3, 24, own]]
    assert client['sounds'] == [[cue, slot, seq, local] for cue, seq, slot, local in client['audio']]
    draws = [[0, 19, 19, 12]]
    for n, shot in enumerate(client['shots'], 1):
        slot, weapon, ammo = (19, 'm4a4', 11) if n == 1 else (24, 'mp5-sd', 17)
        draws.append([n, slot, slot if own else 19, ammo if own else 12])
        assert shot['use'] == [n, slot, weapon, 'miss', slot, ammo]
        assert shot['shot'] == [n, slot, False, True, True, not own]
        assert shot['emission'] == shot['source'] == shot['active']
        assert shot['endpoint'] == shot['target']
        assert len(shot['target']) == 3 and all(type(v) is int for v in shot['target'])
        assert client['receipts'][n-1] == [n, True, slot, weapon, 'miss', shot['target']]
        assert shot['drawn'] > 0 and not shot['moved']
        first = shot['initial']
        assert first['age'] < 220 and first['faces'] >= 16 and first['anchor'] is own
        assert first['carrier'] == (first['from'] if own else None)
    assert client['draws'] == draws
    surfaces = client['surfaces']
    assert [s['slot'] for s in surfaces] == ([19, 24] if own else [19])
    for s in surfaces:
        assert s['spawn'] == spawn and s['scale'] == 512 and s['view'] == [638, 256]
        assert s['first'] and not s['paused'] and s['frames'] > 0
        assert re.fullmatch('[0-9a-f]{64}', s['actual']) and s['actual'] == s['expected']
    if own:
        assert surfaces[0]['actual'] != surfaces[1]['actual']


def verify_states(row, edges, folder):
    from shiftfire_effects import webp_size
    stages = {'opening': (1, 1, 1), 'held': (2, 2, 2), 'delayed': (3, 2, 3),
              'portrait': (3, 3, 3), 'returned': (3, 3, 3), 'released': (3, 3, 3),
              'reload': (4, 4, 4), 'loaded': (5, 5, 4), 'end': (6, 6, 5)}
    cues = [0, 1, 1, 2, 2, 3, 4]
    assert set(row['states']) == set(stages)
    for tag, (raw, seen, sent) in stages.items():
        v = row['states'][tag]
        delayed = tag == 'delayed'
        landscape = tag not in ('delayed', 'portrait')
        assert v['landscape'] is landscape
        assert v['viewport'] == ([640, 320] if landscape else [320, 640])
        assert v['size'] == ([638, 256] if landscape else [318, 576])
        assert len(v['targets']) == 3 and all(w >= 36 and h >= 36 and hit for w, h, hit in v['targets'])
        assert (v['raw'], v['seen'], v['sent']) == (raw, seen, sent)
        assert v['peer'] == [raw, cues[raw]] and v['cues'] == cues[seen]
        assert v['playing'] and v['pose'] == edges[seen]
        assert v['age'] >= 825 if delayed else 0 <= v['age'] < 500
        assert v['phase'] == ('early' if delayed else 'live')
        held = ['use-device', 'reload-device'] if tag in ('delayed', 'portrait', 'returned') else []
        assert v['held'] == held
        slot, _, _, loaded, spare, _, _, busy = edges[seen]
        capacity = 12 if slot == 19 else 18
        label = 'Reloading' if busy else 'Reload'
        assert v['hud'][:4] == [False, busy or loaded == capacity,
                               f'{label} · {loaded}/{capacity} +{spare} · Auto', delayed]
        status = 'Connection delayed' if delayed else 'Reloading' if busy else 'Ready'
        assert v['hud'][4] in (('Fired', 'Ready') if tag == 'opening' else (status,))

    actor = row['actor']
    layers = [[0, 1], [1, 1], [2, 1], [3, 1]]
    end = [[5, 1], [6, 1]]
    assert actor['layers'] in [layers+[[4, k] for k in order]+end
                               for order in ([3], [1, 3], [3, 1], [1, 3, 1])]
    photos = actor['photos']
    assert set(photos) == set(PHOTOS)
    assert set(row['images']) == {f"{row['team']}-{tag}.webp" for tag in PHOTOS}
    previous = 0
    for tag, i in zip(PHOTOS, (0, 1, 2, 2, 2, 3, 3, 3, 4, 5, 6, 6)):
        frame, edge, count, age, remaining, w, h = photos[tag]
        assert previous < frame <= actor['frames'] and edge == i
        previous = frame
        assert count == (3 if i == 4 else 1)
        assert 400 <= remaining <= 580 if i == 4 else remaining == 0
        if tag.startswith('fire-'):
            assert 45 <= age < 200
        portrait = tag in ('delayed', 'fire-2', 'portrait')
        assert (w, h) == ((318, 576) if portrait else (638, 256))
        name = f"{row['team']}-{tag}.webp"
        file = folder/name
        width = min(600, w)
        assert webp_size(file.read_bytes()) == [width, math.floor(width*h/w+.5)]
        assert row['images'][name] == digest(file)
    assert photos['entry'][0] == 1
    assert photos['cold'][0] == actor['surfaces'][0]['frames']+1


def verify(data, folder):
    """Validate trusted input, measured opening times and both views without Chrome."""
    if not __debug__:
        raise RuntimeError('Enable assertions for the evidence check.')
    assert not re.search(r'https?://|wss?://|@|profileId|password|returnProof|resumeProof|cookie|token|EF-[0-9a-f]{8}',
                         json.dumps(data), re.I)
    assert data['reference'] is (data['commit'] == REFERENCE)
    packages = {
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
             [24, 1, 1, 18, 36, 0, 0, False], [24, 1, 2, 17, 36, 0, 0, False],
             [24, 1, 2, 17, 36, 1, 0, True], [24, 1, 2, 18, 35, 1, 1, False],
             [24, 1, 3, 17, 35, 1, 1, False]]
    frames, openings, delays = 0, [], []
    for side, row in enumerate(data['rows']):
        actor, peer = row['actor'], row['peer']
        assert row['sameSeat'] and not any(peer[k] for k in ('events', 'holds', 'sent', 'turns', 'poses', 'frames'))
        assert actor['edges'] == actor['delivered'] == actor['poses'] == peer['edges'] == peer['delivered'] == edges
        assert actor['receipts'] == peer['receipts']
        opening, pause = verify_contacts(actor)
        openings.append(opening)
        delays.append(pause)
        verify_effects(actor, True, 2-side)
        verify_effects(peer, False, 1+side)
        verify_states(row, edges, Path(folder))
        frames += actor['frames']
    return dict(rooms=2, shots=6, traces=12, rotations=4, reloads=2, unintended=0,
                images=24, frames=frames, openingMs=openings, delaysMs=delays)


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
