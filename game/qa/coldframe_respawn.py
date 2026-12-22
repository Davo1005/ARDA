"""Tag a scoped AWP in casual play while right mouse and Space stay down."""
from argparse import ArgumentParser
from base64 import b64decode
import json
from pathlib import Path
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
from roundtrip_series import TEAMS, center, digest, focus, join, setup
from lastseat_browser import DEFAULT, SETTINGS


WATCH = """async ()=>{
  const {ArenaView}=await import('/arena.js');
  const draw=ArenaView.prototype.render;
  const stage=document.getElementById('stage'),canvas=document.getElementById('arena-view');
  const log=window.trace={blurs:0,buttons:[],frames:[],errors:0,rendered:0};
  addEventListener('blur',()=>log.blurs++);
  for(const kind of ['mousedown','mouseup','keydown','keyup'])addEventListener(kind,e=>{
    if(e.button!==2&&e.code!=='Space')return;
    if(!e.isTrusted)log.errors++;
    log.buttons.push([kind,qa.me.spawnSequence]);
  },true);
  ArenaView.prototype.render=function(p,players,yaw,t,active,...rest){
    const result=draw.call(this,p,players,yaw,t,active,...rest);
    if(!active||this.canvas!==canvas||!optic.last)return result;
    const {slot,sequence,draws,size:[w,h],focal,cross}=optic.last;
    const x=w/2,y=h/2,r=Math.min(w,h)*.47;
    const scoped=stage.hasAttribute('data-scoped');
    const expected=scoped?[[x-r,y],[x+r,y],[x,y-r],[x,y+r]]:[];
    const mag=scoped?3:1;
    if((slot!==27&&slot!==19)||!!this.scoped!==scoped||focal!==Math.min(w*.77,h*1.25)*mag||
        draws!==Number(!scoped)||JSON.stringify(cross)!==JSON.stringify(expected))log.errors++;
    log.rendered++;
    const frame=[p.spawnSequence,sequence,mag,draws,slot];
    if(JSON.stringify(frame)!==JSON.stringify(log.frames.at(-1)))log.frames.push(frame);
    return result;
  };
}"""


PHOTO = """()=>{
  const canvas=document.createElement('canvas');
  const view=document.getElementById('arena-view');
  canvas.width=600;
  canvas.height=Math.round(canvas.width*view.height/view.width);
  canvas.getContext('2d').drawImage(view,0,0,canvas.width,canvas.height);
  return canvas.toDataURL('image/webp',.86).split(',')[1];
}"""


LEDGER = """wearer=>{
  const a=wearer?qa.me:qa.peer,b=wearer?qa.peer:qa.me;
  const pick=p=>[p.activeSlot,p.spawnSequence,p.pulseSequence,p.longAmmo.loaded,p.longAmmo.reserve,
      p.hp,p.armor,p.lastLongUse?.outcome??null,p.equipSequence];
  return [pick(a),pick(b),audit.state.scores[b.team],audit.state.scores[a.team]];
}"""


def exercise(actor, peer, delay, folder):
    team = actor.evaluate('qa.me.team')
    images = {}

    def photo(name):
        path = folder/f'{team}-{delay}-{name}.webp'
        path.write_bytes(b64decode(actor.evaluate(PHOTO)))
        images[path.name] = digest(path)

    def ledger():
        a, b = actor.evaluate(LEDGER, True), peer.evaluate(LEDGER, False)
        assert a == b, (a, b)
        return a

    # Place the shooter in the open lane. The wearer turns away from
    # the opponent so the deliberate pre-tag shot cannot end the exchange.
    center(peer)
    center(actor)
    actor.locator('#loadout-toggle').click()
    actor.locator('#loadout-options [data-slot="27"]').click()
    actor.wait_for_function('qa.me.activeSlot===27&&qa.me.weaponReady')
    peer.wait_for_function('qa.peer.activeSlot===27')
    focus(actor)
    actor.keyboard.down('ArrowRight')
    actor.wait_for_timeout(700)
    actor.keyboard.up('ArrowRight')
    actor.mouse.move(710, 405)
    # Include both the shot and the separate impact cue, even on the
    # lethal frame where the target has already returned to the default slot.
    for page in (actor, peer):
        page.evaluate('''()=>{
          window.impactLog=[];
          addEventListener('prism:audio-cue', ({detail:d})=>{
            const team=audit.state.players.find(p=>p.id===d.actorId)?.team;
            impactLog.push([d.cue,team,d.slot,d.pulseSequence,d.spawnSequence]);
          });
        }''')
    actor.evaluate(WATCH)
    actor.wait_for_function('trace.frames.at(-1)?.[2]===1')
    actor.mouse.down(button='right')
    actor.wait_for_function('trace.frames.at(-1)?.[2]===3')
    actor.keyboard.down('Space')
    actor.wait_for_function('qa.me.pulseSequence===1&&qa.me.weaponReady')
    peer.wait_for_function('qa.peer.pulseSequence===1')
    before = ledger()
    print('Scoped', team, delay, flush=True)
    photo('scoped')
    spawn = before[0][1]
    damage = []
    for i in range(1, 4):
        peer.keyboard.press('Space')
        peer.wait_for_function('i=>qa.me.pulseSequence>=i', arg=i, timeout=2000)
        actor.wait_for_function('i=>qa.peer.pulseSequence===i', arg=i)
        damage.append(ledger())
        peer.wait_for_function('qa.me.weaponReady')
    actor.wait_for_function('n=>trace.frames.at(-1)?.[0]===n+1', arg=spawn, timeout=3000)
    start = actor.evaluate('performance.now()')
    actor.wait_for_timeout(980)
    held = ledger()
    photo('respawn')
    held_ms = actor.evaluate('n=>Math.round(performance.now()-n)', start)
    actor.keyboard.up('Space')
    actor.mouse.up(button='right')
    actor.wait_for_timeout(240)
    released = ledger()
    actor.locator('#loadout-toggle').click()
    actor.locator('#loadout-options [data-slot="27"]').click()
    actor.wait_for_function("qa.me.activeSlot===27&&qa.me.weaponReady&&trace.frames.at(-1)?.[4]===27")
    peer.wait_for_function('qa.peer.activeSlot===27')
    back = ledger()
    actor.keyboard.down('ArrowRight')
    actor.wait_for_timeout(700)
    actor.keyboard.up('ArrowRight')
    actor.mouse.move(710, 405)
    actor.mouse.down(button='right')
    actor.wait_for_function('trace.frames.at(-1)?.[2]===3')
    photo('fresh')
    actor.keyboard.press('Space')
    actor.wait_for_function('qa.me.weaponReady&&qa.me.pulseSequence===2')
    peer.wait_for_function('qa.peer.pulseSequence===2')
    actor.mouse.up(button='right')
    actor.wait_for_function('trace.frames.at(-1)?.[2]===1')
    actor.wait_for_timeout(400)
    fresh = ledger()
    trace = actor.evaluate('trace')
    print('Rescoped', team, trace['frames'], flush=True)
    commands = [p.evaluate("audit.sent.filter(c=>c[1]!=='input').map(c=>c.slice(1,3))") for p in (actor, peer)]
    for p in (actor, peer):
        assert p.evaluate(SETTINGS) == DEFAULT
        assert p.evaluate("audit.state.phase==='playing'&&audit.state.activeCount===2&&!audit.state.heldCount"
                          "&&!audit.state.gunGame&&audit.state.roomConfig.mode==='casual'")
    return dict(team=team, delay=delay, lag=actor.evaluate('[Math.min(...qa.lag),Math.max(...qa.lag)]'),
                before=before, damage=damage, held=held, heldMs=held_ms, released=released,
                back=back, fresh=fresh, trace=trace, images=images, commands=commands,
                cues=[p.evaluate('impactLog') for p in (actor, peer)])


def verify(data, folder):
    assert data['mode'] == 'casual' and data['world'] == 'depot' and data['sound'] == DEFAULT
    assert [(row['team'], row['delay']) for row in data['rows']] == list(zip(TEAMS, (0, 160)))
    rendered = 0
    for row in data['rows']:
        team, delay = row['team'], row['delay']
        low, high = row['lag']
        assert delay-2 <= low <= high and (delay or high == 0)
        a, b = row['before'][0][1], row['before'][1][1]
        c = a+1
        # Each ledger contains the wearer's state, the opponent, and their
        # scores in opponent-first order. Both tabs must agree at capture.
        def shooter(shots):
            return [19, b, shots, 12-shots, 24, 100, 50, 'hit' if shots else None, 0]

        def awp(spawn, shots, loaded, hp=100, armor=50):
            return [27, spawn, shots, loaded, 10, hp, armor, 'miss', 1]

        assert row['before'] == [awp(a, 1, 4), shooter(0), 0, 0]
        respawn = [[19, c, 1, 12, 24, 100, 50, 'miss', 0], shooter(3), 1, 0]
        assert row['damage'] == [[awp(a, 1, 4, 100, 0), shooter(1), 0, 0],
                                 [awp(a, 1, 4, 50, 0), shooter(2), 0, 0], respawn]
        assert row['heldMs'] >= 975 and row['held'] == row['released'] == respawn
        assert row['back'] == [awp(c, 1, 5), shooter(3), 1, 0]
        assert row['fresh'] == [awp(c, 2, 4), shooter(3), 1, 0]
        assert row['commands'] == [[['equip', 27], ['pulse', None]]*2, [['pulse', None]]*3]
        # Older Coldframe receipts predate the event recorder.
        if 'cues' in row:
            opponent = 'amber' if team == 'cyan' else 'cyan'
            expected = [['pulse', team, 27, 1, a]]
            expected.extend([kind, opponent, 19, k, b] for k in (1, 2, 3) for kind in ('pulse', 'long-hit'))
            expected.extend([['swap', team, 27, 1, c], ['pulse', team, 27, 2, c]])
            assert row['cues'] == [expected, expected], row['cues']
        trace = row['trace']
        assert trace['blurs'] == trace['errors'] == 0
        assert trace['buttons'] == [['mousedown', a], ['keydown', a], ['keyup', c], ['mouseup', c],
                                    ['mousedown', c], ['keydown', c], ['keyup', c], ['mouseup', c]]
        # spawn, shot sequence, magnification, foreground draw count, slot
        assert trace['frames'] == [
            [a, 0, 1, 1, 27], [a, 0, 3, 0, 27], [a, 1, 3, 0, 27], [c, 1, 1, 1, 19],
            [c, 1, 1, 1, 27], [c, 1, 3, 0, 27], [c, 2, 3, 0, 27], [c, 2, 1, 1, 27]]
        assert trace['rendered'] >= len(trace['frames'])
        rendered += trace['rendered']
        names = {f'{team}-{delay}-{phase}.webp' for phase in ('scoped', 'respawn', 'fresh')}
        assert set(row['images']) == names
        for name in names:
            assert digest(Path(folder)/name) == row['images'][name]
    return dict(rooms=2, tags=2, freshScopes=2, shots=10, rendered=rendered)


def run(game, receipt, out):
    from playwright.sync_api import sync_playwright
    from carryover_scope import OBSERVE
    from shoulder_room import WATCH as LAG
    from verify_web_package import environment, local_game, hashes
    inventory = game/'SHA256SUMS'
    assert digest(inventory) == receipt['inventorySha256']
    assert hashes(game) == dict({s[66:]: s[:64] for s in inventory.read_text('utf8').splitlines()},
                                SHA256SUMS=receipt['inventorySha256'])
    out.mkdir(exist_ok=False, parents=True)
    rows, errors = [], []
    with TemporaryDirectory() as tmp, sync_playwright() as pw:
        work = Path(tmp)
        with local_game(work, game, environment(work)) as server, pw.chromium.launch(
                channel='chrome', args=['--mute-audio']) as browser:
            for seat, delay in ((0, 0), (1, 160)):
                tabs = setup(browser, f'http://127.0.0.1:{server.port}', errors)
                actor, peer = tabs[seat], tabs[1-seat]
                actor.evaluate(LAG, delay)
                peer.evaluate(LAG, 0)
                actor.evaluate(OBSERVE)
                join(tabs, 'casual', 'CR-'+token_hex(4).upper())
                for p in tabs:
                    p.wait_for_function('qa.me&&qa.peer')
                    assert p.evaluate('qa.revision') == receipt['worlds']['depot']
                rows.append(exercise(actor, peer, delay, out))
                assert not errors, errors
                for p in tabs:
                    p.context.close()
            return dict(commit=receipt['commit'], archiveSha256=receipt['sha256'],
                        serverSha256=receipt['serverSha256'], chrome=browser.version, mode='casual',
                        world='depot', worldRevision=receipt['worlds']['depot'], sound=DEFAULT, rows=rows)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    for arg in ('game','receipt','out'):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    if not __debug__ or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and use an unused output directory.')
    report = run(args.game.resolve(), json.loads(args.receipt.read_bytes()), args.out.resolve())
    print(verify(report, args.out))
    (args.out/'summary.json').write_text(json.dumps(report, separators=(',', ':'))+'\n', 'utf8')
