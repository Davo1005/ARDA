"""Measure native Return taps across a controlled 503 on two narrow Chrome seats."""
from argparse import ArgumentParser
from base64 import b64encode
import json
from pathlib import Path
import re
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
from changeover_retry import DEFAULT, PROOF, SETTINGS, drop, restored, seat, stamp, ui, wait_pair

PHONE = dict(width=320, height=700)
CASES = {'grouped': 80, 'pending': 700, 'independent': 700, 'mouse': 700}
PANES = {'cyan': 'settings', 'amber': 'loadout'}

# Capture real input before the button handler runs, including taps which
# never become clicks on a disabled button. Never export labels or IDs.
WATCH = """() => {
  const b=document.getElementById('reconnect-game'),s=document.getElementById('reconnect-status');
  const current=qa.retry={touch:[],click:[],sources:[]};
  const ms=t=>Math.round(t*10)/10;
  for(const type of ['pointerdown','click'])b.addEventListener(type,event=>{
    if(qa.retry!==current)return;
    const touch=type==='pointerdown';
    if(touch&&event.pointerType!=='touch')return;
    if(!touch)current.sources.push(event.pointerType||'keyboard');
    current[touch?'touch':'click'].push([ms(event.timeStamp),event.isTrusted,
      touch?event.pointerType:event.detail,qa.read().status,b.disabled]);
  },true);
  const observer=new MutationObserver(()=>{
    if(qa.read().status==='retry'&&!b.disabled){
      current.ready=ms(performance.now());
      const r=b.getBoundingClientRect();
      current.layout=[document.getElementById('lobby').dataset.view,innerWidth,
        document.documentElement.scrollWidth-innerWidth,r.left>=0&&r.right<=innerWidth,
        s.checkVisibility()&&s.scrollWidth<=s.clientWidth,
        b.contains(document.elementFromPoint(r.left+r.width/2,r.top+r.height/2))];
      observer.disconnect();
    }
  });
  observer.observe(s,{childList:true});
}"""


def image(actor, out, name, hide=False):
    from changeover_tabs import CARD, picture
    # Crop to the controls, masking any room reference before encoding.
    status = actor.locator('#reconnect-status')
    button = actor.locator('#reconnect-game')
    if not hide:
        assert status.text_content() == 'Could not reach your room. Select Return to game to try again.'
    a, b = button.bounding_box(), status.bounding_box()
    clip = dict(x=a['x'], y=a['y'], width=a['width'], height=b['y']+b['height']-a['y'])
    png = actor.screenshot(clip=clip, mask=[status] if hide else [], mask_color='#172532')
    return picture(out, name, actor.evaluate(CARD, b64encode(png).decode('ascii')))


def trial(actor, peer, case, pane, errors, out, images):
    wait_pair(actor, peer)
    actor.bring_to_front()
    old, other = seat(actor), seat(peer)
    team = old[3]
    drop(actor, peer)
    actor.set_viewport_size(PHONE)
    actor.locator(f'[data-pane={pane}]').tap()
    button = actor.locator('#reconnect-game')
    button.scroll_into_view_if_needed()
    if case == 'grouped':
        name = team+'-before.webp'
        images[name] = image(actor, out, name, True)
    before = ui(actor)
    assert before['status'] == 'lost' and before['enabled']
    actor.evaluate(WATCH)
    # Only the first lookup is held. Measure real elapsed time and Chrome's
    # click count. Keep a paired tap at the first target.
    held = []
    actor.route('**/api/identity/me', held.append, times=1)
    box = button.bounding_box()
    point = [round(box[k]+box[axis]/2) for k, axis in [('x','width'),('y','height')]]
    with actor.expect_request('**/api/identity/me'):
        actor.touchscreen.tap(*point)
    actor.wait_for_function("qa.read().status==='pending'&&!qa.read().enabled")
    assert len(held) == 1
    if case == 'pending':
        actor.touchscreen.tap(*point)
    actor.wait_for_timeout(CASES[case])
    with actor.expect_response('**/api/identity/me') as response:
        held[0].fulfill(status=503, content_type='application/json', body='{}')
    actor.wait_for_function("qa.retry.ready&&qa.read().enabled")
    if case == 'grouped':
        actor.touchscreen.tap(*point)
        actor.wait_for_timeout(150)
    state = ui(actor)
    counts = [state[k]-before[k] for k in ('identity', 'opens')]
    if counts != [1, 0] or state['status'] != 'retry' or not state['enabled']:
        print(team, case, actor.evaluate('qa.retry'), counts, state['status'], flush=True)
    assert response.value.status == 503 and errors == ['server']
    errors.clear()
    assert counts == [1, 0] and state['status'] == 'retry' and state['enabled']
    assert actor.evaluate(PROOF) == old[-1]
    if case == 'grouped':
        name = team+'-retry.webp'
        images[name] = image(actor, out, name)
        actor.wait_for_timeout(650)
    if case == 'pending':
        button.press('Enter')
    elif case == 'mouse':
        button.click()
    else:
        button.tap()
    renewed = restored(actor, peer, old, other)
    assert actor.evaluate(SETTINGS) == peer.evaluate(SETTINGS) == DEFAULT
    after = ui(actor)
    events = actor.evaluate('qa.retry')
    events['tapGapMs'] = round(events['touch'][1][0]-events['touch'][0][0], 1) if case != 'mouse' else None
    events['readyMs'] = round(events['ready']-events['touch'][0][0], 1)
    print(team, case, 'tap gap ms', events['tapGapMs'], 'detail', [c[2] for c in events['click']], flush=True)
    return dict(team=team, case=case, delay=CASES[case], status=response.value.status, failed=counts,
                total=[after[k]-before[k] for k in ('identity', 'opens')],
                sameSeats=old[:-1] == renewed[:-1] and seat(peer) == other,
                rotated=old[-1] != renewed[-1], events=events)


def run(game, receipt, out):
    from playwright.sync_api import sync_playwright
    from verify_web_package import hashes, local_game, environment
    from respite_expiry import join, page
    from foyer_room import WORLD

    class Mobile:
        def new_page(self, **kwargs):
            return browser.new_context(**kwargs, has_touch=True, is_mobile=True).new_page()

    inventory = game/'SHA256SUMS'
    assert stamp(inventory) == receipt['inventorySha256']
    assert stamp(game/'PrismYard.Server.dll') == receipt['serverSha256']
    expected = {line[66:]: line[:64] for line in inventory.read_text('utf8').splitlines()}
    expected['SHA256SUMS'] = stamp(inventory)
    assert hashes(game) == expected
    out.mkdir(parents=True)
    rows, errors, images = [], [], {}
    with TemporaryDirectory() as tmp, sync_playwright() as pw:
        work = Path(tmp)
        with local_game(work, game, environment(work)) as server, pw.chromium.launch(
                channel='chrome', args=['--mute-audio']) as browser:
            url = f'http://127.0.0.1:{server.port}'
            room = 'RT-'+token_hex(4).upper()
            pages = [page(Mobile(), url, alias, errors) for alias in ('Cloud', 'Copper')]
            join(pages[0], room)
            pages[0].locator('#inspect-waiting').wait_for(state='visible')
            join(pages[1], room)
            for case in CASES:
                for i, pane in enumerate(PANES.values()):
                    rows.append(trial(pages[i], pages[1-i], case, pane, errors, out, images))
            for p in pages:
                p.context.close()
            version = browser.version
    assert not errors and hashes(game) == expected
    return dict(chrome=version, viewport=PHONE, world=WORLD, revision=receipt['worlds'][WORLD],
                commit=receipt['commit'], archiveSha256=receipt['sha256'], serverSha256=receipt['serverSha256'],
                inventorySha256=receipt['inventorySha256'], images=images, rows=rows)


def verify(data, folder):
    assert __debug__ and data['viewport'] == PHONE and data['world'] == 'harbor'
    assert re.fullmatch('[a-f0-9]{40}', data['commit'])
    assert re.fullmatch(r'\d+(?:\.\d+){3}', data['chrome'])
    for key in ('archiveSha256', 'serverSha256', 'inventorySha256', 'revision'):
        assert re.fullmatch('[a-f0-9]{64}', data[key])
    assert [(r['case'],r['team']) for r in data['rows']] == [(c,t) for c in CASES for t in PANES]
    for row in data['rows']:
        case, events = row['case'], row['events']
        clicks, taps = events['click'], events['touch']
        assert events['layout'] == [PANES[row['team']], 320, 0, True, True, True]
        assert row['status'] == 503
        assert row['failed'] == [1, 0] and row['total'] == [2, 1]
        assert row['sameSeats'] is True and row['rotated'] is True
        assert events['readyMs'] == round(events['ready']-taps[0][0], 1)
        assert events['readyMs'] >= row['delay'] == CASES[case]
        details = {'grouped':[1,2,1], 'pending':[1,0], 'independent':[1,1], 'mouse':[1,1]}[case]
        source = {'pending':'keyboard', 'mouse':'mouse'}.get(case, 'touch')
        assert events['sources'] == ['touch']*(len(details)-1)+[source]
        assert [c[1:] for c in clicks] == [[True, n, 'retry' if i else 'lost', False]
                                            for i, n in enumerate(details)]
        assert 0 < clicks[0][0] < events['ready'] <= clicks[1][0]
        assert taps[0][1:] == [True, 'touch', 'lost', False]
        assert len(taps) == {'grouped':3, 'pending':2, 'independent':2, 'mouse':1}[case]
        acted = taps[:1] if case == 'pending' else taps
        assert all(abs(t[0]-c[0]) < 100 for t, c in zip(acted, clicks))
        gap = events['tapGapMs']
        if case == 'mouse':
            assert gap is None
            continue
        assert gap == round(taps[1][0]-taps[0][0], 1) > 0
        if case == 'pending':
            assert taps[1][1:] == [True, 'touch', 'pending', True]
            assert taps[1][0] < events['ready'] and gap < 300
        else:
            assert all(t[1:] == [True, 'touch', 'retry', False] for t in taps[1:])
            if case == 'grouped':
                assert clicks[2][0]-clicks[1][0] >= 650
            else:
                assert gap >= CASES[case]
    names = {t+'-'+stage+'.webp' for t in PANES for stage in ('before', 'retry')}
    assert set(data['images']) == names
    for name, checksum in data['images'].items():
        file = Path(folder)/name
        assert file.read_bytes()[8:12] == b'WEBP' and stamp(file) == checksum
    return dict(returns=len(data['rows']), doubleTaps=2, blockedWhilePending=2,
                independentTaps=2, keyboard=2, mouse=2, duplicateOpens=0, images=len(names))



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
