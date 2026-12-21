"""Retry Join and Return on both seats after one or several failed identity checks."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lastseat_browser import DEFAULT, SETTINGS

PRIOR = 'daffb153748bc9676bcf9182d8350bfdee703fc7716788e64f1bc406485233ad'
PROOF = """()=>JSON.parse(sessionStorage.getItem('prism-yard.room-return.v1'))?.resumeProof??null"""
PAIR = """qa.state?.phase==='playing'&&qa.state.activeCount===2&&qa.state.heldCount===0&&
    qa.me&&qa.peer&&!qa.me.isBot&&!qa.peer.isBot"""
HELD = 'qa.state?.activeCount===1&&qa.state.heldCount===1'

# Only event names, counters and normalized messages enter the report.
# In particular the storage value, welcome, profile and room never do.
OBSERVE = """()=>{
  const q=qa;
  q.actions=[];q.clicks=[];q.identity=0;q.opens=0;
  const get=window.fetch;
  window.fetch=function(input,...rest){
    if(new URL(input.url??input,location.href).pathname==='/api/identity/me')q.identity++;
    return get.call(this,input,...rest);
  };
  window.WebSocket=class extends WebSocket{
    constructor(...args){super(...args);q.socket=this;q.opens++}
    send(raw){
      const cmd=JSON.parse(raw);
      if(['pulse','reload','equip','restart'].includes(cmd.type))q.actions.push(cmd.type);
      return super.send(raw);
    }
  };
  addEventListener('click',event=>{
    const button=event.target.closest('#join,#reconnect-game');
    if(button)q.clicks.push([button.id,event.isTrusted,event.detail]);
  },true);
  q.read=()=>{
    const find=id=>document.getElementById(id);
    const status=find('reconnect-status').textContent;
    const error=find('join-error').textContent;
    const button=find('reconnect-game');
    return {
      status:!status?'clear':status.startsWith('Returning to ')?'pending':
        status.startsWith('Connection lost')?'lost':/try again/i.test(status)?'retry':'other',
      error:!error?'clear':/check your account/i.test(error)?'identity':'other',
      enabled:button.checkVisibility()&&!button.disabled,
      joinReady:find('join').getAttribute('aria-disabled')==='false'&&!find('room-code').readOnly,
      opens:q.opens,identity:q.identity,actions:q.actions.length,clicks:q.clicks.length
    };
  };
}"""


def stamp(path):
    return sha256(path.read_bytes()).hexdigest()


def seat(page):
    # Retain identifiers in memory only. Never print them on assertion failure.
    from quickdraw_rejoin import SEAT
    return page.evaluate(SEAT)


def ui(page):
    return page.evaluate('qa.read()')


def delta(before, after):
    return [after[k]-before[k] for k in ('identity','opens','actions','clicks')]


def fault(page, button):
    # Install one response on this isolated actor after all welcome/close
    # handling. No global network throttle or changes to the peer socket.
    route = '**/api/identity/me'
    def unavailable(request):
        request.fulfill(status=503,content_type='application/json',body='{}')
    page.route(route,unavailable,times=1)
    before = ui(page)
    with page.expect_response(lambda response: response.url.endswith('/api/identity/me') and response.status==503):
        page.locator('#'+button).click()
    page.wait_for_function("qa.read().joinReady&&document.querySelector('#match').hidden")
    page.wait_for_timeout(180)
    after = ui(page)
    assert page.evaluate('qa.clicks.at(-1)') == [button,True,1]
    return dict(request=delta(before,after),status=after['status'],error=after['error'],
                enabled=after['enabled'],joinReady=after['joinReady'])


def open_seat(browser, url, room, host, errors):
    from frontline_load_check import register
    from foyer_room import WATCH, WORLD, skip
    p = browser.new_page(viewport=dict(width=1360,height=850))
    p.set_default_timeout(9500)
    p.on('pageerror',lambda _:errors.append('page'))
    register(p,url)
    p.add_init_script(f'({WATCH})(false);({OBSERVE})()')
    p.goto(url+'/?world='+WORLD,wait_until='domcontentloaded')
    skip(p)
    p.locator('#player-name').fill('Cloud' if host else 'Copper')
    p.locator('#team-size').select_option('1')
    p.locator('#room-code').fill(room)
    p.wait_for_timeout(350)
    assert p.evaluate(PROOF) is None
    failed = fault(p,'join')
    assert p.evaluate(PROOF) is None
    before = ui(p)
    p.locator('#join').click()
    p.wait_for_function('qa.welcome&&qa.state&&qa.opens===1')
    if host:
        p.locator('#inspect-waiting').wait_for(state='visible')
    after = ui(p)
    assert p.evaluate('qa.clicks.at(-1)') == ['join',True,1]
    assert p.evaluate(PROOF) and not p.evaluate('qa.welcome.returned')
    return p,dict(failed=failed,retry=delta(before,after),status=after['status'],error=after['error'])


def wait_pair(actor, peer):
    for p in (actor,peer):
        p.wait_for_function(PAIR)
        p.locator('#arena-view').wait_for(state='visible')


def drop(actor, peer):
    # Normal close without the Leave reason is the game's held-seat path.
    actor.evaluate('qa.socket.close(1000)')
    actor.locator('#reconnect-game').wait_for(state='visible')
    peer.wait_for_function(HELD)
    actor.wait_for_function('qa.read().enabled&&qa.read().joinReady')


def restored(actor, peer, old, other):
    actor.wait_for_function('qa.welcome?.returned&&qa.socket?.readyState===1')
    wait_pair(actor,peer)
    current = seat(actor)
    assert current[:-1]==old[:-1] and current[-1]!=old[-1] and seat(peer)==other
    assert actor.evaluate(PROOF)==current[-1]
    status = ui(actor)
    assert not status['enabled'] and status['status']==status['error']=='clear'
    return current


def trial(actor, peer, control, baseline, repeat):
    from quickdraw_rejoin import skip
    from shoulder_room import focus
    wait_pair(actor,peer)
    focus(actor)
    actor.locator('#round-start').wait_for(state='hidden')
    old, other = seat(actor), seat(peer)
    team = old[3]
    assert actor.evaluate(PROOF)==old[-1] and peer.evaluate(PROOF)==other[-1]
    peer_actions = peer.evaluate('qa.actions.length')
    offset = peer.evaluate('qa.cues.length')

    def ammo():
        local = actor.evaluate('qa.ammo(qa.me)')
        remote = peer.evaluate('qa.ammo(qa.peer)')
        assert local==remote
        return local

    def fire(seq):
        focus(actor)
        actor.keyboard.press('Space')
        actor.wait_for_function('n=>qa.me.pulseSequence===n&&qa.me.weaponReady',arg=seq)
        peer.wait_for_function('n=>qa.peer.pulseSequence===n',arg=seq)
        return ammo()

    initial = ammo()
    shot = fire(1)
    drop(actor,peer)
    assert actor.evaluate(PROOF)==old[-1]
    lost = ui(actor)
    failure = fault(actor,'reconnect-game')
    assert actor.evaluate(PROOF)==old[-1] and peer.evaluate(HELD)
    before = ui(actor)
    actor.locator('#reconnect-game').click()
    assert actor.evaluate('qa.clicks.at(-1)') == ['reconnect-game',True,1]
    if baseline:
        actor.wait_for_timeout(900)
    else:
        actor.wait_for_function('qa.welcome?.returned&&qa.socket?.readyState===1')
        wait_pair(actor,peer)
    after = ui(actor)
    observed = dict(retry=delta(before,after),enabled=after['enabled'],status=after['status'],
                    error=after['error'],held=peer.evaluate(HELD),sameProof=actor.evaluate(PROOF)==old[-1])
    print(team,'Join',control,'Return',failure,observed,flush=True)
    if baseline:
        # The measured retry above has already ended. Recover the held seat
        # separately to verify its proof still works and to test the peer.
        assert observed['held'] and observed['sameProof'] and observed['retry']==[0,0,0,1]
        actor.reload(wait_until='domcontentloaded')
        skip(actor)
        actor.locator('#reconnect-game').click()
    current = restored(actor,peer,old,other)
    back = ammo()
    assert actor.evaluate('qa.actions') == ([] if baseline else ['pulse'])
    # A later transport loss must allow a fresh attempt, including a longer outage.
    drop(actor,peer)
    burst = []
    if repeat:
        for _ in range(3):
            burst.append(fault(actor,'reconnect-game'))
            assert actor.evaluate(PROOF)==current[-1] and peer.evaluate(HELD)
    actor.locator('#reconnect-game').click()
    restored(actor,peer,current,other)
    second = fire(2)
    assert peer.evaluate('qa.actions.length') == peer_actions
    assert actor.evaluate('qa.actions') == (['pulse'] if baseline else ['pulse','pulse'])
    cues = peer.evaluate('n=>qa.cues.slice(n)',offset)
    assert actor.evaluate(SETTINGS)==peer.evaluate(SETTINGS)==DEFAULT
    result = dict(team=team,control=control,lost=lost['status'],failed=failure,observed=observed,
                  workaroundReload=baseline,retained=True,rotations=2,sameSeatRound=True,
                  ammo=[initial,shot,back,second],observerCues=cues)
    if repeat:
        result['outage'] = burst
    return result


def verify(data, folder, *, repeat=False):
    baseline = data['archiveSha256']==PRIOR
    assert baseline==(data['commit']=='fc2404a5fbaae7ee53440ac6933dd08ef514478e')
    assert not (baseline and repeat)
    assert data['world']=='harbor' and data['sound']==DEFAULT
    assert data['explicitLeaveCleared'] and data['serverRestarts']==0
    assert [row['team'] for row in data['rows']]==['cyan','amber']
    for row in data['rows']:
        control = row['control']
        assert control['failed']==dict(request=[1,0,0,1],status='clear',error='identity',
                                       enabled=False,joinReady=True)
        assert control['retry'][0]>=1 and control['retry'][1:]==[1,0,1]
        assert control['status']==control['error']=='clear'
        assert row['lost']=='lost' and row['workaroundReload']==baseline
        failure, retry = row['failed'], row['observed']
        assert failure['request']==[1,0,0,1] and failure['enabled'] and failure['joinReady']
        assert retry['held']==retry['sameProof']==retry['enabled']==baseline
        if baseline:
            assert failure['status']==retry['status']=='pending'
            assert failure['error']==retry['error']=='identity' and retry['retry']==[0,0,0,1]
        else:
            assert failure['status']=='retry' and failure['error'] in ('clear','identity')
            assert retry['status']==retry['error']=='clear'
            assert retry['retry'][0]>=1 and retry['retry'][1:]==[1,0,1]
        if repeat:
            assert row['outage']==[failure]*3
        else:
            assert 'outage' not in row
        assert row['retained'] and row['rotations']==2 and row['sameSeatRound']
        assert row['ammo']==[[12,24,0],[11,24,1],[11,24,1],[10,24,2]]
        assert row['observerCues']==['pulse','pulse']
    return dict(controls=2, identityFailures=10 if repeat else 4, inertRetries=2 if baseline else 0,
                cleanReturns=2, sameTabRecovery=0 if baseline else 2, shots=4)


def run(game, receipt, out, repeat=False):
    from playwright.sync_api import sync_playwright
    from foyer_room import WORLD
    from verify_web_package import environment, local_game, hashes
    assert stamp(game/'SHA256SUMS')==receipt['inventorySha256']
    assert hashes(game)==dict({s[66:]:s[:64] for s in (game/'SHA256SUMS').read_text('utf8').splitlines()},
                              SHA256SUMS=receipt['inventorySha256'])
    out.mkdir(exist_ok=False,parents=True)
    errors = []
    baseline = receipt['sha256']==PRIOR
    if baseline and repeat:
        raise ValueError('The earlier client cannot send another request without reloading.')
    with TemporaryDirectory() as tmp, sync_playwright() as pw:
        work = Path(tmp)
        with local_game(work,game,environment(work)) as server, pw.chromium.launch(
                channel='chrome',args=['--mute-audio']) as browser:
            url = f'http://127.0.0.1:{server.port}'
            room = 'CR-'+token_hex(4)
            seats = [open_seat(browser,url,room,host,errors) for host in (True,False)]
            pages = [entry[0] for entry in seats]
            wait_pair(*pages)
            for p in pages:
                assert p.evaluate('qa.first.revision')==receipt['worlds'][WORLD]
            rows = [trial(p,pages[1-i],control,baseline,repeat) for i,(p,control) in enumerate(seats)]
            pages[0].locator('#leave').click()
            pages[1].wait_for_function('qa.state.activeCount===1&&qa.state.heldCount===0')
            pages[1].locator('#leave').click()
            for p in pages:
                p.locator('#join').wait_for(state='visible')
                assert p.evaluate(PROOF) is None and not p.locator('#reconnect-game').is_visible()
                p.context.close()
            assert not errors, errors
            return dict(commit=receipt['commit'],archiveSha256=receipt['sha256'],
                        serverSha256=receipt['serverSha256'],chrome=browser.version,
                        world=WORLD,worldRevision=receipt['worlds'][WORLD],sound=DEFAULT,
                        serverRestarts=0,explicitLeaveCleared=True,rows=rows)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for arg in ('game','receipt','out'):
        parser.add_argument(arg,type=Path)
    parser.add_argument('--repeat',action='store_true',help='Inject three failures on the second return as well.')
    args=parser.parse_args()
    if not __debug__ or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and use an unused output directory.')
    data=run(args.game.resolve(),json.loads(args.receipt.read_bytes()),args.out.resolve(),args.repeat)
    print(verify(data,args.out,repeat=args.repeat))
    (args.out/'summary.json').write_text(json.dumps(data,allow_nan=False,separators=(',',':'))+'\n','utf8')
