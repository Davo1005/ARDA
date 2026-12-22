"""Hold the winning Gun Game shot through a real tab switch and a delayed final state."""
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


# Hold incoming final snapshots only on the winning socket. Keep all messages intact.
GATE = """()=>{
  const q=window.track={received:[],cues:[],visibility:[],errors:0,stops:[]};
  const now=()=>Math.floor(performance.now());
  const pending=[];
  const voices=()=>[qaAudio.voices.size,Math.round(qaAudio.master.gain.value*100),qaAudio.environment.nodes.length];
  for(const kind of ['error','unhandledrejection'])addEventListener(kind,()=>q.errors++);
  document.addEventListener('visibilitychange',e=>{
    if(q.hold&&e.isTrusted)q.visibility.push([document.hidden,now(),...voices()]);
  });
  addEventListener('prism:audio-cue',({detail:d})=>{
    q.cues.push([d.cue,d.slot,d.pulseSequence,document.hidden,now(),...voices()]);
  });
  window.WebSocket=class extends WebSocket {
    constructor(...args){
      super(...args);
      this.addEventListener('message',e=>{
        if(!e.isTrusted||!q.hold)return;
        const s=JSON.parse(e.data);
        if(s.type!=='state'||s.phase!=='finished')return;
        q.received.push([s.inputTimeMs,now()]);
        e.stopImmediatePropagation();
        pending.push(e.data);
        window.flushFinal=()=>{
          q.flush=now();q.hold=false;
          for(const data of pending.splice(0))this.dispatchEvent(new MessageEvent('message',{data}));
        };
      },true);
    }
  };
  window.shooter=team=>audit.state.players.find(p=>p.team===team);
  window.readState=team=>{
    const s=audit.state,p=shooter(team),a=p.longAmmo;
    const foe=s.players.find(p=>p.team!==team);
    const el=id=>document.getElementById(id);
    return {actor:[p.activeSlot,a.loaded,a.reserve,p.pulseSequence,p.crouching,a.reloading],
            victim:[foe.spawnSequence,foe.activeSlot,foe.pulseSequence],tick:s.inputTimeMs,
            roster:[s.activeCount,s.heldCount],scores:[s.scores[team],s.scores[foe.team]],
            final:[s.phase,s.winner,s.matchCompleted],voices:voices(),queued:pending.length,
            ui:[document.hidden,el('released').hidden,document.activeElement.id,el('gun-stage').textContent],
            hud:[el(team+'-score').textContent,el(foe.team+'-score').textContent],
            hint:el('control-hint').textContent.includes('Connection delayed'),
            votes:audit.sent.filter(a=>a[1]==='restart').length};
  };
  window.exportQA=()=>({cues:track.cues,errors:track.errors,leaks,visibility,
    commands:audit.sent.map(a=>a[1]).filter(x=>x!=='input'),
    phases:audit.edges.map(x=>x.phase)});
}"""


def trial(pw, addresses, url, out, receipt, side):
    from anchor_tabs import INPUT, key
    from changeover_tabs import picture
    from shiftfire_tabs import align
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
        page.goto(url + '/?world=depot', wait_until='domcontentloaded')
        skip(page)
        for script in (GATE, TAP, ACTIVATION, INPUT):
            page.evaluate(script)
        page.locator('#player-name').fill(alias)
        pages.append(page)
    join(pages, 'gun-game', 'LS-' + token_hex(4))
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
        views = {}
        images = {}
        identity = '[audit.me.id, ...audit.state.players.map(p=>p.id).sort()]'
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

        def capture(p):
            # Restrict the image to the game viewport. Hide identifiers and room details.
            clip = p.read("""(()=>{
              const mask=document.createElement('style');
              mask.id='qa-mask';
              mask.textContent='#stage :is(.hud-room,.player-tag,#score-feedback,#waiting-teams,#ranked-match) {visibility:hidden!important}';
              document.head.append(mask);
              const stage=document.getElementById('stage');
              const box=stage.getBoundingClientRect();
              if(/LS-[0-9a-f]{8}|Copper|Willow/i.test(stage.innerText))return null;
              return {x:box.x+scrollX,y:box.y+scrollY,width:box.width,height:box.height,scale:1};
            })()""")
            try:
                assert clip and not p.read('document.hidden')
                return p.send('Page.captureScreenshot', format='webp', quality=85, clip=clip,
                              captureBeyondViewport=True)['data']
            finally:
                p.read("document.getElementById('qa-mask').remove()")

        def sample(name, photo=None):
            state = f'readState("{team}")'
            views[name] = {role: p.read(state) for role, p in zip(('actor', 'peer'), (game, peer))}
            print(team, name, views[name]['actor']['actor'], views[name]['peer']['actor'], flush=True)
            if photo:
                file = f'{team}-{name}.webp'
                images[file] = picture(out, file, capture(photo))

        def press(code):
            key(game, code)
            key(game, code, False)

        key(game, 'KeyC')
        both('@.crouching&&@.weaponReady')
        for n in range(1, 10):
            if n in (4, 8):
                align(peer)
            press('Space')
            both(f'@.pulseSequence==={n}&&@.weaponReady')
        sample('before', game)
        game.read("""(()=>{
          const stop=qaAudio.stopVoices;
          const source=AudioBufferSourceNode.prototype;
          const stopNode=source.stop;
          const stopped=new Set();
          source.stop=function(){
            const result=stopNode.apply(this,arguments);
            if(document.hidden&&qaAudio.voices.has(this))stopped.add(this);
            return result;
          };
          qaAudio.stopVoices=function(){
            const prior=this.voices.size;
            const result=stop.apply(this,arguments);
            if(track.hold)track.stops.push([document.hidden,prior,this.voices.size,stopped.size]);
            return result;
          };
          track.hold=true;
        })()""")
        # A live team beacon lets us check that hiding actually stops a voice.
        def await_edge(test):
            # Switch before the short beacon voice has time to decay.
            for _ in range(250):
                if game.read(test):
                    return
                sleep(.005)
            raise AssertionError(test)

        for action in ('keyDown', 'keyUp'):
            game.send('Input.dispatchKeyEvent', type=action, code='KeyP', key='p', windowsVirtualKeyCode=80)
        await_edge("track.cues.at(-1)[0]==='team-beacon'")
        key(game, 'Space')
        await_edge('track.received.length>0')
        away.send('Page.bringToFront')
        game.wait("document.hidden&&!document.getElementById('released').hidden")
        peer.wait("audit.state.phase==='finished'")
        sleep(1.40)
        sample('hidden', peer)
        game.send('Page.bringToFront')
        game.wait("!document.hidden&&document.activeElement.id==='resume'&&readState('cyan').hint")
        sample('waiting', game)
        game.read('flushFinal()')
        both("audit.state.phase==='finished'")
        sleep(.18)
        sample('delivered', game)
        for code in ('KeyC', 'Space', 'Enter'):
            key(game, code, repeat=True)
        for code in ('Enter', 'Space', 'KeyC'):
            key(game, code, False)
        sleep(.42)
        sample('released')
        press('Enter')
        both("audit.state.phase==='playing'&&@.weaponReady")
        sleep(.45)
        sample('restart', game)
        key(game, 'KeyC')
        both('@.crouching')
        press('Space')
        both('@.pulseSequence===11&&@.weaponReady')
        key(game, 'KeyC', False)
        both('!@.crouching')
        sleep(.32)
        sample('fresh', game)
        assert [p.read(identity) for p in (game, peer)] == seats
        for p in (game, peer):
            assert p.read('(' + SETTINGS + ')()') == DEFAULT
        actor = game.read('exportQA()')
        actor.update(game.read('({edges,received:track.received,stops:track.stops,changes:track.visibility,flush:track.flush})'))
        return dict(team=team, sameSeats=True, views=views, images=images,
                    actor=actor, peer=peer.read('exportQA()')), version
    finally:
        for p in remotes:
            p.ws.close()


def run(game, receipt, out):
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
            for n in range(2):
                with isolated(work/f'a{n}') as a, isolated(work/f'b{n}') as b:
                    row, version = trial(pw, (a, b), url, out, receipt, n)
                    rows.append(row)
    return dict(commit=receipt['commit'], archiveSha256=receipt['sha256'], serverSha256=receipt['serverSha256'],
                inventorySha256=receipt['inventorySha256'], world='depot', revision=receipt['worlds']['depot'],
                loopbackOnly=True, chrome=version, sound=[65, False, False, False], rows=rows)


def check_input(row):
    actor, peer = row['actor'], row['peer']
    assert actor['visibility'] == [True, False] and peer['visibility'] == []
    for report, team in ((actor, row['team']), (peer, TEAMS[1 - TEAMS.index(row['team'])])):
        assert not report['errors'] and not report['leaks']
        initial = ['waiting'] if team == 'cyan' else []
        assert report['phases'] == initial + ['playing', 'finished', 'playing']
    assert not peer['commands']
    assert actor['commands'] == ['pulse'] * 9 + ['ping', 'pulse', 'restart', 'pulse']

    def down(code):
        return ['keydown', code, False]

    def up(code):
        return ['keyup', code, False]

    fire = [down('Space'), up('Space')]
    edges = [down('KeyC')] + fire * 9 + [down('KeyP'), up('KeyP'), down('Space')]
    edges += [['keydown', k, True] for k in ('KeyC', 'Space', 'Enter')]
    edges += [up('Enter'), up('Space'), up('KeyC'), down('Enter'), up('Enter')]
    edges += [down('KeyC'), *fire, up('KeyC')]
    assert actor['edges'] == edges


def check_delivery(row):
    actor = row['actor']
    first, second = actor['changes']
    assert first == [True, first[1], 0, 0, 0] and second == [False, second[1], 0, 65, 0]
    hidden, shown, flush = first[1], second[1], actor['flush']
    assert shown - hidden > 900
    stop, = actor['stops']
    assert stop[1] > 0 and stop == [True, stop[1], 0, stop[1]]
    frames = actor['received']
    assert len(frames) >= 2
    for col in zip(*frames, strict=True):
        assert sorted(col) == list(col)
    assert frames[0][1] <= hidden <= frames[-1][1] < shown < flush
    assert flush - frames[-1][1] > 900
    views = row['views']
    assert views['hidden']['actor']['tick'] == views['waiting']['actor']['tick'] <= frames[0][0]
    assert views['delivered']['actor']['tick'] == views['delivered']['peer']['tick'] == frames[-1][0]
    assert views['waiting']['peer']['tick'] == frames[-1][0]

    sequence = [19]*3 + [18]*4 + [33]*3
    cues = []
    for n, slot in enumerate(sequence, 1):
        if n in (3, 7):
            cues.append(['swap', sequence[n], n])
        cues.extend([['pulse', slot, n], ['long-hit', slot, n]])
    for role in ('actor', 'peer'):
        expected = cues if role == 'peer' else cues[:-2] + [['team-beacon', 33, 9]]
        actual = row[role]['cues']
        assert [c[:3] for c in actual] == expected + [['pulse', 19, 11]]
        assert [c[4] for c in actual] == sorted(c[4] for c in actual)
        for _, _, n, background, time, active, gain, environment in actual:
            assert not background and active > 0 and gain == 65 and not environment
            if role == 'actor':
                assert time > flush if n == 11 else time <= hidden
    return flush - frames[0][1]


def check_views(row):
    views = row['views']
    names = ['before', 'hidden', 'waiting', 'delivered', 'released', 'restart', 'fresh']
    assert set(views) == set(names)
    spawn = views['before']['peer']['victim'][0]
    for role in ('actor', 'peer'):
        ticks = [views[name][role]['tick'] for name in names]
        assert ticks == sorted(ticks)
        for name in names:
            s = views[name][role]
            local = role == 'actor'
            queued = local and name in ('hidden', 'waiting')
            hidden = local and name == 'hidden'
            replay = name in ('restart', 'fresh')
            final = name != 'before' and not (queued or replay)
            if replay:
                fresh = int(name == 'fresh')
                assert s['actor'] == [19, 12-fresh, 24, 10+fresh, False, False]
                assert s['victim'] == [spawn+2, 19, 0]
            else:
                assert s['actor'] == [33, 10-final, 24, 9+final, True, False]
                assert s['victim'] == [spawn+final, 19, 0]
            assert s['roster'] == [2, 0] and s['votes'] == int(local and replay)
            assert s['scores'] == [0 if replay else 2+final, 0]
            assert s['hud'] == list(map(str, s['scores']))
            assert s['final'] == (['finished', row['team'], True] if final else ['playing', None, False])
            assert s['queued'] == (len(row['actor']['received']) if queued else 0)
            focus = 'resume' if queued else 'restart' if final else 'arena-view'
            assert s['ui'] == [hidden, not queued, focus, '3/3' if local and not replay else '1/3']
            if not hidden:
                assert s['hint'] is queued
            assert s['voices'][1:] == [0 if hidden else 65, 0]
            if name not in ('before', 'fresh'):
                assert s['voices'][0] == 0


def verify(data, folder):
    """Offline validation uses only the standard library and the saved WebPs."""
    if not __debug__:
        raise RuntimeError('Enable assertions')
    private = (r'https?://|wss?://|@|returnProof|resumeProof|profileId|127[.]0[.]0[.]1|'
               r'password|localhost|cookie|token|Copper|Willow|LS-[0-9a-f]{8}')
    assert not re.search(private, json.dumps(data), re.I)
    assert data['world'] == 'depot' and data['loopbackOnly'] and data['sound'] == [65, False, False, False]
    assert re.fullmatch('[a-f0-9]{40}', data['commit']) and re.fullmatch(r'\d+(?:\.\d+){3}', data['chrome'])
    for key in ('archiveSha256', 'serverSha256', 'inventorySha256', 'revision'):
        assert re.fullmatch('[a-f0-9]{64}', data[key])
    assert [r['team'] for r in data['rows']] == list(TEAMS)
    durations, images = [], set()
    for row in data['rows']:
        assert row['sameSeats']
        check_input(row)
        durations.append(check_delivery(row))
        check_views(row)
        names = ['before', 'hidden', 'waiting', 'delivered', 'restart', 'fresh']
        assert set(row['images']) == {f"{row['team']}-{name}.webp" for name in names}
        for name, stamp in row['images'].items():
            file = Path(folder)/name
            assert digest(file) == stamp and file.read_bytes()[8:12] == b'WEBP'
            assert stamp not in images
            images.add(stamp)
    return dict(rooms=2, wins=2, shots=22, delayMs=durations, lateCues=0, peerFinalCues=4,
                stoppedVoices=sum(r['actor']['stops'][0][3] for r in data['rows']),
                unintendedVotes=0, restarts=2, freshShots=2, images=len(images))


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    for arg in ('game', 'receipt', 'out'):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    if not __debug__ or args.out.exists() or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and use a new directory outside the game.')
    report = run(args.game.resolve(), json.loads(args.receipt.read_bytes()), args.out.resolve())
    print(verify(report, args.out))
    save(args.out/'summary.json', report)
