"""Shoot through a Gun Game promotion with held keys, a real tab change and delayed states."""
from argparse import ArgumentParser
import json
from pathlib import Path
import re
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory
from time import sleep
from urllib.request import urlopen

sys.path.insert(0, str(Path(__file__).resolve().parent))
from roundtrip_series import TEAMS, digest, save


# Capture starts on the *incoming* promotion before any game listeners.
# Retain the original payloads in order while the other socket remains live.
GATE = """()=>{
  const q=window.track={ms:0,cues:[],requested:[],errors:0,time:{visibility:[],received:[],sounds:[]}};
  const now=()=>Math.floor(performance.now());
  document.addEventListener("visibilitychange", e=>{
    if(q.at&&e.isTrusted)q.time.visibility.push([document.hidden,now()]);
  });
  const pending=[];
  for(const kind of ['error','unhandledrejection'])addEventListener(kind,()=>q.errors++);
  addEventListener('prism:audio-cue',({detail:d})=>{
    q.cues.push([d.cue,d.slot,d.pulseSequence,document.hidden]);
    q.time.sounds.push(now());
  });
  window.WebSocket=class extends WebSocket {
    constructor(...args) {
      super(...args);
      this.addEventListener('message',e=>{
        if(!e.isTrusted)return;
        const s=JSON.parse(e.data);
        if(s.type!=='state'||s.phase!=='playing')return;
        const me=s.players.find(p=>p.id===audit.id);
        if(!q.hold || (!q.at && me?.activeSlot!==18)){
          if(!q.at)q.time.lastSeen=[s.inputTimeMs,now()];
          return;
        }
        q.time.received.push([s.inputTimeMs,now()]);
        e.stopImmediatePropagation();
        q.at??=performance.now();
        pending.push(e.data);
        window.flushPromotion=()=>{
          q.time.flush=now();q.hold=false;
          q.ms=performance.now()-q.at;
          q.packets=pending.length;
          for(const data of pending.splice(0))this.dispatchEvent(new MessageEvent('message',{data}));
        };
      },true);
    }
    send(raw) {
      const m=JSON.parse(raw);
      if(['pulse','reload','equip'].includes(m.type))
        q.requested.push([m.type,m.seenSlot??m.slot,document.hidden]);
      super.send(raw);
    }
  };
  window.shooter=team=>audit.state.players.find(p=>p.team===team);
  window.readState=team=>{
    const p=shooter(team),a=p.longAmmo;
    const foe=audit.state.players.find(p=>p.team!==team);
    return {actor:[p.activeSlot,a.loaded,a.reserve,p.pulseSequence,p.crouching,a.reloading],
            victim:[foe.spawnSequence,foe.activeSlot,foe.pulseSequence],tick:audit.state.inputTimeMs,
            roster:[audit.state.activeCount,audit.state.heldCount],score:audit.state.scores[team]};
  };
  window.checkView=()=>({
    ui:[document.hidden,document.getElementById('released').hidden,document.activeElement.id],
    stage:document.getElementById('gun-stage').textContent,
    weapon:document.querySelector('.loadout-current span').textContent,
    audio:[Math.round(qaAudio.master.gain.value*100),qaAudio.environment.nodes.length],
    hint:document.getElementById('control-hint').textContent.includes('Connection delayed'),
    count:pending.length
  });
}"""


def trial(pw, addresses, url, out, receipt, side, visible):
    from anchor_tabs import INPUT, key
    from changeover_tabs import picture
    from coldframe_ladder import WORKERS, WATCH
    from frontline_load_check import register
    from lastseat_browser import ACTIVATION, DEFAULT, SETTINGS
    from ratchet_audio import Remote
    from roundtrip_series import TAP, center, join
    from safestop_audio import skip

    browsers, pages, remotes = [], [], []
    for address, alias in zip(addresses, ('Copper', 'Willow')):
        browser = pw.chromium.connect_over_cdp(address)
        browsers.append(browser)
        page = browser.contexts[0].pages[0]
        page.set_default_timeout(12000)
        register(page, url)
        page.add_init_script('(' + WORKERS + ')()')
        page.goto(url + '/?world=depot', wait_until='domcontentloaded')
        skip(page)
        for script in (GATE, TAP, ACTIVATION, INPUT, WATCH):
            page.evaluate(script)
        page.locator('#player-name').fill(alias)
        pages.append(page)
    join(pages, 'gun-game', 'SF-' + token_hex(4))
    for page in pages:
        assert page.evaluate('audit.state.mapRevision') == receipt['worlds']['depot']
        assert page.evaluate('audit.state.gunGame.slots') == [19, 18, 33]
        assert page.evaluate('audit.state.players.length===2&&audit.state.players.every(p=>!p.isBot)')
        page.wait_for_function("qaAudio?.context?.state==='running'&&qaAudio.longEmitterCues")
        center(page)
    version = browser.version
    try:
        # Detach Playwright so its focus emulation cannot suppress visibilitychange.
        for address, browser, page in zip(addresses, browsers, pages):
            page.context.new_page()
            page.bring_to_front()
            with urlopen(address + '/json/list', timeout=4) as stream:
                tabs = [t for t in json.load(stream) if t['type'] == 'page']
            for prefix in (url + '/', 'about:blank'):
                tab, = [t for t in tabs if t['url'].startswith(prefix)]
                remotes.append(Remote(tab['webSocketDebuggerUrl']))
            browser.close()
        game, away = remotes[2*side:2*side+2]
        peer = remotes[2*(1-side)]
        team = TEAMS[side]
        label = team + ('-visible' if visible else '-hidden')
        views = {}
        images = {}
        identity = '[audit.state.roundId,audit.me.id, ...audit.state.players.map(p=>p.id).sort()]'
        seats = [p.read(identity) for p in (game, peer)]
        for p in (game, peer):
            if p.read("!document.getElementById('released').hidden"):
                p.click('resume')
            p.read("document.getElementById('arena-view').focus()")
            p.wait("!document.hidden&&document.getElementById('released').hidden&&!audit.me.crouching")
            p.read('edges.length=leaks.length=visibility.length=0')
        assert game.read('audit.me.team') == team

        def both(condition):
            for p in (game, peer):
                p.wait(condition.replace('@', f'shooter("{team}")'))

        def sample(name, photo=False):
            state = f'readState("{team}")'
            actor, other = (p.read(state) for p in (game, peer))
            ui = game.read('checkView()')
            views[name] = dict(actor=actor, peer=other, display=ui)
            print(label, name, actor['actor'], other['actor'], ui, flush=True)
            if photo:
                file = f'{label}-{name}.webp'
                raw = game.read("document.getElementById('arena-view').toDataURL('image/webp',.86).split(',')[1]")
                images[file] = picture(out, file, raw)

        def press(code):
            key(game, code)
            key(game, code, False)

        key(game, 'KeyC')
        both('@.crouching&&@.weaponReady')
        sample('before', True)
        game.read('track.hold=true')
        key(game, 'Space')
        game.wait('!!track.at')
        away.send('Page.bringToFront')
        game.wait("document.hidden&&!document.getElementById('released').hidden")
        peer.wait(f'!shooter("{team}").crouching&&shooter("{team}").activeSlot===18')
        sleep(.8)
        sample('paused')
        if visible:
            game.send('Page.bringToFront')
            game.wait("!document.hidden&&document.activeElement.id==='resume'&&checkView().hint")
            sample('waiting', True)
        game.read('flushPromotion()')
        both('@.activeSlot===18&&@.weaponReady')
        sample('delivered')
        if not visible:
            game.send('Page.bringToFront')
        game.wait("!document.hidden&&document.activeElement.id==='resume'&&cold.steps.length===2")
        for code in ('KeyC', 'Space'):
            key(game, code, repeat=True)
        sleep(.12)
        sample('returned')
        press('Enter')
        game.wait("document.activeElement.id==='arena-view'")
        for code in ('KeyC', 'Space'):
            key(game, code, repeat=True)
        sleep(.4)
        for code in ('Space', 'KeyC'):
            key(game, code, False)
        sleep(.16)
        sample('resumed', True)
        print(label, 'delay, packets and cues', game.read('[track.ms,track.packets,track.cues]'), flush=True)

        # The tagged player respawned at the side of the lane.
        align(peer)
        key(game, 'KeyC')
        both('@.crouching&&@.weaponReady')
        for n in range(4, 8):
            press('Space')
            both(f'@.pulseSequence==={n}&&@.weaponReady')
        both('@.activeSlot===33')
        game.wait('cold.steps.length===3')
        sample('rifle', True)
        press('Space')
        both('@.pulseSequence===8&&@.weaponReady')
        key(game, 'KeyC', False)
        both('!@.crouching')
        sleep(.28)
        sample('fresh')
        reports = []
        assert [p.read(identity) for p in (game, peer)] == seats
        for role, p in zip(('actor', 'peer'), (game, peer)):
            assert p.read('(' + SETTINGS + ')()') == DEFAULT
            report = p.read('cold.read()')
            report.update(p.read('({visibility,leaks,requested:track.requested,errors:track.errors})'))
            if role == 'actor':
                report['edges'] = p.read('edges')
                report['time'] = p.read('track.time')
            for i, encoded in enumerate(p.read('cold.images')):
                name = f'{label}-{role}-{i}.webp'
                images[name] = picture(out, name, encoded)
            reports.append(report)
        return dict(team=team, visible=visible, sameSeats=True, views=views, images=images,
                    actor=reports[0], peer=reports[1]), version
    finally:
        for p in remotes:
            p.ws.close()


def align(peer):
    from anchor_tabs import key
    key(peer, 'KeyC')
    for _ in range(8):
        x, team = peer.read('[audit.me.x,audit.me.team]')
        if abs(x) < .16:
            break
        left = (x > 0) == (team == 'cyan')
        code = 'KeyA' if left else 'KeyD'
        for kind in ('keyDown', 'keyUp'):
            peer.send('Input.dispatchKeyEvent', type=kind, code=code, key=code[-1].lower(),
                      windowsVirtualKeyCode=ord(code[-1]))
            if kind == 'keyDown':
                if abs(x) > .42:
                    peer.wait(f'{1 if x > 0 else -1}*audit.me.x<.21')
                else:
                    sleep(.078)
        sleep(.25)
    key(peer, 'KeyC', False)
    sleep(.24)
    assert abs(peer.read('audit.me.x')) < .16


def run(game, receipt, out, reference):
    from playwright.sync_api import sync_playwright
    from ratchet_audio import isolated
    from verify_web_package import environment, hashes, local_game

    inventory = game/'SHA256SUMS'
    assert digest(inventory) == receipt['inventorySha256']
    assert digest(game/'PrismYard.Server.dll') == receipt['serverSha256']
    expected = {s[66:]: s[:64] for s in inventory.read_text('utf8').splitlines()}
    assert hashes(game) == dict(expected, SHA256SUMS=digest(inventory))
    out.mkdir(parents=True)
    rows = []
    with TemporaryDirectory() as tmp, sync_playwright() as pw:
        work = Path(tmp)
        with local_game(work, game, environment(work)) as host:
            url = f'http://127.0.0.1:{host.port}'
            for n in range(4):
                with isolated(work/f'a{n}') as a, isolated(work/f'b{n}') as b:
                    row, version = trial(pw, (a, b), url, out, receipt, n % 2, n < 2)
                    rows.append(row)
    return dict(commit=receipt['commit'], archiveSha256=receipt['sha256'], serverSha256=receipt['serverSha256'],
                inventorySha256=receipt['inventorySha256'], world='depot', revision=receipt['worlds']['depot'],
                loopbackOnly=True, reference=reference, chrome=version, sound=[65, False, False, False], rows=rows)

WEAPONS = [(19, 'M4A4', [12, 24, 0]), (18, 'Five-SeveN', [10, 20, 3]), (33, 'AK-47', [12, 24, 7])]


def check_frames(report, owner, shooter, sprites):
    assert not report['errors'] and not report['wrong'] and not report['equips'] and not report['leaks']
    assert report['frames'] > 0 and report['phase'] == 'playing' and report['winner'] is None
    assert len(report['steps']) == 3
    assert {s for _, s, _ in report['jobs']} == {19, 18, 33}
    for phase, slot, team in report['jobs']:
        assert phase in ('lobby', 'waiting', 'playing') and team in TEAMS
        assert slot == 19 if phase == 'lobby' else owner == team
    for i, step in enumerate(report['steps']):
        stage = i if shooter else 0
        slot, name, ammo = WEAPONS[stage]
        assert (step['slot'], step['name'], step['ammo']) == (slot, name, ammo)
        assert step['stage'] == f'{stage + 1}/3' and step['finish'] is None
        assert step['spawn'] == report['steps'][0]['spawn'] + (0 if shooter else i)
        assert re.fullmatch('[a-f0-9]{64}', step['actual'])
        assert step['actual'] == step['expected'] == sprites.setdefault((owner, slot), step['actual'])


def check_delivery(row, late):
    actor, peer = row['actor'], row['peer']
    assert actor['visibility'] == [True, False] and peer['visibility'] == []
    assert peer['packets'] == peer['delayMs'] == 0 and not peer['requested']
    time = actor['time']
    (hidden, start), (shown, end) = time['visibility']
    assert hidden is True and shown is False and end - start >= 750
    frames = time['received']
    assert actor['packets'] == len(frames) >= 2
    assert abs(actor['delayMs'] - (time['flush'] - frames[0][1])) <= 1
    assert frames[0][1] <= start <= frames[-1][1] <= time['flush']
    assert actor['delayMs'] >= 750 and frames[-1][0] - frames[0][0] >= 500
    if row['visible']:
        assert end <= time['flush']
    else:
        assert time['flush'] <= end
    timeline = [time['lastSeen'], *frames]
    for col in zip(*timeline):
        assert sorted(col) == list(col)
    assert row['views']['paused']['actor']['tick'] == time['lastSeen'][0]
    assert row['views']['delivered']['actor']['tick'] >= frames[-1][0]

    fire = [19]*3 + [18]*4 + [33]
    assert actor['requested'] == [['pulse', slot, False] for slot in fire]
    cues = []
    for n, slot in enumerate(fire, 1):
        if n in (3, 7):
            cues.append(['swap', fire[n], n, False])
        cues.append(['pulse', slot, n, False])
        if n <= 7:
            cues.append(['long-hit', slot, n, False])
    assert peer['cues'] == cues
    assert actor['cues'] == (cues if late else [c for c in cues if c[2] != 3])
    sounds = time['sounds']
    assert len(sounds) == len(actor['cues']) and sorted(sounds) == sounds
    for (_, _, n, _), ms in zip(actor['cues'], sounds):
        if n < 3:
            assert ms <= start
        else:
            assert ms >= max(end, time['flush'])

    def down(code):
        return ['keydown', code, False]

    def up(code):
        return ['keyup', code, False]

    repeat = [['keydown', k, True] for k in ('KeyC', 'Space')]
    expected = [down('KeyC'), down('Space')] + repeat + [down('Enter'), ['resume', 0], up('Enter')]
    expected += repeat + [up('Space'), up('KeyC'), down('KeyC')]
    expected += [down('Space'), up('Space')]*5 + [up('KeyC')]
    assert actor['edges'] == expected


def check_views(row):
    views = row['views']
    tags = ['before', 'paused'] + (['waiting'] if row['visible'] else [])
    tags += ['delivered', 'returned', 'resumed', 'rifle', 'fresh']
    assert set(views) == set(tags)
    spawn = row['peer']['steps'][0]['spawn']
    for tag in tags:
        sample = views[tag]
        queued = tag in ('paused', 'waiting')
        hidden = tag == 'paused' or (tag == 'delivered' and not row['visible'])
        active = tag in ('before', 'resumed', 'rifle', 'fresh')
        stage = 0 if tag == 'before' else 2 if tag in ('rifle', 'fresh') else 1
        ui = sample['display']
        assert ui['ui'] == [hidden, active, 'arena-view' if active else 'resume']
        assert ui['audio'] == [0 if hidden else 65, 0]
        # A hidden document can suspend animation before it draws the warning.
        if tag != 'paused':
            assert ui['hint'] is (tag == 'waiting')
        if queued:
            assert 1 < ui['count'] <= row['actor']['packets']
        else:
            assert ui['count'] == 0
        visible = 0 if queued else stage
        assert ui['stage'] == f'{visible + 1}/3' and ui['weapon'] == WEAPONS[visible][1]
        for role in ('actor', 'peer'):
            seen = sample[role]
            stalled = queued and role == 'actor'
            step = 0 if stalled else stage
            slot, _, ammo = WEAPONS[step]
            if stalled:
                ammo = [10, 24, 2]
            elif tag == 'fresh':
                ammo = [11, 24, 8]
            assert seen['actor'] == [slot, *ammo, stalled or tag in ('before', 'rifle'), False]
            assert seen['victim'] == [spawn + step, 19, 0]
            assert seen['score'] == step and seen['roster'] == [2, 0]
    for role in ('actor', 'peer'):
        ticks = [views[tag][role]['tick'] for tag in tags]
        assert ticks == sorted(ticks)
    assert views['paused']['peer']['tick'] - views['paused']['actor']['tick'] >= 500


def verify(data, folder):
    """Validate local receipt fields, held keys, delivery timing, peer views and actual sprites offline."""
    if not __debug__:
        raise RuntimeError('Enable assertions')
    private = (r'https?://|wss?://|@|returnProof|resumeProof|profileId|127[.]0[.]0[.]1|'
               r'password|localhost|cookie|token|SF-[0-9a-f]{8}')
    assert not re.search(private, json.dumps(data), re.I)
    assert data['world'] == 'depot' and data['loopbackOnly'] and data['sound'] == [65, False, False, False]
    assert type(data['reference']) is bool and re.fullmatch('[a-f0-9]{40}', data['commit'])
    assert re.fullmatch(r'\d+(?:\.\d+){3}', data['chrome'])
    for key in ('archiveSha256', 'serverSha256', 'inventorySha256', 'revision'):
        assert re.fullmatch('[a-f0-9]{64}', data[key])
    assert [(r['visible'], r['team']) for r in data['rows']] == [(v, t) for v in (True, False) for t in TEAMS]
    sprites = {}
    frames = late = images = 0
    for index, row in enumerate(data['rows']):
        team = row['team']
        assert row['sameSeats']
        visible = row['visible']
        assert type(visible) is bool
        check_delivery(row, data['reference'] and visible)
        check_views(row)
        late += sum(c[2] == 3 for c in row['actor']['cues'])
        label = team + ('-visible' if visible else '-hidden')
        names = ['before', 'resumed', 'rifle'] + (['waiting'] if visible else [])
        for role in ('actor', 'peer'):
            owner = team if role == 'actor' else TEAMS[1 - index % 2]
            check_frames(row[role], owner, role == 'actor', sprites)
            frames += row[role]['frames']
            names += [f'{role}-{i}' for i in range(3)]
        assert set(row['images']) == {f'{label}-{tag}.webp' for tag in names}
        for name, stamp in row['images'].items():
            file = Path(folder)/name
            assert digest(file) == stamp and file.read_bytes()[8:12] == b'WEBP'
            images += 1
    assert len(set(sprites.values())) == 6
    assert late == (6 if data['reference'] else 0)
    return dict(rooms=4, promotions=8, respawns=8, shots=32, frames=frames, wrongFrames=0,
                lateCues=late, unexpectedShots=0, images=images)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    for arg in ('game', 'receipt', 'out'):
        parser.add_argument(arg, type=Path)
    parser.add_argument('--reference', action='store_true')
    args = parser.parse_args()
    if not __debug__ or args.out.exists() or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and use a new directory outside the game.')
    report = run(args.game.resolve(), json.loads(args.receipt.read_bytes()), args.out.resolve(), args.reference)
    print(verify(report, args.out))
    save(args.out/'summary.json', report)
