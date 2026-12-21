"""Hold real Chrome inputs across tab changes, then verify paired authoritative state."""
from argparse import ArgumentParser
from base64 import b64decode
import json
from pathlib import Path
import re
from secrets import token_hex
from tempfile import TemporaryDirectory
from time import sleep
from urllib.request import urlopen

from playwright.sync_api import expect, sync_playwright
from anchor_inputs import verify
from frontline_load_check import register
from lastseat_browser import DEFAULT, SETTINGS, ACTIVATION, IDENTITY, WATCH, digest
from ratchet_audio import Remote, isolated
from safestop_audio import skip
from verify_web_package import environment, local_game, require


INPUT="""()=>{
  window.visibility=[];
  window.edges=[];
  window.leaks=[];
  document.addEventListener('visibilitychange',e=>{if(e.isTrusted)visibility.push(document.hidden)});
  for(const type of ['keydown','keyup','mousedown','mouseup','click']){
    addEventListener(type,e=>{
      if(!e.isTrusted)throw Error('Native input required');
      if(type==='click'){
        if(e.target.id==='resume')edges.push(['resume',e.detail]);
      }else if(type.startsWith('key')){
        edges.push([type,e.code,e.repeat]);
      }else if(e.button===2)edges.push([type,'right']);
    },true);
  }
  const original=WebSocket.prototype.send;
  WebSocket.prototype.send=function(raw){
    if(document.hidden||!document.getElementById('released').hidden){
      const m=JSON.parse(raw);
      if(m.type==='input'&&(m.forward||m.strafe||m.crouch||m.sprint))leaks.push('move');
      if(['pulse','jump','reload','equip','ping'].includes(m.type))leaks.push(m.type);
    }
    return original.call(this,raw);
  };
  window.avatar=p=>({slot:p.activeSlot,running:p.sprinting,low:p.crouching,ammo:[p.longAmmo.loaded,p.longAmmo.reserve,p.pulseSequence],
    where:[p.x,p.y,p.z]});
  window.readTab=()=>({...avatar(mine),hidden:document.hidden,released:!document.getElementById('released').hidden,
    scoped:document.getElementById('stage').hasAttribute('data-scoped'),focus:document.activeElement.id,
    gain:Math.round(100*qaAudio.master.gain.value),nodes:qaAudio.environment.nodes.length});
}"""


def key(game,code,down=True,repeat=False):
    name,vk,flags={'ShiftLeft':('Shift',16,8),'KeyW':('w',87,0),'KeyC':('c',67,0),'Space':(' ',32,0),
                   'Enter':('Enter',13,0),'Escape':('Escape',27,0)}[code]
    text={'Space':' ','Enter':'\r'}.get(code,'') if down else ''
    game.send('Input.dispatchKeyEvent',type='keyDown' if down else 'keyUp',code=code,key=name,
              windowsVirtualKeyCode=vk,autoRepeat=repeat,modifiers=flags if down else 0,text=text)


def mouse(game,selector,button,down):
    x,y=game.read("""(()=>{const e=document.querySelector('"""+selector+"""');
        e.scrollIntoView({block:'center',behavior:'instant'});
        const b=e.getBoundingClientRect();
        const x=b.x+b.width/2,y=b.y+b.height/2;
        return e.contains(document.elementFromPoint(x,y))?[x,y]:null;
    })()""")
    game.send('Input.dispatchMouseEvent',type='mousePressed' if down else 'mouseReleased',
              button=button,x=x,y=y,clickCount=1)
    return x,y


def test(game,other,peer,out,team):
    photos={}
    rows=[]

    def snap(tag):
        file=out/f'{team}-{tag}.png'
        game.read("""(()=>{const style=document.createElement('style');
          style.id='qa-mask';style.textContent='#room-display{background:#18212b!important;color:transparent!important;text-shadow:none!important}';
          document.head.append(style);})()""")
        try:
            assert game.read("getComputedStyle(document.getElementById('room-display')).color==='rgba(0, 0, 0, 0)'")
            file.write_bytes(b64decode(game.send('Page.captureScreenshot',format='png')['data']))
            photos[file.name]=digest(file)
        finally:
            game.read("document.getElementById('qa-mask').remove()")

    def resume():
        if game.read("readTab().released"):
            game.click('resume')
        game.read("document.getElementById('arena-view').focus()")
        game.wait("!readTab().released&&mine.weaponReady")

    for automatic in (True,False):
        name='auto' if automatic else 'scope'
        resume()
        if not automatic:
            game.click('loadout-toggle')
            selector='#loadout-options [data-slot="27"]'
            mouse(game,selector,'left',True)
            mouse(game,selector,'left',False)
            game.wait('mine.activeSlot===27&&mine.weaponReady')
            peer.wait('rival.activeSlot===27')
        game.read('edges.length=leaks.length=cues.length=0')
        keys=['ShiftLeft','KeyW','Space'] if automatic else ['KeyC','Enter']
        shots=game.read('mine.pulseSequence')
        for code in keys:
            key(game,code)
        if automatic:
            peer.wait(f'rival.sprinting&&rival.pulseSequence>={shots+2}')
        else:
            peer.wait('rival.crouching')
            x,y=mouse(game,'#arena-view','right',True)
            game.wait('readTab().scoped')
        held=game.read('readTab()')
        print(team,name,'held',held['ammo'],held['running'],held['low'],held['scoped'],flush=True)
        snap(name+'-held')
        other.send('Page.bringToFront')
        game.wait('document.hidden&&readTab().released')
        sleep(.46)
        hidden=game.read('readTab()')
        sleep(.44)
        stopped=peer.read('avatar(rival)')
        game.send('Page.bringToFront')
        game.wait('!document.hidden')
        sleep(.25)
        returned=game.read('readTab()')
        snap(name+'-return')
        # Browsers can deliver repeat events before the physical key-up.
        for code in keys:
            key(game,code,repeat=True)
        for code in reversed(keys):
            key(game,code,down=False)
        if not automatic:
            game.send('Input.dispatchMouseEvent',type='mouseReleased',button='right',x=x,y=y,clickCount=1)
        sleep(.26)
        released=game.read('readTab()')
        edges=game.read('edges')
        leaks=game.read('leaks')
        snap(name+'-repeat')
        print(team,name,'stale resume:',not released['released'],'leaks',leaks,flush=True)
        # On older builds a repeat already dismissed the overlay. Restore it
        # so both revisions also exercise deliberate keyboard and pointer use.
        def pause():
            key(game,'Escape')
            key(game,'Escape',False)
            game.wait("readTab().released&&readTab().focus==='resume'")
        if not released['released']:
            pause()
        game.read('edges.length=0')
        key(game,keys[-1])
        key(game,keys[-1],False)
        game.wait("!readTab().released&&readTab().focus==='arena-view'")
        pause()
        game.click('resume')
        game.wait("!readTab().released&&readTab().focus==='arena-view'")
        clicks=game.read("edges.filter(e=>e[0]==='resume').map(e=>e[1])")
        assert game.read('avatar(mine).ammo')==released['ammo']
        resume()
        if automatic:
            for code in keys:key(game,code)
            peer.wait(f"rival.sprinting&&rival.pulseSequence>{released['ammo'][2]}")
        else:
            key(game,'KeyC')
            mouse(game,'#arena-view','right',True)
            game.wait('readTab().scoped')
            peer.wait('rival.crouching')
        game.wait("mine.sprinting" if automatic else "mine.crouching")
        fresh=game.read('readTab()')
        if not automatic:
            mouse(game,'#arena-view','right',False)
        for code in reversed(keys):key(game,code,down=False)
        peer.wait('!rival.crouching&&!rival.sprinting')
        sleep(.38)
        rows.append(dict(kind=name,held=held,hidden=hidden,stopped=stopped,returned=returned,
                         released=released,edges=edges,leaks=leaks,fresh=fresh,clicks=clicks))
    return dict(team=team,rows=rows,images=photos,visibility=game.read('visibility'))


def exercise(pw,url,out,addresses):
    expect.set_options(timeout=24000)
    room='AT-'+token_hex(4)
    rows=[]
    ids=[]
    games=[]
    panels=[]
    errors=[]
    for i,address in enumerate(addresses):
        browser=pw.chromium.connect_over_cdp(address)
        version=browser.version
        context=browser.contexts[0]
        p=context.pages[0]
        p.set_default_timeout(30000)
        p.on('pageerror',lambda _:errors.append('script'))
        register(p,url)
        p.add_init_script('('+WATCH+')()')
        p.goto(url+'/?world=yerevan',wait_until='domcontentloaded')
        skip(p)
        assert p.evaluate(SETTINGS)==DEFAULT
        p.evaluate(ACTIVATION)
        p.locator('[data-pane="play"]').click()
        p.locator('#player-name').fill(('Mallow','Fern')[i])
        p.locator('#team-size').select_option('1')
        p.locator('#room-code').fill(room)
        p.locator('#join').click()
        p.wait_for_function("window.mine && qaAudio?.context?.state==='running' && qaAudio.longEmitterCues")
        other=context.new_page()
        other.goto(url+'/?world=yerevan',wait_until='domcontentloaded')
        skip(other)
        other.locator('[data-pane="settings"]').click()
        assert other.evaluate(SETTINGS)==DEFAULT
        p.bring_to_front()
        p.evaluate(INPUT)
        with urlopen(address+'/json/list',timeout=4) as result:
            tabs=json.load(result)
        pages=[Remote(t['webSocketDebuggerUrl']) for t in tabs if t['type']=='page' and t['url'].startswith(url+'/')]
        assert len(pages)==2
        game,options=sorted(pages,key=lambda tab:not tab.read('!!window.qaAudio'))
        games.append(game)
        panels.append(options)
        browser.close()

    for game in games:
        game.wait("state?.phase==='playing'&&state.activeCount===2&&mine&&rival&&!document.hidden")
        ids.append(game.read(IDENTITY))
    for i,game in enumerate(games):
        row=test(game,panels[i],games[1-i],out,ids[i][3])
        assert game.read(IDENTITY)==ids[i] and games[1-i].read(IDENTITY)==ids[1-i]
        assert game.read('('+SETTINGS+')()')==DEFAULT
        row['sameSeats']=True
        rows.append(row)
    for remote in games+panels:remote.ws.close()
    assert not errors
    return rows,version


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('game',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--receipt',required=True,type=Path)
    parser.add_argument('--reference',action='store_true')
    args=parser.parse_args()
    game,out=args.game.resolve(),args.out.resolve()
    require(__debug__ and not out.is_relative_to(game),'Use assertions and a separate output folder')
    record=json.loads(args.receipt.read_bytes())
    assert digest(game/'SHA256SUMS')==record['inventorySha256']
    assert digest(game/'PrismYard.Server.dll')==record['serverSha256']
    for line in (game/'SHA256SUMS').read_text('utf8').splitlines():
        expected,name=line.split('  ',1)
        assert (game/name).resolve().is_relative_to(game) and digest(game/name)==expected
    out.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=out) as tmp,sync_playwright() as pw:
        work=Path(tmp)
        with local_game(work,game,environment(work)) as server,isolated(work/'a') as a,isolated(work/'b') as b:
            url=f'http://127.0.0.1:{server.port}'
            rows,version=exercise(pw,url,out,[a,b])
            report=dict(commit=record['commit'],archiveSha256=record['sha256'],
                        chrome=version,reference=args.reference,world='yerevan',rows=rows,sound=DEFAULT)
    verify(report)
    raw=json.dumps(report,indent=2)+'\n'
    assert not re.search(r'https?://|@|returnProof|profileId|127[.]0[.]0[.]1|password|localhost|AT-[0-9a-f]{8}',raw,re.I)
    (out/'summary.json').write_text(raw,encoding='utf8')


if __name__=='__main__':
    main()
