"""Gate desktop opening shot and reload receipts without changing either client's commands."""
from argparse import ArgumentParser
from base64 import b64encode
import json
from pathlib import Path
import re
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
from roundtrip_series import TEAMS, digest, focus, join

WATCH = """()=>{
  const q=window.g={cmd:[],events:[],cues:[],holds:[]},queue=[];
  const b=document.getElementById('reload-device'), canvas=document.getElementById('arena-view');
  const t=()=>Math.round(performance.now());
  const ammo=p=>{
    const a=p.longAmmo;
    return [p.pulseSequence,a.loaded,a.reserve,a.reloadStartedSequence,a.reloadCompletedSequence,a.reloading];
  };
  const ready=()=>b.getAttribute('aria-disabled')==='false';
  const paused=()=>document.getElementById('control-hint').textContent.includes('Connection delayed');
  const locked=()=>document.pointerLockElement===canvas;
  q.state=()=>[...ammo(audit.me),ready(),paused(),locked(),document.activeElement===canvas,q.cmd.length];
  q.rival=()=>ammo(audit.other);
  q.open=()=>{q.wait=true;q.at=t();q.shot=false};
  addEventListener('prism:audio-cue',({detail:d})=>{
    if(['pulse','long-empty','long-reload-complete','long-hit'].includes(d.cue))
      q.cues.push([d.cue,d.slot,d.pulseSequence,d.actorId===d.listenerId]);
  });
  for(const type of ['mousedown','mouseup','click','keydown','keyup']){
    addEventListener(type,e=>{
      if(!q.stage||!(e.target===b||e.target===canvas))return;
      if(e.code&&!['Space','KeyR'].includes(e.code))return;
      q.events.push([q.stage,e.type,e.code||(e.target===b?'button':'arena'),!!e.repeat,
        e.isTrusted,locked(),paused(),ready()]);
    },true);
  }
  window.WebSocket=class extends WebSocket{
    constructor(...args){
      super(...args);
      this.addEventListener('message',e=>{
        if(!q.wait||!e.isTrusted)return;
        const s=JSON.parse(e.data);
        if(s.type!=='state')return;
        e.stopImmediatePropagation();
        const p=s.players.find(p=>p.id===audit.id);
        queue.push([e.data,p.pulseSequence]);
        if(p.pulseSequence>audit.me.pulseSequence)q.shot=true;
      });
      q.flush=(one=false)=>{
        const initial=audit.me.pulseSequence;
        let n=0;
        while(queue.length){
          const [data,sequence]=queue.shift();
          this.dispatchEvent(new MessageEvent('message',{data}));
          n++;
          if(one&&sequence>initial)break;
        }
        q.holds.push([q.stage,n,t()-q.at]);
        q.wait=one;
      };
    }
    send(raw){
      const m=JSON.parse(raw);
      if(['pulse','reload','equip'].includes(m.type)){
        if(m.seenSlot!==19||m.seenEquip!==audit.me.equipSequence||m.seenSpawn!==audit.me.spawnSequence)
          throw Error('wrong weapon receipt');
        q.cmd.push([q.stage,m.type,t()-q.at,...ammo(audit.me)]);
      }
      super.send(raw);
    }
  };
}"""


def trial(pages, index, out):
    from changeover_tabs import CARD, picture
    from lastseat_browser import SETTINGS
    a, b = pages[index], pages[1-index]
    focus(a)
    team = TEAMS[index]
    assert a.evaluate('audit.me.team') == b.evaluate('audit.other.team') == team
    a.wait_for_function('audit.me.weaponReady && audit.me.activeSlot===19')
    row = dict(team=team, images={}, states={})
    key, mouse = a.keyboard, a.mouse

    def snap(name):
        row['states'][name] = [a.evaluate('g.state()'), b.evaluate('g.rival()')]
        print(team, name, *row['states'][name], flush=True)

    def photo(name):
        file = team+'-'+name+'.webp'
        c = a.locator('#arena-view').bounding_box()
        clip = dict(x=c['x']+c['width']*.43, y=c['y']+c['height']*.22,
                    width=c['width']*.57, height=c['height']*.78)
        if name in ('partial', 'duplicate'):
            clip = a.locator('#reload-device').bounding_box()
        png = a.screenshot(clip=clip, mask=[a.locator('.player-tag'), a.locator('.hud-room')])
        row['images'][file] = picture(out, file, a.evaluate(CARD, b64encode(png).decode('ascii')))

    def button():
        rect = a.locator('#reload-device').bounding_box()
        return [rect[k]+rect[s]/2 for k,s in [('x','width'), ('y','height')]]

    def both(n):
        for p, seat in ((a,'me'), (b,'other')):
            p.wait_for_function('n=>audit.'+seat+'.longAmmo.reloadCompletedSequence===n&&audit.'+seat+'.weaponReady', arg=n)
        a.wait_for_timeout(280)

    def repeat():
        key.down('r')
        key.down('r')
        key.up('r')
        key.press('r')

    ids = [p.evaluate('[audit.state.roundId,audit.state.matchId,audit.id,audit.me.spawnSequence]') for p in (a,b)]
    for p in (a,b):
        p.evaluate('g.cmd=[];g.cues=[];g.events=[];g.holds=[]')
    snap('start')
    # Mouse Reload while Space remains held. Let the first shot reach the
    # second browser before the click, but keep the shooter's readout full.
    spot = button()
    mouse.move(*spot)
    a.evaluate("g.stage='button'; g.open()")
    key.down('Space')
    a.wait_for_function('g.shot', polling=5)
    mouse.click(*spot)
    repeat()
    b.wait_for_function('audit.other.longAmmo.reloading')
    snap('request')
    a.evaluate('g.flush(true)')
    snap('partial')
    repeat()
    snap('duplicate')
    photo('partial')
    a.evaluate('g.flush()')
    a.wait_for_function('audit.me.longAmmo.reloading')
    key.press('r')
    photo('button')
    both(1)
    snap('button')
    key.up('Space')

    # Begin a mouse press with a valid pending opening shot, then let it
    # expire. Releasing it after the feed resumes cannot accept an old press.
    mouse.move(*button())
    a.evaluate("g.stage='stale'; g.open()")
    key.down('Space')
    mouse.down()
    a.wait_for_timeout(570)
    a.wait_for_function("g.state()[7] && document.getElementById('pulse-status').textContent==='Connection delayed'")
    repeat()
    snap('delayed')
    photo('delayed')
    a.evaluate('g.flush()')
    a.wait_for_function('!g.state()[7]&&g.state()[6]')
    mouse.up()
    a.wait_for_timeout(320)
    snap('cancelled')
    key.up('Space')
    mouse.click(*button())
    both(2)
    snap('recovered')

    # A real pointer lock gives the held left button to the arena. Request
    # using R while the full magazine is still visible, no DOM dispatch.
    a.evaluate('g.stage=null')
    a.locator('#arena-view').click()
    a.wait_for_function('document.pointerLockElement===document.getElementById("arena-view")')
    a.evaluate("g.stage='locked'; g.open()")
    mouse.down()
    a.wait_for_function('g.shot', polling=5)
    repeat()
    b.wait_for_function('audit.other.longAmmo.reloading')
    snap('lockedRequest')
    a.evaluate('g.flush(true)')
    snap('lockedPartial')
    repeat()
    snap('lockedDuplicate')
    photo('duplicate')
    a.evaluate('g.flush()')
    a.wait_for_function('audit.me.longAmmo.reloading')
    key.press('r')
    photo('locked')
    both(3)
    snap('held')
    mouse.up()
    a.evaluate("g.stage='fresh';g.at=Math.round(performance.now())")
    mouse.down()
    mouse.up()
    for p, seat in ((a,'me'), (b,'other')):
        p.wait_for_function('audit.'+seat+'.pulseSequence===4 && audit.'+seat+'.weaponReady')
    a.wait_for_timeout(270)
    snap('fresh')
    photo('fresh')
    row['actor'], row['rival'] = [p.evaluate('()=>({cmd:g.cmd,cues:g.cues,holds:g.holds,events:g.events})') for p in (a,b)]
    print(team, row['actor']['holds'], 'commands', len(row['actor']['cmd']), flush=True)
    row['sound'] = [p.evaluate(SETTINGS) for p in (a,b)]
    assert ids == [p.evaluate('[audit.state.roundId,audit.state.matchId,audit.id,audit.me.spawnSequence]') for p in (a,b)]
    a.evaluate("g.stage=null;document.exitPointerLock()")
    a.wait_for_function('!document.pointerLockElement')
    return row


def run(game, receipt, out):
    from playwright.sync_api import sync_playwright
    from verify_web_package import environment, hashes, local_game
    from safestop_browser import DRIVER
    from safestop_audio import skip
    from frontline_load_check import register
    from lastseat_browser import ACTIVATION
    inventory = game/'SHA256SUMS'
    assert digest(inventory) == receipt['inventorySha256']
    assert digest(game/'PrismYard.Server.dll') == receipt['serverSha256']
    expected = {s[66:]: s[:64] for s in inventory.read_text('utf8').splitlines()}
    expected['SHA256SUMS'] = digest(inventory)
    assert hashes(game) == expected
    out.mkdir(parents=True)
    pages, errors = [], []
    with TemporaryDirectory() as tmp, sync_playwright() as pw:
        work = Path(tmp)
        with local_game(work, game, environment(work)) as host, pw.chromium.launch(
                channel='chrome', args=['--mute-audio']) as browser:
            url = f'http://127.0.0.1:{host.port}'
            for alias in ('Copper','Willow'):
                p = browser.new_page(viewport=dict(width=1280, height=800))
                p.set_default_timeout(11000)
                p.on('pageerror', lambda _: errors.append('page'))
                register(p, url)
                p.goto(url+'/?world=depot', wait_until='domcontentloaded')
                skip(p)
                p.evaluate(WATCH)
                p.evaluate(DRIVER)
                p.evaluate(ACTIVATION)
                p.locator('#player-name').fill(alias)
                pages.append(p)
            join(pages, 'gun-game', 'FD-'+token_hex(4))
            for p in pages:
                assert p.evaluate('audit.state.mapRevision') == receipt['worlds']['depot']
                assert p.evaluate('audit.state.players.length===2&&audit.state.players.every(p=>!p.isBot)')
                p.wait_for_function("qaAudio?.context?.state==='running'&&qaAudio.longEmitterCues")
            rows = [trial(pages, i, out) for i in range(2)]
            for p in pages:
                p.context.close()
            version = browser.version
    assert not errors and hashes(game) == expected
    return dict(commit=receipt['commit'], archiveSha256=receipt['sha256'], serverSha256=receipt['serverSha256'],
                inventorySha256=receipt['inventorySha256'], world='depot', revision=receipt['worlds']['depot'],
                loopbackOnly=True, chrome=version, rows=rows)


PRIOR = 'a31ef522edcc3dce70f9e5b118ad591fdccd3930'


def full(n):
    return [n, 12, 24-n, n, n, False]


def spent(n):
    return [n+1, 11, 24-n, n, n, False]


def loading(n):
    return [n+1, 11, 24-n, n+1, n, True]


def check_states(row, prior):
    # Every row pairs the shooter's HUD and the rival's live view of that
    # same magazine. No ammunition is predicted during the split delivery.
    states = {}

    def need(name, local, requests, peer=None, enabled=False, paused=False, lock=False):
        states[name] = [[*local, enabled, paused, lock, True, requests], peer or local]

    extra = 2 if prior else 0
    need('start', full(0), 0)
    need('request', full(0), 2, loading(0))
    need('partial', spent(0), 2, loading(0), prior)
    need('duplicate', spent(0), 2+extra, loading(0), prior)
    need('button', full(1), 2+extra)
    need('delayed', full(1), 3+extra, spent(1), paused=True)
    need('cancelled', spent(1), 3+extra, enabled=True)
    need('recovered', full(2), 4+extra)
    need('lockedRequest', full(2), 6+extra, loading(2), lock=True)
    need('lockedPartial', spent(2), 6+extra, loading(2), prior, lock=True)
    need('lockedDuplicate', spent(2), 6+2*extra, loading(2), prior, lock=True)
    need('held', full(3), 6+2*extra, lock=True)
    need('fresh', spent(3), 7+2*extra, enabled=True, lock=True)
    assert row['states'].keys() == states.keys()
    for name, expected in states.items():
        assert row['states'][name] == expected, (row['team'], name, row['states'][name], expected)


def check_events(events, prior):
    assert all(e[4] and e[5] == (e[0] in ('locked','fresh')) for e in events)
    assert [e[0] for e in events] == ['button']*17 + ['stale']*13 + ['locked']*15 + ['fresh']*3
    assert [e[1:3] for e in events if e[2] != 'KeyR'] == [
        ['keydown','Space'], ['mousedown','button'], ['mouseup','button'], ['click','button'], ['keyup','Space'],
        ['keydown','Space'], ['mousedown','button'], ['mouseup','button'], ['click','button'], ['keyup','Space'],
        ['mousedown','button'], ['mouseup','button'], ['click','button'],
    ] + [['mousedown','arena'], ['mouseup','arena'], ['click','arena']]*2
    assert [e[7] for e in events if e[2] == 'button'] == [True]*9
    repeated = [('keydown',False),('keydown',True),('keyup',False),('keydown',False),('keyup',False)]
    single = [('keydown',False),('keyup',False)]
    r = [e for e in events if e[2] == 'KeyR']
    assert [(e[1],e[3]) for e in r] == (repeated*2+single) + repeated + (repeated*2+single)
    assert [e[6] for e in r] == [False]*12+[True]*5+[False]*12
    assert [e[7] for e in r] == [False]*5+[prior]*5+[False]*7+[True]+[False]*4+[prior]*5+[False]*2


def check_commands(row, prior):
    actor, rival = row['actor'], row['rival']
    assert not any(rival[k] for k in ('cmd','holds','events'))
    check_events(actor['events'], prior)
    holds = actor['holds']
    assert [h[0] for h in holds] == ['button','button','stale','locked','locked']
    assert all(n > 0 and elapsed > 0 for _,n,elapsed in holds)
    assert holds[0][2] < 500 and holds[3][2] < 500 and holds[2][2] >= 500
    for stage, n in [('button',0),('stale',1),('locked',2),('fresh',3)]:
        calls = [c for c in actor['cmd'] if c[0] == stage]
        assert len(calls) == {'button':2+2*prior, 'stale':2, 'locked':2+2*prior, 'fresh':1}[stage]
        expected = [['pulse',*full(n)]]
        if stage in ('button','locked'):
            expected.append(['reload',*full(n)])
            if prior:
                expected += [['reload',*spent(n)]]*2
            split = holds[0 if not n else 3][2]
            assert calls[1][2] <= split and all(c[2] >= split for c in calls[2:])
        if stage == 'stale':
            expected.append(['reload',*spent(n)])
            assert calls[1][2] >= holds[2][2]+300
        assert [c[1:2]+c[3:] for c in calls] == expected
        assert [c[2] for c in calls] == sorted(c[2] for c in calls) and calls[0][2] >= 0
    assert len(actor['cmd']) == 7+4*prior
    for client, listener in [(actor,True),(rival,False)]:
        assert client['cues'] == [[cue,19,n,listener] for n in range(1,5)
                                  for cue in ('pulse','long-reload-complete')][:-1]


def verify(data, folder):
    assert __debug__ and data['loopbackOnly'] and data['world'] == 'depot'
    assert re.fullmatch('[a-f0-9]{40}', data['commit'])
    assert re.fullmatch(r'\d+(?:\.\d+){3}', data['chrome'])
    for key in ('archiveSha256', 'serverSha256', 'inventorySha256', 'revision'):
        assert re.fullmatch('[a-f0-9]{64}', data[key])
    prior = data['commit'] == PRIOR
    assert [r['team'] for r in data['rows']] == list(TEAMS)
    for row in data['rows']:
        assert row['sound'] == [[65,False,False,False]]*2
        check_states(row, prior)
        check_commands(row, prior)
        names = {row['team']+'-'+stage+'.webp' for stage in ('partial','button','delayed','duplicate','locked','fresh')}
        assert set(row['images']) == names
        for name, stamp in row['images'].items():
            file = Path(folder)/name
            assert file.read_bytes()[8:12] == b'WEBP' and digest(file) == stamp
    return dict(teams=2, shots=8, earlyReloads=4, staleCancelled=2, reloads=6,
                reloadRequests=6+8*prior, duplicateRequests=8*prior, pulseCues=16, reloadCues=12, images=12)



if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    for arg in ('game', 'receipt', 'out'):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    if not __debug__ or args.out.exists() or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and use a new directory outside the game.')
    report = run(args.game.resolve(), json.loads(args.receipt.read_bytes()), args.out.resolve())
    (args.out/'summary.json').write_bytes((json.dumps(report, separators=(',', ':'))+'\n').encode())
    print(verify(report, args.out))
