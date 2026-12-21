"""Test trusted touch presses, cancellation and round exit in a real two-player Chrome match."""
from argparse import ArgumentParser
import json
from pathlib import Path
from secrets import token_hex
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright

from deckview_rotate import PAIR, digest, join, wait
from eyepiece_rapid import choose
from shoulder_room import focus
from verify_web_package import environment, local_game, require


# Monitor only trusted browser events and count outgoing commands without
# altering their timing or contents. Receipts never contain seat/account data.
OBSERVE = """()=>{
  let row;
  const begin=()=>performance.now();
  const fire=document.querySelector('#use-device');
  qa.start=()=>{
    const p=qa.me;
    row={start:begin(),events:[],commands:[],pressed:false};
    return {slot:p.activeSlot,team:p.team,automatic:p.longAmmo.automatic,
      cadence:p.longAmmo.cadenceMs,pulse:p.pulseSequence,loaded:p.longAmmo.loaded};
  };
  const send=WebSocket.prototype.send;
  WebSocket.prototype.send=function(raw){
    if(row&&JSON.parse(raw).type==='pulse')
      row.commands.push({ms:Math.round(begin()-row.start),held:row.pressed});
    return send.call(this,raw);
  };
  for(const kind of ['pointerdown','pointerup','pointercancel','click']){
    fire.addEventListener(kind,e=>{
      if(!row)return;
      if(!e.isTrusted||kind!=='click'&&e.pointerType!=='touch')throw Error('unexpected touch');
      if(kind!=='click')row.pressed=kind==='pointerdown';
      row.events.push({kind,primary:e.isPrimary,ms:Math.round(begin()-row.start)});
    },true);
  }
  qa.count=()=>row.commands.length;
  qa.read=()=>{
    const {events,commands,pressed}=row,p=qa.me;
    row=null;
    return {events,commands,pressed,phase:qa.state.phase,
      pulseAfter:p.pulseSequence,loadedAfter:p.longAmmo.loaded,
      scoped:document.querySelector('#stage').hasAttribute('data-scoped')};
  };
}"""


def center(page, selector, pid):
    return page.locator(selector).evaluate("""(el,id)=>{
        const r=el.getBoundingClientRect(),x=Math.round(r.x+r.width/2),y=Math.round(r.y+r.height/2);
        if(!el.contains(document.elementFromPoint(x,y)))throw Error('occluded control');
        return {x,y,id};
    }""", pid)


def exercise(actor, peer, reference):
    focus(actor)
    actor.evaluate(OBSERVE)
    cdp = actor.context.new_cdp_session(actor)

    def touch(kind, *points):
        cdp.send('Input.dispatchTouchEvent', dict(type='touch'+kind, touchPoints=list(points)))

    rows = []
    for slot, action in [(19,'tap'), (19,'hold'), (20,'tap'), (20,'hold'),
                         (33,'cancel'), (27,'scope-cancel'), (19,'aim-fire'), (33,'exit')]:
        if actor.evaluate('qa.me.activeSlot') != slot:
            choose(actor, slot)
        wait(actor, f'qa.me.activeSlot==={slot}&&qa.me.weaponReady&&qa.me.feedback===0')
        wait(peer, f'qa.peer.activeSlot==={slot}')
        if action == 'scope-cancel':
            actor.locator('#touch-scope').tap()
            wait(actor, "document.querySelector('#stage').hasAttribute('data-scoped')")
        row = actor.evaluate('qa.start()')
        row['action'] = action
        cadence = row['cadence']
        if action == 'tap':
            actor.locator('#use-device').tap()
        else:
            points = []
            if action in ('scope-cancel', 'aim-fire'):
                aim = center(actor, '#arena-view', 1)
                touch('Start', aim)
                aim['x'] += 24
                touch('Move', aim)
                points.append(aim)
            if action != 'scope-cancel':
                points.append(center(actor, '#use-device', 2))
                touch('Start', *points)
                if row['automatic'] and not reference:
                    wait(actor, f"qa.me.pulseSequence>={row['pulse']+2}")
                else:
                    actor.wait_for_timeout(max(425, cadence+90))
            if action == 'exit':
                peer.locator('#leave').tap()
                wait(actor, "qa.state.phase!=='playing'")
                row['commandsAtExit'] = actor.evaluate('qa.count()')
                actor.wait_for_timeout(3*cadence)
            touch('Cancel' if action != 'hold' else 'End')
        # Detect both a stray compatibility click and a trigger still down
        # once the next server-authorized shot could have been accepted.
        actor.wait_for_timeout(max(360, 2*cadence+75))
        row.update(actor.evaluate('qa.read()'))
        if action == 'scope-cancel' and not reference:
            # A canceled look finger must leave the touch zoom latched.
            # An intentional second tap then releases it.
            actor.locator('#touch-scope').tap()
            wait(actor, "!document.querySelector('#stage').hasAttribute('data-scoped')")
            row['unscopedByTap'] = True
        if action != 'exit':
            wait(peer, f"qa.peer.pulseSequence==={row['pulseAfter']}")
            row['peerPulse'] = peer.evaluate('qa.peer.pulseSequence')
        row['accepted'] = row['pulseAfter']-row['pulse']
        row['whileHeld'] = sum(command['held'] for command in row['commands'])
        print(slot, action, 'sent', len(row['commands']), 'held', row['whileHeld'],
              'received', row['accepted'], row['phase'], flush=True)
        rows.append(row)
    cdp.detach()
    return rows


def run(game, out, receipt, reference):
    info = json.loads(receipt.read_bytes())
    assert digest(game/'SHA256SUMS') == info['inventorySha256']
    for line in (game/'SHA256SUMS').read_text('utf8').splitlines():
        checksum, name = line.split('  ', 1)
        assert (game/name).resolve().is_relative_to(game) and digest(game/name) == checksum
    errors = []
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        with local_game(root, game, environment(root)) as server:
            with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
                url = f'http://127.0.0.1:{server.port}'
                room = 'ST-'+token_hex(3)
                pages = [join(browser, url, room, name, errors, (568, 320)) for name in ('Cloud', 'Copper')]
                for page in pages:
                    wait(page, PAIR)
                rows = exercise(*pages, reference)
                report = dict(commit=info['commit'], archive=info['sha256'], chrome=browser.version,
                              reference=reference, errors=errors, rows=rows)
    report['totals'] = dict(actions=len(rows), accepted=sum(r['accepted'] for r in rows),
                          whileHeld=sum(r['whileHeld'] for r in rows),
                          afterRelease=sum(len(r['commands'])-r['whileHeld'] for r in rows))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes((json.dumps(report, indent=2)+'\n').encode())
    assert not errors
    for row in rows:
        action = row['action']
        count = len(row['commands'])
        assert not row['pressed']
        assert row['scoped'] == (action == 'scope-cancel' and not reference)
        assert row['automatic'] == (row['slot'] in (19, 33))
        if action == 'exit':
            assert row['phase'] != 'playing' and row['commandsAtExit'] == count
        else:
            assert row['phase'] == 'playing' and row['peerPulse'] == row['pulseAfter']
            assert count == row['accepted'] == row['loaded']-row['loadedAfter']
        if action == 'scope-cancel':
            assert not row['events'] and count == 0
            continue
        down = [e for e in row['events'] if e['kind']=='pointerdown']
        assert len(down) == 1 and down[0]['primary'] == (action != 'aim-fire')
        if action == 'tap':
            assert count == 1
        if reference:
            assert not row['whileHeld'] and count <= 1
        else:
            assert row['whileHeld'] == count
            if action != 'tap' and row['automatic']:
                assert count >= 2
            else:
                assert count == 1


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('game', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('--receipt', type=Path, required=True)
    parser.add_argument('--reference', action='store_true', help='Measure the pre-hold Eyepiece package')
    args = parser.parse_args()
    require(__debug__ and not args.out.exists(), 'Use assertions and a fresh output file')
    run(args.game.resolve(), args.out, args.receipt, args.reference)
