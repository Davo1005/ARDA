"""Exercise early and ordinary reload taps under ordered, split M4A4 receipt delivery."""
from argparse import ArgumentParser
from pathlib import Path
import json
import re
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
from roundtrip_series import TEAMS, digest, focus, join, save, setup


REFERENCE = 'a31ef522edcc3dce70f9e5b118ad591fdccd3930'
PHOTOS = ('full', 'shot', 'reloading', 'first', 'regular', 'second',
          'paused', 'knife', 'returned', 'fresh', 'final', 'retry', 'recovered')


# Hold only incoming game snapshots, beginning at the specified real send.
# Forward original strings in order. The observer client always stays live.
WATCH = """async team=>{
  const {ArenaView}=await import('/arena.js');
  const el=id=>document.getElementById(id),button=el('reload-device');
  const q=window.first={retry:[],edges:[],sent:[],events:[],delivered:[],sounds:[],holds:[],frames:0,poses:[]};
  const ms=()=>Math.floor(performance.now()),held=new Map(),queue=[];
  const disabled=()=>button.getAttribute('aria-disabled')==='true';
  const add=(rows,row)=>{if(String(rows.at(-1))!==String(row))rows.push(row)};
  const row=p=>{
    const m=p.longAmmo;
    return [p.activeSlot,p.equipSequence,p.pulseSequence,m?.loaded??null,m?.reserve??null,
            m?.reloadStartedSequence??null,m?.reloadCompletedSequence??null,m?.reloading??false];
  };
  let socket,arm,start,last,stage='live';
  let dropNext=false,dropped;
  window.arm=name=>arm=name;
  window.dropReload=()=>dropNext=true;
  window.drain=next=>{
    const before=queue.length;
    while(queue.length&&(next==='live'||!queue[0].busy)){
      socket.dispatchEvent(new MessageEvent('message',{data:queue.shift().raw}));
    }
    const now=ms();
    q.holds.push([stage,now-start,before-queue.length,queue.length,[...held.values()]]);
    stage=next;start=now;
  };
  window.readFirst=()=>({
    raw:q.edges.length-1,seen:q.delivered.length-1,pose:q.poses.at(-1),
    phase:stage,sent:q.sent.length,cues:q.sounds.length,held:[...held.values()],
    hud:[button.hidden,disabled(),button.hidden?null:button.textContent.split(' · ').slice(0,3).join(' · '),
         el('control-hint').textContent.includes('Connection delayed'),el('pulse-status').textContent],
    playing:el('released').hidden&&el('loadout').dataset.open==='false',
    age:ms()-last
  });
  for(const kind of ['pointerdown','pointerup','pointercancel'])addEventListener(kind,e=>{
    if(e.pointerType!=='touch')return;
    const target=e.target.closest('button'),key=target?.dataset.slot??target?.id;
    if(kind==='pointerdown')held.set(e.pointerId,key);
    const original=held.get(e.pointerId);
    if(kind!=='pointerdown')held.delete(e.pointerId);
    q.events.push([kind,original,key,e.isTrusted,e.isPrimary,held.size,disabled(),q.delivered.length-1,stage,ms()-last]);
  },true);
  addEventListener('prism:audio-cue',({detail:d})=>{
    if(['pulse','long-empty','long-reload-complete','long-hit'].includes(d.cue))
      q.sounds.push([d.cue,d.slot,d.pulseSequence,d.actorId===d.listenerId]);
  });
  const render=ArenaView.prototype.render;
  ArenaView.prototype.render=function(p,others,yaw,t,active){
    const result=render.apply(this,arguments);
    if(active&&p.team===team&&this.canvas.id==='arena-view'){
      q.frames++;
      if(dropped!=null)q.retry.push([ms()-dropped,last-dropped,disabled(),q.delivered.length-1]);
      add(q.poses,row(p));
    }
    return result;
  };
  window.WebSocket=class extends WebSocket{
    constructor(...args){
      super(...args);
      socket=this;
      this.addEventListener('message',e=>{
        const s=JSON.parse(e.data);
        if(s.type!=='state'||s.phase==='waiting')return;
        const p=s.players.find(p=>p.team===team),m=p.longAmmo,edge=row(p);
        if(s.phase!=='playing'||s.activeCount!==2||s.heldCount||s.scores.cyan||s.scores.amber||
           s.players.some(v=>v.isBot||v.sprinting||v.crouching)||p.spawnSequence!==(team==='cyan'?2:1)||m?.emptySequence||
           (p.activeSlot===19&&(!m.automatic||m.reloadDurationMs!==1200)))throw Error('unexpected room or weapon');
        if(e.isTrusted){
          add(q.edges,edge);
          if(stage!=='live'){
            queue.push({raw:e.data,busy:m?.reloading});
            e.stopImmediatePropagation();
            return;
          }
        }
        add(q.delivered,edge);
        last=ms();
      },true);
    }
    send(raw){
      const c=JSON.parse(raw);
      if(arm&&(arm==='regular'?c.type==='reload':c.type==='pulse')){
        stage=arm;start=ms();arm=null;
      }
      const lost=dropNext&&c.type==='reload';
      if(['pulse','reload','equip','jump','restart','ping'].includes(c.type)||
          (c.type==='input'&&(c.forward||c.strafe||c.sprint||c.crouch))){
        q.sent.push([c.type,c.slot??c.seenSlot,c.seenEquip??null,q.events.length,
                     q.delivered.length-1,lost?'lost':stage,ms()-last,ms()]);
      }
      // Isolate a missing request from a stale connection. Exactly one
      // outgoing attempt is omitted. The live seat keeps receiving updates.
      if(lost){
        dropped=ms();dropNext=false;
        return;
      }
      if(c.type==='reload')dropped=null;
      return super.send(raw);
    }
  };
}"""


def exercise(browser, url, out, receipt, side):
    from changeover_tabs import picture
    from coldframe_respawn import PHOTO
    from focusreturn_touch import Touch
    from lastseat_browser import DEFAULT, SETTINGS
    from sidestep_fire import center
    from sidestep_motion import Fingers
    team = TEAMS[side]
    errors, states, images = [], {}, {}
    tabs = setup(Touch(browser), url, errors)
    for p in tabs:
        p.evaluate(WATCH, team)
    join(tabs, 'casual', 'FD-' + token_hex(4))
    actor, peer = tabs[side], tabs[1-side]
    for p in tabs:
        assert p.evaluate('audit.state.mapRevision') == receipt['worlds']['depot']
    assert actor.evaluate('audit.me.team') == team
    identity = '[audit.state.matchId,audit.state.roundId,audit.id,audit.me.spawnSequence]'
    before = actor.evaluate(identity)
    focus(actor)
    fingers = Fingers(actor)

    def wait(test):
        actor.wait_for_function('()=>'+test, polling=7)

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

    def snap(tag):
        row = actor.evaluate('readFirst()')
        row['peer'] = peer.evaluate('[first.delivered.length-1,first.sounds.length]')
        states[tag] = row
        if tag in PHOTOS:
            name = f'{team}-{tag}.webp'
            images[name] = picture(out, name, actor.evaluate(PHOTO))
        print(team, tag, row['raw'], row['seen'], row['sent'], row['hud'], flush=True)

    reload, fire = '#reload-device', '#use-device'
    snap('full')
    # Cyan keeps Fire down. Amber uses two distinct primary taps. The first
    # request must go to the server while the local display still reads 12.
    actor.evaluate("arm('early')")
    trigger = hold(fire)
    if side:
        up(trigger)
    tap(reload)
    wait('first.edges.at(-1)[7]')
    snap('early')
    tap(reload)
    snap('repeat')
    # Deliver the shot, still holding the later, accepted reload receipt.
    actor.evaluate("drain('split')")
    wait('first.poses.at(-1)[2]===1')
    tap(reload)
    snap('shot')
    if not side:
        up(trigger)
    actor.evaluate("drain('live')")
    wait('first.poses.at(-1)[7]&&audit.me.longAmmo.reloadRemainingMs<850')
    snap('reloading')
    wait('first.poses.at(-1)[6]===1&&audit.me.weaponReady')
    actor.wait_for_timeout(180)
    snap('first')

    # Now deliver the shot normally and delay only the reload acknowledgement.
    tap(fire)
    wait('first.poses.at(-1)[2]===2')
    actor.wait_for_timeout(240)
    snap('spent')
    actor.evaluate("arm('regular')")
    tap(reload)
    wait('first.edges.at(-1)[7]')
    snap('normal')
    tap(reload)
    snap('regular')
    actor.evaluate("drain('live')")
    wait('first.poses.at(-1)[7]&&audit.me.longAmmo.reloadRemainingMs<860')
    snap('busy')
    wait('first.poses.at(-1)[6]===2&&audit.me.weaponReady')
    actor.wait_for_timeout(180)
    snap('second')

    # A new reload contact begins on the opening-shot allowance. Hold it
    # across a knife switch, a connection pause and the return to M4A4.
    actor.evaluate("arm('switch')")
    trigger = hold(fire)
    old = hold(reload, 2)
    equip(35)
    wait('first.edges.at(-1)[0]===35')
    actor.wait_for_timeout(825)
    wait("document.getElementById('pulse-status').textContent==='Connection delayed'")
    snap('paused')
    actor.evaluate("drain('live')")
    wait('first.poses.at(-1)[0]===35')
    actor.wait_for_timeout(215)
    snap('knife')
    equip(19)
    wait('first.poses.at(-1)[1]===2&&audit.me.weaponReady')
    actor.wait_for_timeout(245)
    snap('returned')
    up(old)
    up(trigger)
    actor.wait_for_timeout(350)
    snap('released')
    tap(reload)
    wait('first.poses.at(-1)[7]&&audit.me.longAmmo.reloadRemainingMs<720')
    snap('fresh')
    wait('first.poses.at(-1)[6]===3&&audit.me.weaponReady')
    tap(fire)
    wait('first.poses.at(-1)[2]===4')
    actor.wait_for_timeout(380)
    snap('final')

    # Simulate a lost reload request, leaving both snapshot streams live.
    actor.evaluate("dropReload()")
    tap(reload)
    wait('first.retry.at(-1)?.[1]>=160')
    snap('dropped')
    wait('first.retry.at(-1)?.[1]>=620')
    snap('expired')
    tap(reload)
    wait('first.poses.at(-1)[7]&&audit.me.longAmmo.reloadRemainingMs<700')
    snap('retry')
    wait('first.poses.at(-1)[6]===4&&audit.me.weaponReady')
    actor.wait_for_timeout(140)
    snap('recovered')

    fingers.channel.detach()
    assert before == actor.evaluate(identity)
    for p in tabs:
        assert p.evaluate(SETTINGS) == DEFAULT
    a, b = [p.evaluate('first') for p in (actor, peer)]
    print(team, a['sent'], a['holds'], a['sounds'], len(errors), flush=True)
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


def verify_contacts(actor, side, reference):
    fire, reload = 'use-device', 'reload-device'
    expected = []
    held = []

    def contact(key, edge, disabled, stage='live', down=True):
        if down:
            primary = not held
            held.append((key, primary))
        else:
            primary = next(p for k, p in held if k == key)
            held.remove((key, primary))
        expected.append(['pointerdown' if down else 'pointerup', key, key, True,
                         primary, len(held), disabled, edge, stage])

    def tap(key, edge, disabled=False, stage='live'):
        contact(key, edge, disabled, stage)
        contact(key, edge, disabled, stage, False)

    contact(fire, 0, True)
    if side:
        contact(fire, 0, False, 'early', False)
    tap(reload, 0, False, 'early')
    tap(reload, 0, True, 'early')
    tap(reload, 1, not reference, 'split')
    if not side:
        contact(fire, 1, not reference, 'split', False)
    contact(fire, 3, True)
    contact(fire, (3, 4), False, down=False)
    tap(reload, 4)
    tap(reload, 4, not reference, 'regular')
    contact(fire, 6, True)
    contact(reload, 6, False, 'switch')
    tap('loadout-toggle', 6, False, 'switch')
    tap('35', 6, True, 'switch')
    tap('loadout-toggle', 8)
    tap('19', 8)
    contact(reload, 9, False, down=False)
    contact(fire, 9, False, down=False)
    tap(reload, 9)
    contact(fire, 11, True)
    contact(fire, (11, 12), False, down=False)
    tap(reload, 12)
    tap(reload, 12)
    assert not held and len(actor['events']) == len(expected)
    for e, want in zip(actor['events'], expected):
        assert len(e) == 10 and 0 <= e[9] < 500
        assert e[:7] == want[:7] and e[8] == want[8]
        edge = want[7]
        assert e[7] in (edge if isinstance(edge, tuple) else (edge,))

    # Each redundant packet in the original release has an actual pointer
    # release and a specific last-delivered authoritative state.
    commands = [['pulse', 19, 0, 1, 0, 'early'], ['reload', 19, 0, 3+side, 0, 'early']]
    if reference:
        commands.append(['reload', 19, 0, 7+side, 1, 'split'])
    commands += [['pulse', 19, 0, 9, 3, 'live'], ['reload', 19, 0, 12, 4, 'regular']]
    if reference:
        commands.append(['reload', 19, 0, 14, 4, 'regular'])
    commands += [['pulse', 19, 0, 15, 6, 'switch'], ['equip', 35, None, 20, 6, 'switch'],
                 ['equip', 19, None, 24, 8, 'live'], ['reload', 19, 2, 28, 9, 'live'],
                 ['pulse', 19, 2, 29, 11, 'live'], ['reload', 19, 2, 32, 12, 'lost'],
                 ['reload', 19, 2, 34, 12, 'live']]
    sent = actor['sent']
    assert [c[:6] for c in sent] == commands
    assert all(len(c) == 8 and 0 <= c[6] < 500 for c in sent)
    assert all(a[7] < b[7] for a, b in zip(sent, sent[1:]))
    assert 0 < sent[1][7]-sent[0][7] < 500
    assert sent[-1][7]-sent[-2][7] >= 620
    holds = actor['holds']
    assert [h[0] for h in holds] == ['early', 'split', 'regular', 'switch']
    for phase, duration, delivered, queued, contacts in holds:
        assert delivered >= 1
        if phase == 'switch':
            assert duration >= 800 and contacts == [fire, reload]
        else:
            assert 0 < duration < 500
            assert contacts == ([fire] if phase == 'early' and not side else [])
        assert queued >= 1 if phase == 'early' else queued == 0

    # Each frame records elapsed time since the omitted command, most recent
    # real update relative to that command and current button availability.
    retry = actor['retry']
    assert any(100 <= last <= 450 for _, last, _, _ in retry)
    assert any(last >= 620 for _, last, _, _ in retry)
    assert all(a[0] <= b[0] and a[1] <= b[1] for a, b in zip(retry, retry[1:]))
    for elapsed, last, disabled, edge in retry:
        assert edge == 12 and 0 <= elapsed-last < 500
        if reference or last >= 505:
            assert not disabled
        elif last < 495:
            assert disabled
    return sent[1][7]-sent[0][7], sent[-1][7]-sent[-2][7]


def verify_states(row, folder, edges, reference):
    from shiftfire_effects import webp_size
    # Wire index, visible index, attempted commands (including our one
    # deliberately omitted reload), then the phase of the delivery gate.
    n = int(reference)
    stages = {
        'full': (0, 0, 0, 'live'), 'early': (2, 0, 2, 'early'), 'repeat': (2, 0, 2, 'early'),
        'shot': (2, 1, 2+n, 'split'), 'reloading': (2, 2, 2+n, 'live'),
        'first': (3, 3, 2+n, 'live'), 'spent': (4, 4, 3+n, 'live'),
        'normal': (5, 4, 4+n, 'regular'), 'regular': (5, 4, 4+2*n, 'regular'),
        'busy': (5, 5, 4+2*n, 'live'), 'second': (6, 6, 4+2*n, 'live'),
        'paused': (8, 6, 6+2*n, 'switch'), 'knife': (8, 8, 6+2*n, 'live'),
        'returned': (9, 9, 7+2*n, 'live'), 'released': (9, 9, 7+2*n, 'live'),
        'fresh': (10, 10, 8+2*n, 'live'), 'final': (12, 12, 9+2*n, 'live'),
        'dropped': (12, 12, 10+2*n, 'live'), 'expired': (12, 12, 10+2*n, 'live'),
        'retry': (13, 13, 11+2*n, 'live'), 'recovered': (14, 14, 11+2*n, 'live'),
    }
    cues = [0, 1, 1, 2, 3, 3, 4, 5, 5, 5, 5, 6, 7, 7, 8]
    assert set(row['states']) == set(stages)
    for key, (raw, seen, sent, phase) in stages.items():
        v = row['states'][key]
        assert (v['raw'], v['seen'], v['sent'], v['phase']) == (raw, seen, sent, phase)
        assert v['peer'] == [raw, cues[raw]] and v['cues'] == cues[seen]
        assert v['playing'] and v['pose'] == edges[seen]
        held = []
        if key in ('early', 'repeat', 'shot') and row['team'] == 'cyan':
            held = ['use-device']
        if key in ('paused', 'knife', 'returned'):
            held = ['use-device', 'reload-device']
        assert v['held'] == held
        paused = key == 'paused'
        assert v['age'] >= 800 if paused else 0 <= v['age'] < 500
        if key == 'knife':
            assert v['hud'] == [True, False, None, False, 'Knife ready']
            continue
        _, _, _, loaded, spare, _, _, loading = edges[seen]
        pending = not reference and key in ('shot', 'normal', 'regular', 'dropped')
        disabled = loading or loaded == 12 or pending
        label = 'Reloading' if loading else 'Reload'
        assert v['hud'][:4] == [False, disabled, f'{label} · {loaded}/12 +{spare} · Auto', paused]
        status = 'Connection delayed' if paused else 'Reloading' if loading else 'Ready'
        assert v['hud'][4] in (('Fired', 'Ready') if key == 'shot' else (status,))
    assert set(row['images']) == {f"{row['team']}-{tag}.webp" for tag in PHOTOS}
    for name, stamp in row['images'].items():
        path = folder/name
        assert webp_size(path.read_bytes()) == [600, 241] and digest(path) == stamp


def verify(data, folder, reference=None):
    """Verify both touch seats, the receipt ordering and private gameplay images offline."""
    if not __debug__:
        raise RuntimeError('Enable assertions for the evidence check.')
    assert not re.search(r'https?://|wss?://|@|profileId|password|returnProof|resumeProof|cookie|token|FD-[0-9a-f]{8}',
                         json.dumps(data), re.I)
    if reference is None:
        reference = data['commit'] == REFERENCE
    assert data['reference'] is reference and (data['commit'] == REFERENCE) is reference
    packages = {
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
    edges = [[19, 0, 0, 12, 24, 0, 0, False]]
    for shot in range(1, 5):
        generation = 0 if shot < 4 else 2
        edges.append([19, generation, shot, 11, 25-shot, shot-1, shot-1, False])
        if shot == 3:
            edges += [[35, 1, 3, None, None, None, None, False], [19, 2, 3, 11, 22, 2, 2, False]]
            generation = 2
        edges += [[19, generation, shot, 11, 25-shot, shot, shot-1, True],
                  [19, generation, shot, 12, 24-shot, shot, shot, False]]
    early, retries, frames = [], [], 0
    for side, row in enumerate(data['rows']):
        actor, peer = row['actor'], row['peer']
        assert row['sameSeat']
        assert not any(peer[k] for k in ('events', 'sent', 'poses', 'frames', 'holds', 'retry'))
        for client, own in ((actor, True), (peer, False)):
            assert client['edges'] == client['delivered'] == edges
            assert client['sounds'] == [[cue, 19, n, own] for n in range(1, 5)
                                        for cue in ('pulse', 'long-reload-complete')]
        # Draining the third shot and knife in one pass skips the intermediate hand.
        assert actor['poses'] == edges[:7] + edges[8:] and actor['frames'] >= len(actor['poses'])
        frames += actor['frames']
        first, retry = verify_contacts(actor, side, reference)
        early.append(first)
        retries.append(retry)
        verify_states(row, Path(folder), edges, reference)
    return dict(rooms=2, shots=8, reloads=8, duplicateRequests=4 if reference else 0,
                dropped=2, retries=2, swaps=4, staleReleases=0, images=26, frames=frames,
                earlyMs=early, retryMs=retries)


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
