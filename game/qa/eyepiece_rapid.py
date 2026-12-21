"""Repeat real touch fire, open and equip actions on a CPU-throttled two-player loopback pair."""
from argparse import ArgumentParser
import json
from pathlib import Path
from secrets import token_hex
from tempfile import TemporaryDirectory

from playwright.sync_api import TimeoutError as TapTimeout, sync_playwright
from deckview_rotate import join
from shoulder_room import focus
from turnback_room import PAIR, digest, wait
from verify_web_package import environment, local_game, require


SIZES = ((568, 320), (320, 568))
THROTTLE = 4
# The first three slots are automatic. The R8 checks single-shot behaviour.
SLOTS = (19, 24, 33, 20)

# Restrict observations to game controls and counters. No input or snapshot
# is replaced or delayed. Focus normally returns to the canvas after a tile
# click, but returning to it *before* the click is a lost selection.
OBSERVE = """()=>{
  const panel=document.querySelector('#loadout');
  const target=e=>e?.closest?.('[data-slot]')?.dataset.slot??e?.id;
  const q=window.rapid={};
  q.start=()=>{
    Object.assign(q,{begin:performance.now(),clicks:[],touches:[],commands:[],moves:0,
      changes:[],prematureFocus:false,tile:false});
    const p=qa.me;
    return {team:p.team,slot:p.activeSlot,automatic:p.longAmmo.automatic,pulse:p.pulseSequence};
  };
  const ms=()=>Math.round(performance.now()-q.begin);
  const send=WebSocket.prototype.send;
  WebSocket.prototype.send=function(raw){
    if(q.commands){
      const command=JSON.parse(raw);
      if(command.type==='pulse')q.commands.push('pulse');
      if(command.type==='equip')q.commands.push('equip-'+command.slot);
      if(command.type==='input'&&(command.forward||command.strafe))q.moves++;
    }
    return send.call(this,raw);
  };
  for(const type of ['pointerdown','click'])addEventListener(type,event=>{
    if(!q.clicks)return;
    const id=target(event.target);
    if(!event.isTrusted||type==='pointerdown'&&event.pointerType!=='touch')throw Error('unexpected activation');
    const slot=event.target.closest('[data-slot]')?.dataset.slot;
    const label=slot?'tile-'+slot:['use-device','loadout-toggle','arena-view'].includes(id)?id:'other';
    if(type==='pointerdown')q.touches.push(label);
    else{
      q.clicks.push([label,ms()]);
      if(slot)q.tile=true;
    }
  },true);
  addEventListener('focusin',event=>{
    if(q.changes?.some(r=>r.open)&&!q.tile&&!panel.contains(event.target))q.prematureFocus=true;
  },true);
  new MutationObserver(()=>{
    if(!q.changes)return;
    const p=qa.me;
    q.changes.push({ms:ms(),open:panel.dataset.open==='true',feedback:+p.feedback.toFixed(5),
      x:+p.x.toFixed(6),z:+p.z.toFixed(6),pulse:p.pulseSequence,ready:p.weaponReady,spawn:p.spawnSequence});
  }).observe(panel,{attributes:true,attributeFilter:['data-open']});
  q.result=()=>{
    const {clicks,touches,changes,commands,moves,prematureFocus}=q;
    const p=qa.me;
    q.clicks=q.changes=q.commands=null;
    return {clicks,touches,changes,commands,moves,prematureFocus,pulseAfter:p.pulseSequence,
      selected:p.activeSlot,closed:panel.dataset.open==='false',resumed:document.activeElement.id==='arena-view'};
  };
}"""


def choose(p, slot):
    if p.locator('#loadout').get_attribute('data-open') != 'true':
        p.locator('#loadout-toggle').tap()
    p.locator(f'#loadout-options [data-slot="{slot}"]').tap()
    wait(p, f'qa.me.activeSlot==={slot}')


def exercise(actor, peer, size):
    focus(actor)
    actor.set_viewport_size(dict(width=size[0], height=size[1]))
    actor.wait_for_function('([x,y])=>innerWidth===x&&innerHeight===y', arg=list(size))
    actor.evaluate(OBSERVE)
    cdp = actor.context.new_cdp_session(actor)
    cdp.send('Emulation.setCPUThrottlingRate', {'rate': THROTTLE})
    rows = []
    try:
        for cycle in range(3):
            for index, slot in enumerate(SLOTS):
                next_slot = SLOTS[(index+1) % len(SLOTS)]
                wait(actor, f'qa.me.activeSlot==={slot}&&qa.me.weaponReady&&qa.me.feedback===0')
                wait(peer, f'qa.peer.activeSlot==={slot}')
                row = actor.evaluate('rapid.start()')
                seq = row['pulse'] + 1
                row.update(size=list(size), target=next_slot, onReady=cycle == 1)
                actor.locator('#use-device').tap()
                if row['onReady']:
                    wait(actor, f'qa.me.pulseSequence==={seq}&&qa.me.weaponReady')
                actor.locator('#loadout-toggle').tap()
                try:
                    actor.locator(f'#loadout-options [data-slot="{next_slot}"]').tap(timeout=750)
                except TapTimeout:
                    # A closed rack cannot be selected. Keep this as a failure
                    # and restore the intended slot only after collecting evidence.
                    if actor.locator('#loadout-options').is_visible():
                        raise
                wait(actor, f'qa.me.pulseSequence>={seq}&&qa.me.feedback===0')
                wait(peer, f'qa.peer.pulseSequence>={seq}')
                if actor.evaluate('rapid.tile'):
                    # Recovery may finish before this equip reaches the client.
                    wait(actor, f'qa.me.activeSlot==={next_slot}')
                row.update(actor.evaluate('rapid.result()'))
                row['failed'] = row['selected'] != next_slot
                wait(peer, f"qa.peer.activeSlot==={row['selected']}")
                row['peerPulse'] = peer.evaluate('qa.peer.pulseSequence')
                row['duplicates'] = sum(max(0, row['commands'].count(c)-1) for c in set(row['commands']))
                rows.append(row)
                print(row['team'], slot, next_slot, row['clicks'], 'FAILED' if row['failed'] else 'ok', flush=True)
                if row['failed']:
                    choose(actor, next_slot)
    finally:
        cdp.send('Emulation.setCPUThrottlingRate', {'rate': 1})
        cdp.detach()
    return rows


def run(game, out, receipt, reference):
    info = json.loads(receipt.read_bytes())
    assert digest(game/'SHA256SUMS') == info['inventorySha256']
    for line in (game/'SHA256SUMS').read_text('utf8').splitlines():
        checksum, name = line.split('  ', 1)
        assert (game/name).resolve().is_relative_to(game) and digest(game/name) == checksum
    errors, rows = [], []
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        with local_game(root, game, environment(root)) as server:
            with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
                url = f'http://127.0.0.1:{server.port}'
                room = 'EV-'+token_hex(3)
                tabs = [join(browser, url, room, alias, errors, (390, 844)) for alias in ('Cloud', 'Copper')]
                for page in tabs:
                    wait(page, PAIR)
                for i, size in enumerate(SIZES):
                    rows.extend(exercise(tabs[i], tabs[1-i], size))
                report = dict(commit=info['commit'], archive=info['sha256'], chrome=browser.version,
                              reference=reference, cpuThrottle=THROTTLE, rows=rows)
    totals = dict(attempts=len(rows), automatic=sum(r['automatic'] for r in rows),
                  failed=sum(r['failed'] for r in rows), lostFocus=sum(r['prematureFocus'] for r in rows),
                  duplicates=sum(r['duplicates'] for r in rows), taps=sum(len(r['touches']) for r in rows))
    print(totals)
    report['totals'] = totals
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes((json.dumps(report, indent=2)+'\n').encode())
    assert not errors and totals['attempts'] == 24 and totals['automatic'] == 18
    assert totals['duplicates'] == 0
    for row in rows:
        assert row['pulseAfter'] == row['peerPulse'] == row['pulse']+1 and not row['moves']
        assert row['touches'] == [k for k, _ in row['clicks']]
        assert row['closed'] and row['resumed']
        if row['failed']:
            assert reference and row['touches'] == ['use-device', 'loadout-toggle']
            assert row['commands'] == ['pulse']
        else:
            assert row['touches'] == ['use-device', 'loadout-toggle', f"tile-{row['target']}"]
            assert row['commands'] == ['pulse', f"equip-{row['target']}"]
    if not reference:
        assert totals['failed'] == totals['lostFocus'] == 0 and totals['taps'] == 72


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('game', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('--receipt', type=Path, required=True)
    parser.add_argument('--reference', action='store_true')
    args = parser.parse_args()
    require(__debug__ and not args.out.exists(), 'Use assertions and a fresh output file')
    run(args.game.resolve(), args.out, args.receipt, args.reference)
