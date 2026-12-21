"""Record only the local game canvas while two keyboard profiles share a match."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
import json
from pathlib import Path
import secrets
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0,str(Path(__file__).resolve().parent))
from playwright.sync_api import sync_playwright,expect
import stride_match
import verify_web_package as package


START = """canvas => {
  const stream=canvas.captureStream(30);
  const chunks=[];
  const recorder=new MediaRecorder(stream,{mimeType:'video/webm;codecs=vp8',videoBitsPerSecond:2300000});
  const started=performance.now();
  window.mark = () => Math.round(performance.now()-started);
  window.finish = () => new Promise(resolve=>{
    recorder.onstop=()=>{
      stream.getTracks().forEach(t=>t.stop());
      const reader=new FileReader();
      reader.onload=()=>resolve(reader.result);
      reader.readAsDataURL(new Blob(chunks,{type:'video/webm'}));
    };
    recorder.stop();
  });
  recorder.ondataavailable=e=>chunks.push(e.data);
  recorder.start();
  return [canvas.width,canvas.height,stream.getAudioTracks().length];
}"""


def capture(browser,url,game,folder):
    room='SIGHT-'+secrets.token_hex(4)
    errors=[]
    tabs=[]
    for alias in ('Sky','Ochre'):
        p=browser.new_page(viewport=dict(width=1410,height=884))
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.add_init_script('('+stride_match.OBSERVE+')()')
        stride_match.register(p,url)
        p.goto(url+'/?world=gyumri',wait_until='domcontentloaded')
        if p.locator('#arda-intro-skip').is_visible():
            p.locator('#arda-intro-skip').click()
        expect(p.locator('#world')).to_have_value('gyumri')
        p.locator('#player-name').fill(alias)
        p.locator('#room-code').fill(room)
        p.locator('#team-size').select_option('1')
        p.locator('#join').click()
        if not tabs:
            expect(p.locator('#inspect-waiting')).to_be_visible()
        tabs.append(p)
    p,other=tabs
    p.bring_to_front()
    def both(condition):
        stride_match.wait(p,condition)
        stride_match.wait(other,condition.replace('me.','other.'))
    both("me.activeSlot===19 && me.weaponReady && me.team==='cyan'")
    canvas=p.locator('#arena-view')
    expect(canvas).to_be_visible()
    if p.locator('#resume').is_visible():
        p.locator('#resume').click()
    canvas.focus()
    keys=p.keyboard
    p.wait_for_timeout(700)
    width,height,audio=canvas.evaluate(START)
    assert not audio and width>=850
    cues={}
    def mark(key):
        cues[key]=p.evaluate('mark()')
    mark('ready')
    p.wait_for_timeout(570)
    keys.down('w')
    keys.down('Shift')
    both('me.sprinting')
    mark('sprint')
    p.wait_for_timeout(795)
    keys.down('c')
    both('me.crouching && !me.sprinting')
    mark('crouch')
    keys.up('Shift')
    p.wait_for_timeout(510)
    keys.up('c')
    keys.press('j')
    both('!me.grounded')
    mark('jump')
    keys.up('w')
    both('me.grounded && me.landingSequence===1')
    mark('land')
    p.wait_for_timeout(445)
    keys.press('Space')
    both('me.pulseSequence===1')
    mark('shot')
    p.wait_for_timeout(410)
    keys.press('r')
    both('me.longAmmo.reloading')
    mark('reload')
    both('!me.longAmmo.reloading && me.longAmmo.reserve===23')
    mark('readyAgain')
    p.wait_for_timeout(350)
    keys.press('k')
    keys.down('Shift')
    keys.down('w')
    both('me.sprinting && me.activeSlot===35 && me.moveScale===1.18')
    mark('knife')
    p.wait_for_timeout(725)
    keys.up('w')
    keys.up('Shift')
    keys.press('1')
    both('me.activeSlot===19 && !me.sprinting && me.weaponReady')
    mark('rifle')
    p.wait_for_timeout(625)
    mark('end')
    clip=p.evaluate('finish()')
    for tab in tabs:
        tab.close()
    assert not errors,errors
    mime,blob=clip.split(',',1)
    assert mime=='data:video/webm;base64'
    video=b64decode(blob)
    assert video.startswith(b'\x1aE\xdf\xa3')
    (folder/'room.webm').write_bytes(video)
    stats=dict(server=package.sha((game/package.DLL).read_bytes()),chrome=browser.version,
               sha256=sha256(video).hexdigest(),width=width,height=height,audioTracks=audio,
               observedMs=cues)
    (folder/'room.json').write_bytes((json.dumps(stats,indent=2)+'\n').encode())
    print(stats)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('game',type=Path)
    parser.add_argument('out',type=Path)
    args=parser.parse_args()
    package.require(__debug__,'Enable assertions')
    args.out.mkdir(parents=True,exist_ok=False)
    with TemporaryDirectory() as tmp:
        work=Path(tmp)
        with package.local_game(work,args.game.resolve(),package.environment(work)) as server:
            url='http://127.0.0.1:'+str(server.port)
            with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
                capture(browser,url,args.game,args.out)
