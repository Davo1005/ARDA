"""Withhold the first room packets on a live socket. Verify release from the other seat."""
from argparse import ArgumentParser
import json
from pathlib import Path
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory
from time import monotonic

sys.path.insert(0,str(Path(__file__).resolve().parent))
from changeover_retry import PROOF, DEFAULT, SETTINGS, HELD, drop, seat, stamp, wait_pair
from respite_expiry import page, join

PREVIOUS='8ba28d5f7e315491696dc7d1b95eabc815d40b42'

# Intercept delivery to the document only. Chrome still performs the upgrade,
# authentication and close. The server and the second player's client run normally.
HOLD="""()=>{
 const original=window.WebSocket;
 const q=window.gate={installed:performance.now(),frames:[],closed:[],opened:false,closedAt:0};
 window.WebSocket=class extends original{
  constructor(...args){
   super(...args);
   window.WebSocket=original;
   q.ws=this;
   this.addEventListener('open',()=>q.opened=true);
   // The observers installed by super() track the current seat. Deliver old
   // messages only to this socket's game listener, keeping observers independent.
   const game=[];
   this.addEventListener('message',event=>{
    event.stopImmediatePropagation();
    if(q.frames.length<5)q.frames.push(event.data);
   },true);
   q.late=()=>{
    for(const data of q.frames){
     for(const listener of game)listener.call(this,{currentTarget:this,target:this,data});
    }
    return q.frames.length;
   };
   this.addEventListener=(type,listener,...opts)=>{
    if(type==='message'){game.push(listener);q.listenerCount=game.length}
    else super.addEventListener(type,listener,...opts);
   };
   this.addEventListener('close',()=>q.closedAt=performance.now());
  }
  close(code,reason){
   q.closed.push([code??0,reason==='Left room.',this.readyState]);
   return super.close(...arguments);
  }
 };
}"""

EMPTY="qa.state?.activeCount===1&&qa.state?.heldCount===0"
OCCUPIED="qa.state?.activeCount===2&&qa.state?.heldCount===0"


def play(browser,url,returning,manual,baseline,world):
    from shoulder_room import focus
    errors=[]
    room='WA-'+token_hex(4)
    host,guest=[page(browser,url,alias,errors) for alias in ('Copper','Cloud')]
    join(host,room)
    host.locator('#inspect-waiting').wait_for(state='visible')
    if returning:
        join(guest,room)
        actor,peer=host,guest
        wait_pair(actor,peer)
        focus(actor)
        actor.locator('#round-start').wait_for(state='hidden')
        actor.keyboard.press('Space')
        peer.wait_for_function('qa.peer.pulseSequence===1')
        drop(actor,peer)
    else:
        actor,peer=guest,host
        actor.set_viewport_size(dict(width=320,height=700))
        actor.locator('#room-code').fill(room)
    actor.bring_to_front()
    assert bool(actor.evaluate(PROOF))==returning
    actor.evaluate(HOLD)
    action='#reconnect-game' if returning else '#join'
    start=monotonic()
    actor.locator(action).click()
    actor.wait_for_function("gate.opened&&gate.frames.length>=2")
    peer.wait_for_function(OCCUPIED)
    assert actor.evaluate("gate.listenerCount===1&&JSON.parse(gate.frames[0]).type==='welcome'")
    assert actor.evaluate("JSON.parse(gate.frames[0]).mapRevision")==world
    assert actor.evaluate("!!JSON.parse(gate.frames[0]).returned")==returning
    assert actor.locator('#match').is_hidden()
    leave=actor.locator('#leave-loading')
    visible=leave.is_visible()
    assert visible!=baseline and actor.locator('#cancel-return').is_hidden()
    if manual:
        leave.click()
    actor.wait_for_function("gate.closedAt>0&&qa.read().joinReady",timeout=16000)
    duration=round(1000*(monotonic()-start))
    peer.wait_for_function('qa.state?.activeCount===1')
    held=peer.evaluate('qa.state.heldCount')
    reserved=bool(actor.evaluate(PROOF))
    offered=actor.locator('#reconnect-game').is_visible()
    closed=actor.evaluate('gate.closed')
    ready=actor.evaluate("document.activeElement.id==='join'")
    message=actor.evaluate("document.getElementById('join-error').textContent.includes('too long')")
    print('return' if returning else 'join','manual',manual,'leave visible',visible,
          'close',closed,'held',held,'retry offered',offered,'elapsed',duration,flush=True)
    assert actor.locator('#match').is_hidden() and leave.is_hidden()
    assert actor.evaluate(SETTINGS)==peer.evaluate(SETTINGS)==DEFAULT
    before=actor.evaluate('qa.opens')
    actor.locator('#reconnect-game' if offered else '#join').click()
    actor.wait_for_function("n=>qa.opens===n+1",arg=before)
    stillHeld=False
    if baseline:
        actor.wait_for_function("qa.socket.readyState===3&&qa.read().joinReady")
        stillHeld=peer.evaluate(HELD)
        assert not actor.evaluate(PROOF) and actor.locator('#reconnect-game').is_hidden()
        assert actor.locator('#match').is_hidden()
    else:
        wait_pair(actor,peer)
        focus(actor)
        actor.locator('#round-start').wait_for(state='hidden')
        assert not actor.evaluate('qa.welcome.returned')
        assert actor.evaluate('qa.ammo(qa.me)')==[12,24,0]
        beforeSeat=seat(actor)
        assert actor.evaluate(PROOF)==beforeSeat[-1]
        cues=peer.evaluate('qa.cues.length')
        assert actor.evaluate('gate.late()')>=2
        actor.wait_for_timeout(220)
        assert seat(actor)==beforeSeat and actor.evaluate(PROOF)==beforeSeat[-1]
        assert actor.evaluate('qa.ammo(qa.me)')==peer.evaluate('qa.ammo(qa.peer)')==[12,24,0]
        assert actor.evaluate("document.activeElement.id==='arena-view' && !qa.me.sprinting && !qa.me.crouching")
        actor.keyboard.press('Space')
        peer.wait_for_function('qa.peer.pulseSequence===1')
        actor.wait_for_function('qa.me.pulseSequence===1&&qa.me.weaponReady')
        assert peer.evaluate('qa.ammo(qa.peer)')==actor.evaluate('qa.ammo(qa.me)')==[11,24,1]
        assert peer.evaluate('n=>qa.cues.slice(n)',cues)==['pulse']
    assert not errors
    for p in (actor,peer):
        p.context.close()
    print('retry blocked',stillHeld,flush=True)
    return dict(returning=returning,manual=manual,visible=visible,duration=duration,closed=closed,
                held=held,reserved=reserved,offered=offered,focused=ready,timeout=message,
                retryBlocked=stillHeld,latePacketsChecked=not baseline,shotsAfterRetry=int(not baseline))


def unrelated(browser,url):
    """Leaving a stalled new room must not discard the previous team's reservation."""
    from changeover_retry import restored
    from shoulder_room import focus
    errors=[]
    actor,peer,host=[page(browser,url,alias,errors) for alias in ('North','East','West')]
    a,b=['WA-'+token_hex(4) for _ in range(2)]
    join(host,b)
    host.locator('#inspect-waiting').wait_for(state='visible')
    join(peer,a)
    peer.locator('#inspect-waiting').wait_for(state='visible')
    join(actor,a)
    wait_pair(actor,peer)
    focus(actor)
    actor.locator('#round-start').wait_for(state='hidden')
    actor.keyboard.press('Space')
    peer.wait_for_function('qa.peer.pulseSequence===1')
    actor.wait_for_function('qa.me.pulseSequence===1&&qa.me.weaponReady')
    old,other=seat(actor),seat(peer)
    drop(actor,peer)
    actor.evaluate(HOLD)
    join(actor,b)
    actor.wait_for_function('gate.opened&&gate.frames.length>=2')
    host.wait_for_function(OCCUPIED)
    actor.locator('#leave-loading').click()
    host.wait_for_function(EMPTY)
    actor.wait_for_function('qa.read().enabled&&qa.read().joinReady')
    assert actor.evaluate('gate.closed')==[[1000,True,1]]
    assert actor.evaluate(PROOF)==old[-1] and peer.evaluate(HELD)
    actor.locator('#reconnect-game').click()
    current=restored(actor,peer,old,other)
    focus(actor)
    assert actor.evaluate('gate.late()')>=2
    actor.wait_for_timeout(180)
    assert seat(actor)==current and actor.evaluate(PROOF)==current[-1]
    assert actor.evaluate('qa.ammo(qa.me)')==peer.evaluate('qa.ammo(qa.peer)')==[11,24,1]
    actor.keyboard.press('Space')
    peer.wait_for_function('qa.peer.pulseSequence===2')
    actor.wait_for_function('qa.me.pulseSequence===2&&qa.me.weaponReady')
    assert actor.evaluate('qa.ammo(qa.me)')==peer.evaluate('qa.ammo(qa.peer)')==[10,24,2]
    assert host.evaluate(EMPTY) and not errors
    for p in (actor,peer,host):
        assert p.evaluate(SETTINGS)==DEFAULT
        p.context.close()
    return dict(originalReturned=True,otherHeld=0,roundPreserved=True,ammo=[11,10],shots=[1,2])


def verify(data,folder):
    baseline=data['commit']==PREVIOUS
    assert data['world']=='harbor' and data['sound']==DEFAULT
    plan=[(r,m) for m in ([False] if baseline else [False,True]) for r in [False,True]]
    assert [(r['returning'],r['manual']) for r in data['rows']]==plan
    for row in data['rows']:
        assert row['visible'] is not baseline
        assert row['duration']>0
        if row['manual']:
            assert row['duration']<10000
        else:
            assert row['duration']>=9800
        assert row['closed']==([[0,False,1]] if baseline else [[1000,True,1]])
        assert row['held']==int(baseline) and row['retryBlocked']==baseline
        assert row['offered']==row['reserved']==(baseline and row['returning'])
        assert row['focused']==(not row['offered'])
        assert row['timeout']==(not row['manual'] and not row['offered'])
        assert row['latePacketsChecked'] is not baseline and row['shotsAfterRetry']==int(not baseline)
    if not baseline:
        assert data['unrelated']==dict(originalReturned=True,otherHeld=0,roundPreserved=True,
                                       ammo=[11,10],shots=[1,2])
    return dict(trials=len(plan),stranded=sum(r['held'] for r in data['rows']),
                retryShots=sum(r['shotsAfterRetry'] for r in data['rows']))


def run(game,receipt,out):
    from playwright.sync_api import sync_playwright
    from verify_web_package import environment,hashes,local_game
    from foyer_room import WORLD
    manifest=game/'SHA256SUMS'
    assert stamp(manifest)==receipt['inventorySha256']
    assert hashes(game)==dict({s[66:]:s[:64] for s in manifest.read_text('utf8').splitlines()},
                              SHA256SUMS=receipt['inventorySha256'])
    out.mkdir(exist_ok=False,parents=True)
    baseline=receipt['commit']==PREVIOUS
    world=receipt['worlds'][WORLD]
    with TemporaryDirectory() as tmp,sync_playwright() as pw:
        work=Path(tmp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(
                channel='chrome',args=['--mute-audio']) as browser:
            url=f'http://127.0.0.1:{server.port}'
            rows=[play(browser,url,r,m,baseline,world) for m in ([False] if baseline else [False,True])
                  for r in [False,True]]
            return dict(commit=receipt['commit'],archiveSha256=receipt['sha256'],
                        serverSha256=receipt['serverSha256'],chrome=browser.version,sound=DEFAULT,
                        world=WORLD,worldRevision=world,rows=rows,
                        unrelated=None if baseline else unrelated(browser,url))


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for name in ('game','receipt','out'):
        parser.add_argument(name,type=Path)
    args=parser.parse_args()
    if not __debug__ or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Use a separate output directory with assertions enabled.')
    data=run(args.game.resolve(),json.loads(args.receipt.read_bytes()),args.out.resolve())
    print(verify(data,args.out))
    (args.out/'summary.json').write_bytes((json.dumps(data,indent=2)+'\n').encode())
