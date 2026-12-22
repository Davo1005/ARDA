"""Measure real touch reload recovery and the Fired-to-Ready frame boundary in Depot."""
from argparse import ArgumentParser
import json
from pathlib import Path
import re
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
from roundtrip_series import TEAMS, digest, focus, join, save, setup

REFERENCE = '16d06c8c4d63620dbd191f007eea4e48d88cd9d4'
DELAYS = (40, 90)
STALE_MS = 620

# This observer runs before Drawclock's queue. It never changes the game
# clock. Capture the incoming reload time before any observer can stop it.
WIRE = """({delay,stale})=>{
  const now=()=>Math.round(performance.now()*1000);
  const q=window.line={delay,stale,times:[],arrivals:[],firstReady:[],windows:[],frames:[],samples:{}};
  const el=id=>document.getElementById(id),backlog=[];
  let sock,paused=false;
  const waiters=new Set();
  const notify=()=>{ for(const fn of waiters)fn() };
  window.until=condition=>new Promise((done,fail)=>{
    const timer=setTimeout(()=>{waiters.delete(check);fail(Error('condition not reached'))},4000);
    function check(){
      if(!condition())return;
      clearTimeout(timer);waiters.delete(check);done(true);
    }
    waiters.add(check);check();
  });
  window.nextFrame=notify;
  const after=(at,fn)=>{
    const step=()=>{
      const remaining=(at-now())/1000;
      if(remaining>0)setTimeout(step,Math.ceil(remaining));
      else fn();
    };
    step();
  };
  window.sample=name=>{q.samples[name]=readClock()};
  window.WebSocket=class extends WebSocket {
    constructor(...args){
      super(...args);
      sock=this;
      this.addEventListener('message',e=>{
        if(!e.isTrusted)return;
        const s=JSON.parse(e.data);
        if(s.type!=='state'||s.phase!=='playing')return;
        const p=s.players.find(v=>v.id===audit.id);
        if(paused){
          if(p.activeSlot!==30||p.pulseSequence!==3||p.longAmmo.loaded!==15||p.longAmmo.reloading)
            throw Error('unexpected action during stale interval');
          e.stopImmediatePropagation();backlog.push(e.data);return;
        }
        const a=p.longAmmo;
        const key=[p.activeSlot,p.equipSequence,p.pulseSequence,a.loaded,a.reloading];
        if(String(q.arrivals.at(-1)?.slice(1))!==String(key))q.arrivals.push([now(),...key]);
        if(p.weaponReady&&((p.equipSequence===0&&p.pulseSequence===1)||
                           (p.equipSequence===3&&p.pulseSequence===3))&&
           q.firstReady.at(-1)?.[0]!==p.pulseSequence)
          q.firstReady.push([p.pulseSequence,now(),q.frames.length,el('pulse-status').textContent]);
        if(p.equipSequence===1&&a.reloading&&q.gate==null){
          q.gate=now();
          // Do not ask Python or the peer page when to release the queue.
          after(q.gate+delay*1000,()=>{
            q.release=now();sample('queued');drain(0);sample('prior');
            q.fullAt=now();drain(1);q.shotAt=now();
          });
        }
      },true);
    }
  };
  window.flushReload=()=>{sample('shot');q.reloadAt=now();drain(2)};
  window.pauseDelivery=()=>{
    paused=true;q.paused=now();
    after(q.paused+stale*1000,()=>{q.expired=now();notify()});
  };
  window.resumeDelivery=()=>{
    q.resume=now();q.buffered=backlog.length;
    paused=false;
    while(backlog.length)sock.dispatchEvent(new MessageEvent('message',{data:backlog.shift()}));
  };
  for(const type of ['pointerdown','pointerup','pointercancel'])addEventListener(type,e=>{
    if(e.pointerType==='touch')q.times.push(now());
  },true);
  window.pointFor=id=>{
    const node=id.startsWith('#')?document.querySelector(id):el(id);
    if(id.startsWith('#'))node.scrollIntoView({block:'nearest'});
    const r=node.getBoundingClientRect(),x=Math.round(r.x+r.width/2),y=Math.round(r.y+r.height/2);
    if(!node.contains(document.elementFromPoint(x,y)))throw Error('occluded control');
    return [x,y];
  };
}"""

# The game samples performance.now() for lastPulse between applyState's
# timestamp (now) and feedback.update. Bound the real transition using
# those two readings. Render time t may differ from the callback's wall time.
METER = """async()=>{
  const {ArenaView}=await import('/arena.js');
  const {LongEmitterFeedback}=await import('/long-emitter-feedback.js');
  const q=line,us=t=>Math.round(t*1000),now=()=>us(performance.now());
  clock.poses=[];
  const update=LongEmitterFeedback.prototype.update;
  LongEmitterFeedback.prototype.update=function(state,id,audio,t,skip){
    if(state.phase==='playing'){
      const p=state.players.find(v=>v.id===id);
      if(p.pulseSequence>q.windows.length)
        q.windows.push([p.pulseSequence,p.activeSlot,us(t),now(),!!skip]);
    }
    return update.apply(this,arguments);
  };
  const paint=ArenaView.prototype.render;
  ArenaView.prototype.render=function(p,others,yaw,t,active){
    const start=now();
    const result=paint.apply(this,arguments);
    if(!active||this.canvas.id!=='arena-view')return result;
    const edge=clock.seen.length-1,a=p.longAmmo;
    const pose=[p.activeSlot,p.equipSequence,p.pulseSequence,a.loaded,a.reserve,
                a.reloadStartedSequence,a.reloadCompletedSequence,a.reloading];
    if(String(clock.poses.at(-1))!==String(pose))clock.poses.push(pose);
    const status=document.getElementById('pulse-status').textContent;
    q.frames.push([edge,us(t),start,now(),status,p.weaponReady,a.reloadRemainingMs]);
    nextFrame();
    return result;
  };
  window.atEdge=(edge,status)=>until(()=>{
    const f=q.frames.at(-1);
    return f?.[0]===edge&&f[4]===status&&(status!=='Ready'||f[5]);
  });
  window.atReload=edge=>until(()=>{
    const f=q.frames.at(-1);
    return f?.[0]===edge&&f[4]==='Reloading'&&f[6]<=830;
  });
  window.readyToFire=()=>until(()=>queued()>0&&line.frames.at(-1)?.[0]===2&&audit.me.weaponReady);
}"""


def exercise(browser, url, out, receipt, side):
    from changeover_tabs import picture
    from coldframe_respawn import PHOTO
    from drawclock_touch import WATCH
    from focusreturn_touch import Touch
    from lastseat_browser import DEFAULT, SETTINGS
    from shiftfire_effects import MEASURE
    from sidestep_motion import Fingers
    team = TEAMS[side]
    errors, images = [], {}
    tabs = setup(Touch(browser), url, errors)
    actor, peer = tabs[side], tabs[1-side]
    actor.evaluate(WIRE, dict(delay=DELAYS[side], stale=STALE_MS))
    for p in tabs:
        p.evaluate(WATCH, team)
        p.evaluate(MEASURE)
    actor.evaluate(METER)
    join(tabs, 'casual', 'LW-' + token_hex(4))
    focus(actor)
    for p in tabs:
        assert p.evaluate('audit.state.mapRevision') == receipt['worlds']['depot']
    assert actor.evaluate('audit.me.team') == team
    identity = '[audit.state.matchId,audit.state.roundId,audit.id,audit.me.spawnSequence]'
    before = actor.evaluate(identity)
    fingers = Fingers(actor)
    fire, reload, rack = 'use-device', 'reload-device', 'loadout-toggle'
    centers = actor.evaluate('ids=>Object.fromEntries(ids.map(k=>[k,pointFor(k)]))', [fire, reload, rack])

    def down(key, index=1):
        pos = centers[key] if key in centers else actor.evaluate('pointFor', key)
        fingers.event('Start', index, *pos)
        return (index, *pos)

    def up(point):
        fingers.event('End', *point)

    def tap(key, index=2):
        up(down(key, index))

    def equip(slot):
        tap(rack, 4)
        tap(f'#loadout-options [data-slot="{slot}"]', 4)

    def ready(i, tag):
        actor.evaluate('([i,k])=>atEdge(i,"Ready").then(()=>sample(k))', [i, tag])

    def photo(tag):
        name = f'{team}-{tag}.webp'
        images[name] = picture(out, name, actor.evaluate(PHOTO))

    try:
        ready(0, 'start')
        tap(fire)
        # Require the rendered Ready frame as well as the authoritative
        # weaponReady flag. The previous check sampled either side of 180 ms.
        ready(1, 'spent')
        tap(reload)
        equip(30)
        actor.evaluate('readyToFire()')
        trigger = down(fire)
        tap(reload)
        actor.evaluate('atEdge(3,"Fired")')
        tap(reload)
        actor.evaluate('flushReload()')
        actor.evaluate('atEdge(4,"Reloading")')
        held = down(reload, 3)
        actor.evaluate('atReload(4).then(()=>sample("interrupt"))')
        equip(19)
        ready(5, 'returned')
        up(held)
        up(trigger)
        actor.wait_for_timeout(310)
        ready(5, 'released')
        tap(reload)
        actor.evaluate('atReload(6).then(()=>sample("retry"))')
        ready(7, 'original')
        equip(30)
        ready(8, 'held')
        tap(reload)
        actor.evaluate('atReload(9).then(()=>sample("reload"))')
        ready(10, 'loaded')
        tap(fire)
        ready(11, 'end')

        # Fully stale interval outside the 500 ms positive test. Hold Fire
        # and Reload through recovery, release both and require no commands.
        actor.evaluate('pauseDelivery()')
        actor.evaluate('until(()=>line.expired&&line.frames.at(-1)[4]==="Connection delayed")')
        trigger = down(fire)
        held = down(reload, 2)
        actor.evaluate('sample("stale");resumeDelivery()')
        ready(11, 'live')
        up(held)
        up(trigger)
        actor.wait_for_timeout(350)
        ready(11, 'settled')
        assert before == actor.evaluate(identity)
        assert not errors, len(errors)
        # No copies, encoding, peer queries or host polling in the timed path.
        photo('settled')
        views = []
        for p in (actor, peer):
            assert p.evaluate(SETTINGS) == DEFAULT
            trace = p.evaluate('clock')
            trace.update(p.evaluate('readSurfaces()'))
            views.append(trace)
        timing = actor.evaluate('line')
        print(team, timing['windows'], views[0]['sent'], views[0]['holds'], flush=True)
        return dict(team=team, sameSeat=True, actor=views[0], peer=views[1], timing=timing, images=images)
    except Exception as error:
        # Never serialize raw events, room IDs or browser error strings.
        sample = actor.evaluate('({timing:line,events:clock.events,sent:clock.sent,holds:clock.holds})')
        save(out/f'{team}-failed.json', dict(reason=type(error).__name__, **sample))
        raise
    finally:
        fingers.channel.detach()
        for page in tabs:
            page.context.close()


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


def verify_contacts(actor, q):
    from drawclock_touch import verify_contacts as drawclock_contacts
    events = actor['events']
    assert len(events) == len(q['times']) == 34
    # Reuse all original event, pending-slot, queue and strict 500 ms checks.
    # The last four contacts deliberately fall outside the original scenario.
    lost, early = drawclock_contacts(dict(actor, events=events[:30]))
    assert all(a < b for a, b in zip(q['times'], q['times'][1:]))
    for command in actor['sent']:
        event = command[3]-1
        assert q['times'][event] <= 1000*(command[7]+1)
        assert command[6] >= events[event][9]
    down, up = 'pointerdown', 'pointerup'
    fire, reload = 'use-device', 'reload-device'
    expected = [
        [down, fire, fire, True, True, 1, True, 11, 'live'],
        [down, reload, reload, True, False, 2, True, 11, 'live'],
        [up, reload, reload, True, False, 1, False, 11, 'live'],
        [up, fire, fire, True, True, 0, False, 11, 'live']]
    assert [e[:9] for e in events[30:]] == expected
    assert all(len(e) == 10 for e in events[30:])
    assert min(events[30][9], events[31][9]) >= STALE_MS
    assert all(0 <= e[9] < 500 for e in events[32:])
    assert q['buffered'] > 1 and q['stale'] == STALE_MS
    assert q['expired']-q['paused'] >= STALE_MS*1000
    times = q['times']
    assert q['expired'] <= times[30] < times[31] <= q['resume'] <= times[32] < times[33]
    assert q['frames'][-1][2]-times[-1] >= 300000
    return lost, early


def verify_timing(q, actor, edges, delay):
    """Use microseconds on the browser clock. Keep wire, HUD and renderer times distinct."""
    wire = q['arrivals']
    assert [s[1:] for s in wire] == [[e[0], e[1], e[2], e[3], e[7]] for e in edges]
    assert all(a[0] <= b[0] for a, b in zip(wire, wire[1:]))
    for command, edge in zip(actor['sent'], (1, None, 2, 3, 4, 5, 6, 8, 9, 11)):
        if edge is not None:
            assert command[7]*1000 <= wire[edge][0]
    assert q['delay'] == delay and wire[4][0] <= q['gate'] < wire[4][0]+5000
    delay_us = q['release']-q['gate']
    assert delay*1000 <= delay_us < (delay+100)*1000
    assert q['release'] <= q['fullAt'] <= q['shotAt'] < q['reloadAt'] < wire[5][0]
    assert 0 < q['reloadAt']-wire[2][0] < 500000
    assert q['shotAt'] <= q['times'][11] < q['times'][12] <= q['reloadAt']
    assert [w[:2] for w in q['windows']] == [[1, 19], [2, 30], [3, 30]]
    for (_, _, lower, upper, skip), edge in zip(q['windows'], (1, 3, 11)):
        assert not skip and wire[edge][0] <= lower <= upper < lower+10000
    assert q['fullAt'] <= q['windows'][1][2] <= q['windows'][1][3] <= q['shotAt']

    frames = q['frames']
    assert sorted(set(f[0] for f in frames)) == list(range(12))
    assert all(a[0] <= b[0] and a[1] <= b[1] and a[3] <= b[2] for a, b in zip(frames, frames[1:]))
    changes = []
    for i, render, start, finish, label, ready, remaining in frames:
        assert wire[i][0] <= render <= start <= finish
        assert type(ready) is bool
        assert (remaining > 0) is edges[i][7]
        if not changes or changes[-1] != (i, label):
            changes.append((i, label))
        if i in (1, 3, 11) and label in ('Ready', 'Fired'):
            _, _, lower, upper, _ = q['windows'][{1: 0, 3: 1, 11: 2}[i]]
            # lastPulse lies between the state timestamp and feedback.update.
            # Only frames straddling that measured bracket can go either way.
            if label == 'Ready':
                assert render-lower >= 180000
            else:
                assert render-upper < 180000
        if label == 'Connection delayed':
            assert q['paused'] < start < q['resume']
    assert changes == [(0, 'Ready'), (1, 'Fired'), (1, 'Ready'), (2, 'Ready'), (3, 'Fired'),
                       (4, 'Reloading'), (5, 'Ready'), (6, 'Reloading'), (7, 'Ready'),
                       (8, 'Ready'), (9, 'Reloading'), (10, 'Ready'), (11, 'Fired'),
                       (11, 'Ready'), (11, 'Connection delayed'), (11, 'Ready')], changes
    assert [r[0] for r in q['firstReady']] == [1, 3]
    results = []
    for (pulse, received, k, status), edge in zip(q['firstReady'], (1, 11)):
        lower = q['windows'][pulse-1][2]
        assert 0 < k < len(frames) and frames[k-1][3] <= received <= frames[k][2]
        assert frames[k-1][4] == status and frames[k][0] == edge and frames[k][5]
        assert not any(f[0] == edge and f[5] for f in frames[:k])
        hud = next(f for f in frames if f[0] == edge and f[4] == 'Ready')
        results.append([round((received-lower)/1000, 2), round((hud[1]-lower)/1000, 2), status])
    return dict(wireAndHudMs=results, requestedMs=delay, actualMs=delay_us/1000,
                staleMs=(q['resume']-q['paused'])/1000, frames=len(frames),
                longestGapMs=max(b[1]-a[1] for a, b in zip(frames, frames[1:]))/1000)


def verify_states(q, edges):
    stages = {'start': (0, 0, 0), 'spent': (1, 1, 1), 'queued': (4, 2, 5), 'prior': (4, 2, 5),
              'shot': (4, 3, 5), 'interrupt': (4, 4, 5), 'returned': (5, 5, 6), 'released': (5, 5, 6),
              'retry': (6, 6, 7), 'original': (7, 7, 7), 'held': (8, 8, 8), 'reload': (9, 9, 9),
              'loaded': (10, 10, 9), 'end': (11, 11, 10), 'stale': (11, 11, 10),
              'live': (11, 11, 10), 'settled': (11, 11, 10)}
    phases = {'queued': 'incoming', 'prior': 'full', 'shot': 'shot'}
    cues = [0, 1, 1, 2, 2, 2, 2, 3, 3, 3, 4, 5]
    assert set(q['samples']) == set(stages)
    for tag, (raw, seen, sent) in stages.items():
        v = q['samples'][tag]
        assert (v['raw'], v['seen'], v['sent']) == (raw, seen, sent)
        assert v['playing'] and v['draw'] == edges[seen] and v['cues'] == cues[seen]
        assert v['age'] >= STALE_MS if tag == 'stale' else 0 <= v['age'] < 500
        assert v['stage'] == phases.get(tag, 'live')
        held = ['use-device'] if tag in phases else []
        if tag in ('interrupt', 'returned', 'stale', 'live'):
            held = ['use-device', 'reload-device']
        assert v['held'] == held
        slot, _, _, loaded, spare, _, _, busy = edges[seen]
        capacity = 12 if slot == 19 else 16
        label = 'Reloading' if busy else 'Reload'
        disabled = loaded == capacity or busy or tag in ('shot', 'stale')
        status = {'shot': 'Fired', 'stale': 'Connection delayed'}.get(tag, 'Reloading' if busy else 'Ready')
        assert v['hud'] == [disabled, f'{label} · {loaded}/{capacity} +{spare} · Auto', status]


def verify(data, folder):
    """Check private build identity, touch order, time bounds, two sockets and render samples."""
    from drawclock_touch import verify_effects
    from shiftfire_effects import webp_size
    if not __debug__:
        raise RuntimeError('Enable assertions for the evidence check.')
    assert not re.search(r'https?://|wss?://|@|profileId|password|returnProof|resumeProof|cookie|token|LW-[0-9a-f]{8}',
                         json.dumps(data), re.I)
    assert data['reference'] is (data['commit'] == REFERENCE)
    packages = {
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
    assert data['revision'] == 'f55a1d7d9b47936f36b781c166b4a7159316c138bcdf2f2bde003289ab66015c'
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
    results = []
    for side, row in enumerate(data['rows']):
        actor, peer, q = row['actor'], row['peer'], row['timing']
        assert row['sameSeat'] and not any(peer[k] for k in ('events', 'holds', 'sent'))
        assert actor['edges'] == actor['seen'] == actor['poses'] == peer['edges'] == peer['seen'] == edges
        assert actor['receipts'] == peer['receipts']
        lost, early = verify_contacts(actor, q)
        stats = verify_timing(q, actor, edges, DELAYS[side])
        verify_states(q, edges)
        verify_effects(actor, True, 2-side)
        verify_effects(peer, False, 1+side)
        image = Path(folder)/f"{row['team']}-settled.webp"
        assert webp_size(image.read_bytes()) == [600, 241]
        assert row['images'] == {image.name: digest(image)}
        results.append(dict(team=row['team'], lostToReloadMs=lost, earlyMs=early, **stats))
    return dict(rooms=2, shots=6, traces=12, dropped=2, interruptions=2, reloads=4,
                swaps=6, unintended=0, staleContacts=4, images=2, timings=results)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    for key in ('game', 'receipt', 'out'):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    if not __debug__ or args.out.exists() or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and choose an unused output directory outside the game.')
    report = run(args.game.resolve(), json.loads(args.receipt.read_bytes()), args.out.resolve())
    try:
        print(verify(report, args.out))
    except Exception:
        save(args.out/'failed-summary.json', report)
        raise
    save(args.out/'summary.json', report)
