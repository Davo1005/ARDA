"""Verify the private server ZIP in two Chrome profiles through HTTPS, WSS and local SMTP."""
from argparse import ArgumentParser
from base64 import b64decode, b64encode
from hashlib import sha256
import json
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright

import crossing_wss as w
from anchor_transitions import verify_transitions
from lastseat_browser import DEFAULT, SETTINGS
from roundtrip_series import focus

WORLD = 'yerevan'
# Read the game's traffic without changing it. Only observe input after the
# arena opens. Keep account fields, message bodies and identifiers out of traces.
OBSERVE = """()=>{
  window.qa={welcome:null,pulses:0,completions:0,errors:0,sockets:0,frames:0};
  let trace,role,last,lastFrame;
  const now=()=>Math.round(performance.now());
  function sample(){
    if(!trace||!qa.state)return;
    const atMs=now(),serverMs=qa.state.inputTimeMs,p=qa[role],m=p?.longAmmo;
    trace.maxGapMs=Math.max(trace.maxGapMs,atMs-lastFrame);
    lastFrame=atMs;
    const pose=p?[p.crouching,m.reloading,p.pulseSequence,m.loaded,m.reserve,m.reloadCompletedSequence]:null;
    const signature=JSON.stringify(pose);
    if(signature!==last)trace.states.push({atMs,serverMs,pose});
    last=signature;
  }
  qa.arm=what=>{
    role=what;last=undefined;lastFrame=now();
    trace={maxGapMs:0,states:[],events:[]};
    sample();
  };
  qa.read=()=>({...trace,atMs:now(),serverMs:qa.state?.inputTimeMs,errors:qa.errors,
    frames:qa.frames,reloading:qa[role]?.longAmmo.reloading,crouching:qa[role]?.crouching,
    reloadMs:qa[role]?.longAmmo.reloadDurationMs});
  function mark(event,seenMs=null){
    if(trace&&role==='mine')trace.events.push({event,atMs:now(),seenMs});
  }
  for(const type of ['keydown','keyup'])addEventListener(type,e=>{
    if(e.isTrusted && ['KeyC','Space','KeyR'].includes(e.code))mark(type+'-'+e.code);
  },true);
  addEventListener('blur',()=>mark('blur'));
  document.addEventListener('visibilitychange',()=>mark(document.hidden?'hidden':'visible'));
  addEventListener('prism:audio-cue',({detail:d})=>{
    if(d.cue==='pulse')qa.pulses++;
    if(d.cue==='long-reload-complete')qa.completions++;
  });
  window.WebSocket=class extends WebSocket{
    constructor(...args){
      super(...args);
      const address=new URL(this.url);
      if(address.protocol!=='wss:'||address.host!==location.host)qa.errors++;
      qa.sockets++;
      this.addEventListener('error',()=>qa.errors++);
      this.addEventListener('message',e=>{
        if(!e.isTrusted){qa.errors++;return}
        const f=JSON.parse(e.data);
        if(f.type==='welcome')qa.welcome=f;
        if(f.type!=='state')return;
        qa.frames++;
        qa.state=f;
        qa.mine=f.players.find(p=>p.id===qa.welcome?.id);
        qa.peer=f.players.find(p=>p.id!==qa.welcome?.id);
        if(f.mapRevision!==qa.welcome?.mapRevision||f.players.some(p=>p.isBot))qa.errors++;
        sample();
      });
    }
    send(data){
      if(trace&&role==='mine'){
        const m=JSON.parse(data);
        if(m.type==='input')mark(m.crouch?'crouch':'neutral',m.seenTimeMs);
        if(m.type==='pulse'||m.type==='reload')mark(m.type,m.seenTimeMs);
      }
      super.send(data);
    }
  };
}"""
PAIR = """qa.state?.phase==='playing' && qa.state.activeCount===2 && qa.state.heldCount===0 &&
 qa.state.players.length===2 && qa.mine && qa.peer && qa.mine.team!==qa.peer.team"""
SNAPSHOT = """()=>[qa.state.roundId,qa.state.matchId,qa.mine.id,qa.mine.team,
                   qa.peer.id,qa.peer.team,qa.welcome.returnProof]"""


def pin(cert):
    # Same one-certificate SPKI exception as handback_browser, scoped to this child.
    tool = shutil.which('openssl')
    if not tool:
        tool = Path(shutil.which('git')).resolve().parents[1]/'usr/bin/openssl.exe'
    key = subprocess.check_output([str(tool),'x509','-in',str(cert),'-noout','-pubkey'])
    spki = b64decode(b''.join(key.splitlines()[1:-1]))
    return b64encode(sha256(spki).digest()).decode()


def step(label):
    print(label,flush=True)


def landing(browser, origin, errors):
    p = browser.new_page(viewport=dict(width=1360,height=850))
    p.set_default_timeout(9500)
    p.add_init_script('('+OBSERVE+')()')
    p.on('pageerror',lambda _:errors.append('page'))
    p.on('response',lambda r:errors.append('server') if r.status>=500 else None)
    def request(req):
        address = urlsplit(req.url)
        if address.scheme in ('http','https') and (address.scheme!='https' or address.netloc!=urlsplit(origin).netloc):
            errors.append('external')
        if 'trailer' in address.path.lower() or address.path.lower().endswith('.mp4'):
            errors.append('opening')
    p.on('request',request)
    p.goto(origin,wait_until='domcontentloaded')
    assert p.evaluate("isSecureContext && performance.getEntriesByType('navigation')[0].nextHopProtocol==='h2'")
    assert not p.locator('#arda-intro, #arda-intro-film').count()
    return p


def account_form(p, fields):
    p.locator('#account-email').fill(fields['email'])
    p.locator('#account-password').fill(fields['password'])
    p.locator('#access-submit').click()


def verified(p):
    expect(p.locator('#join')).to_be_visible()
    expect(p.locator('#lobby-signin-options')).to_be_hidden()
    assert p.evaluate("isSecureContext && performance.getEntriesByType('navigation')[0].nextHopProtocol==='h2'")
    cookie, = [c for c in p.context.cookies() if c['name']=='prism_player_identity']
    assert cookie['secure'] and cookie['httpOnly']
    # Read-only confirmation of the account opened by the front end.
    me = p.evaluate("""async()=>{const r=await fetch('/api/identity/me');const a=await r.json();
        return a.authenticated && a.verified && a.profileId}""")
    assert me
    return me


def sign_in(browser, origin, sink, name, mode, errors):
    fields = w.Account().fields
    p = landing(browser,origin,errors)
    step(mode+' registration')
    p.locator('#player-name').fill(name)
    p.locator('#lobby-register').click()
    account_form(p,fields)
    expect(p.locator('#verification-panel')).to_be_visible()
    expect(p.locator('#local-mail')).to_be_hidden()
    mail = sink.messages.get(timeout=10)
    assert str(mail['To'])==fields['email'] and str(mail['From'])=='game@arda.invalid'
    assert mail['Subject']=='Verify your ARDA account'
    content = mail.get_content()
    link, = re.findall(re.escape(origin)+r'/account/#token=[a-f0-9]{64}\b',content)
    code, = re.findall(r'browser where you started: ([0-9]{8})\b',content)
    step(mode+' verification')
    if mode=='link':
        p.goto(link,wait_until='domcontentloaded')
        p.locator('#confirm-proof button').click()
    else:
        p.locator('#verification-code').fill(code)
        p.locator('#verify-code-form button').click()
    profile = verified(p)
    p.context.close()
    step(mode+' fresh profile sign-in')
    p = landing(browser,origin,errors)
    p.locator('#lobby-signin').click()
    with p.expect_response(origin+'/api/identity/login') as result:
        account_form(p,fields)
    assert result.value.ok and verified(p)==profile
    assert p.evaluate(SETTINGS)==DEFAULT
    p.locator('#player-name').fill(name)
    return p, profile


def play(host, guest, revision, diagnostics):
    step('create casual room')
    host.locator('#world').select_option(WORLD)
    pick = host.locator('[name="gameMode"][value="casual"]')
    if not pick.is_visible():
        host.locator('#panorama-mode-menu summary').click()
    pick.check()
    host.locator('#team-size').select_option('1')
    host.locator('#new-code').click()
    code = host.locator('#room-code').input_value()
    assert re.fullmatch(r'[A-Z0-9-]{1,16}',code)
    host.locator('#join').click()
    expect(host.locator('#inspect-waiting')).to_be_visible()
    step('second player joins')
    guest.locator('#room-code').fill(code)
    guest.locator('#join').click()

    def paired(p, returned):
        p.wait_for_function(PAIR)
        expect(p.locator('#arena-view')).to_be_visible()
        assert p.evaluate("""([revision,code,returned])=>qa.welcome.mapRevision===revision &&
          qa.welcome.room===code && qa.welcome.returned===returned && !!qa.welcome.returnProof &&
          qa.state.roomConfig.world==='yerevan' && qa.state.roomConfig.mode==='casual' &&
          qa.sockets===1 && !qa.errors""",[revision,code,returned])
        return p.evaluate(SNAPSHOT)

    a,b = paired(host,False),paired(guest,False)
    assert a[:2]==b[:2] and a[2:4]==b[4:6] and a[4:6]==b[2:4]
    assert a[0] and a[1] and {a[3],b[3]}=={'cyan','amber'} and a[-1]!=b[-1]
    step('two WSS seats confirmed')
    presence = [host.evaluate('[qa.state.activeCount,qa.state.heldCount]')]
    second, returned = return_to_game(guest,host,b,a,False,paired,presence,diagnostics)
    first, _ = return_to_game(host,guest,a,returned,True,paired,presence,diagnostics)
    assert presence==[[2,0],[1,1],[2,0],[1,1],[2,0]]
    return dict(world=WORLD,mode='casual',worldRevision=revision,activeAndHeld=presence,
        sameRound=True,sameSeats=True,rotatedReturnProofs=2,teams=[a[3],b[3]],wssConnections=4,
        acceptedShots=2,ammoFields=['loaded','reserve','completedReloads'],returns=[second,first],
        duplicateCues=0,soundDefaultsPreserved=True,staleCrouch=False,
        poseFields=['crouching','reloading','shots','loaded','reserve','completedReloads'])


def ammo(p,role):
    return p.evaluate("""role=>{
      const a=qa[role],m=a.longAmmo;
      if(qa.errors||a.crouching||a.sprinting||a.pulseSequence!==1||m.reloading||a.activeSlot!==19)
        throw Error('stale input or slot');
      return [m.loaded,m.reserve,m.reloadCompletedSequence];
    }""",role)


def interrupt(actor,observer,team,before,observed,timing):
    actor.keyboard.down('c')
    observer.wait_for_function('qa.peer.crouching')
    actor.keyboard.press('Space')
    observer.wait_for_function('qa.peer.pulseSequence===1 && qa.peer.longAmmo.loaded===11')
    actor.wait_for_function('n=>qa.mine.weaponReady && qa.pulses===n+1',arg=before)
    observer.wait_for_function('n=>qa.pulses===n+1',arg=observed)
    step('one accepted shot, interrupt reload')
    actor.keyboard.press('r')
    observer.wait_for_function('qa.peer.longAmmo.reloading')
    expect(actor.locator('#reload-device')).to_contain_text('Reloading')
    for label,page in [('actor',actor),('observer',observer)]:
        read=timing[label]=page.evaluate('qa.read()')
        step(f"{team} {label} reloading={read['reloading']} crouching={read['crouching']} "
             f"errors={read['errors']} maxGapMs={read['maxGapMs']}")
        assert not read['errors']
        assert read['reloading']
        assert read['crouching']
        assert read['frames']>0 and read['reloadMs']>0
    assert timing['actor']['reloadMs']==timing['observer']['reloadMs']


def return_to_game(actor,observer,previous,other,observer_returned,paired,presence,diagnostics):
    step('shot and reload on '+previous[3])
    before = actor.evaluate('qa.pulses')
    observed = observer.evaluate('qa.pulses')
    old_completions = observer.evaluate('qa.completions')
    focus(actor)
    actor.wait_for_function('qa.mine.weaponReady && qa.mine.longAmmo.loaded===12')
    observer.evaluate("qa.arm('peer')")
    actor.evaluate("qa.arm('mine')")
    timing={}
    diagnostics.append(dict(team=previous[3],timing=timing))
    try:
        interrupt(actor,observer,previous[3],before,observed,timing)
    except Exception:
        # Retain the exact failing sample. A subsequent state could mask it.
        for label,page in [('actor',actor),('observer',observer)]:
            if label not in timing and not page.is_closed():
                timing[label]=page.evaluate('qa.read()')
        raise
    duration = timing['actor']['reloadMs']
    actor.reload(wait_until='domcontentloaded')
    actor.keyboard.up('c')
    observer.wait_for_function('qa.state.activeCount===1 && qa.state.heldCount===1 && !qa.peer')
    presence.append(observer.evaluate('[qa.state.activeCount,qa.state.heldCount]'))
    step('held seat, return via lobby')
    actor.evaluate("qa.arm('mine')")
    actor.locator('#reconnect-game').click()
    returned = paired(actor,True)
    assert paired(observer,observer_returned)==other
    assert returned[:-1]==previous[:-1] and returned[-1]!=previous[-1]
    presence.append(actor.evaluate('[qa.state.activeCount,qa.state.heldCount]'))
    focus(actor)
    assert actor.evaluate(SETTINGS)==DEFAULT
    # Give a stale server reload enough time to finish even if resumed from scratch.
    actor.wait_for_timeout(duration+100)
    interrupted = ammo(actor,'mine')
    assert interrupted==ammo(observer,'peer')==[11,24,0]
    expect(actor.locator('#reload-device')).to_contain_text('11/12 +24')
    assert actor.evaluate('qa.pulses===0 && qa.completions===0')
    step('fresh reload')
    actor.locator('#arena-view').focus()
    actor.keyboard.press('r')
    observer.wait_for_function('qa.peer.longAmmo.reloading')
    observer.wait_for_function('n=>qa.peer.longAmmo.reloadCompletedSequence===1 && qa.completions===n+1',arg=old_completions)
    actor.wait_for_function('qa.mine.longAmmo.reloadCompletedSequence===1 && qa.completions===1')
    completed = ammo(actor,'mine')
    assert completed==ammo(observer,'peer')==[12,23,1]
    expect(actor.locator('#reload-device')).to_contain_text('12/12 +23')
    actor.wait_for_timeout(200)
    assert observer.evaluate('([n,m])=>qa.pulses===n+1 && qa.completions===m+1 && !qa.errors',
                             [observed,old_completions])
    assert actor.evaluate('qa.pulses===0 && qa.completions===1 && !qa.errors')
    assert actor.evaluate(SNAPSHOT)==returned and observer.evaluate(SNAPSHOT)==other
    timing['returned']=actor.evaluate('qa.read()')
    timing['peer']=observer.evaluate('qa.read()')
    row=dict(team=previous[3],reloadMs=duration,interrupted=interrupted,completed=completed,
             framesBefore=timing['actor']['frames'],framesAfter=timing['returned']['frames'],timing=timing)
    verify_transitions(row)
    return row,returned


def run(source, checkpoint, diagnostics):
    assert re.fullmatch(r'[a-z0-9-]+',checkpoint)
    record = json.loads((w.ROOT/checkpoint/'internal-server.json').read_bytes())
    assert record['internalOnly'] and json.loads((source/'verification.json').read_bytes())==record
    with TemporaryDirectory() as tmp, w.mailbox() as sink:
        work = Path(tmp)
        w.dispatch_stage.reopen(source,work)
        app = work/'extracted'
        initial = w.package.hashes(app)
        env = w.package.environment(work)
        tls = w.private_tls(work,env)
        errors = []
        with w.package.local_game(work,app,env,local_smtp_port=sink.server_address[1],tls_context=tls) as server:
            server.connect()
            assert server.sock.getpeername()[0]==w.ADDRESS and server.sock.getpeercert()
            origin = f'https://{w.ADDRESS}:{server.port}'
            flags = ['--ignore-certificate-errors-spki-list='+pin(work/'local.pem'),'--mute-audio',
                     '--disable-background-networking','--disable-background-timer-throttling',
                     '--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1','--no-proxy-server']
            with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=flags) as browser:
                host, first = sign_in(browser,origin,sink,'Copper','link',errors)
                guest, second = sign_in(browser,origin,sink,'Willow','code',errors)
                assert first!=second and sink.messages.empty()
                match = play(host,guest,record['worlds'][WORLD],diagnostics)
                assert not errors and sink.messages.empty()
                result = dict(commit=record['commit'],sha256=record['sha256'],chrome=browser.version,
                    loopbackOnly=True,https='h2',localSmtp=2,codeVerified=True,linkVerified=True,
                    freshSignIns=2,secureHttpOnly=True,match=match)
        assert w.package.hashes(app)==initial
        return result


if __name__=='__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--checkpoint',default='handback')
    args = parser.parse_args()
    w.package.require(__debug__ and not args.out.exists(),'Use assertions and a fresh output file')
    diagnostics=[]
    try:
        result = run(args.source.resolve(), args.checkpoint, diagnostics)
    except Exception as e:
        # Browser exception strings can include account URLs and form values.
        import traceback
        line = traceback.extract_tb(e.__traceback__)
        here = [f.lineno for f in line if f.filename==__file__]
        if diagnostics:
            args.out.parent.mkdir(parents=True,exist_ok=True)
            with args.out.with_suffix('.failed.json').open('x',encoding='utf8',newline='\n') as output:
                json.dump(dict(lines=here,returns=diagnostics),output,indent=2)
                output.write('\n')
        raise RuntimeError(f'Private rehearsal failed at {here} ({type(e).__name__})') from None
    args.out.parent.mkdir(parents=True,exist_ok=True)
    with args.out.open('x',encoding='utf8',newline='\n') as output:
        json.dump(result,output,indent=2)
        output.write('\n')
    step('PASS fresh Chrome logins and interrupted reload over private HTTPS')
