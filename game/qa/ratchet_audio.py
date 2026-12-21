"""Measure background gain and cue handling via native Chrome tab changes in two disposable profiles."""
from argparse import ArgumentParser
from ratchet_check import PROFILES, verify_sound
from contextlib import contextmanager
import json
from os import environ
from pathlib import Path
import re
from secrets import token_hex
from subprocess import DEVNULL, Popen
from tempfile import TemporaryDirectory
from time import sleep
from urllib.request import urlopen

from playwright.sync_api import sync_playwright
from websockets.sync.client import connect

from frontline_load_check import register
from lastseat_browser import DEFAULT, SETTINGS, ACTIVATION, IDENTITY, WATCH, digest
from safestop_audio import READ, settings, skip, walk
from verify_web_package import environment, local_game, require

# Playwright's focus emulation keeps the selected document visible to the
# renderer. Disconnect it during tab changes and use the same Chrome process
# via its temporary loopback endpoint. Never set document.hidden in script.
class Remote:
    def __init__(self,url):
        self.ws=connect(url,proxy=None,max_size=8000000)
        self.seq=0
    def send(self,method,**params):
        self.seq+=1
        self.ws.send(json.dumps(dict(id=self.seq,method=method,params=params)))
        while True:
            result=json.loads(self.ws.recv(timeout=14))
            if result.get('id')!=self.seq: continue
            assert 'error' not in result,method
            return result['result']
    def read(self,expression):
        value=self.send('Runtime.evaluate',expression=expression,returnByValue=True,awaitPromise=True)
        assert 'exceptionDetails' not in value,expression[:40]
        return value['result'].get('value')

    def wait(self,expression):
        for _ in range(150):
            if self.read(expression):return
            sleep(.06)
        raise AssertionError(expression[:70])

    def click(self,key):
        x,y=self.read("""(()=>{const el=document.getElementById('"""+key+"""');
            el.scrollIntoView({block:'center',behavior:'instant'});
            const r=el.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})()""")
        for kind in ('mousePressed','mouseReleased'):
            self.send('Input.dispatchMouseEvent',type=kind,x=x,y=y,button='left',clickCount=1)


@contextmanager
def isolated(root):
    exe=Path(environ['ProgramFiles'])/'Google/Chrome/Application/chrome.exe'
    root.mkdir()
    port=root/'DevToolsActivePort'
    address=None
    p=Popen([str(exe),'--headless=new','--mute-audio','--no-first-run','--no-default-browser-check','--disable-background-networking',
             '--window-size=1200,860','--remote-debugging-port=0','--remote-debugging-address=127.0.0.1','--user-data-dir='+str(root),'about:blank'],
             stdin=DEVNULL,stdout=DEVNULL,stderr=DEVNULL)
    try:
        for _ in range(150):
            if port.exists() and len(port.read_text().splitlines())>=2:break
            sleep(.075)
        address='127.0.0.1:'+port.read_text().splitlines()[0]
        yield 'http://'+address
    finally:
        if address and port.exists():
            try:
                ws=Remote('ws://'+address+port.read_text().splitlines()[1])
                ws.send('Browser.close')
                p.wait(timeout=6)
            except Exception: pass
        if p.poll() is None:
            p.terminate()
            p.wait(4)





def exercise(pw,url,out,addresses):
    room='RA-'+token_hex(4)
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
        p.set_default_timeout(12500)
        p.on('pageerror',lambda _:errors.append('script'))
        register(p,url)
        p.add_init_script('('+WATCH+')()')
        p.goto(url+'/?world=yerevan',wait_until='domcontentloaded')
        skip(p)
        assert p.evaluate(SETTINGS)==DEFAULT
        gain,_,bed,steps=PROFILES[i]
        settings(p,bed,steps,gain=gain)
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
        assert other.evaluate(SETTINGS)==PROFILES[i]
        p.bring_to_front()
        p.evaluate("""()=>{
            window.visibility=[];
            document.addEventListener('visibilitychange',e=>{if(e.isTrusted)visibility.push(document.hidden)});
        }""")
        with urlopen(address+'/json/list',timeout=4) as result:
            tabs=json.load(result)
        pages=[Remote(t['webSocketDebuggerUrl']) for t in tabs if t['type']=='page' and t['url'].startswith(url+'/')]
        assert len(pages)==2
        game,options=sorted(pages,key=lambda tab:not tab.read('!!window.qaAudio'))
        games.append(game)
        panels.append(options)
        browser.close()

    def read(game):
        r=game.read('('+READ+')()')
        r['hidden']=game.read('document.hidden')
        assert r['ui']==r['actual'] and r['manual']==r['ui'][:2]
        return r

    def fire(shooter,listener):
        shooter.wait('mine.weaponReady&&!mine.longAmmo.reloading')
        if shooter.read("!document.getElementById('released').hidden"):
            shooter.click('resume')
            shooter.wait("document.getElementById('released').hidden")
        previous=shooter.read('mine.pulseSequence')
        shooter.read("document.getElementById('arena-view').focus()")
        for kind in ('keyDown','keyUp'):
            shooter.send('Input.dispatchKeyEvent',type=kind,code='Space',key=' ',windowsVirtualKeyCode=32)
        listener.wait(f'rival.pulseSequence==={previous+1}')
        sleep(.14)

    for game in games:
        game.wait("state?.phase==='playing'&&state.activeCount===2&&mine&&rival&&!document.hidden")
        game.wait('qaAudio.environment.nodes.length>0')
        ids.append(game.read(IDENTITY))
    for i,game in enumerate(games):
        opts=panels[i]
        team=ids[i][3]
        peer=games[1-i]
        game.read('cues.length=0')
        stages={'start':read(game)}
        opts.send('Page.bringToFront')
        game.wait('document.hidden&&qaAudio.environment.nodes.length===0')
        fire(peer,game)
        stages['hidden']=read(game)
        print(team,'hidden',stages['hidden']['gain'],stages['hidden']['cues'],flush=True)
        for key,expression in [('lobby-mute','qaAudio.muted'),
                               ('sector-bed',f'qaAudio.environment.bed==={json.dumps(bool(i))}'),
                               ('sector-steps',f'qaAudio.environment.steps==={json.dumps(not i)}')]:
            opts.click(key)
            game.wait(expression)
        stages['muted']=read(game)
        opts.click('lobby-mute')
        game.wait('!qaAudio.muted')
        fire(peer,game)
        stages['changed']=read(game)
        print(team,'changed',stages['changed']['actual'],stages['changed']['gain'],stages['changed']['cues'],flush=True)
        game.read('cues.length=0')
        game.send('Page.bringToFront')
        game.wait('!document.hidden&&qaAudio.environment.nodes.length>0')
        sleep(.38)
        stages['resumed']=read(game)
        fire(peer,game)
        stages['fresh']=read(game)
        print(team,'resumed',stages['resumed']['cues'],'fresh',stages['fresh']['cues'],flush=True)
        assert game.read(IDENTITY)==ids[i]
        rows.append(dict(team=team,stages=stages,visibility=game.read('visibility'),images={}))

    for remote in games+panels:
        remote.ws.close()
    for i,address in enumerate(addresses):
        browser=pw.chromium.connect_over_cdp(address)
        page=next(p for p in browser.contexts[0].pages if p.evaluate('!!window.qaAudio'))
        page.bring_to_front()
        if page.locator('#resume').is_visible():
            page.locator('#resume').click()
        walk(page,not i)
        assert page.evaluate(IDENTITY)==ids[i]
        r=rows[i]
        r['walk']=page.evaluate('qaAudio.environment.stride>0')
        r['sameSeats']=True
        photo=out/(r['team']+'-resumed.png')
        page.screenshot(path=photo,mask=[page.locator('#room-display')],mask_color='#18212b')
        r['images'][photo.name]=digest(photo)
        browser.close()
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
    verify_sound(report)
    raw=json.dumps(report,indent=2)+'\n'
    assert not re.search(r'https?://|@|returnProof|profileId|127[.]0[.]0[.]1|password|localhost|RA-[0-9a-f]{8}',raw,re.I)
    (out/'summary.json').write_text(raw,encoding='utf8')


if __name__=='__main__':
    main()
