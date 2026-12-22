"""Begin touch controls after the 500 ms pause and release after updates restart."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lastseat_browser import SETTINGS, DEFAULT
from verify_web_package import environment, hashes, local_game

# Hold only real state events, preserving their order and contents.
GATE = """()=>{
  const pending=[];
  let active=false, started, edges=[];
  window.WebSocket=class extends WebSocket{
    constructor(...args){
      super(...args);
      this.addEventListener('message',e=>{
        if(!active||!e.isTrusted||JSON.parse(e.data).type!=='state')return;
        e.stopImmediatePropagation();
        pending.push(new MessageEvent('message',{data:e.data,origin:e.origin}));
      },true);
      window.stopFrames=()=>{edges=[];started=performance.now();active=true};
      window.continueFrames=()=>{
        const count=pending.length;
        active=false;
        for(const packet of pending.splice(0))this.dispatchEvent(packet);
        return count;
      };
    }
  };
  window.late=()=>document.getElementById('control-hint').textContent.includes('Connection delayed');
  for(const kind of ['pointerdown','pointerup']){
    addEventListener(kind,e=>started!==undefined&&edges.push([kind,e.target.closest('button')?.id,e.isTrusted,
      e.pointerType,active,late(),Math.floor(performance.now()-started)]),true);
  }
  window.sampleTouch=()=>[document.getElementById('stage').hasAttribute('data-scoped'),qa.me.crouching,
                          qa.me.activeSlot,qa.me.pulseSequence];
  window.touchLog=()=>edges.slice();
}"""


def exercise(actor, peer, errors):
    from shoulder_room import focus
    from sidestep_motion import Fingers, point

    focus(actor)
    actor.locator('#round-start').wait_for(state='hidden')
    actor.locator('#loadout-toggle').tap()
    actor.locator('#loadout-options [data-slot="27"]').tap()
    actor.wait_for_function("qa.me.activeSlot===27&&qa.me.weaponReady")
    peer.wait_for_function("qa.peer.activeSlot===27&&qa.peer.weaponReady")
    finger = Fingers(actor)
    team = actor.evaluate('qa.me.team')
    results = []
    for index, button in enumerate(('touch-scope', 'touch-crouch')):
        actor.wait_for_function('!late()&&!qa.me.crouching&&!sampleTouch()[0]')
        start = actor.evaluate('sampleTouch()')
        actor.evaluate('stopFrames()')
        actor.wait_for_function('late()')
        actor.wait_for_timeout(80)
        x, y, _ = point(actor, button)
        finger.event('Start', 1, x, y)
        actor.wait_for_timeout(55)
        queued = actor.evaluate('continueFrames()')
        actor.wait_for_function('!late()')
        finger.event('End', 1, x, y)
        actor.wait_for_timeout(310)
        observed = actor.evaluate('sampleTouch()')
        remote = peer.evaluate('[qa.peer.crouching,qa.peer.activeSlot,qa.peer.pulseSequence]')
        edges = actor.evaluate('touchLog()')
        print(team, button, start, observed, remote, edges, queued, flush=True)
        if observed[index]:
            finger.tap(button)
            actor.wait_for_function('!sampleTouch()[0]&&!qa.me.crouching')
        actor.wait_for_timeout(400)
        finger.tap(button)
        actor.wait_for_function('i=>sampleTouch()[i]', arg=index)
        if index:
            peer.wait_for_function('qa.peer.crouching')
        fresh = actor.evaluate('sampleTouch()')
        actor.wait_for_timeout(400)
        finger.tap(button)
        actor.wait_for_function('!sampleTouch()[0]&&!qa.me.crouching')
        peer.wait_for_function('!qa.peer.crouching')
        assert actor.evaluate(SETTINGS) == DEFAULT
        assert not errors, errors
        results.append(dict(team=team, control=button, queued=queued, events=edges, start=start,
                            observed=observed, remote=remote, fresh=fresh))
    return results


def run(game, receipt):
    from playwright.sync_api import sync_playwright
    from deckview_rotate import join, PAIR, WORLD, wait

    class Mobile:
        def new_page(self, **options):
            tab = browser.new_page(**options)
            tab.add_init_script(f'({GATE})()')
            return tab

    manifest = game/'SHA256SUMS'
    assert sha256(manifest.read_bytes()).hexdigest() == receipt['inventorySha256']
    files = dict({s[66:]: s[:64] for s in manifest.read_text('utf8').splitlines()},
                 SHA256SUMS=receipt['inventorySha256'])
    assert hashes(game) == files
    room, errors = 'ST-' + token_hex(4).upper(), []
    with TemporaryDirectory() as tmp, sync_playwright() as pw:
        work = Path(tmp)
        with local_game(work, game, environment(work)) as host, pw.chromium.launch(
                channel='chrome', args=['--mute-audio']) as browser:
            url = f'http://127.0.0.1:{host.port}'
            pages = [join(Mobile(), url, room, name, errors, (820, 440)) for name in ('Cloud', 'Copper')]
            for page in pages:
                wait(page, PAIR)
            rows = exercise(*pages, errors) + exercise(*pages[::-1], errors)
            version = browser.version
    assert hashes(game) == files and not errors
    return dict(commit=receipt['commit'], archive=receipt['sha256'], world=WORLD,
                revision=receipt['worlds'][WORLD], chrome=version, rows=rows)


def verify(data, receipt, reference):
    assert data['commit'] == receipt['commit'] and data['archive'] == receipt['sha256']
    assert data['world'] == 'harbor' and data['revision'] == receipt['worlds']['harbor']
    assert len(data['rows']) == 4
    for n, row in enumerate(data['rows']):
        index = n % 2
        assert row['team'] == ('cyan', 'amber')[n // 2]
        button = ('touch-scope', 'touch-crouch')[index]
        assert row['control'] == button and row['queued'] > 1
        down, up = row['events']
        assert down[:-1] == ['pointerdown', button, True, 'touch', True, True]
        assert up[:-1] == ['pointerup', button, True, 'touch', False, False]
        assert 500 <= down[-1] < up[-1]
        expected = [False, False, 27, 0]
        assert row['start'] == expected
        expected[index] = reference
        assert row['observed'] == expected and row['remote'] == expected[1:]
        expected[index] = True
        assert row['fresh'] == expected
    return sum(any(row['observed'][:2]) for row in data['rows'])


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    for key in ('game', 'receipt', 'output'):
        parser.add_argument(key, type=Path)
    parser.add_argument('--reference', action='store_true')
    args = parser.parse_args()
    if not __debug__ or args.output.exists() or args.output.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and choose a new file outside the game.')
    receipt = json.loads(args.receipt.read_bytes())
    data = run(args.game.resolve(), receipt)
    print('Unexpected late controls', verify(data, receipt, args.reference))
    with args.output.open('x', encoding='utf8', newline='\n') as stream:
        json.dump(data, stream, indent=2)
        stream.write('\n')
