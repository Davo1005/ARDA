"""Check native repeat activation during Join, Resume and a delayed Return preflight."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory

OLD = '7ea40cca67a066513b0e54181c4324b81871c766253465630247203516e8dcd2'
NEW = '5fe6f41eddb7e93077d63d4f65d05b35e32d3ddd78a2a75d9a2ea93f83cfc88b'
BUTTONS = ('join', 'resume', 'reconnect-game', 'cancel-return')
TRIALS = ('hold-Enter', 'hold-Space', 'Enter', 'Space', 'click')

# Hold just the local preflight, after startup. No cookie, proof, room,
# player identity or packet is copied to the observations.
WATCH = """()=>{
  const native=window.fetch,controls='#join,#resume,#reconnect-game,#cancel-return';
  const q=window.actions={delay:false,checks:0,log:[],cancelled:0};
  window.fetch=function(input,options){
    if(!q.delay||new URL(input.url??input,location.href).pathname!=='/api/identity/me')
      return native.apply(this,arguments);
    q.checks++;
    return new Promise((resolve,reject)=>{
      const stop=()=>{q.cancelled++;q.fail=null;reject(new DOMException('Cancelled','AbortError'))};
      q.fail=()=>{
        options?.signal?.removeEventListener('abort',stop);
        q.fail=null;
        resolve(new Response('{}',{status:503,headers:{'Content-Type':'application/json'}}));
      };
      options?.signal?.addEventListener('abort',stop,{once:true});
    });
  };
  addEventListener('keydown',e=>{
    const b=e.target.closest?.(controls);
    if(!b||!['Enter','Space'].includes(e.code))return;
    const row=['key',b.id,e.code,e.repeat,e.isTrusted,false];
    q.log.push(row);
    setTimeout(()=>row[5]=e.defaultPrevented,0);
  },true);
  addEventListener('click',e=>{
    const b=e.target.closest?.(controls);
    if(b)q.log.push(['click',b.id,e.detail,e.isTrusted]);
  },true);
  q.mark=()=>{q.log=[];q.n=q.checks;q.c=q.cancelled;q.o=qa.opens};
  q.read=()=>({events:q.log,checks:q.checks-q.n,aborts:q.cancelled-q.c,
    opens:qa.opens-q.o,pending:!!q.fail,released:!document.querySelector('#released').hidden,
    ready:qa.read().joinReady,seat:!!sessionStorage.getItem('prism-yard.room-return.v1')});
}"""


def exercise(page, button):
    records = []
    keys = page.keyboard
    target = page.locator('#'+button)
    for action in TRIALS:
        if button == 'resume':
            if not target.is_visible():
                page.locator('#arena-view').focus()
                keys.press('Escape')
        if button == 'cancel-return':
            page.locator('#reconnect-game').click()
            page.wait_for_function('!!actions.fail')
        target.wait_for(state='visible')
        page.evaluate('actions.mark()')
        if action.startswith('hold-'):
            key = action[5:]
            page.evaluate('()=>{document.body.tabIndex=-1;document.body.focus()}')
            keys.down(key)
            target.focus()
            keys.down(key)
            keys.up(key)
        elif action == 'click':
            target.click()
        else:
            target.press(action)
        page.wait_for_timeout(60)
        result = page.evaluate('actions.read()')
        records.append(dict(button=button, action=action, **result))
        print(button, action, result['events'], result['checks'], result['aborts'], flush=True)
        if button == 'join' and result['pending']:
            page.evaluate('actions.fail()')
            page.wait_for_function('qa.read().joinReady')
        if button in ('reconnect-game', 'cancel-return'):
            if result['pending']:
                page.locator('#cancel-return').click()
            page.wait_for_function('qa.read().joinReady&&qa.read().enabled&&!actions.fail')
    return records


def verify(report, *, candidate=NEW):
    """Validate both the unpatched reference and the candidate using only JSON."""
    if not __debug__:
        raise RuntimeError('Enable Python assertions')
    reference = report['reference']
    assert type(reference) is bool and report['overlay'] is False
    assert report['client'] == (OLD if reference else candidate)
    assert report['returned'] is True
    assert len(report['inventory']) == 64 and all(c in '0123456789abcdef' for c in report['inventory'])
    pairs = [(button, action) for button in BUTTONS for action in TRIALS]
    assert [(r['button'], r['action']) for r in report['rows']] == pairs
    for row in report['rows']:
        button, action = row['button'], row['action']
        repeated = action.startswith('hold-')
        prevented = repeated and (not reference or button == 'resume')
        events = []
        if action != 'click':
            events.append(['key', button, action.removeprefix('hold-'), repeated, True, prevented])
        if not prevented:
            events.append(['click', button, int(action == 'click'), True])
        assert row['events'] == events, (button, action)
        start = button in ('join', 'reconnect-game') and not prevented
        stop = button == 'cancel-return' and not prevented
        pending = start or (button == 'cancel-return' and prevented)
        assert [row['checks'], row['aborts'], row['opens']] == [int(start), int(stop), 0]
        assert row['pending'] is pending and row['ready'] is not pending
        assert row['released'] is (button == 'resume' and prevented)
        assert row['seat'] is (button != 'join')


def run(game, out, reference, *, candidate=NEW):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from playwright.sync_api import sync_playwright
    from switchyard_pending import prepare
    from changeover_retry import wait_pair, drop
    from verify_web_package import environment, hashes, local_game
    game, out = game.resolve(), out.resolve()
    inventory = (game/'SHA256SUMS').read_bytes()
    expected = {line[66:]:line[:64] for line in inventory.decode().splitlines()}
    expected['SHA256SUMS'] = sha256(inventory).hexdigest()
    assert hashes(game) == expected
    client = expected['wwwroot/client.js']
    assert client == (OLD if reference else candidate)
    out.mkdir(parents=True, exist_ok=True)
    rows, errors = [], []
    with TemporaryDirectory(prefix='arda-buttons-') as temp, sync_playwright() as pw:
        work = Path(temp)
        with local_game(work, game, environment(work)) as server, pw.chromium.launch(
                channel='chrome', args=['--mute-audio','--disable-background-networking']) as browser:
            class Pages:
                def new_page(self, **options):
                    return browser.new_context(**options).new_page()
            url = f'http://127.0.0.1:{server.port}'
            room = 'FB-'+token_hex(4).upper()
            actor = prepare(Pages(), url, 'Cloud', room, errors)
            actor.evaluate(WATCH)
            actor.evaluate('actions.delay=true')
            rows += exercise(actor, 'join')
            actor.evaluate('actions.delay=false')
            actor.locator('#join').press('Enter')
            actor.locator('#inspect-waiting').wait_for(state='visible')
            peer = prepare(Pages(), url, 'Copper', room, errors)
            peer.locator('#join').click()
            wait_pair(actor, peer)
            actor.bring_to_front()
            actor.locator('#round-start').wait_for(state='hidden')
            rows += exercise(actor, 'resume')
            drop(actor, peer)
            actor.evaluate('actions.delay=true')
            rows += exercise(actor, 'reconnect-game')
            rows += exercise(actor, 'cancel-return')
            actor.evaluate('actions.delay=false')
            actor.locator('#reconnect-game').press('Enter')
            actor.wait_for_function('qa.welcome?.returned&&qa.socket.readyState===1')
            wait_pair(actor, peer)
            assert not errors, errors
            report = dict(reference=reference, chrome=browser.version, client=client, returned=True,
                          inventory=expected['SHA256SUMS'], overlay=False, rows=rows)
    verify(report, candidate=candidate)
    (out/'summary.json').write_bytes((json.dumps(report, indent=2)+'\n').encode())


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('player', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('--reference', action='store_true')
    parser.add_argument('--candidate-sha256', default=NEW, help='Pinned client.js digest for a later build')
    args = parser.parse_args()
    if not __debug__:
        parser.error('Enable Python assertions')
    run(args.player, args.out, args.reference, candidate=args.candidate_sha256)
