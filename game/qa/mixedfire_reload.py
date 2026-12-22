"""Delay a held trigger's last shot, interrupt the empty reload and recover the same seat."""
from argparse import ArgumentParser
from base64 import b64encode
import json
from pathlib import Path
import re
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
from roundtrip_series import TAP, TEAMS, digest, focus, join

# Install ahead of the audit and game listeners. Delay only the shooter's
# inbound state stream, preserving packet order. All commands are genuine.
WATCH = """team=>{
  const q=window.mag={team,actions:[],keys:[],welcomes:[],audio:[],presence:[],history:[]};
  const held=[];
  let offline;
  const clock=()=>Math.floor(performance.now());
  const append=(rows,r)=>{if(String(rows.at(-1))!==String(r))rows.push(r)};
  const actor=s=>s.players.find(p=>p.team===team);
  const magazine=p=>{
    const m=p.longAmmo;
    return [p.pulseSequence,m.loaded,m.reserve,m.reloading,m.emptySequence,
      m.reloadStartedSequence,m.reloadCompletedSequence];
  };
  addEventListener('prism:audio-cue',({detail:d})=>{
    if(['pulse','long-empty','long-reload-complete','long-hit'].includes(d.cue))
      q.audio.push([d.cue,d.slot,d.pulseSequence,d.actorId===d.listenerId,q.welcomes.length]);
  });
  for(const kind of ['keydown','keyup'])addEventListener(kind,e=>{
    if(e.isTrusted&&['Space','KeyR'].includes(e.code))
      q.keys.push([kind,e.code,e.repeat,e.target.id,q.welcomes.length]);
  },true);
  window.WebSocket=class extends WebSocket{
    constructor(...args){
      super(...args);
      q.socket=this;
      this.addEventListener('message',e=>{
        const s=JSON.parse(e.data);
        if(s.type==='welcome')q.welcomes.push(!!s.returned);
        if(s.type!=='state'||s.phase!=='playing')return;
        const p=actor(s);
        if(q.waiting&&e.isTrusted&&(held.length||p?.pulseSequence===12)){
          e.stopImmediatePropagation();
          if(!held.length)q.started=clock();
          held.push(e.data);
          return;
        }
        if(s.heldCount===1)offline??=clock();
        if(offline&&s.activeCount===2)q.absentMs??=clock()-offline;
        append(q.presence,[s.activeCount,s.heldCount]);
        if(p)append(q.history,magazine(p));
      });
    }
    send(raw){
      const m=JSON.parse(raw);
      if(['pulse','reload','equip'].includes(m.type))
        q.actions.push([m.type,m.seenSlot,q.welcomes.length]);
      super.send(raw);
    }
  };
  q.flush=()=>{
    q.waiting=false;
    const delay=[held.length,clock()-q.started];
    for(const data of held.splice(0))q.socket.dispatchEvent(new MessageEvent('message',{data}));
    return delay;
  };
  q.read=()=>{
    const s=audit.state,p=actor(s),m=p.longAmmo;
    const by=id=>document.getElementById(id);
    const r=by('reload-device'),hint=by('control-hint');
    return {round:[s.phase,s.activeCount,s.heldCount,s.scores.cyan,s.scores.amber],
      ammo:magazine(p),remaining:m.reloadRemainingMs,slot:p.activeSlot,
      pose:[p.crouching,p.sprinting],cues:q.audio.length,
      sound:[qaAudio.context.state,Math.round(qaAudio.master.gain.value*100),qaAudio.environment.nodes.length],
      focus:document.activeElement.id,paused:hint.textContent.includes('Connection delayed'),
      status:by('pulse-status').textContent,
      reload:[r.textContent,r.hasAttribute('data-empty'),r.getAttribute('aria-disabled'),
        r.style.getPropertyValue('--reload-progress')],requests:q.actions.length};
  };
  q.finish=()=>{
    const {actions,keys,welcomes,audio,presence,history}=q;
    return {actions,keys,welcomes,audio,presence,history,absentMs:q.absentMs??0};
  };
}"""


def trial(browser, url, out, receipt, side):
    from changeover_retry import PROOF
    from changeover_tabs import CARD, picture
    from frontline_load_check import register
    from lastseat_browser import ACTIVATION, SETTINGS
    from safestop_audio import skip

    team = TEAMS[side]
    pages, errors = [], []
    for alias in ('Copper', 'Willow'):
        p = browser.new_page(viewport=dict(width=1280, height=800))
        p.set_default_timeout(12000)
        p.on('pageerror', lambda _: errors.append('page'))
        register(p, url)
        p.goto(url+'/?world=depot', wait_until='domcontentloaded')
        skip(p)
        p.evaluate(WATCH, team)
        p.evaluate(TAP)
        p.evaluate(ACTIVATION)
        p.locator('#player-name').fill(alias)
        pages.append(p)
    join(pages, 'gun-game', 'MR-'+token_hex(4))
    for p in pages:
        assert p.evaluate('audit.state.mapRevision') == receipt['worlds']['depot']
        assert p.evaluate('audit.state.players.length===2&&audit.state.players.every(p=>!p.isBot)')
        p.wait_for_function("qaAudio?.context?.state==='running'&&qaAudio.longEmitterCues")
    a, b = pages[side], pages[1-side]
    assert a.evaluate('audit.me.team') == team and b.evaluate('audit.me.team') == TEAMS[1-side]
    identity = '[audit.id,audit.me.team,audit.me.spawnSequence,audit.state.roundId,audit.state.matchId]'
    seats = [p.evaluate(identity) for p in pages]
    proof = a.evaluate(PROOF)
    assert proof
    views, images = {}, {}

    def both(test):
        for p in (a, b):
            p.wait_for_function('()=>'+test, polling=10)

    def snap(name):
        views[name] = [p.evaluate('mag.read()') for p in (a, b)]
        local, remote = views[name]
        print(team, name, local['ammo'], remote['ammo'], local['status'], local['requests'], flush=True)

    def photo(name):
        file = f'{team}-{name}.webp'
        # Only the weapon and status. Keep the room and player labels outside the clip.
        canvas = a.locator('#arena-view').bounding_box()
        clip = dict(x=canvas['x']+canvas['width']*.43, y=canvas['y']+canvas['height']*.22,
                    width=canvas['width']*.57, height=canvas['height']*.78)
        for selector in ('.player-tag', '.hud-room'):
            label = a.locator(selector).bounding_box()
            assert not label or label['x']+label['width'] < clip['x']
        png = a.screenshot(clip=clip)
        images[file] = picture(out, file, a.evaluate(CARD, b64encode(png).decode('ascii')))

    focus(a)
    duration = a.evaluate('audit.me.longAmmo.reloadDurationMs')
    snap('start')
    a.evaluate('mag.waiting=true')
    a.keyboard.down('Space')
    a.wait_for_function('mag.started&&mag.read().paused')
    b.wait_for_function('mag.read().ammo[0]===12')
    a.wait_for_timeout(240)
    a.keyboard.press('r')  # Stale input must not start a reload.
    snap('delayed')
    photo('delayed')
    held = a.evaluate('mag.flush()')
    both('mag.read().ammo[0]===12')
    a.wait_for_function("mag.read().status==='Empty · R to reload'")
    snap('empty')
    a.keyboard.up('Space')

    # A dry press with reserve starts a real reload. Leave the key physically
    # down while the server cancels that transaction and reserves this seat.
    a.keyboard.down('Space')
    both('mag.read().ammo[3]')
    a.wait_for_function("mag.read().status==='Reloading'")
    snap('interrupted')
    a.evaluate('mag.socket.close(1000)')
    a.locator('#reconnect-game').wait_for(state='visible')
    b.wait_for_function('audit.state.activeCount===1&&audit.state.heldCount===1')
    assert a.evaluate(PROOF) == proof
    a.wait_for_timeout(duration+160)
    a.locator('#reconnect-game').click()
    a.wait_for_function("mag.welcomes.length===2&&document.activeElement.id==='arena-view'")
    both('audit.state.activeCount===2&&!audit.state.heldCount')
    renewed = a.evaluate(PROOF)
    assert renewed and renewed != proof
    assert seats == [p.evaluate(identity) for p in pages]
    a.keyboard.down('Space')
    a.wait_for_timeout(400)
    a.keyboard.up('Space')
    snap('returned')
    photo('returned')

    a.keyboard.press('r')
    both('mag.read().ammo[3]')
    a.keyboard.press('Space')
    a.keyboard.press('r')
    a.wait_for_function("mag.read().status==='Reloading'&&mag.read().remaining<1050")
    snap('loading')
    photo('loading')
    both('mag.read().ammo[6]===1')
    a.wait_for_timeout(290)
    snap('loaded')
    a.keyboard.press('Space')
    a.wait_for_function("audit.me.pulseSequence===13", polling=10)
    photo('fresh')
    both('mag.read().ammo[0]===13')
    a.wait_for_function("mag.read().status==='Ready'&&audit.me.weaponReady")
    a.wait_for_timeout(280)
    snap('fresh')
    actor, peer = [p.evaluate('mag.finish()') for p in (a, b)]
    print(team, 'held', held, 'away', peer['absentMs'], 'cues', len(actor['audio']), len(peer['audio']), flush=True)
    sound = [p.evaluate(SETTINGS) for p in (a,b)]
    assert seats == [p.evaluate(identity) for p in pages]
    for p in pages:
        p.context.close()
    assert not errors
    return dict(team=team, sound=sound, sameSeats=True, rotated=True, duration=duration,
                held=held, views=views, images=images, actor=actor, peer=peer)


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
                rows = [trial(browser, f'http://127.0.0.1:{host.port}', out, receipt, side) for side in range(2)]
                version = browser.version
    return dict(commit=receipt['commit'], archiveSha256=receipt['sha256'], serverSha256=receipt['serverSha256'],
                inventorySha256=receipt['inventorySha256'], world='depot', revision=receipt['worlds']['depot'],
                loopbackOnly=True, chrome=version, rows=rows)


# [pulse, loaded, reserve, reloading, dry attempts, starts, completions]
HISTORY = [[i, 12-i, 24, False, 0, 0, 0] for i in range(13)] + [
    [12, 0, 24, True, 1, 1, 0], [12, 0, 24, False, 1, 1, 0],
    [12, 0, 24, True, 1, 2, 0], [12, 12, 12, False, 1, 2, 1], [13, 11, 12, False, 1, 2, 1],
]


# The three pre-Glassrun captures showed the warning only in the control hint.
# Require it in the weapon status too for every subsequent build.
HINT_ONLY_BUILDS = {
    'ffaa6249d13665f2de6cb28a7a40541199222574',  # Lastshot
    '165bee1ceda50acd537d8c7cf4f780adf42c00d3',  # Mixedfire
    'a52b0945287a5b5097368ffa0b180135204a23a9',  # Marchline
}


def check_views(views, duration, delayed_status):
    # Stage -> expected history index, outgoing command count, sound count.
    stages = dict(start=(0, 0, 0), delayed=(11, 12, 11), empty=(12, 12, 12), interrupted=(13, 13, 13),
                  returned=(14, 13, 13), loading=(15, 14, 13), loaded=(16, 14, 14), fresh=(17, 15, 15))
    assert views.keys() == stages.keys()
    for name, (step, requests, cues) in stages.items():
        actor, peer = views[name]
        delayed = name == 'delayed'
        assert actor['ammo'] == HISTORY[step] and peer['ammo'] == HISTORY[step+delayed]
        assert actor['cues'] == cues and peer['cues'] == cues+delayed
        assert actor['requests'] == requests and not peer['requests']
        assert actor['paused'] is delayed and not peer['paused']
        _, loaded, reserve, loading, *_ = HISTORY[step]
        for view in (actor, peer):
            assert view['round'] == ['playing', 2, 0, 0, 0] and view['slot'] == 19
            assert view['sound'] == ['running', 65, 0] and view['pose'] == [False, False]
            assert view['focus'] == 'arena-view'
            assert 0 <= view['remaining'] <= duration and (view['remaining'] > 0) == loading
        assert peer['status'] == 'Ready'
        assert peer['reload'] == ['Reload · 12/12 +24 · Auto · steady', False, 'true', '']
        action = 'Reloading' if loading else 'Reload'
        label, empty, disabled, progress = actor['reload']
        assert label == f'{action} · {loaded}/12 +{reserve} · Auto · steady'
        assert empty == (not loading and loaded == 0)
        assert disabled == ('true' if delayed or loading or loaded == 12 else 'false')
        status = 'Reloading' if loading else 'Empty · R to reload' if empty else 'Ready'
        assert actor['status'] == (delayed_status if delayed else status)
        if loading:
            assert progress.endswith('%')
            assert abs(float(progress[:-1]) - 100*(1-actor['remaining']/duration)) < .01
        else:
            assert not progress


def check_input(row):
    actor, peer = row['actor'], row['peer']
    assert actor['welcomes'] == [False, True] and peer['welcomes'] == [False]
    assert actor['presence'] == [[2, 0]] and peer['presence'] == [[2, 0], [1, 1], [2, 0]]
    assert actor['absentMs'] == 0 and peer['absentMs'] > row['duration']
    assert actor['history'] == peer['history'] == HISTORY
    assert not peer['keys'] and not peer['actions']
    assert actor['actions'] == [['pulse', 19, 1]]*13 + [['reload', 19, 2], ['pulse', 19, 2]]

    def press(key, session=2):
        return [[kind, key, False, 'arena-view', session] for kind in ('keydown', 'keyup')]

    down, up = press('Space', 1)
    expected = [down, *press('KeyR', 1), up, down, ['keydown', 'Space', True, 'arena-view', 2],
                ['keyup', 'Space', False, 'arena-view', 2]]
    assert actor['keys'] == expected + (press('KeyR') + press('Space'))*2
    for client, local in ((actor, True), (peer, False)):
        connection = 2 if local else 1
        audio = [['pulse', 19, n, local, 1] for n in range(1, 13)]
        audio += [['long-empty', 19, 12, local, 1], ['long-reload-complete', 19, 12, local, connection],
                  ['pulse', 19, 13, local, connection]]
        assert client['audio'] == audio


def verify(data, folder):
    """Check both magazine histories, interruption, sound, controls and pictures offline."""
    if not __debug__:
        raise RuntimeError('Enable assertions')
    private = (r'https?://|wss?://|@|returnProof|resumeProof|profileId|127[.]0[.]0[.]1|'
               r'password|localhost|cookie|token|MR-[0-9a-f]{8}')
    assert not re.search(private, json.dumps(data), re.I)
    assert data['world'] == 'depot' and data['loopbackOnly'] is True
    assert re.fullmatch('[a-f0-9]{40}', data['commit'])
    assert re.fullmatch(r'\d+(?:\.\d+){3}', data['chrome'])
    for key in ('archiveSha256', 'serverSha256', 'inventorySha256', 'revision'):
        assert re.fullmatch('[a-f0-9]{64}', data[key])
    assert [row['team'] for row in data['rows']] == list(TEAMS)
    delayed_status = 'Ready' if data['commit'] in HINT_ONLY_BUILDS else 'Connection delayed'
    for row in data['rows']:
        assert row['rotated'] is True and row['sameSeats'] is True and row['duration'] == 1200
        assert row['sound'] == [[65, False, False, False]]*2
        count, delay = row['held']
        assert count >= 2 and delay >= 700
        check_views(row['views'], row['duration'], delayed_status)
        check_input(row)
        names = {row['team']+'-'+stage+'.webp' for stage in ('delayed', 'returned', 'loading', 'fresh')}
        assert set(row['images']) == names
        for name, checksum in row['images'].items():
            file = Path(folder)/name
            assert file.read_bytes()[8:12] == b'WEBP' and digest(file) == checksum
    return dict(rooms=2, shots=26, dryAttempts=2, interrupted=2, returns=2, reloads=2, images=8,
                pulseCues=52, emptyCues=4, reloadCues=4, extraShots=0)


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
