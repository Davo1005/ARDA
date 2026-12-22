"""Follow a declined Return from each secondary menu to a new, playable seat."""
from argparse import ArgumentParser
from pathlib import Path
from secrets import token_hex
from tempfile import TemporaryDirectory
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from changeover_retry import OBSERVE, PROOF, SETTINGS, DEFAULT, drop, restored, seat, stamp, ui, wait_pair
from respite_expiry import FREE, join, page

PANELS = ('settings', 'friends', 'loadout')
TEAMS = ('cyan', 'amber')


def trial(actor, peer, room, panel, reference, errors, images):
    from foyer_room import WATCH, skip, focus

    wait_pair(actor, peer)
    old, other = seat(actor), seat(peer)
    drop(actor, peer)
    # A new same-origin tab inherits the opener's return, then has its own storage.
    with actor.expect_popup() as event:
        actor.evaluate('()=>{window.open("about:blank","_blank")}')
    copy = event.value
    copy.set_default_timeout(9000)
    copy.on('pageerror', lambda _: errors.append('page'))
    copy.add_init_script(f'({WATCH})(false);({OBSERVE})()')
    copy.goto(actor.url, wait_until='domcontentloaded')
    skip(copy)
    copy.wait_for_function('qa.read().enabled')
    assert copy.evaluate(PROOF) == old[-1]
    actor.locator('#reconnect-game').click()
    winner = restored(actor, peer, old, other)
    copy.bring_to_front()
    copy.locator(f'[data-pane={panel}]').click()
    button = copy.locator('#join')
    assert not button.is_visible()
    copy.locator('#reconnect-game').click()
    copy.wait_for_function('qa.opens===1&&qa.socket.readyState===3&&qa.read().joinReady')
    status = copy.locator('#reconnect-status')
    status.wait_for(state='visible')
    assert 'no longer available' in status.inner_text()
    assert ('Join room' if reference else 'Play') in status.inner_text()
    assert copy.evaluate(PROOF) is None and actor.evaluate(PROOF) == winner[-1]
    assert copy.locator('#room-code').input_value().upper() == room
    state = copy.evaluate("""()=>[document.querySelector('#lobby').dataset.view,
        document.querySelector('#join').checkVisibility(), document.activeElement.id==='join',
        document.querySelector('[data-pane=play]').getAttribute('aria-current')==='page']""")
    print(old[3], panel, state, flush=True)
    # Capture the panel immediately, before the baseline's manual Game click.
    # Mask the disposable profile and room fields in the local screenshot.
    path = images / (old[3] + '-' + panel + '.png')
    mask = [copy.locator('#' + key) for key in ('player-name', 'room-code', 'room-access-status')
            if copy.locator('#' + key).is_visible()]
    copy.locator('#panorama-desk').screenshot(path=str(path), mask=mask, mask_color='#263439')
    if reference:
        assert state == [panel, False, False, False]
        copy.locator('[data-pane=play]').click()
    else:
        assert state == ['play', True, True, True]
    assert button.locator('span').first.inner_text() == 'Play'
    # Deliberately free that seat. An ordinary Play must now create a new player.
    actor.locator('#leave').click()
    peer.wait_for_function(FREE)
    assert actor.evaluate(PROOF) is None
    copy.bring_to_front()
    if old[3] == 'amber' and not reference:
        assert copy.evaluate("document.activeElement.id==='join'")
        copy.keyboard.press('Enter')
    else:
        button.click()
    copy.wait_for_function('qa.opens===2&&qa.welcome&&!qa.welcome.returned')
    wait_pair(copy, peer)
    fresh = seat(copy)
    assert fresh[2] != old[2] and fresh[3:6] == old[3:6]
    assert fresh[-1] not in (winner[-1], old[-1]) and fresh[-1] == copy.evaluate(PROOF)
    assert copy.evaluate('qa.welcome.room') == room and ui(copy)['status'] == 'clear'
    assert seat(peer)[-1] == other[-1] and seat(peer)[4] == fresh[2]
    focus(copy)
    copy.locator('#round-start').wait_for(state='hidden')
    copy.wait_for_function('qa.me.weaponReady')
    copy.keyboard.press('Space')
    peer.wait_for_function('qa.peer.pulseSequence===1')
    copy.wait_for_function('qa.me.pulseSequence===1&&qa.me.weaponReady')
    assert copy.evaluate('qa.ammo(qa.me)') == peer.evaluate('qa.ammo(qa.peer)') == [11, 24, 1]
    assert copy.evaluate(SETTINGS) == DEFAULT and not errors
    return copy, dict(team=old[3], panel=panel, result=state, image=stamp(path),
                      action='enter' if old[3] == 'amber' and not reference else 'click',
                      newSeat=True, sameRoom=True, peerShots=1)


def run(game, receipt, reference, images):
    from playwright.sync_api import sync_playwright
    from verify_web_package import hashes, local_game, environment

    assert stamp(game/'SHA256SUMS') == receipt['inventorySha256']
    inventory = dict({s[66:]: s[:64] for s in (game/'SHA256SUMS').read_text('utf8').splitlines()},
                     SHA256SUMS=receipt['inventorySha256'])
    assert hashes(game) == inventory
    errors, rows = [], []
    with TemporaryDirectory() as tmp, sync_playwright() as pw:
        work = Path(tmp)
        with local_game(work, game, environment(work)) as server, pw.chromium.launch(
                channel='chrome', args=['--mute-audio', '--disable-renderer-backgrounding']) as browser:
            url = f'http://127.0.0.1:{server.port}'
            for panel in PANELS:
                room = 'PA-' + token_hex(4).upper()
                players = [page(browser, url, name, errors) for name in ('Cloud', 'Copper')]
                contexts = [p.context for p in players]
                join(players[0], room)
                players[0].locator('#inspect-waiting').wait_for(state='visible')
                join(players[1], room)
                for index in (0, 1):
                    players[index], row = trial(players[index], players[1-index], room, panel, reference, errors, images)
                    rows.append(row)
                for p in players:
                    p.locator('#leave').click()
                for context in contexts:
                    context.close()
            version = browser.version
    assert hashes(game) == inventory and not errors
    return dict(archive=receipt['sha256'], browser=version, reference=reference, rows=rows)


def verify(data, receipt, reference, images):
    assert data['archive'] == receipt['sha256'] and data['reference'] is reference
    assert data['rows'] == [dict(team=team, panel=panel, image=stamp(images / (team + '-' + panel + '.png')),
        result=[panel, False, False, False] if reference else ['play', True, True, True],
        action='enter' if team == 'amber' and not reference else 'click',
        newSeat=True, sameRoom=True, peerShots=1) for panel in PANELS for team in TEAMS]
    return sum(row['result'][2] for row in data['rows'])


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    for field in ('game', 'receipt', 'output'):
        parser.add_argument(field, type=Path)
    parser.add_argument('--reference', action='store_true')
    args = parser.parse_args()
    game = args.game.resolve()
    if not __debug__ or args.output.exists() or args.output.resolve().is_relative_to(game):
        parser.error('Use a new file outside the installation with assertions enabled.')
    receipt = json.loads(args.receipt.read_bytes())
    images = args.output.with_suffix('')
    images.mkdir(parents=True, exist_ok=False)
    data = run(game, receipt, args.reference, images)
    print('Play focused automatically', verify(data, receipt, args.reference, images), 'of 6')
    with args.output.open('x', encoding='utf8', newline='\n') as stream:
        json.dump(data, stream, indent=2)
        stream.write('\n')
