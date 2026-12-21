"""Exercise expired seat sign-in on a 320 px phone, with and without Web Storage."""
from argparse import ArgumentParser
from base64 import b64encode
import json
from pathlib import Path
import re
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory
import time
import traceback

QA=Path(__file__).resolve().parent
sys.path.insert(0,str(QA))
from carryover_progress import account_id,register
from changeover_tabs import CARD,picture
from lastseat_browser import DEFAULT,SETTINGS
from roundtrip_series import TAP,digest
from verify_web_package import environment,hashes,local_game

PHONE=dict(width=320,height=700)
PAIR="""audit.state?.phase==='playing'&&audit.state.activeCount===2&&
    !audit.state.heldCount&&audit.state.players.every(p=>!p.isBot)&&audit.me"""
DENY="""()=>{
  for(const key of ['localStorage','sessionStorage']){
    Object.defineProperty(window,key,{get(){
      throw new DOMException('Web Storage is disabled','SecurityError');
    }});
  }
}"""
PROBE="""()=>['localStorage','sessionStorage'].map(k=>{
  try{return window[k] instanceof Storage?'available':'other'}catch(e){return e.name}
})"""
TRACK="""()=>{
  const q=window.narrow={opens:0,joins:0,returns:0};
  window.WebSocket=class extends WebSocket{
    constructor(...args){
      super(...args);q.socket=this;q.opens++;
      this.addEventListener('message',e=>{
        const msg=JSON.parse(e.data);
        if(msg.type!=='welcome')return;
        if(msg.returned)q.returns++;else q.joins++;
        q.window=msg.returnWindowSeconds;q.hasSeat=!!msg.returnProof;
      });
    }
  };
}"""
BOUNDS="""button=>{
  const box=button.getBoundingClientRect(),doc=document.documentElement;
  const x=box.left+box.width/2,y=box.top+box.height/2;
  return {width:doc.clientWidth,overflow:doc.scrollWidth-doc.clientWidth,
    x:Math.round(box.left),right:Math.round(box.right),height:Math.round(box.height),
    center:button.contains(document.elementFromPoint(x,y)),enabled:!button.disabled};
}"""
SAVED="""()=>{
  try{return !!sessionStorage.getItem('prism-yard.room-return.v1')}
  catch(e){return e.name==='SecurityError'?null:'other'}
}"""


def bounds(button):
    button.scroll_into_view_if_needed()
    button.evaluate("b=>b.scrollIntoView({block:'center',behavior:'instant'})")
    return button.evaluate(BOUNDS)


def lobby(p):
    # A tap can return before navigation commits. Wait for the new lobby
    # document before deciding whether its intro modal needs a real tap.
    p.locator('#join').wait_for(state='attached')
    p.wait_for_load_state('domcontentloaded')
    intro=p.locator('#arda-intro-skip')
    shown=intro.is_visible()
    if shown:
        intro.tap()
        intro.wait_for(state='hidden')
    p.locator('#join').wait_for(state='visible')
    p.wait_for_function("document.querySelector('#lobby-volume').value==='65'")
    assert p.evaluate(SETTINGS)==DEFAULT
    return shown


def open_seat(browser,url,room,blocked,errors):
    context=browser.new_context(viewport=dict(width=1280,height=800),has_touch=True,is_mobile=True)
    # Enrollment is fixture setup. Only the two live player tabs participate
    # in the storage comparison. Never persist their credentials to disk.
    setup=context.new_page()
    user=register(setup,url)
    setup.close()
    p=context.new_page()
    p.set_default_timeout(12000)
    p.set_viewport_size(PHONE)
    p.on('pageerror',lambda _:errors.append('page'))
    if blocked:
        p.add_init_script('('+DENY+')()')
    p.add_init_script('('+TAP+')();('+TRACK+')()')
    p.goto(url+'/?world=depot',wait_until='domcontentloaded')
    lobby(p)
    p.locator('#player-name').fill('Copper' if blocked else 'Cloud')
    if blocked:
        pick=p.locator('[name="gameMode"][value="casual"]')
        if not pick.is_visible():
            p.locator('#panorama-mode-menu summary').tap()
        pick.check()
        p.locator('#team-size').select_option('1')
    p.locator('#room-code').fill(room)
    p.locator('#join').tap()
    p.wait_for_function('narrow.hasSeat&&narrow.joins===1')
    print('Joined', 'blocked' if blocked else 'control',flush=True)
    return p,user


def dropped(actor,peer):
    # A normal close without the explicit Leave reason holds a real seat.
    actor.evaluate('narrow.socket.close(1000)')
    peer.wait_for_function('audit.state.activeCount===1&&audit.state.heldCount===1')
    actor.locator('#reconnect-game').wait_for(state='visible')
    actor.wait_for_function("!document.querySelector('#reconnect-game').disabled")


def collect(actor,peer,user,blocked,url,room,out,encoder):
    name='blocked' if blocked else 'normal'
    actor.bring_to_front()
    me=actor.evaluate('audit.id')
    other=peer.evaluate('audit.id')
    clock=actor.evaluate('narrow.window')
    storage=[actor.evaluate(PROBE)]
    assert actor.evaluate('narrow.hasSeat')
    dropped(actor,peer)
    saved=actor.evaluate(SAVED)
    # The first real return exercises the in-memory proof before expiration.
    actor.locator('#reconnect-game').tap()
    actor.wait_for_function('narrow.returns===1&&narrow.opens===2')
    for p in (actor,peer):
        p.wait_for_function(PAIR)
    assert actor.evaluate('audit.id')==me and peer.evaluate('audit.id')==other
    print(name,'same-tab return passed, waiting for the original server deadline',flush=True)
    dropped(actor,peer)
    start=time.monotonic()
    peer.wait_for_function('audit.state.activeCount===1&&!audit.state.heldCount',
                           timeout=1000*(clock+12))
    elapsed=round(1000*(time.monotonic()-start))
    assert actor.evaluate('narrow.opens===2')
    # Sign out only the expired actor, through its normal account page.
    signout=actor.context.new_page()
    signout.goto(url+'/account/',wait_until='domcontentloaded')
    with signout.expect_response(url+'/api/identity/logout') as result:
        signout.locator('#sign-out').tap()
    assert result.value.ok
    signout.close()
    actor.bring_to_front()
    assert not actor.request.get(url+'/api/identity/me').json()['authenticated']
    images={}
    def capture(tag,loc,mask=()):
        raw=loc.screenshot(mask=list(mask),mask_color='#314454',animations='disabled')
        file=f'{name}-{tag}.webp'
        images[file]=picture(out,file,encoder.evaluate(CARD,b64encode(raw).decode('ascii')))
    button=actor.locator('#reconnect-game')
    before=bounds(button)
    assert button.inner_text().strip().lower()=='return to game'
    capture('return',button)
    button.tap()
    actor.locator('#access-panel').wait_for(state='visible')
    storage.append(actor.evaluate(PROBE))
    actor.wait_for_function("!document.querySelector('#access-submit').disabled")
    title=actor.locator('#access-title').text_content().strip()
    assert title=='Sign in'
    submit=actor.locator('#access-submit')
    access=bounds(submit)
    capture('signin',actor.locator('#access-panel'),[actor.locator('#access-panel input')])
    actor.locator('#account-email').fill(user[0])
    actor.locator('#account-password').fill(user[1])
    with actor.expect_response(url+'/api/identity/login') as result:
        submit.tap()
    assert result.value.ok
    actor.locator('#join:visible, #profile-panel:visible').first.wait_for(state='visible')
    manual=actor.locator('#profile-panel').is_visible()
    back=None
    if manual:
        link=actor.locator('#profile-panel .account-return')
        back=bounds(link)
        link.tap()
    intro=lobby(actor)
    storage.append(actor.evaluate(PROBE))
    assert account_id(actor,url)==user[2]
    cleared=actor.locator('#reconnect-game').is_hidden()
    code=actor.locator('#room-code')
    restored=code.input_value().upper()==room
    if not restored:
        code.fill(room)
    if not actor.locator('#player-name').input_value().strip():
        actor.locator('#player-name').fill('Copper' if blocked else 'Cloud')
    play=bounds(actor.locator('#join'))
    print(name,'manual return',manual,'intro',intro,'room restored',restored,
          'buttons',[before,access,back,play],flush=True)
    actor.locator('#join').tap()
    for p in (actor,peer):
        p.wait_for_function(PAIR)
    actor.locator('#arena-view').wait_for(state='visible')
    assert actor.evaluate('narrow.joins===1&&narrow.returns===0&&narrow.hasSeat')
    assert actor.evaluate('audit.id')!=me and peer.evaluate('audit.id')==other
    assert actor.evaluate('code=>audit.state.players.length===2&&document.querySelector("#room-code").value.toUpperCase()===code',room)
    canvas=actor.locator('#arena-view')
    actor.wait_for_function("()=>{const c=document.getElementById('arena-view');return c.width===c.clientWidth&&c.width>200&&c.height>200}")
    file=name+'-rejoined.webp'
    images[file]=picture(out,file,canvas.evaluate("c=>c.toDataURL('image/webp',.83).split(',')[1]"))
    return dict(case=name,storage=storage,saved=saved,returned=True,window=clock,elapsedMs=elapsed,
                expired=True,signedOut=True,title=title,accountRetained=True,manual=manual,
                intro=intro,draft=restored,cleared=cleared,peerStayed=True,newSeat=True,
                buttons=dict(reconnect=before,submit=access,back=back,play=play),images=images)


def run(game,receipt,out):
    from playwright.sync_api import sync_playwright
    inventory=game/'SHA256SUMS'
    assert digest(inventory)==receipt['inventorySha256']
    assert digest(game/'PrismYard.Server.dll')==receipt['serverSha256']
    assert hashes(game)==dict({s[66:]:s[:64] for s in inventory.read_text('utf8').splitlines()},
                              SHA256SUMS=receipt['inventorySha256'])
    out.mkdir(exist_ok=False,parents=True)
    with TemporaryDirectory(prefix='arda-narrow-') as tmp,sync_playwright() as pw:
        work=Path(tmp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(
                channel='chrome',args=['--mute-audio','--disable-background-networking']) as browser:
            url=f'http://127.0.0.1:{server.port}'
            code='RN-'+token_hex(4).upper()
            errors=[]
            a,first=open_seat(browser,url,code,True,errors)
            b,second=open_seat(browser,url,code,False,errors)
            assert first[2]!=second[2]
            for p in (a,b):
                p.wait_for_function(PAIR)
                assert p.evaluate('audit.state.mapRevision')==receipt['worlds']['depot']
            encoder=browser.new_page()
            rows=[collect(a,b,first,True,url,code,out,encoder),collect(b,a,second,False,url,code,out,encoder)]
            encoder.close()
            for p in (a,b):
                p.context.close()
            assert not errors
            return dict(commit=receipt['commit'],archiveSha256=receipt['sha256'],chrome=browser.version,
                        loopbackOnly=True,world='depot',worldRevision=receipt['worlds']['depot'],
                        viewport=PHONE,sound=DEFAULT,rows=rows)


def verify(data,folder):
    """Audit the observations and WebPs without browser dependencies."""
    if not __debug__:
        raise RuntimeError('Enable assertions')
    folder=Path(folder)
    assert data['viewport']==PHONE and data['sound']==DEFAULT and data['world']=='depot' and data['loopbackOnly']
    assert not re.search(r'https?://|wss?://|@|returnProof|resumeProof|profileId|127[.]0[.]0[.]1|password|localhost|cookie|token|RN-[0-9a-f]{8}',
                         json.dumps(data),re.I)
    assert [r['case'] for r in data['rows']]==['blocked','normal']
    extra=[]
    for r in data['rows']:
        name=r['case']
        blocked=name=='blocked'
        assert r['storage']==[['SecurityError' if blocked else 'available']*2]*3
        assert r['saved'] is (None if blocked else True)
        assert r['returned'] and r['expired'] and r['signedOut']
        assert r['window']==30 and r['elapsedMs']>=28000
        assert r['title']=='Sign in' and r['accountRetained'] and r['cleared']
        assert r['peerStayed'] and r['newSeat']
        assert all(type(r[k]) is bool for k in ('draft','manual','intro'))
        if not blocked:
            assert not r['manual'] and not r['intro'] and r['draft']
        elif data['commit'].startswith('c35b855'):
            assert r['manual'] and r['intro'] and not r['draft']
        assert set(r['buttons'])=={'reconnect','submit','back','play'}
        assert (r['buttons']['back'] is not None)==r['manual']
        for b in r['buttons'].values():
            if b is None:
                continue
            assert b['enabled'] and b['center'] and b['width']==320
            assert b['height']>0 and 0<=b['x']<b['right']<=320 and b['overflow']==0
        assert len(r['images'])==3
        for key in ('return','signin','rejoined'):
            file=folder/f'{name}-{key}.webp'
            assert digest(file)==r['images'][file.name] and file.read_bytes()[8:12]==b'WEBP'
        extra.append(int(r['manual'])+int(r['intro']))
    return dict(rooms=1,players=2,returns=2,expired=2,freshSeats=2,images=6,
                extraTaps=extra,restoredDrafts=sum(r['draft'] for r in data['rows']))


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for arg in ('game','receipt','out'):
        parser.add_argument(arg,type=Path)
    args=parser.parse_args()
    if not __debug__ or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and use an unused output directory.')
    try:
        report=run(args.game.resolve(),json.loads(args.receipt.read_bytes()),args.out.resolve())
        print(verify(report,args.out))
        (args.out/'summary.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
    except Exception as error:
        frames=[f'{Path(f.filename).name}:{f.lineno}' for f in traceback.extract_tb(error.__traceback__)
                if Path(f.filename).parent==QA]
        sys.exit(f'Narrow check failed ({type(error).__name__}) at {" > ".join(frames)}')
