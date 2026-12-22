"""Negative first-shot reload checks with two real, isolated Chrome seats."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory

TEAMS = ('cyan', 'amber')
# One dropped outgoing pulse, no fabricated state or ammo. The ordinary server
# sees the subsequent reload and decides whether any ammunition can move.
INBOUND = """()=>{
  // Capture the real packet before DRIVER holds delivery to the game. Only
  // the firing sequence, active slot and loaded count leave this callback.
  window.WebSocket=class extends WebSocket{
    constructor(...args){
      super(...args);
      this.addEventListener('message',event=>{
        const a=window.audit,q=a.test;
        if(!a.pausedIn||!event.isTrusted)return;
        const s=JSON.parse(event.data);
        if(s.type!=='state')return;
        const p=s.players.find(p=>p.id===a.id);
        q.arrived=[p.pulseSequence,p.activeSlot,p.longAmmo?.loaded];
      });
    }
  };
}"""


WATCH = """()=>{
  const a=audit,q=a.test={commands:[],edges:[],drop:false};
  const hud=()=>document.getElementById('reload-device');
  const delayed=()=>document.getElementById('control-hint').textContent.includes('Connection delayed');
  q.ammo=p=>[p.pulseSequence,p.longAmmo.loaded,p.longAmmo.reserve,
      p.longAmmo.reloadStartedSequence,p.longAmmo.reloadCompletedSequence];
  q.status=()=>[...q.ammo(a.me),hud().getAttribute('aria-disabled')==='false',delayed()];
  let state=a.state;
  q.seen=performance.now();
  Object.defineProperty(a,'state',{get:()=>state,set:s=>{state=s;q.seen=performance.now()}});
  const send=WebSocket.prototype.send;
  WebSocket.prototype.send=function(raw){
    const m=JSON.parse(raw);
    if(m.type==='pulse'&&q.drop){
      q.drop=false;q.commands.push('dropped');
      return;
    }
    if(m.type==='pulse'||m.type==='reload'){
      if(m.seenSlot!==19||m.seenEquip!==a.me.equipSequence||m.seenSpawn!==a.me.spawnSequence)
        throw Error('wrong weapon receipt');
      q.commands.push(m.type);
    }
    if(m.type==='equip')q.commands.push('equip-'+m.slot);
    return send.call(this,raw);
  };
  addEventListener('keydown',e=>{
    if(!['Space','KeyR','KeyK'].includes(e.code))return;
    if(!e.isTrusted||e.repeat||e.target.id!=='arena-view')throw Error('invalid key source');
    if(a.pausedIn)q.edges.push([e.code,Math.floor(performance.now()-q.seen)]);
  },true);
  q.hold=drop=>{q.drop=drop;q.arrived=null;a.pausedIn=true;q.start=performance.now()};
  q.delayed=delayed;
}"""


def exercise(actor, peer):
    from roundtrip_series import focus
    focus(actor)
    actor.wait_for_function('audit.me?.activeSlot===19&&audit.me.weaponReady')
    team = actor.evaluate('audit.me.team')
    assert peer.evaluate('audit.other.team') == team
    keys = actor.keyboard
    row = dict(team=team, pending=[], checks={})

    def wait_both(predicate):
        for page, seat in ((actor, 'me'), (peer, 'other')):
            page.wait_for_function(predicate.replace('@', 'audit.'+seat))

    def status():
        return actor.evaluate('audit.test.status()')

    def agreed(label):
        own = actor.evaluate('audit.test.ammo(audit.me)')
        other = peer.evaluate('audit.test.ammo(audit.other)')
        assert own == other, (team, label, own, other)
        row['checks'][label] = own

    def hold(drop=False):
        # Lock just after a real packet. The existing client timeout stays 500 ms.
        actor.wait_for_function('performance.now()-audit.test.seen<100&&audit.me.weaponReady')
        actor.evaluate('flag=>audit.test.hold(flag)', drop)
        keys.press('Space')

    def release():
        row['pending'].append(actor.evaluate('audit.resumeIn()'))
        actor.wait_for_function('!audit.test.delayed()')

    def reload(number):
        keys.press('r')
        wait_both(f'@.longAmmo.reloadStartedSequence==={number}')
        wait_both(f'@.longAmmo.reloadCompletedSequence==={number}&&@.weaponReady')

    agreed('full')
    hold(True)
    row['dropped'] = status()
    keys.press('r')
    keys.press('r')
    row['consumed'] = status()
    seen = peer.evaluate('audit.received')
    peer.wait_for_function('n=>audit.received>=n+2', arg=seen)
    actor.wait_for_function('audit.test.arrived!==null')
    release()
    agreed('ignored')
    keys.press('Space')
    wait_both('@.pulseSequence===1&&@.weaponReady')
    actor.wait_for_timeout(330)
    agreed('nextShot')
    reload(1)
    agreed('firstReload')
    print(team, 'dropped shot and recovery', flush=True)

    hold()
    actor.wait_for_function('audit.test.arrived?.[0]===2', polling=8)
    row['switchReceipt'] = actor.evaluate('audit.test.arrived')
    row['switchStart'] = status()
    keys.press('k')
    keys.press('r')
    row['switchEnd'] = status()
    peer.wait_for_function('audit.other.activeSlot===35&&audit.other.pulseSequence===2')
    release()
    wait_both('@.activeSlot===35')
    actor.locator('#loadout-toggle').press('Enter')
    actor.locator('#loadout-options [data-slot="19"]').press('Enter')
    wait_both('@.activeSlot===19&&@.weaponReady')
    actor.wait_for_timeout(330)
    agreed('switchedBack')
    focus(actor)
    reload(2)
    agreed('secondReload')
    print(team, 'knife switch and recovery', flush=True)

    hold()
    row['gapStart'] = status()
    peer.wait_for_function('audit.other.pulseSequence===3&&audit.other.longAmmo.loaded===11')
    actor.wait_for_function('audit.test.delayed()&&performance.now()-audit.test.start>500')
    keys.press('r')
    keys.press('Space')
    row['gapEnd'] = status()
    row['heldMs'] = actor.evaluate('Math.floor(performance.now()-audit.test.start)')
    release()
    wait_both('@.pulseSequence===3&&@.weaponReady')
    actor.wait_for_timeout(330)
    row['restored'] = status()
    agreed('afterGap')
    reload(3)
    agreed('freshReload')
    keys.press('Space')
    wait_both('@.pulseSequence===4&&@.weaponReady')
    agreed('freshShot')
    row.update(actor.evaluate('()=>({commands:audit.test.commands,edges:audit.test.edges})'))
    print(team, row['commands'], row['edges'], flush=True)
    return row


def verify(data, folder):
    """Validate the sanitized two-seat report without a server or browser."""
    if not __debug__:
        raise RuntimeError('Enable Python assertions')
    assert data['world'] == 'depot' and data['errors'] == 0
    for key in ('inventory', 'client'):
        assert len(data[key]) == 64 and all(c in '0123456789abcdef' for c in data[key])
    assert tuple(row['team'] for row in data['rows']) == TEAMS
    for row in data['rows']:
        assert row['commands'] == ['dropped', 'reload', 'pulse', 'reload', 'pulse', 'equip-35',
                                   'equip-19', 'reload', 'pulse', 'reload', 'pulse']
        assert len(row['pending']) == 3 and min(row['pending']) > 0
        assert row['checks'] == dict(full=[0,12,24,0,0], ignored=[0,12,24,0,0],
                                     nextShot=[1,11,24,0,0], firstReload=[1,12,23,1,1],
                                     switchedBack=[2,11,23,1,1], secondReload=[2,12,22,2,2],
                                     afterGap=[3,11,22,2,2], freshReload=[3,12,21,3,3],
                                     freshShot=[4,11,21,3,3])
        assert row['dropped'] == [0,12,24,0,0,True,False]
        assert row['consumed'] == [0,12,24,0,0,False,False]
        assert row['switchStart'] == [1,12,23,1,1,True,False]
        assert row['switchReceipt'] == [2,19,11]
        assert row['switchEnd'] == [1,12,23,1,1,False,False]
        assert row['gapStart'] == [2,12,22,2,2,True,False]
        assert row['gapEnd'] == [2,12,22,2,2,False,True]
        assert row['restored'] == [3,11,22,2,2,True,False]
        assert row['heldMs'] > 500
        assert [k for k, age in row['edges']] == ['Space','KeyR','KeyR','Space','KeyK','KeyR',
                                                   'Space','KeyR','Space']
        assert all(0 <= age < 500 for _, age in row['edges'][:7])
        assert all(age >= 500 for _, age in row['edges'][7:])


def run(game, out):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from playwright.sync_api import sync_playwright
    from verify_web_package import local_game, environment, hashes
    from frontline_load_check import register
    from roundtrip_series import join
    from safestop_browser import DRIVER
    inventory = (game/'SHA256SUMS').read_bytes()
    files = {s[66:]: s[:64] for s in inventory.decode().splitlines()}
    files['SHA256SUMS'] = sha256(inventory).hexdigest()
    assert hashes(game) == files
    errors, tabs = [], []
    out.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory() as tmp, sync_playwright() as pw, pw.chromium.launch(
            channel='chrome', args=['--mute-audio', '--disable-background-networking']) as browser:
        work = Path(tmp)
        with local_game(work, game.resolve(), environment(work)) as host:
            url = 'http://127.0.0.1:'+str(host.port)
            for name in ['Copper', 'Willow']:
                page = browser.new_page(viewport=dict(width=1280, height=800))
                page.set_default_timeout(9000)
                page.on('pageerror', lambda _: errors.append('page'))
                register(page, url)
                page.goto(url+'/?world=depot', wait_until='domcontentloaded')
                if page.locator('#arda-intro-skip').is_visible():
                    page.locator('#arda-intro-skip').click()
                page.locator('#player-name').fill(name)
                page.evaluate(INBOUND)
                page.evaluate(DRIVER)
                page.evaluate(WATCH)
                tabs.append(page)
            join(tabs, 'casual', 'VD-'+token_hex(4).upper())
            rows = [exercise(tabs[i], tabs[1-i]) for i in range(2)]
            data = dict(chrome=browser.version, world='depot', rows=rows, errors=len(errors),
                        inventory=files['SHA256SUMS'], client=files['wwwroot/client.js'])
    verify(data, out)
    (out/'summary.json').write_bytes((json.dumps(data, indent=2)+'\n').encode())


if __name__=='__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('game', type=Path)
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    if not __debug__:
        parser.error('Enable Python assertions')
    run(args.game, args.out)
