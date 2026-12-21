"""Compare AWP taps after a swipe with and without a browser compatibility click."""
from argparse import ArgumentParser
import json
from pathlib import Path
from secrets import token_hex
from tempfile import TemporaryDirectory
from playwright.sync_api import sync_playwright
from deckview_rotate import PAIR, SEAT, WORLD, digest, join, wait
from eyepiece_touch import INPUT, LANDSCAPE, PORTRAIT, READ, swipe
from carryover_scope import OBSERVE
from lastseat_browser import DEFAULT, SETTINGS
from verify_web_package import environment, local_game, require


WATCH="""()=>{
  const q=qa;
  q.edges=[];q.sent=[];q.suppress=false;
  const send=WebSocket.prototype.send;
  WebSocket.prototype.send=function(raw){
    const cmd=JSON.parse(raw);
    if(['equip','reload','pulse'].includes(cmd.type))q.sent.push([cmd.type,cmd.slot??null]);
    return send.call(this,raw);
  };
  for(const t of ['touchstart','pointerdown','pointerup','pointercancel','click']){
    addEventListener(t,e=>{
      const b=e.target.closest('#touch-scope,#reload-device');
      if(!b)return;
      if(!e.isTrusted)throw Error('Native input required');
      q.edges.push([t,b.id,Math.round(performance.now())]);
      // Reproduce the missing browser click without changing the game.
      if(t==='touchstart' && q.suppress)e.preventDefault();
    },{capture:true,passive:false});
  }
}"""


def run(browser,url,out,record,side,reference):
    size=(PORTRAIT,LANDSCAPE)[side]
    room='DT-'+token_hex(4)
    errors=[]
    pages=[join(browser,url,room,alias,errors,size) for alias in ('Cloud','Copper')]
    actor,peer=pages[side],pages[1-side]
    actor.bring_to_front()
    for p in pages:
        wait(p,PAIR+'&&qa.me.weaponReady')
        assert p.evaluate('qa.first.revision')==record['worlds'][WORLD]
    actor.evaluate(OBSERVE)
    actor.evaluate(INPUT)
    actor.evaluate(WATCH)
    session=actor.context.new_cdp_session(actor)
    seat=actor.evaluate(SEAT)
    team=seat[3]
    images={}
    samples=[]

    def snap(name):
        path=out/(team+'-'+name+'.png')
        actor.screenshot(path=path,mask=[actor.locator('#room-display')],mask_color='#303e49')
        images[path.name]=digest(path)

    actor.locator('#loadout-toggle').tap()
    actor.locator('#loadout-options [data-slot="27"]').tap()
    wait(actor,'qa.me.activeSlot===27&&qa.me.weaponReady')
    wait(peer,'qa.peer.activeSlot===27')
    actor.wait_for_timeout(240)
    scoped=False
    # Same initial view and swipe sequence for the two suppressed pairs.
    for lap,suppress in enumerate([True,True,False,False,True,True]):
        drift=[]
        swipe(actor,peer,session,scoped,drift)
        actor.evaluate('v=>{qa.suppress=v;qa.edges=[]}',suppress)
        actor.locator('#touch-scope').tap()
        actor.wait_for_timeout(235)
        state=actor.evaluate(READ)
        changed=not(reference and suppress)
        if changed:
            scoped=not scoped
        print(team,lap,suppress,state['stage'],actor.evaluate('qa.edges'),flush=True)
        assert state['stage']==scoped and state['pressed']==str(scoped).lower()
        assert state['projection'] and state['reticle'] and state['mag']==(3 if scoped else 1)
        assert state['draws']==int(not scoped) and state['ammo']==[5,10,0]
        edges=actor.evaluate('qa.edges')
        actions=[e[0] for e in edges]
        assert actions.count('pointerup')==actions.count('pointerdown')==1 and 'pointercancel' not in actions
        assert actions.count('click')==int(not suppress)
        samples.append(dict(edges=edges,scope=scoped,suppress=suppress,scale=state['mag'],drift=drift))
        if lap in (0,1,2):
            snap('scope-'+str(lap))
    assert not scoped
    actor.locator('#use-device').tap()
    wait(actor,'qa.me.longAmmo.loaded===4&&qa.me.weaponReady')
    wait(peer,'qa.peer.longAmmo.loaded===4')
    actor.evaluate('qa.edges=[]')
    actor.locator('#reload-device').tap()
    actor.wait_for_timeout(260)
    reloading=actor.evaluate('qa.me.longAmmo.reloading')
    assert reloading!=reference
    reload_edges=actor.evaluate('qa.edges')
    assert all(t!='click' for t,_,_ in reload_edges)
    snap('reload')
    actor.evaluate('qa.suppress=false')
    if reference:
        actor.locator('#reload-device').tap()
    wait(actor,'qa.me.longAmmo.loaded===5&&!qa.me.longAmmo.reloading')
    wait(peer,'qa.peer.longAmmo.loaded===5')
    final=actor.evaluate('qa.ammo(qa.me)')
    assert final==peer.evaluate('qa.ammo(qa.peer)')==[5,9,1]
    sent=actor.evaluate('qa.sent')
    assert sent==[['equip',27],['pulse',None],['reload',None]],sent
    assert actor.evaluate(SEAT)==seat and not actor.evaluate('qa.pressed.size') and not errors
    for p in pages:
        assert p.evaluate(SETTINGS)==DEFAULT
        p.context.close()
    return dict(team=team,size=size,images=images,samples=samples,reloading=reloading,
                reloadEdges=reload_edges,final=final,sent=sent)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('game',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--receipt',type=Path,required=True)
    parser.add_argument('--reference',action='store_true')
    args=parser.parse_args()
    game,out=args.game.resolve(),args.out.resolve()
    require(__debug__ and not out.is_relative_to(game),'Use assertions and a separate output folder')
    out.mkdir(exist_ok=False,parents=True)
    receipt=json.loads(args.receipt.read_bytes())
    assert digest(game/'SHA256SUMS')==receipt['inventorySha256']
    for line in (game/'SHA256SUMS').read_text('utf8').splitlines():
        stamp,name=line.split('  ',1)
        assert (game/name).resolve().is_relative_to(game) and digest(game/name)==stamp
    with TemporaryDirectory() as tmp,sync_playwright() as pw:
        work=Path(tmp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
            rows=[run(browser,f'http://127.0.0.1:{server.port}',out,receipt,i,args.reference) for i in (0,1)]
            result=dict(commit=receipt['commit'],archiveSha256=receipt['sha256'],chrome=browser.version,
                        reference=args.reference,world=WORLD,rows=rows,sound=DEFAULT)
    (out/'summary.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
