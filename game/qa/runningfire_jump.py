"""Jump while sprinting and reload the first shot before its local receipt."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory

WORLDS = ('yerevan', 'cape-town')
TEAMS = ('cyan', 'amber')
COLUMNS = ('xMm', 'yMm', 'zMm', 'grounded', 'landing', 'sprinting', 'crouching',
           'pulse', 'loaded', 'reserve', 'started', 'completed')
STRIDE = Path(__file__).resolve().parents[1]/'verification/arda-worlds/stride/match/match.json'

# DRIVER holds real packets on the shooter. Measure the states as each app
# receives them, including ordered delivery of the shooter's delayed updates.
WATCH = """()=>{
  const a=audit,q=window.flight={team:null};
  const mm=n=>Math.round(n*1000);
  const sample=s=>{
    if(!q.team)return;
    const p=s.players.find(p=>p.team===q.team),m=p.longAmmo;
    if(s.phase!=='playing'||s.activeCount!==2||s.heldCount||s.players.some(x=>x.isBot)||
       p.activeSlot!==19||p.moveScale!==1||m.capacity!==12||m.reloadDurationMs!==1200)
      throw Error('unexpected seat or weapon');
    const state=[mm(p.x),mm(p.y),mm(p.z),p.grounded,p.landingSequence,p.sprinting,p.crouching,
      p.pulseSequence,m.loaded,m.reserve,m.reloadStartedSequence,m.reloadCompletedSequence];
    if(q.trace.at(-1)?.join()!==state.join())q.trace.push(state);
    q.seen=performance.now();
  };
  let state=a.state;
  Object.defineProperty(a,'state',{get:()=>state,set:s=>{state=s;sample(s)}});
  q.start=team=>{
    Object.assign(q,{team,keys:[],actions:[],inputs:[],trace:[],started:performance.now()});
    sample(a.state);
  };
  q.end=()=>{q.team=null;return q.trace};
  q.hud=()=>{
    const b=document.getElementById('reload-device'),p=a.me,m=p.longAmmo;
    if(b.hidden||!b.textContent.includes(m.loaded+'/12 +'+m.reserve))throw Error('wrong ammo label');
    return [m.loaded,m.reserve,p.pulseSequence,b.getAttribute('aria-disabled')==='false',
      m.reloading,p.grounded,p.sprinting,p.landingSequence];
  };
  q.hold=()=>{a.pausedIn=true;q.at=performance.now()};
  q.release=()=>[a.resumeIn(),Math.round(performance.now()-q.at)];
  for(const type of ['keydown','keyup'])addEventListener(type,e=>{
    if(!q.team||q.team!==a.me?.team||!['Space','KeyW','KeyJ','KeyR','ShiftLeft'].includes(e.code))return;
    if(!e.isTrusted||e.target.id!=='arena-view')throw Error('keyboard focus lost');
    q.keys.push([type==='keydown'?'down':'up',e.code,e.repeat,a.me.grounded,
      a.pausedIn,Math.floor(performance.now()-q.seen)]);
  },true);
  const send=WebSocket.prototype.send;
  WebSocket.prototype.send=function(raw){
    if(q.team&&a.me?.team===q.team){
      const m=JSON.parse(raw);
      if(['pulse','reload','jump','equip'].includes(m.type)){
        if(m.seenSpawn!==a.me.spawnSequence)throw Error('life changed');
        if(['pulse','reload'].includes(m.type)&&(m.seenSlot!==19||m.seenEquip!==a.me.equipSequence))
          throw Error('weapon changed');
        q.actions.push([m.type,a.me.grounded,a.me.sprinting,a.pausedIn]);
      }
      if(m.type==='input'){
        const input=[m.forward,m.strafe,!!m.crouch,!!m.sprint];
        if(q.inputs.at(-1)?.join()!==input.join())q.inputs.push(input);
      }
    }
    return send.call(this,raw);
  };
}"""


def exercise(actor, peer, world):
    from roundtrip_series import focus
    focus(actor)
    actor.wait_for_function('audit.me?.weaponReady&&audit.me.grounded')
    team = actor.evaluate('audit.me.team')
    assert team == peer.evaluate('audit.other.team')
    keys = actor.keyboard
    row = dict(world=world, team=team)

    def both(condition):
        for page, seat in ((actor, 'me'), (peer, 'other')):
            page.wait_for_function(condition.replace('@', 'audit.'+seat), polling=8)

    for page in (actor, peer):
        assert page.evaluate('audit.state.roomConfig.world') == world
        page.evaluate('team=>flight.start(team)', team)
    before = actor.evaluate('audit.me.landingSequence')
    row['start'] = actor.evaluate('flight.hud()')
    keys.down('Shift')
    keys.down('w')
    both('@.sprinting&&@.grounded')
    actor.wait_for_function('Math.hypot(flight.trace[0][0]-audit.me.x*1000,'
                            'flight.trace[0][2]-audit.me.z*1000)>40', polling=8)
    keys.down('j')
    keys.down('j')
    keys.up('j')
    both('!@.grounded&&@.sprinting')
    keys.press('j')
    actor.evaluate('flight.hold()')
    keys.down('Space')
    peer.wait_for_function('audit.other.pulseSequence===1&&audit.other.longAmmo.loaded===11', polling=8)
    row['early'] = actor.evaluate('flight.hud()')
    keys.press('r')
    row['requested'] = actor.evaluate('flight.hud()')
    keys.up('w')
    keys.up('Shift')
    peer.wait_for_function('audit.other.longAmmo.reloading', polling=8)
    row['queued'], row['holdMs'] = actor.evaluate('flight.release()')
    both('@.longAmmo.reloading')
    both(f'@.grounded&&!@.sprinting&&!@.crouching&&@.landingSequence==={before+1}')
    row['landed'] = actor.evaluate('flight.hud()')
    both('@.longAmmo.reloadCompletedSequence===1&&@.weaponReady')
    actor.wait_for_timeout(330)
    row['held'] = actor.evaluate('flight.hud()')
    packets = [page.evaluate('audit.received') for page in (actor, peer)]
    row['stop'] = [page.evaluate('flight.trace.at(-1)') for page in (actor, peer)]
    keys.up('Space')
    actor.wait_for_timeout(330)
    row['postStopPackets'] = [p.evaluate('audit.received')-n for p,n in zip((actor,peer), packets)]
    row['final'] = actor.evaluate('flight.hud()')
    row.update(actor.evaluate('()=>({keys:flight.keys,actions:flight.actions,inputs:flight.inputs})'))
    row['shooter'] = actor.evaluate('flight.end()')
    row['peer'] = peer.evaluate('flight.end()')
    print(world, team, row['actions'], row['queued'], row['holdMs'], row['stop'], flush=True)
    return row


def stride():
    raw = STRIDE.read_bytes()
    record = json.loads(raw)
    values = {name: [record[name][k] for k in ('grounded', 'landingSequence', 'loaded',
                                               'reserve', 'reloading')]
              for name in ('jump', 'touchdown', 'reload', 'loaded', 'release')}
    return dict(sha256=sha256(raw).hexdigest(), states=values)


def transitions(records):
    result = []
    for sample in records:
        if not result or result[-1] != sample:
            result.append(sample)
    return result


def verify(data, folder):
    """Validate the packaged traces and the embedded Stride comparison offline."""
    if not __debug__:
        raise RuntimeError('Enable Python assertions')
    assert data['errors'] == 0 and tuple(data['columns']) == COLUMNS
    for key in ('inventory', 'client'):
        assert len(data[key]) == 64 and all(c in '0123456789abcdef' for c in data[key])
    assert data['stride']['sha256'] == 'bbd12dd96f4fcc71b39a87904255bbd10baf407be2928262893ad01c010267fa'
    prior = data['stride']['states']
    assert prior == dict(jump=[False,0,12,24,False], touchdown=[True,1,12,24,False],
                         reload=[True,1,11,24,True], loaded=[True,1,12,23,False],
                         release=[True,1,12,23,False])
    assert [(r['world'],r['team']) for r in data['rows']] == [(w,t) for w in WORLDS for t in TEAMS]
    for row in data['rows']:
        assert row['queued'] > 0 and 0 < row['holdMs'] < 500
        assert row['start'] == [12,24,0,False,False,True,False,0]
        assert row['early'] == [12,24,0,True,False,False,True,0]
        assert row['requested'] == [12,24,0,False,False,False,True,0]
        assert row['landed'] == [11,24,1,False,True,True,False,1]
        assert row['held'] == row['final'] == [12,23,1,False,False,True,False,1]
        assert row['actions'] == [['jump',True,True,False], ['pulse',False,True,True],
                                  ['reload',False,True,True]]
        assert row['inputs'] == [[0,0,False,True], [1,0,False,True],
                                 [0,0,False,True], [0,0,False,False]]
        keys = row['keys']
        assert [k[:3] for k in keys] == [
            ['down','ShiftLeft',False], ['down','KeyW',False], ['down','KeyJ',False],
            ['down','KeyJ',True], ['up','KeyJ',False], ['down','KeyJ',False],
            ['up','KeyJ',False], ['down','Space',False], ['down','KeyR',False],
            ['up','KeyR',False], ['up','KeyW',False], ['up','ShiftLeft',False],
            ['up','Space',False]]
        assert keys[2][3] and not keys[5][3] and keys[-1][3]
        assert all(not k[3] and k[4] and 0 <= k[5] < 500 for k in keys[7:12])
        assert len(row['postStopPackets']) == 2 and min(row['postStopPackets']) > 0
        trace = row['shooter']
        assert trace == row['peer'] and row['stop'] == [trace[-1],trace[-1]]
        assert all(len(s) == len(COLUMNS) and not s[6] for s in trace)
        # Stride jumped before firing. Here both actions occur aloft, so
        # compare the grounding sequence and magazine transitions separately.
        assert transitions(s[3:5] for s in trace) == [
            [True,0], prior['jump'][:2], prior['touchdown'][:2]]
        assert transitions(s[7:] for s in trace) == [
            [0,*prior['jump'][2:4],0,0], [1,*prior['reload'][2:4],0,0],
            [1,*prior['reload'][2:4],1,0], [1,*prior['release'][2:4],1,1]]
        assert transitions(s[5] for s in trace) == [False,True,False]
        air = [s for s in trace if not s[3]]
        assert air[0][5] and air[0][7] == 0 and not air[-1][5]
        assert any(s[5] and s[7] == 1 and s[10] == 0 for s in air)
        assert any(s[10] == 1 and s[11] == 0 for s in air)
        assert (air[0][0]-trace[0][0])**2 + (air[0][2]-trace[0][2])**2 >= 40**2
        assert (air[-1][0], air[-1][2]) != (air[0][0], air[0][2])
        # A 3-unit launch under gravity 12 peaks at 0.375. Sampling may
        # miss the exact apex. The floor at both tested starts is flat.
        heights = [s[1]-trace[0][1] for s in air]
        top = heights.index(max(heights))
        assert 250 <= heights[top] <= 376 and trace[0][1] == trace[-1][1]
        assert heights[:top+1] == sorted(heights[:top+1])
        assert heights[top:] == sorted(heights[top:], reverse=True)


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
    errors, rows = [], []
    out.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory() as tmp, sync_playwright() as pw, pw.chromium.launch(
            channel='chrome', args=['--mute-audio', '--disable-background-networking']) as browser:
        work = Path(tmp)
        with local_game(work, game.resolve(), environment(work)) as host:
            url = 'http://127.0.0.1:'+str(host.port)
            for world in WORLDS:
                tabs = []
                for name in ('Copper', 'Willow'):
                    page = browser.new_page(viewport=dict(width=1280, height=800))
                    page.set_default_timeout(9000)
                    page.on('pageerror', lambda _: errors.append('page'))
                    register(page, url)
                    page.goto(url+'/?world='+world, wait_until='domcontentloaded')
                    if page.locator('#arda-intro-skip').is_visible():
                        page.locator('#arda-intro-skip').click()
                    page.locator('#player-name').fill(name)
                    page.evaluate(DRIVER)
                    page.evaluate(WATCH)
                    tabs.append(page)
                join(tabs, 'casual', 'RJ-'+token_hex(4).upper())
                rows.extend(exercise(tabs[i], tabs[1-i], world) for i in range(2))
                for page in tabs:
                    page.close()
            data = dict(chrome=browser.version, rows=rows, errors=len(errors), stride=stride(),
                        columns=COLUMNS, inventory=files['SHA256SUMS'], client=files['wwwroot/client.js'])
    verify(data, out)
    (out/'summary.json').write_bytes((json.dumps(data, separators=(',', ':'))+'\n').encode())


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('game', type=Path)
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    if not __debug__:
        parser.error('Enable Python assertions')
    run(args.game, args.out)
