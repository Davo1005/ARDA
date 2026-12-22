"""Check keyboard, wheel and touch actions during a one-sided network stall in a 2v2."""
from argparse import ArgumentParser
import json
from pathlib import Path
import re
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory
import traceback

QA = Path(__file__).resolve().parent
sys.path.insert(0, str(QA))
from changeover_tabs import picture
from coldframe_respawn import PHOTO
from lastseat_browser import DEFAULT, SETTINGS
from roundtrip_series import TEAMS, digest, focus
from verify_web_package import environment, hashes, local_game

SIZE = (820, 440)
WORLD = 'yerevan'

# Hold actual inbound states via DRIVER on only one client. Team pings are
# private, so a teammate confirms delivery while both opponents check isolation.
WATCH = """id=>{
  let state=audit.state,last=performance.now();
  const src=state.players.find(p=>p.id===id),round=state.roundId;
  const q=audit.test={events:[],commands:[],edges:[],pings:0,errors:0,frames:0};
  const marks=new Set();
  const observe=s=>{
    q.frames++;
    last=performance.now();
    const p=s.players.find(p=>p.id===id);
    if(s.roundId!==round || s.phase!=='playing'||s.activeCount!==4||s.heldCount||
       s.players.some(v=>v.isBot)||p.spawnSequence!==src.spawnSequence || p.sprinting || p.crouching ||
       !p.grounded || p.longAmmo?.reloading)q.errors++;
    const edge=[p.activeSlot,p.equipSequence,p.pulseSequence,p.longAmmo?.loaded??null];
    if(JSON.stringify(edge)!==JSON.stringify(q.edges.at(-1)))q.edges.push(edge);
    for(const m of s.teamPings)if(m.sourceId===id)marks.add(m.id);
    q.pings=marks.size;
  };
  observe(state);
  Object.defineProperty(audit,'state',{get:()=>state,set:s=>{state=s;observe(s)},configurable:true});
  q.lag=()=>Math.floor(performance.now()-last);
  q.delayed=()=>document.querySelector('#control-hint').textContent.includes('Connection delayed');
  const track=e=>{
    const button=e.target.closest('button');
    const key=e.code||(e.type==='wheel'?'wheel':button?.id||button?.dataset.slot);
    if(!e.isTrusted||e.repeat||e.type==='pointerdown'&&e.pointerType!=='touch')q.errors++;
    q.events.push([key,audit.pausedIn,q.delayed(),q.lag()]);
  };
  const types=['keydown','wheel','pointerdown'];
  for(const type of types)addEventListener(type,track,true);
  const send=WebSocket.prototype.send;
  WebSocket.prototype.send=function(raw){
    const c=JSON.parse(raw);
    if(c.type==='input'){
      if(c.forward||c.strafe||c.crouch||c.sprint)q.errors++;
    }else{
      if(c.seenSpawn!==src.spawnSequence)q.errors++;
      q.commands.push([c.type,c.slot??null,audit.pausedIn]);
    }
    return send.apply(this,arguments);
  };
  q.summary=()=>[q.edges.at(-1),q.pings,q.frames];
  q.done=()=>{
    for(const type of types)removeEventListener(type,track,true);
    WebSocket.prototype.send=send;
    Object.defineProperty(audit,'state',{value:state,writable:true,configurable:true});
    const {events,commands,edges,pings,frames,errors}=q;
    return {events,commands,edges,pings,frames,errors};
  };
}"""


def exercise(tabs, i, out, reference):
    actor, ally = tabs[i], tabs[i+2]
    witnesses = [actor, ally, tabs[1-i], tabs[3-i]]
    team = TEAMS[i]
    focus(actor)
    actor.locator('#round-start').wait_for(state='hidden')
    subject = actor.evaluate('audit.id')
    for p in witnesses:
        p.evaluate(WATCH, subject)
    images = {}
    def capture(tag):
        name = f'{team}-{tag}.webp'
        images[name] = picture(out, name, actor.evaluate(PHOTO))

    def slot(n):
        for p in witnesses:
            p.wait_for_function('n=>audit.test.edges.at(-1)[0]===n', arg=n)

    def wheel():
        actor.locator('#arena-view').hover()
        actor.mouse.wheel(0, 100)
        actor.wait_for_function("audit.test.events.at(-1)?.[0]==='wheel'")

    def rack():
        actor.locator('#loadout-toggle').tap()
        actor.locator('#loadout-options [data-slot="27"]').tap()
        actor.wait_for_timeout(145)  # include the 80 ms fallback for a suppressed touch click

    key = actor.keyboard.press
    beacon = actor.locator('#team-beacon')
    actor.wait_for_function('audit.test.lag()<100')
    actor.evaluate('audit.pausedIn=true')
    actor.wait_for_function('audit.test.delayed()&&audit.test.lag()>=625')
    for code in ('k','p','Space','Digit2'):
        key(code)
    wheel()
    # Exercise the beacon first, while the canvas still owns focus. A
    # rejected rack choice deliberately leaves the rack expanded.
    beacon.tap()
    rack()
    rack_open = actor.locator('#loadout-options').is_visible()
    actor.wait_for_timeout(220)
    held = [p.evaluate('audit.test.summary()') for p in witnesses]
    print(team, 'held', held, 'rack open', rack_open, flush=True)
    gap, queued = actor.evaluate('()=>[audit.test.lag(),audit.resumeIn()]')
    actor.wait_for_function('!audit.test.delayed()')
    actor.wait_for_timeout(300)
    restored = [p.evaluate('audit.test.summary()') for p in witnesses]
    capture('restored')

    # Use a real key, scroll and tap after the held states have drained.
    # Wait out the server's two-second ping interval for each positive control.
    focus(actor)
    key('k')
    slot(35)
    key('Digit2')
    slot(18)
    wheel()
    slot(19)
    rack()
    slot(27)
    key('Digit1')
    slot(19)
    prior = int(reference)
    for n, action in enumerate((beacon.tap, lambda:key('p')), start=1):
        if n>1 or prior:
            ally.wait_for_function('''id=>audit.state.teamPings.every(
                m=>m.sourceId!==id||m.remainingMs<1850)''', arg=subject)
        action()
        for p in (actor,ally):
            p.wait_for_function('n=>audit.test.pings===n',arg=prior+n)
    key('Space')
    for p in witnesses:
        p.wait_for_function('audit.test.edges.at(-1)[2]===1')
    actor.wait_for_timeout(420)
    capture('fresh')
    assert actor.evaluate("document.activeElement.id==='arena-view'&&!audit.test.delayed()")
    logs = [p.evaluate('audit.test.done()') for p in witnesses]
    return dict(team=team, gapMs=gap, queued=queued, rackOpen=rack_open, held=held, restored=restored,
                actor=logs[0], ally=logs[1], opponents=logs[2:], images=images)


def verify(data, folder):
    """Check the time of each gesture and agreement of all four seats, without Playwright."""
    if not __debug__:
        raise RuntimeError('Enable assertions')
    assert not re.search(r'https?://|wss?://|@|profileId|password|token|cookie|127[.]0[.]0[.]1|returnProof|resumeProof',
                         json.dumps(data), re.I)
    assert re.fullmatch('[0-9a-f]{40}', data['commit'])
    for field in ('archiveSha256','serverSha256','inventorySha256','clientSha256','hudSha256','revision'):
        assert re.fullmatch('[0-9a-f]{64}', data[field])
    assert data['mode']=='casual' and data['world']==WORLD and data['teamSize']==2
    assert data['sound']==DEFAULT and data['loopbackOnly'] and data['viewport']==list(SIZE)
    assert re.fullmatch(r'\d+(?:\.\d+){3}', data['chrome'])
    reference = data['reference']
    assert type(reference) is bool and len(data['rows'])==2
    blocked = ['KeyK','KeyP','Space','Digit2','wheel','team-beacon','loadout-toggle','27']
    fresh = ['KeyK','Digit2','wheel','loadout-toggle','27','Digit1','team-beacon','KeyP','Space']
    early = [18,20,27] if reference else []
    normal = [35,18,19,27,19]
    commands = [['equip',18,True],['equip',20,True],['ping',None,True],['equip',27,True]] if reference else []
    commands += [['equip',s,False] for s in normal] + [['ping',None,False]]*2 + [['pulse',None,False]]
    # Active slot, equip sequence, shot sequence, loaded rounds.
    capacities = {18:10,19:12,20:6,27:5,35:None}
    edges = [[slot,n,0,capacities[slot]] for n,slot in enumerate([19]+early+normal)]
    edges.append([19,edges[-1][1],1,11])
    for team,row in zip(TEAMS,data['rows']):
        assert row['team']==team and row['rackOpen'] is (not reference)
        assert row['gapMs']>=600 and row['queued']>=2
        actor = row['actor']
        assert actor['commands']==commands
        assert [event[0] for event in actor['events']]==blocked+fresh
        for n,(_,paused,hint,age) in enumerate(actor['events']):
            assert paused is hint is (n<len(blocked))
            assert (600<=age<=row['gapMs']) if paused else (0<=age<500)
        witnesses = [actor, row['ally'], *row['opponents']]
        assert len(witnesses)==len(row['held'])==len(row['restored'])==4
        for i,(log,held,restored) in enumerate(zip(witnesses,row['held'],row['restored'])):
            assert log['errors']==0 and log['edges']==edges
            assert log['pings']==(2+reference if i<2 else 0)
            if i:
                assert not log['commands'] and not log['events'] and held[2]>1
            else:
                assert restored[2]>=held[2]+row['queued']
            assert 0<held[2]<=restored[2]<log['frames']
            assert held[:2]==[edges[len(early) if i else 0], int(i==1 and reference)]
            assert restored[:2]==[edges[len(early)], int(i<2 and reference)]
        assert set(row['images'])=={f'{team}-{tag}.webp' for tag in ('restored','fresh')}
        for name,expected in row['images'].items():
            path = Path(folder)/name
            assert path.read_bytes()[8:12]==b'WEBP' and digest(path)==expected
    return dict(teams=2, seats=4, staleEquips=2*len(early), staleBeacons=2*reference,
                freshEquips=10, freshBeacons=4, freshShots=2, opponentBeacons=0, images=4)


def run(game, receipt, out, reference):
    from playwright.sync_api import sync_playwright
    from safestop_browser import DRIVER, register
    inventory = game/'SHA256SUMS'
    assert digest(inventory) == receipt['inventorySha256']
    assert digest(game/'PrismYard.Server.dll') == receipt['serverSha256']
    assert hashes(game) == dict({s[66:]:s[:64] for s in inventory.read_text('utf8').splitlines()},
                                SHA256SUMS=receipt['inventorySha256'])
    out.mkdir(exist_ok=False, parents=True)
    with TemporaryDirectory(prefix='arda-stillaim-') as tmp, sync_playwright() as pw:
        work = Path(tmp)
        with local_game(work, game, environment(work)) as server, pw.chromium.launch(
                channel='chrome', args=['--mute-audio','--disable-background-networking']) as browser:
            url = f'http://127.0.0.1:{server.port}'
            code = 'SA-'+token_hex(4).upper()
            errors, tabs = [], []
            for i, alias in enumerate(('Copper','Willow','Hazel','Silver')):
                p = browser.new_page(viewport=dict(width=SIZE[0], height=SIZE[1]), is_mobile=True, has_touch=True)
                p.set_default_timeout(9000)
                p.on('pageerror', lambda _:errors.append('page'))
                register(p, url)
                p.goto(url+'/?world='+WORLD, wait_until='domcontentloaded')
                if p.locator('#arda-intro-skip').is_visible():
                    p.locator('#arda-intro-skip').click()
                p.locator('#player-name').fill(alias)
                p.evaluate(DRIVER)
                p.locator('#room-code').fill(code)
                if not i:
                    p.locator('#team-size').select_option('2')
                p.locator('#join').click()
                p.wait_for_function('n=>audit.state?.activeCount===n', arg=i+1)
                assert p.evaluate('audit.me.team') == TEAMS[i%2]
                tabs.append(p)
            for p in tabs:
                p.wait_for_function("audit.state.phase==='playing'")
                assert p.evaluate('audit.state.roomConfig.mode') == 'casual'
                assert p.evaluate('audit.state.mapRevision') == receipt['worlds'][WORLD]
            rows = [exercise(tabs, i, out, reference) for i in (0,1)]
            for p in tabs:
                assert p.evaluate(SETTINGS) == DEFAULT
                p.context.close()
            assert not errors
            return dict(commit=receipt['commit'], archiveSha256=receipt['sha256'],
                        serverSha256=receipt['serverSha256'], inventorySha256=receipt['inventorySha256'],
                        clientSha256=digest(game/'wwwroot/client.js'), hudSha256=digest(game/'wwwroot/loadout-hud.js'),
                        chrome=browser.version, world=WORLD, revision=receipt['worlds'][WORLD],
                        viewport=list(SIZE), mode='casual', teamSize=2, loopbackOnly=True,
                        reference=reference, sound=DEFAULT, rows=rows)


if __name__=='__main__':
    parser = ArgumentParser(description=__doc__)
    for arg in ('game','receipt','out'):
        parser.add_argument(arg, type=Path)
    parser.add_argument('--reference', action='store_true')
    args = parser.parse_args()
    if not __debug__ or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and use an unused output directory.')
    try:
        report = run(args.game.resolve(), json.loads(args.receipt.read_bytes()), args.out.resolve(), args.reference)
        print(verify(report, args.out))
        (args.out/'summary.json').write_bytes((json.dumps(report,separators=(',',':'))+'\n').encode())
    except Exception as error:
        frames = [f'{Path(f.filename).name}:{f.lineno}' for f in traceback.extract_tb(error.__traceback__)
                  if Path(f.filename).parent == QA]
        sys.exit(f'Gap check failed ({type(error).__name__}) at {" > ".join(frames)}')
