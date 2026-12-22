"""Exercise retryable Return and keyboard focus on a narrow lobby."""
from argparse import ArgumentParser
from pathlib import Path
from secrets import token_hex
from tempfile import TemporaryDirectory
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from changeover_retry import PROOF, SETTINGS, DEFAULT, drop, restored, seat, stamp, ui, wait_pair
from respite_expiry import join, page

PHONE = {'width': 320, 'height': 700}


def run(game, receipt):
    from playwright.sync_api import sync_playwright
    from verify_web_package import hashes, local_game, environment

    class Mobile:
        def new_page(self, **kwargs):
            return browser.new_context(**kwargs, has_touch=True, is_mobile=True).new_page()

    assert stamp(game/'SHA256SUMS') == receipt['inventorySha256']
    inventory = dict({s[66:]: s[:64] for s in (game/'SHA256SUMS').read_text('utf8').splitlines()},
                     SHA256SUMS=receipt['inventorySha256'])
    assert hashes(game) == inventory
    rows, errors = [], []
    with TemporaryDirectory() as tmp, sync_playwright() as pw:
        work = Path(tmp)
        with local_game(work, game, environment(work)) as server, pw.chromium.launch(
                channel='chrome', args=['--mute-audio']) as browser:
            url = f'http://127.0.0.1:{server.port}'
            room = 'RT-' + token_hex(4).upper()
            pages = [page(Mobile(), url, name, errors) for name in ('Cloud', 'Copper')]
            join(pages[0], room)
            pages[0].locator('#inspect-waiting').wait_for(state='visible')
            join(pages[1], room)
            for i, pane in enumerate(('settings', 'loadout')):
                actor, peer = pages[i], pages[1 - i]
                wait_pair(actor, peer)
                actor.bring_to_front()
                previous, other = seat(actor), seat(peer)
                drop(actor, peer)
                actor.set_viewport_size(PHONE)
                actor.locator(f'[data-pane={pane}]').tap()
                assert not actor.locator('#join').is_visible()
                button = actor.locator('#reconnect-game')
                button.scroll_into_view_if_needed()
                before = ui(actor)
                actor.route('**/api/identity/me', lambda route: route.fulfill(
                    status=503, content_type='application/json', body='{}'), times=1)
                actor.evaluate('''() => {
                    window.retryTaps = [];
                    document.addEventListener('click', event => {
                        if (event.target.closest('#reconnect-game')) retryTaps.push(Math.round(event.timeStamp));
                    }, true);
                }''')
                with actor.expect_response(lambda r: r.url.endswith('/api/identity/me') and r.status == 503):
                    button.tap()
                # The shared page observer also counts the deliberately interrupted lookup.
                assert errors == ['server']
                errors.clear()
                actor.wait_for_function("qa.read().status==='retry'&&qa.read().enabled")
                assert actor.evaluate(PROOF) == previous[-1] and ui(actor)['opens'] == before['opens']
                button.scroll_into_view_if_needed()
                pose = button.evaluate("""b=>{
                  const r=b.getBoundingClientRect(),s=document.getElementById('reconnect-status');
                  return [document.getElementById('lobby').dataset.view,innerWidth,
                          document.documentElement.scrollWidth-innerWidth,r.left>=0&&r.right<=innerWidth,
                          s.checkVisibility()&&s.scrollWidth<=s.clientWidth,
                          b.contains(document.elementFromPoint(r.left+r.width/2,r.top+r.height/2))];
                }""")
                print(previous[3], pose, flush=True)
                # Chrome groups an immediate second tap into the same double click.
                # A duplicate may not submit. A distinct retry must submit exactly once.
                button.tap()
                actor.wait_for_timeout(150)
                details = actor.evaluate('qa.clicks.slice(-2).map(c=>c[2])')
                status = ui(actor)
                taps = actor.evaluate('retryTaps')
                print('retry', previous[3], 'tap times', taps, 'click counts', details,
                      'enabled', status['enabled'], 'opens', status['opens'] - before['opens'], flush=True)
                assert len(taps) == 2 and details == [1, 2]
                assert status['enabled'] and status['opens'] == before['opens']
                actor.wait_for_timeout(650)
                button.tap()
                assert actor.evaluate('qa.clicks.at(-1)') == ['reconnect-game', True, 1]
                restored(actor, peer, previous, other)
                assert actor.evaluate(SETTINGS) == DEFAULT
                rows.append(dict(team=previous[3], layout=pose, clicks=details+[1], opens=ui(actor)['opens']-before['opens']))
            for p in pages:
                p.context.close()
            version = browser.version
    assert not errors and hashes(game) == inventory
    return dict(archive=receipt['sha256'], browser=version, viewport=PHONE, rows=rows)


def verify(data, receipt):
    assert data['archive'] == receipt['sha256'] and data['viewport'] == PHONE
    assert data['rows'] == [dict(team=t, clicks=[1, 2, 1], layout=[p, 320, 0, True, True, True], opens=1)
                            for t, p in [('cyan', 'settings'), ('amber', 'loadout')]]
    return len(data['rows'])


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    for key in ('game', 'receipt', 'output'):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    if not __debug__ or args.output.exists() or args.output.resolve().is_relative_to(args.game.resolve()):
        parser.error('Use a new file outside the game and enable assertions.')
    receipt = json.loads(args.receipt.read_bytes())
    data = run(args.game.resolve(), receipt)
    print('Successful narrow retries', verify(data, receipt))
    with args.output.open('x', encoding='utf8', newline='\n') as stream:
        json.dump(data, stream, indent=2)
        stream.write('\n')
