"""Follow two open player tabs across a verified ZIP upgrade at the same loopback origin."""
from argparse import ArgumentParser
from base64 import b64decode, b64encode
import json
from pathlib import Path
import re
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory
import traceback

QA=Path(__file__).resolve().parent
sys.path.insert(0,str(QA))
from anchor_rollback import FIELDS,boot,install,reference
from carryover_progress import account_id,register
from crossfade_rejoin import EQUIP,STARTER
from lastseat_browser import DEFAULT,SETTINGS
from roundtrip_series import TEAMS,digest,focus,join,setup
from verify_web_package import hashes

# Both wire state and the actual viewport must use the new map. Capture
# only the game canvas, never the lobby, player names or the room header.
WATCH="""async finish=>{
  const {ArenaView}=await import('/arena.js');
  const {HeldDeviceView}=await import('/loadout-view.js');
  const {selectedProp,skinForPlayerDevice}=await import('/loadout-model.js');
  const {heldFirearm}=await import('/assets/arda/devices/held-firearm.js');
  const q=window.changed={frames:0,wrong:0,cues:[],welcomes:0,closed:false};
  const target=document.getElementById('arena-view');
  let sprite,painted;
  window.WebSocket=class extends WebSocket{
    constructor(...args){
      super(...args);
      this.addEventListener('message',e=>{
        const msg=JSON.parse(e.data);
        if(msg.type==='welcome'){
          q.welcomes++;q.map=msg.mapRevision;q.returned=!!msg.returned;
        }
      });
      this.addEventListener('close',()=>q.closed=true);
    }
  };
  addEventListener('prism:audio-cue',({detail:d})=>{
    if(d.cue==='pulse'){
      const team=audit.state.players.find(p=>p.id===d.actorId)?.team;
      q.cues.push([team,d.slot,d.pulseSequence]);
    }
  });
  const draw=HeldDeviceView.prototype.draw,render=ArenaView.prototype.render;
  HeldDeviceView.prototype.draw=function(ctx,p,t,light,motion,f){
    if(ctx.canvas===target&&f?.sprite?.gun)painted=f.sprite;
    return draw.apply(this,arguments);
  };
  ArenaView.prototype.render=function(p,others,yaw,t,active){
    if(!active||this.canvas!==target||audit.state?.phase!=='playing')return render.apply(this,arguments);
    painted=null;
    const result=render.apply(this,arguments);
    q.frames++;
    if(!painted||p.activeSlot!==19||skinForPlayerDevice(p)!==finish||
        this.layout?.mapRevision!==q.map||audit.state.mapRevision!==q.map)q.wrong++;
    if(!sprite&&painted){
      sprite=painted;
      q.layout=this.layout?.mapRevision;
    }else if(painted?.surface!==sprite?.surface)q.wrong++;
    return result;
  };
  q.inspect=async()=>{
    const canvas=document.createElement('canvas');
    canvas.width=760;canvas.height=Math.round(canvas.width*target.height/target.width);
    canvas.getContext('2d').drawImage(target,0,0,canvas.width,canvas.height);
    const image=canvas.toDataURL('image/webp',.87).split(',')[1];
    async function digest(c){
      const data=c.getContext('2d').getImageData(0,0,c.width,c.height).data;
      const hash=await crypto.subtle.digest('SHA-256',data);
      return [...new Uint8Array(hash)].map(n=>n.toString(16).padStart(2,'0')).join('');
    }
    const fresh=id=>heldFirearm(selectedProp(19,id),19,audit.me.team,sprite.scale).surface;
    const actual=await digest(sprite.surface),expected=await digest(fresh(finish)),base=await digest(fresh(null));
    const {frames,wrong,cues,map,layout,returned,welcomes}=q;
    return {frames,wrong,cues,map,layout,returned,welcomes,actual,expected,base,image};
  };
}"""

STATE="""()=>audit.state.players.map(p=>[p.team,p.activeSlot,p.activeSkinId,p.longAmmo.loaded,
  p.longAmmo.reserve,p.pulseSequence,p.weaponReady]).sort((a,b)=>b[0].localeCompare(a[0]))"""

# Check ownership and the equipped inventory entry without exporting any identifiers.
FINISH="""async skin=>{
  const r=await fetch('/api/economy/state',{cache:'no-store'});
  if(!r.ok)return false;
  const state=await r.json(),account=state.accounts[0];
  return account?.id===state.profileId&&state.items.some(item=>item.owner===account.id&&
    item.id===account.equippedItemIdsBySlot?.[19]&&item.skinId===skin);
}"""

CARD="""async png=>{
  const img=new Image();
  img.src='data:image/png;base64,'+png;
  await img.decode();
  const canvas=document.createElement('canvas');
  canvas.width=Math.min(500,img.width);canvas.height=Math.round(img.height*canvas.width/img.width);
  canvas.getContext('2d').drawImage(img,0,0,canvas.width,canvas.height);
  return canvas.toDataURL('image/webp',.92).split(',')[1];
}"""


def picture(out,name,encoded):
    file=out/name
    file.write_bytes(b64decode(encoded,validate=True))
    assert file.read_bytes()[8:12]==b'WEBP'
    return digest(file)


def play(tabs,room,revision,out,label):
    from playwright.sync_api import expect
    for p in tabs:
        expect(p.locator('#world')).to_have_value('depot')
        assert p.evaluate(FINISH,STARTER)
        p.evaluate(WATCH,STARTER)
    join(tabs,'casual',room,settle_ms=0)
    for p in tabs:
        p.wait_for_function('changed.frames>0&&audit.me.weaponReady')
        assert p.evaluate('audit.state.mapRevision')==revision
        assert p.evaluate('audit.state.players.length===2&&audit.state.players.every(p=>!p.isBot)')
    states=[]
    for i in range(3):
        if i:
            p=tabs[i-1]
            focus(p)
            p.keyboard.press('Space')
            for observer in tabs:
                observer.wait_for_function('t=>audit.state.players.some(p=>p.team===t&&p.pulseSequence===1&&p.weaponReady)',
                                           arg=TEAMS[i-1])
        local,other=(p.evaluate(STATE) for p in tabs)
        assert local==other
        states.append(local)
    seats=[]
    for team,p in zip(TEAMS,tabs):
        assert p.evaluate('audit.me.team')==team and p.evaluate(SETTINGS)==DEFAULT
        result=p.evaluate('changed.inspect()')
        name=f'{label}-{team}.webp'
        result.update(team=team,image=name,sha256=picture(out,name,result.pop('image')))
        seats.append(result)
    print(label,'map',revision[:12],'both seats fired','frames and wrong counts',
          [(s['frames'],s['wrong']) for s in seats],flush=True)
    return dict(revision=revision,states=states,seats=seats)


def lost(p):
    # Wait while the old process is down, so the check following socket
    # loss cannot accidentally talk to the replacement server.
    p.wait_for_function("""changed.closed&&document.getElementById('match').hidden&&
        !document.getElementById('reconnect-game').hidden""")
    return p.evaluate("""()=>({
        hadSeat:!!sessionStorage.getItem('prism-yard.room-return.v1'),
        offered:!document.getElementById('reconnect-game').disabled,
        explained:/connection lost/i.test(document.getElementById('reconnect-status').textContent)
    })""")


def recover(page,url,user,team,room,out,stage,encoder):
    from playwright.sync_api import expect
    from trigger_upgrade import fill
    page.bring_to_front()
    # Only the second seat refreshes the old document. Its session storage
    # and stale cookie are kept. Do not force logout or clear browser data.
    refresh=team=='amber'
    if refresh:
        page.reload(wait_until='domcontentloaded')
        if page.locator('#arda-intro-skip').is_visible():
            page.locator('#arda-intro-skip').click()
    page.locator('#reconnect-game').wait_for(state='visible')
    sameDocument=page.evaluate('!!window.changed')
    assert sameDocument!=refresh
    identity=page.request.get(url+'/api/identity/me').json()
    assert identity['authenticated'] is False and identity['verified'] is False
    actions=[]
    page.locator('#reconnect-game').click()
    entry=page.locator('#access-panel:visible, #play-account:visible')
    entry.first.wait_for(state='visible')
    if page.locator('#play-account').is_visible():
        actions.append('sign-in-link')
        page.locator('#play-account').click()
    page.locator('#access-panel').wait_for(state='visible')
    expect(page.locator('#access-submit')).to_be_enabled()
    title=page.locator('#access-title').text_content().strip()
    assert title in ('Create an account','Sign in')
    loginRoute=page.evaluate("new URLSearchParams(location.search).get('view')==='login'")
    print(team,'refreshed',refresh,'entry',title,'login route',loginRoute,flush=True)
    # Only the empty access panel, before filling anything. Mask all input
    # rectangles as an extra precaution. No profile panel is photographed.
    raw=page.locator('#access-panel').screenshot(
        mask=[page.locator('#access-panel input')],mask_color='#314454',animations='disabled')
    image=team+'-entry.webp'
    stamp=picture(out,image,encoder.evaluate(CARD,b64encode(raw).decode('ascii')))
    if title=='Create an account':
        actions.append('switch-to-sign-in')
        page.locator('#switch-access').click()
    expect(page.locator('#access-title')).to_have_text('Sign in')
    with page.expect_response(url+'/api/identity/login') as response:
        fill(page,user[0],user[1])
    assert response.value.ok
    page.locator('#join:visible, #profile-panel:visible').first.wait_for(state='visible')
    if page.locator('#profile-panel').is_visible():
        actions.append('return-to-game')
        page.locator('#profile-panel .account-return').click()
    page.locator('#join').wait_for(state='visible')
    if page.locator('#arda-intro-skip').is_visible():
        page.locator('#arda-intro-skip').click()
    assert account_id(page,url)==user[2]
    # The form is visible in the HTML before the module restores the audio controls.
    page.wait_for_load_state('domcontentloaded')
    expect(page.locator('#lobby-volume')).to_have_value(str(DEFAULT[0]))
    assert page.evaluate(SETTINGS)==DEFAULT
    assert page.evaluate(FINISH,STARTER)
    restored=page.locator('#room-code').input_value().upper()==room
    cleared=page.evaluate("""document.getElementById('reconnect-game').hidden&&
        !sessionStorage.getItem('prism-yard.room-return.v1')""")
    print(team,'extra actions',actions,'restored draft',restored,'old seat cleared',cleared,flush=True)
    return dict(team=team,refreshed=refresh,sameDocument=sameDocument,loss=stage,stale=True,
                title=title,loginRoute=loginRoute,extraActions=actions,restoredDraft=restored,
                oldSeatCleared=cleared,accountRetained=True,finishRetained=True,image=image,sha256=stamp)


def run(previous,current,out):
    from playwright.sync_api import sync_playwright
    out.mkdir(exist_ok=False,parents=True)
    with TemporaryDirectory(prefix='arda-tabs-') as tmp:
        root=Path(tmp).resolve()
        apps=[root/'prior',root/'current']
        work=root/'active'
        checks=[install(source,app) for source,app in zip((previous,current),apps)]
        versions=[item[1] for item in checks]
        revisions=[reference(v['checkpoint'])['worlds']['depot'] for v in versions]
        assert versions[0]['commit']!=versions[1]['commit'] and revisions[0]!=revisions[1]
        old,new=('CT-'+token_hex(4).upper() for _ in range(2))
        assert old!=new
        users=[]
        errors=[]
        def create(page,url):
            users.append(register(page,url))
            page.evaluate(EQUIP,[[19,STARTER]])
        with sync_playwright() as pw,pw.chromium.launch(
                channel='chrome',args=['--mute-audio','--disable-background-networking']) as browser:
            with boot(apps[0],work) as origin:
                tabs=setup(browser,origin,errors,create)
                assert len({user[2] for user in users})==2
                before=play(tabs,old,revisions[0],out,'before')
                assert tabs[0].request.get(origin+'/api/rooms/'+old+'/access').json()['activeCount']==2
            loss=[lost(p) for p in tabs]
            print('Both open tabs lost the previous room',flush=True)
            with boot(apps[1],work,origin) as url:
                assert url==origin
                assert tabs[0].request.get(url+'/api/rooms/'+old+'/access').json()['exists'] is False
                encoder=browser.new_page()
                routes=[recover(p,url,user,team,old,out,stage,encoder)
                        for p,user,team,stage in zip(tabs,users,TEAMS,loss)]
                encoder.close()
                assert tabs[0].request.get(url+'/api/rooms/'+old+'/access').json()['exists'] is False
                after=play(tabs,new,revisions[1],out,'after')
                for p in tabs:
                    p.context.close()
                assert not errors
                chrome=browser.version
        assert all(hashes(app)==check[0] for app,check in zip(apps,checks))
    return dict(versions=versions,world='depot',chrome=chrome,loopbackOnly=True,sameOrigin=True,
                replacedRoom=True,unchangedInstalls=True,sound=DEFAULT,before=before,after=after,routes=routes)


def verify(data,folder):
    """Verify the recorded journey, distinguishing one-step and assisted returns."""
    if not __debug__:
        raise RuntimeError('Enable assertions for verification')
    folder=Path(folder)
    assert data['world']=='depot' and data['sound']==DEFAULT and data['chrome']
    assert data['loopbackOnly'] and data['sameOrigin'] and data['replacedRoom'] and data['unchangedInstalls']
    assert not re.search(r'https?://|wss?://|@|returnProof|resumeProof|profileId|127[.]0[.]0[.]1|password|localhost|cookie|token|CT-[0-9a-f]{8}',
                         json.dumps(data),re.I)
    assert len(data['versions'])==2
    assert data['versions'][0]['commit']!=data['versions'][1]['commit']
    assert data['before']['revision']!=data['after']['revision']
    def check_image(row,name):
        assert row['image']==name
        file=folder/name
        assert digest(file)==row['sha256'] and file.read_bytes()[8:12]==b'WEBP'
    surfaces={}
    for version,label in zip(data['versions'],('before','after')):
        receipt=reference(version['checkpoint'])
        assert version=={key:receipt[key] for key in FIELDS}
        match=data[label]
        revision=receipt['worlds'][data['world']]
        assert match['revision']==revision
        states=[]
        for count in range(3):
            states.append([[team,19,STARTER,12-int(i<count),24,int(i<count),True]
                           for i,team in enumerate(TEAMS)])
        assert match['states']==states
        assert [r['team'] for r in match['seats']]==list(TEAMS)
        for r in match['seats']:
            team=r['team']
            assert r['frames']>0 and r['wrong']==0 and r['welcomes']==1 and not r['returned']
            assert r['map']==r['layout']==revision
            assert r['cues']==[[t,19,1] for t in TEAMS]
            assert re.fullmatch('[a-f0-9]{64}',r['actual']) and re.fullmatch('[a-f0-9]{64}',r['base'])
            assert r['actual']==r['expected']==surfaces.setdefault(team,r['actual'])!=r['base']
            check_image(r,f'{label}-{team}.webp')
    assert len(set(surfaces.values()))==2
    assert [r['team'] for r in data['routes']]==list(TEAMS)
    clicks=[]
    for i,route in enumerate(data['routes']):
        assert route['refreshed']==bool(i) and route['sameDocument']==(not i)
        assert route['loss']==dict(hadSeat=True,offered=True,explained=True)
        assert route['stale'] and route['accountRetained'] and route['finishRetained']
        assert route['oldSeatCleared'] and type(route['restoredDraft']) is bool
        assert route['title'] in ('Create an account','Sign in') and type(route['loginRoute']) is bool
        actions=route['extraActions']
        assert actions==[k for k in ('sign-in-link','switch-to-sign-in','return-to-game') if k in actions]
        assert ('switch-to-sign-in' in actions)==(route['title']=='Create an account')
        # An already open page keeps its original client code. A refresh
        # must exercise the replacement and go straight to sign-in once fixed.
        client=data['versions'][i]['commit']
        if client.startswith(('f020eda','fc2404a')):
            assert not route['loginRoute'] and route['title']=='Create an account'
            assert actions==['switch-to-sign-in','return-to-game']
        if client.startswith('c35b855'):
            assert route['loginRoute'] and route['title']=='Sign in' and not actions
            assert route['restoredDraft']
        clicks.append(len(actions))
        check_image(route,route['team']+'-entry.webp')
    return dict(rooms=2,logins=2,shots=4,images=6,extraClicks=clicks,
                directReturns=clicks.count(0),restoredDrafts=sum(r['restoredDraft'] for r in data['routes']))


def main():
    parser=ArgumentParser(description=__doc__)
    for name in ('previous','current','out'):
        parser.add_argument(name,type=Path)
    args=parser.parse_args()
    previous,current,out=(v.resolve() for v in (args.previous,args.current,args.out))
    if not __debug__ or any(out.is_relative_to(p) for p in (previous,current)) or out.exists():
        parser.error('Use assertions and a fresh output folder separate from both installations.')
    data=run(previous,current,out)
    print(verify(data,out))
    (out/'summary.json').write_bytes((json.dumps(data,indent=2)+'\n').encode())


if __name__=='__main__':
    try:
        main()
    except Exception as error:
        # Browser exceptions can contain a test-mail link or form values.
        frames=[f'{Path(f.filename).name}:{f.lineno}' for f in traceback.extract_tb(error.__traceback__)
                if Path(f.filename).parent==QA]
        sys.exit(f'Changeover failed ({type(error).__name__}) at {" > ".join(frames)}')
