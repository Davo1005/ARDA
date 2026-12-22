"""Let real browser sockets time out in CONNECTING before a named Join and Return."""
from argparse import ArgumentParser
import json
from pathlib import Path
from secrets import token_hex
import socket
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0,str(Path(__file__).resolve().parent))
from changeover_retry import (DEFAULT, SETTINGS, OBSERVE, PROOF, HELD, drop, restored,
                               seat, stamp, ui, wait_pair)

ALONE = "qa.state?.activeCount===1&&qa.state.heldCount===0&&qa.state.phase==='waiting'"


# Substitute exactly one constructor. The loopback listener never accepts
# or responds, so Chrome stays genuinely CONNECTING until the game closes it.
# Do not forward the requested path, query, or return subprotocol.
PENDING = """({endpoint,returning})=>{
  const Base=window.WebSocket;
  const expected='/ws/'+document.getElementById('room-code').value.toUpperCase();
  const log=qa.pending={returning,opened:0,messages:0,closed:0,closes:[],trusted:true};
  window.WebSocket=class extends Base{
    constructor(url,...rest){
      if(new URL(url,location.href).pathname!==expected){super(url,...rest);return}
      window.WebSocket=Base;
      const t=performance.now();
      super(endpoint);
      log.named=true;
      log.resume=typeof rest[0]==='string'&&rest[0].startsWith('py-return.v1.');
      log.start=this.readyState;
      const close=this.close.bind(this);
      this.close=(...args)=>{
        log.closes.push({at:Math.round(performance.now()-t),state:this.readyState,
          explicit:args[0]===1000&&args[1]==='Left room.'});
        return close(...args);
      };
      this.addEventListener('open',()=>log.opened++);
      this.addEventListener('message',()=>log.messages++);
      this.addEventListener('close',e=>{
        log.end=this.readyState;
        log.closed++;
        log.trusted=e.isTrusted;
        log.code=e.code;
      });
    }
  };
}"""


# Sample the peer even in the waiting phase, which need not emit a new state
# on every tick. Also observe each actual inbound state between those samples.
PEER = """held=>{
  const ws=qa.socket,who=qa.welcome.id;
  const log=qa.span={held,samples:0,packets:0,wrong:0};
  const check=s=>{
    if(ws.readyState!==1||qa.socket!==ws||qa.welcome.id!==who||
       s.activeCount!==1||s.heldCount!==held)log.wrong++;
  };
  const input=e=>{
    const state=JSON.parse(e.data);
    if(state.type==='state'){log.packets++;check(state)}
  };
  const sample=()=>{log.samples++;check(qa.state)};
  sample();
  const timer=setInterval(sample,100);
  ws.addEventListener('message',input);
  qa.stopSpan=()=>{
    ws.removeEventListener('message',input);
    clearInterval(timer);
    sample();
    return log;
  };
}"""


def prepare(browser,url,alias,room,errors):
    from frontline_load_check import register
    from foyer_room import WATCH, WORLD, skip
    p=browser.new_page(viewport=dict(width=1360,height=850))
    p.set_default_timeout(9500)
    p.on('pageerror',lambda _:errors.append('page'))
    p.on('response',lambda r:errors.append('server') if r.status>=500 else None)
    register(p,url)
    p.add_init_script(f'({WATCH})(false);({OBSERVE})()')
    p.goto(url+'/?world='+WORLD,wait_until='domcontentloaded')
    skip(p)
    p.locator('#player-name').fill(alias)
    p.locator('#team-size').select_option('1')
    p.locator('#room-code').fill(room)
    p.wait_for_timeout(320)
    return p


def stall(actor,peer,returning):
    from changeover_retry import delta
    peer.wait_for_function(HELD if returning else ALONE)
    peer.evaluate(PEER,int(returning))
    button='reconnect-game' if returning else 'join'
    proof=actor.evaluate(PROOF)
    assert bool(proof)==returning
    before=ui(actor)
    with socket.socket(socket.AF_INET,socket.SOCK_STREAM) as listener:
        listener.bind(('127.0.0.1',0))
        listener.listen(1)
        endpoint=f'ws://127.0.0.1:{listener.getsockname()[1]}/pending'
        actor.evaluate(PENDING,dict(endpoint=endpoint,returning=returning))
        actor.locator('#'+button).click()
        actor.wait_for_function('qa.pending.named&&qa.socket.readyState===0')
        assert actor.evaluate('qa.clicks.at(-1)')==[button,True,1]
        actor.wait_for_timeout(400)
        controls=actor.evaluate("""()=>({
          busy:!qa.read().joinReady,returnEnabled:qa.read().enabled,
          leave:document.getElementById('leave-loading').checkVisibility(),
          cancel:document.getElementById('cancel-return').checkVisibility()
        })""")
        print(button,'waiting',controls,flush=True)
        actor.wait_for_function('qa.pending.closed===1&&qa.read().joinReady',timeout=14500)
    actor.wait_for_timeout(250)
    span=peer.evaluate('qa.stopSpan()')
    trace=actor.evaluate('qa.pending')
    after=ui(actor)
    assert actor.evaluate(PROOF)==proof
    cleanup=actor.evaluate("""()=>({
      joinTimeout:/too long/i.test(document.getElementById('join-error').textContent),
      returnRetry:qa.read().status==='retry', enabled:qa.read().enabled,
      leaveHidden:document.getElementById('leave-loading').hidden,
      cancelHidden:document.getElementById('cancel-return').hidden,
      focus:document.activeElement.id==='reconnect-game'?'return':
            document.activeElement.id==='join'?'join':'other'
    })""")
    print(button,trace,span,cleanup,flush=True)
    return dict(trace=trace,peer=span,controls=controls,cleanup=cleanup,proofUnchanged=True,
                delta=delta(before,after))


def verify(data,folder):
    assert data['world']=='harbor' and data['sound']==DEFAULT
    delays=[]
    samples=0
    for returning,key in ((False,'join'),(True,'reconnect')):
        row=data[key]
        assert row['delta']==[1,1,0,1] and row['proofUnchanged']
        assert row['controls']==dict(busy=True,returnEnabled=False,leave=False,cancel=False)
        assert row['cleanup']==dict(joinTimeout=not returning,returnRetry=returning,
                                    enabled=returning,leaveHidden=True,cancelHidden=True,
                                    focus='return' if returning else 'join')
        trace=row['trace']
        (close,)=trace['closes']
        assert trace==dict(returning=returning,opened=0,messages=0,closed=1,closes=[close],
                           trusted=True,named=True,resume=returning,start=0,end=3,code=1006)
        assert close['state']==0 and not close['explicit'] and 9990<=close['at']<14500
        delays.append(close['at'])
        peer=row['peer']
        assert peer['held']==int(returning) and peer['wrong']==0 and peer['samples']>=5
        assert peer['packets']>=int(returning)
        samples+=peer['samples']
    assert data['sameSeatRound'] and data['rotated'] and data['leaveCleared']
    assert data['ammo']==[[11,24,1],[11,24,1],[10,24,2]]
    assert data['commands']==[['pulse','pulse'],[]] and data['cues']==[['pulse','pulse']]*2
    return dict(timeoutsMs=delays,peerSamples=samples,reclaimed=1,shots=2)


def run(game,receipt,out):
    from playwright.sync_api import sync_playwright
    from foyer_room import WORLD
    from shoulder_room import focus
    from verify_web_package import environment,local_game,hashes
    assert stamp(game/'SHA256SUMS')==receipt['inventorySha256']
    assert hashes(game)==dict({s[66:]:s[:64] for s in (game/'SHA256SUMS').read_text('utf8').splitlines()},
                              SHA256SUMS=receipt['inventorySha256'])
    out.mkdir(exist_ok=False,parents=True)
    errors=[]
    with TemporaryDirectory() as tmp,sync_playwright() as pw:
        work=Path(tmp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(
                channel='chrome',args=['--mute-audio']) as browser:
            url=f'http://127.0.0.1:{server.port}'
            room='SP-'+token_hex(4).upper()
            peer=prepare(browser,url,'Cloud',room,errors)
            peer.locator('#join').click()
            peer.locator('#inspect-waiting').wait_for(state='visible')
            actor=prepare(browser,url,'Copper',room,errors)
            first=stall(actor,peer,False)
            actor.locator('#join').click()
            wait_pair(actor,peer)
            for p in (actor,peer):
                assert p.evaluate('qa.first.revision')==receipt['worlds'][WORLD]
                assert p.evaluate(SETTINGS)==DEFAULT
            old,other=seat(actor),seat(peer)
            assert actor.evaluate(PROOF)==old[-1] and not actor.evaluate('qa.welcome.returned')
            focus(actor)
            actor.locator('#round-start').wait_for(state='hidden')
            actor.keyboard.press('Space')
            actor.wait_for_function('qa.me.pulseSequence===1&&qa.me.weaponReady')
            peer.wait_for_function('qa.peer.pulseSequence===1')
            shot=actor.evaluate('qa.ammo(qa.me)')
            assert shot==peer.evaluate('qa.ammo(qa.peer)')
            drop(actor,peer)
            second=stall(actor,peer,True)
            actor.locator('#reconnect-game').click()
            restored(actor,peer,old,other)
            actor.wait_for_timeout(430)
            back=actor.evaluate('qa.ammo(qa.me)')
            assert back==peer.evaluate('qa.ammo(qa.peer)')
            focus(actor)
            actor.keyboard.press('Space')
            actor.wait_for_function('qa.me.pulseSequence===2&&qa.me.weaponReady')
            peer.wait_for_function('qa.peer.pulseSequence===2')
            final=actor.evaluate('qa.ammo(qa.me)')
            assert final==peer.evaluate('qa.ammo(qa.peer)')
            commands=[p.evaluate('qa.actions') for p in (actor,peer)]
            cues=[p.evaluate('qa.cues') for p in (actor,peer)]
            print('reclaimed',shot,back,final,commands,cues,flush=True)
            actor.locator('#leave').click()
            peer.wait_for_function(ALONE)
            peer.locator('#leave').click()
            for p in (actor,peer):
                assert p.evaluate(PROOF) is None and p.evaluate(SETTINGS)==DEFAULT
                p.context.close()
            assert not errors,errors
            return dict(commit=receipt['commit'],archiveSha256=receipt['sha256'],
                        serverSha256=receipt['serverSha256'],chrome=browser.version,
                        world=WORLD,worldRevision=receipt['worlds'][WORLD],sound=DEFAULT,
                        join=first,reconnect=second,commands=commands,cues=cues,
                        ammo=[shot,back,final],sameSeatRound=True,rotated=True,leaveCleared=True)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for arg in ('game','receipt','out'):
        parser.add_argument(arg,type=Path)
    args=parser.parse_args()
    if not __debug__ or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and use an unused output directory.')
    result=run(args.game.resolve(),json.loads(args.receipt.read_bytes()),args.out.resolve())
    print(verify(result,args.out))
    (args.out/'summary.json').write_text(json.dumps(result,separators=(',',':'))+'\n','utf8')
