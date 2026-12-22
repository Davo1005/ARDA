"""Check the final reserve transfer and a second shot with no reserve on two Chrome seats."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory

TEAMS = ('cyan', 'amber')
# This listener precedes the ordered delivery hold. Read only the six counters
# for the selected slot and team, including when delivery to the HUD is paused.
TRACE = """()=>{
  const q=window.reserveTest={team:null,trace:[],keys:[]};
  q.ammo=p=>[p.pulseSequence,p.longAmmo.loaded,p.longAmmo.reserve,
    p.longAmmo.reloadStartedSequence,p.longAmmo.reloadCompletedSequence,p.longAmmo.reloading];
  q.capture=p=>{
    if(p.activeSlot!==20||p.longAmmo.capacity!==6||p.longAmmo.automatic||
       p.longAmmo.reloadDurationMs!==1450||p.longAmmo.cadenceMs!==520)throw Error('changed profile');
    const next=q.ammo(p);
    if(next.join()!==q.trace.at(-1)?.join())q.trace.push(next);
  };
  q.follow=team=>{
    q.team=team;q.trace=[];
    q.capture(audit.state.players.find(p=>p.team===team));
  };
  window.WebSocket=class extends WebSocket{
    constructor(...args){
      super(...args);
      this.addEventListener('message',event=>{
        if(!q.team||!event.isTrusted)return;
        const s=JSON.parse(event.data);
        if(s.type==='state')q.capture(s.players.find(p=>p.team===q.team));
      });
    }
  };
  q.away=()=>{
    const p=audit.me,other=audit.other;
    return (other.x-p.x)*Math.sin(p.yaw)+(other.z-p.z)*Math.cos(p.yaw)<-1;
  };
  q.status=()=>{
    const b=document.getElementById('reload-device'),a=audit.me.longAmmo;
    if(b.hidden||!b.textContent.includes(a.loaded+'/6 +'+a.reserve))throw Error('HUD mismatch');
    return [...q.ammo(audit.me),b.getAttribute('aria-disabled')==='false',
      audit.sent.filter(t=>t==='reload').length];
  };
  addEventListener('keydown',event=>{
    if(!audit.pausedIn||!['KeyR','Space'].includes(event.code))return;
    if(!event.isTrusted||event.target.id!=='arena-view')throw Error('untrusted key source');
    q.keys.push([event.code,event.repeat,Math.floor(performance.now()-q.seen)]);
  },true);
}"""

WATCH = """()=>{
  let state=audit.state;
  const q=reserveTest;
  q.seen=performance.now();
  Object.defineProperty(audit,'state',{get:()=>state,set:s=>{state=s;q.seen=performance.now()}});
}"""


def exercise(actor, peer):
    from roundtrip_series import focus
    focus(actor)
    team = actor.evaluate('audit.me.team')
    keys = actor.keyboard
    row = dict(team=team)
    assert team == peer.evaluate('audit.other.team')

    def both(predicate):
        for page, seat in ((actor, 'me'), (peer, 'other')):
            page.wait_for_function(predicate.replace('@', 'audit.'+seat), polling=12)

    def fire(number):
        actor.wait_for_function('audit.me.weaponReady')
        keys.press('Space')
        both(f'@.pulseSequence==={number}')

    def transfer(number):
        keys.press('r')
        both(f'@.longAmmo.reloadStartedSequence==={number}')
        both(f'@.longAmmo.reloadCompletedSequence==={number}&&@.weaponReady')

    actor.locator('#loadout-toggle').press('Enter')
    actor.locator('#loadout-options [data-slot="20"]').press('Enter')
    both('@.activeSlot===20&&@.weaponReady')
    row['profile'] = actor.evaluate("""()=>{
      const p=audit.me,m=p.longAmmo;
      return [p.activeSlot,m.capacity,m.reloadDurationMs,m.cadenceMs,m.automatic];
    }""")
    focus(actor)
    # Fire away from the other seat, using the regular turn control.
    if not actor.evaluate('reserveTest.away()'):
        keys.down('ArrowRight')
        actor.wait_for_function('reserveTest.away()', polling=12)
        keys.up('ArrowRight')
    for page in (actor, peer):
        page.evaluate('team=>reserveTest.follow(team)', team)

    for n in range(1, 7):
        fire(n)
    transfer(1)
    for n in range(7, 12):
        fire(n)
    transfer(2)
    row['lastReserve'] = actor.evaluate('reserveTest.status()')
    print(team, 'last reserve', row['lastReserve'], flush=True)

    def delayed(number, reserve):
        actor.wait_for_function('performance.now()-reserveTest.seen<100&&audit.me.weaponReady')
        actor.evaluate('audit.pausedIn=true')
        keys.press('Space')
        peer.wait_for_function(f'audit.other.pulseSequence==={number}&&audit.other.longAmmo.loaded===5',
                               polling=8)
        observed = peer.evaluate('reserveTest.ammo(audit.other)')
        actor.wait_for_function(f'reserveTest.trace.at(-1)[0]==={number}', polling=8)
        held = actor.evaluate('reserveTest.trace.at(-1)')
        before = actor.evaluate('reserveTest.status()')
        keys.down('r')
        keys.down('r')
        keys.up('r')
        keys.press('r')
        after = actor.evaluate('reserveTest.status()')
        if reserve:
            peer.wait_for_function('audit.other.longAmmo.reloading', polling=12)
        queued = actor.evaluate('audit.resumeIn()')
        if reserve:
            both('@.longAmmo.reloading')
            keys.press('r')
            both('@.longAmmo.reloadCompletedSequence===3&&@.weaponReady')
        else:
            both('@.pulseSequence===13&&@.weaponReady')
            keys.press('r')
            actor.wait_for_timeout(1500)
        settled = actor.evaluate('reserveTest.status()')
        print(team, number, observed, before, after, settled, flush=True)
        return dict(observer=observed, held=held, before=before, after=after,
                    queued=queued, settled=settled)

    row['one'] = delayed(12, True)
    row['zero'] = delayed(13, False)
    for n in range(14, 19):
        fire(n)
    keys.press('r')
    actor.wait_for_timeout(1500)
    row['empty'] = actor.evaluate('reserveTest.status()')
    row['shooter'] = actor.evaluate('reserveTest.trace')
    row['observer'] = peer.evaluate('reserveTest.trace')
    row['keys'] = actor.evaluate('reserveTest.keys')
    row['commands'] = actor.evaluate("audit.sent.filter(t=>t==='pulse'||t==='reload')")
    for page in (actor, peer):
        page.evaluate('reserveTest.team=null')
    print(team, 'empty', row['empty'], row['keys'], flush=True)
    return row


def verify(data, folder):
    """Check shot, reload, transfer and UI traces using the standalone report."""
    if not __debug__:
        raise RuntimeError('Enable Python assertions')
    assert data['world'] == 'depot' and data['errors'] == 0
    for field in ('client', 'inventory'):
        digest = data[field]
        assert len(digest) == 64 and all(c in '0123456789abcdef' for c in digest)
    assert tuple(row['team'] for row in data['rows']) == TEAMS
    # Derive every state independently. One accepted shot spends one round.
    loaded, reserve, completed = 6, 12, 0
    trace = [[0, loaded, reserve, 0, 0, False]]
    commands = []
    for shot in range(1, 19):
        commands.append('pulse')
        loaded -= 1
        trace.append([shot, loaded, reserve, completed, completed, False])
        if shot in (6, 11, 12):
            commands.append('reload')
            trace.append([shot, loaded, reserve, completed+1, completed, True])
            transferred = min(6-loaded, reserve)
            loaded += transferred
            reserve -= transferred
            completed += 1
            trace.append([shot, loaded, reserve, completed, completed, False])
    for row in data['rows']:
        assert row['profile'] == [20, 6, 1450, 520, False]
        assert row['commands'] == commands
        assert row['shooter'] == row['observer'] == trace
        assert all(spent+inside+remaining == 18 for spent, inside, remaining, *_ in row['shooter'])
        assert row['lastReserve'] == [11,6,1,2,2,False,False,2]
        one, zero = row['one'], row['zero']
        assert one['queued'] > 0 and zero['queued'] > 0
        assert one['observer'] == one['held'] == [12,5,1,2,2,False]
        assert one['before'] == [11,6,1,2,2,False,True,2]
        assert one['after'] == [11,6,1,2,2,False,False,3]
        assert one['settled'] == [12,6,0,3,3,False,False,3]
        assert zero['observer'] == zero['held'] == [13,5,0,3,3,False]
        assert zero['before'] == zero['after'] == one['settled']
        assert zero['settled'] == [13,5,0,3,3,False,False,3]
        assert row['empty'] == [18,0,0,3,3,False,False,3]
        assert [(key, repeat) for key, repeat, _ in row['keys']] == [
            ('Space', False), ('KeyR', False), ('KeyR', True), ('KeyR', False)]*2
        assert all(0 <= age < 500 for _, _, age in row['keys'])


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
                page.evaluate(TRACE)
                page.evaluate(DRIVER)
                page.evaluate(WATCH)
                tabs.append(page)
            join(tabs, 'casual', 'CR-'+token_hex(4).upper())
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
