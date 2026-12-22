"""Finish two consecutive Gun Games, delay the loser's result, then check both season balances."""
from argparse import ArgumentParser
from base64 import b64encode
import json
from pathlib import Path
import re
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
from roundtrip_series import TAP, TEAMS, center, digest, focus, join

# Stop at the loser's first finished state. Keep the original bytes and order.
# Release the result first, while still buffering the next game's states.
GATE = """()=>{
  const held=[];
  window.actions=[];
  for (const kind of ['keydown','keyup']) addEventListener(kind, e=>{
    if(e.isTrusted&&window.watchKeys&&['Space','Enter'].includes(e.code))
      actions.push([kind,e.code,e.target.id,e.repeat]);
  },true);
  document.getElementById('restart').addEventListener('click',e=>{
    if(e.isTrusted)actions.push(['restart',e.detail]);
  });
  window.WebSocket=class extends WebSocket {
    constructor(...args) {
      super(...args);
      this.addEventListener('message', e=>{
        if(!e.isTrusted || !window.delayEnd)return;
        const state=JSON.parse(e.data);
        if(state.type!=='state'||(!held.length&&state.phase!=='finished'))return;
        e.stopImmediatePropagation();
        held.push({phase:state.phase,raw:e.data,ms:performance.now()});
      },true);
      window.pending=phase=>held.some(row=>row.phase===phase);
      window.deliver=phase=>{
        const start=held[0].ms;
        let count=0;
        while(held[0]?.phase===phase){
          this.dispatchEvent(new MessageEvent('message',{data:held.shift().raw}));
          count++;
        }
        if(!held.length)window.delayEnd=false;
        return [count,Math.floor(performance.now()-start)];
      };
    }
  };
}"""

READ = """()=>{
  const s=audit.state;
  const value=id=>{const e=document.getElementById(id);return e.getClientRects().length?e.textContent.trim():null};
  return {
    team:audit.me.team,phase:s.phase,won:[s.winner,s.matchWinner,s.matchCompleted],
    seats:[s.activeCount,s.heldCount,s.players.filter(p=>p.isBot).length],
    scores:[s.scores.cyan,s.scores.amber],hud:['cyan-score','amber-score','gun-stage',
      'phase-title','phase-detail','restart-label'].map(value),
    players:['cyan','amber'].map(team=>{
      const p=s.players.find(p=>p.team===team);
      return [p.activeSlot,p.pulseSequence,p.xp,p.longAmmo.loaded,p.spawnSequence];
    }),
    requests:audit.sent.filter(e=>e[1]==='restart').length,
    shots:audit.sent.filter(e=>e[1]==='pulse').length
  };
}"""


def play(browser, url, receipt, out):
    from carryover_progress import register, sign_in, account_id, read_progress
    from changeover_tabs import CARD, picture
    from lastseat_browser import DEFAULT, SETTINGS
    from safestop_audio import skip
    errors, users, tabs = [], [], []
    for alias in ('Copper', 'Willow'):
        p = browser.new_page(viewport=dict(width=1280, height=800))
        p.set_default_timeout(12000)
        p.on('pageerror', lambda _: errors.append('page'))
        users.append(register(p, url))
        p.goto(url+'/?world=depot', wait_until='domcontentloaded')
        skip(p)
        p.evaluate(GATE)
        p.evaluate(TAP)
        p.locator('#player-name').fill(alias)
        tabs.append(p)
    assert len({u[2] for u in users}) == 2
    join(tabs, 'gun-game', 'LR-' + token_hex(4))
    for p in tabs:
        assert p.evaluate('audit.state.mapRevision') == receipt['worlds']['depot']
        assert p.evaluate('audit.state.gunGame.slots') == [19, 18, 33]
    views, images, delays = {}, {}, []
    matches, rounds = {}, {}
    seats = [p.evaluate('audit.id') for p in tabs]

    def balance(p):
        rank, season = read_progress(p, url)
        assert rank['rating'] == 1000 and not rank['lastResult']
        return season['xp']

    def progress(p):
        p.locator('#arda-pass-panel > summary').click()
        ui = p.locator('.arda-pass__xp')
        ui.wait_for(state='visible')
        return [balance(p), ui.text_content()]

    def snap(name):
        rows = []
        for p in tabs:
            state = p.evaluate(READ)
            state.update(audio=p.evaluate(SETTINGS))
            m, r, ids = p.evaluate('[audit.state.matchId,audit.state.roundId,audit.state.players.map(p=>p.id)]')
            assert m and r and set(ids) == set(seats)
            state.update(match=matches.setdefault(m, len(matches)+1),
                         round=rounds.setdefault(r, len(rounds)+1), season=balance(p))
            rows.append(state)
        views[name] = rows
        print(name, [(s['phase'], s['scores'], s['season'], s['requests']) for s in rows], flush=True)

    def card(p, name):
        png = p.locator('#phase-card').screenshot(animations='disabled')
        images[name] = picture(out, name, p.evaluate(CARD, b64encode(png).decode('ascii')))

    def photo(p, name):
        raw = p.evaluate("document.getElementById('arena-view').toDataURL('image/webp',.86).split(',')[1]")
        images[name] = picture(out, name, raw)

    actions = []
    snap('spawn')
    for side, team in enumerate(TEAMS):
        winner, loser = tabs[side], tabs[1-side]
        assert winner.evaluate('audit.me.pulseSequence') == 0
        center(winner)
        for stage, sequence in enumerate(((1, 2, 3), (4, 5, 6, 7), (8, 9))):
            center(loser)
            focus(winner)
            winner.keyboard.down('c')
            winner.wait_for_function('audit.me.crouching&&audit.me.weaponReady')
            for n in sequence:
                winner.keyboard.press('Space')
                winner.wait_for_function('n=>audit.me.pulseSequence===n&&audit.me.weaponReady',
                                         arg=n, polling=10)
            if stage < 2:
                winner.keyboard.up('c')
                winner.wait_for_timeout(180)
        loser.wait_for_function('t=>audit.state.players.find(p=>p.team===t).pulseSequence===9', arg=team)
        snap(team+'-last')
        photo(winner, team+'-last.webp')
        for p in tabs:
            p.evaluate('actions.length=0;window.watchKeys=true')
        loser.evaluate('window.delayEnd=true')
        winner.keyboard.down('Space')
        winner.wait_for_function("audit.state.phase==='finished'")
        loser.wait_for_function("pending('finished')")
        winner.wait_for_timeout(810)
        snap(team+'-held')
        card(winner, team+'-win.webp')
        winner.keyboard.up('Space')
        winner.keyboard.up('c')
        winner.keyboard.press('Enter')
        winner.wait_for_function("audit.state.phase==='playing'")
        loser.wait_for_function("pending('playing')")
        end = loser.evaluate("deliver('finished')")
        snap(team+'-late')
        card(loser, team+'-late.webp')
        loser.keyboard.press('Space')
        loser.wait_for_function("audit.sent.at(-1)[1]==='restart'")
        new = loser.evaluate("deliver('playing')")
        delays.append([end, new])
        loser.wait_for_function("audit.state.phase==='playing'")
        winner.wait_for_timeout(480)
        snap(team+'-again')
        actions.append([p.evaluate('window.watchKeys=false;actions') for p in (winner, loser)])
        photo(winner, team+'-again.webp')

    for p in tabs:
        focus(p)
        p.keyboard.press('Space')
        p.wait_for_function('audit.me.pulseSequence===11')
    tabs[0].wait_for_timeout(380)
    snap('fresh')
    # Inspect every transition in case a second reset occurred between samples.
    # Match and round identifiers leave the browser only for ordinal comparison.
    histories = []
    for p in tabs:
        edges = p.evaluate("audit.edges.filter(e=>e.phase!=='waiting').map(e=>[e.match,e.id,e.phase])")
        histories.append([[matches[m], rounds[r], phase] for m, r, phase in edges])

    persistence = []
    for p, user in zip(tabs, users):
        p.locator('#leave').click()
        p.locator('#join').wait_for(state='visible')
        p.reload(wait_until='domcontentloaded')
        p.locator('#join').wait_for(state='visible')
        assert account_id(p, url) == user[2] and p.evaluate(SETTINGS) == DEFAULT
        refreshed = progress(p)
        p.context.close()
        fresh = browser.new_page()
        fresh.on('pageerror', lambda _: errors.append('page'))
        sign_in(fresh, url, user)
        persistence.append([refreshed, progress(fresh)])
        fresh.context.close()
    assert not errors
    return dict(views=views, images=images, delays=delays, actions=actions,
                histories=histories, persistence=persistence)


def run(game, receipt, out):
    from playwright.sync_api import sync_playwright
    from verify_web_package import environment, hashes, local_game
    inventory = game/'SHA256SUMS'
    assert digest(inventory) == receipt['inventorySha256']
    assert digest(game/'PrismYard.Server.dll') == receipt['serverSha256']
    expected = {s[66:]: s[:64] for s in inventory.read_text('utf8').splitlines()}
    assert hashes(game) == dict(expected, SHA256SUMS=digest(inventory))
    out.mkdir(parents=True)
    with TemporaryDirectory() as tmp, sync_playwright() as pw:
        work = Path(tmp)
        with local_game(work, game, environment(work)) as host:
            with pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
                data = play(browser, f'http://127.0.0.1:{host.port}', receipt, out)
                data.update(chrome=browser.version)
    return dict(commit=receipt['commit'], archiveSha256=receipt['sha256'], serverSha256=receipt['serverSha256'],
                inventorySha256=receipt['inventorySha256'], world='depot', revision=receipt['worlds']['depot'],
                loopbackOnly=True, **data)


def check_view(view, seat, replay, points, balance, fresh=False):
    """Each game has one scorer. The loser respawns after every point."""
    cyan, amber = points
    terminal = 3 in points
    title = TEAMS[points.index(3)] if terminal else None
    assert view['team'] == TEAMS[seat] and view['seats'] == [2, 0, 0]
    assert view['phase'] == ('finished' if terminal else 'playing')
    assert view['won'] == [title, title, terminal] and view['scores'] == points
    assert view['season'] == balance and view['audio'] == [65, False, False, False]
    assert view['match'] == view['round'] == replay + 1
    assert view['requests'] == replay
    card = [None]*3
    if terminal:
        card = [title.title()+' wins!', f'Final score · Cyan {cyan} — {amber} Amber', 'Play again']
    stage = '3/3' if points[seat] else '1/3'
    assert view['hud'] == [str(cyan), str(amber), stage, *card]
    assert len(view['players']) == 2
    for i, row in enumerate(view['players']):
        # Cyan scores in match one, Amber in match two. Room XP and pulse
        # counters persist across replays, while magazines and scores reset.
        prior = i < replay
        xp = 3*prior + points[i]
        opponent_xp = 3*(1-i < replay) + points[1-i]
        spawn = (2-i) + replay + opponent_xp  # Cyan also spawned alone while waiting.
        slot = 33 if points[i] else 19
        pulses = 10*prior + {0: 0, 2: 9, 3: 10}[points[i]] + fresh
        ammo = 12 - points[i] - fresh
        assert row == [slot, pulses, xp, ammo, spawn]
        if seat == i:
            assert view['shots'] == pulses


def verify(data, folder):
    """Validate delayed states, controls, season balances and local evidence offline."""
    if not __debug__:
        raise RuntimeError('Enable assertions')
    private = (r'https?://|wss?://|@|returnProof|resumeProof|profileId|127[.]0[.]0[.]1|'
               r'password|localhost|cookie|token|LR-[0-9a-f]{8}')
    assert not re.search(private, json.dumps(data), re.I)
    assert data['world'] == 'depot' and data['loopbackOnly'] is True
    assert re.fullmatch('[a-f0-9]{40}', data['commit'])
    assert re.fullmatch(r'\d+(?:\.\d+){3}', data['chrome'])
    for key in ('archiveSha256', 'serverSha256', 'inventorySha256', 'revision'):
        assert re.fullmatch('[a-f0-9]{64}', data[key])
    images = data['images']
    names = {f'{team}-{tag}.webp' for team in TEAMS for tag in ('last', 'again', 'win', 'late')}
    assert set(images) == names
    for filename, checksum in images.items():
        file = Path(folder)/filename
        assert file.read_bytes()[8:12] == b'WEBP' and digest(file) == checksum
    states = data['views']
    checkpoints = ('last', 'held', 'late', 'again')
    assert set(states) == {'spawn', 'fresh'} | {f'{t}-{s}' for t in TEAMS for s in checkpoints}
    assert all(len(pair) == 2 for pair in states.values())
    phases = [[1, 1, 'playing'], [1, 1, 'finished'], [2, 2, 'playing'], [2, 2, 'finished'], [3, 3, 'playing']]
    assert data['histories'] == [phases, phases]
    assert len(data['delays']) == len(data['actions']) == 2
    for side, team in enumerate(TEAMS):
        (finished, delay), (playing, wait) = data['delays'][side]
        assert finished >= 2 and delay >= 800 and playing >= 1 and wait >= 0
        winner, loser = data['actions'][side]
        assert winner[:4] == [['keydown', 'Space', 'arena-view', False], ['keyup', 'Space', 'restart', False],
                              ['keydown', 'Enter', 'restart', False], ['restart', 0]]
        # A fast replay may have already returned focus by the Enter keyup.
        assert len(winner) == 5 and winner[-1] in (
            ['keyup', 'Enter', 'restart', False], ['keyup', 'Enter', 'arena-view', False])
        assert loser == [['keydown', 'Space', 'restart', False], ['keyup', 'Space', 'restart', False],
                         ['restart', 0]]
        # While each ending is in flight, /api/pass already reflects that match
        # for both players. A late Play again must not start a second replay.
        two, three = [0, 0], [0, 0]
        two[side], three[side] = 2, 3
        earned = 25*(side+1)
        for seat in range(2):
            first = side == seat
            check_view(states[team+'-last'][seat], seat, side, two, 25*side)
            check_view(states[team+'-held'][seat], seat, side, three if first else two, earned)
            check_view(states[team+'-late'][seat], seat, side+first, [0, 0] if first else three, earned)
            check_view(states[team+'-again'][seat], seat, side+1, [0, 0], earned)
        check_view(states['spawn'][side], side, 0, [0, 0], 0)
        check_view(states['fresh'][side], side, 2, [0, 0], 50, True)
    assert data['persistence'] == [[[50, '50 / 100 XP']]*2]*2
    return dict(rooms=1, matches=2, players=2, shots=22, delayedResults=2, replays=2, requests=4,
                reloads=2, freshSignIns=2, xp=[50, 50], images=len(images))


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    for arg in ('game', 'receipt', 'out'):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    if not __debug__ or args.out.exists() or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and use a new directory outside the game.')
    report = run(args.game.resolve(), json.loads(args.receipt.read_bytes()), args.out.resolve())
    print(verify(report, args.out))
    (args.out/'summary.json').write_bytes((json.dumps(report, separators=(',', ':'))+'\n').encode())
