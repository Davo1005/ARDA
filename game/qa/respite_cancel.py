"""Exercise the cancel action while the authenticated return is waiting for identity."""
from argparse import ArgumentParser
import json
from pathlib import Path
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
from changeover_retry import HELD, PROOF, drop, open_seat, restored, seat, stamp, ui, wait_pair
from lastseat_browser import DEFAULT, SETTINGS

PREVIOUS = 'c35b855981c6e0620e3309ce32505bf1408a6156'

# Complete a real identity request, then hold its delivery. A late response
# is deliberately delivered even when the client aborts its request.
DELAY = """() => {
  const get=window.fetch;
  const gate=window.gate={calls:0, held:false, releases:0};
  window.fetch=async function(input, ...rest) {
    if(new URL(input.url??input,location.href).pathname!=='/api/identity/me')return get.call(this,input,...rest);
    const first=++gate.calls===1;
    const response=await get.call(this,input,...rest);
    if(!first)return response;
    gate.signal=rest[0].signal;
    gate.ok=response.ok;
    await new Promise(resolve=>{gate.send=resolve; gate.held=true;});
    gate.releases++;
    return gate.expired?new Response('{}',{status:401}):response;
  };
}"""

def controls(page, folder, team):
    button = page.locator('#reconnect-game')
    cancel = page.locator('#cancel-return')
    button.evaluate("el=>el.scrollIntoView({block:'center',behavior:'instant'})")
    page.evaluate("()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(done)))")
    boxes = [button.bounding_box()]
    visible = cancel.is_visible()
    if visible:
        assert cancel.is_enabled()
        boxes.append(cancel.bounding_box())
        assert boxes[1]['height']>=44 and boxes[1]['y']>=boxes[0]['y']+boxes[0]['height']
        assert cancel.inner_text().strip()=='Cancel return'
    assert button.is_disabled() and not page.locator('#leave-loading').is_visible()
    images={}
    for name,target,box in zip(['return','cancel'],[button,cancel],boxes):
        # The lobby and document scroll independently at phone width.
        # Capture each control by element, excluding the private status line.
        assert 0<=box['x']<box['x']+box['width']<=page.viewport_size['width']
        assert box['height']>=44
        file=folder/f'{team}-{name}.png'
        target.screenshot(path=str(file),animations='disabled')
        images[name]=stamp(file)
    return visible,images


def exercise(actor, peer, folder, baseline, width):
    from shoulder_room import focus
    wait_pair(actor,peer)
    focus(actor)
    actor.locator('#round-start').wait_for(state='hidden')
    old,other=seat(actor),seat(peer)
    team=old[3]
    actor.keyboard.press('Space')
    actor.wait_for_function('qa.me.pulseSequence===1&&qa.me.weaponReady')
    peer.wait_for_function('qa.peer.pulseSequence===1')
    ammo=actor.evaluate('qa.ammo(qa.me)')
    drop(actor,peer)
    actor.set_viewport_size(dict(width=width,height=568 if width==320 else 850))
    actor.evaluate(DELAY)
    start=ui(actor)
    button=actor.locator('#reconnect-game')
    button.click()
    actor.wait_for_function("gate.held && gate.ok && qa.read().status==='pending'")
    available,images=controls(actor,folder,team)
    assert available!=baseline
    assert actor.evaluate(PROOF)==old[-1] and peer.evaluate(HELD)
    expired=available and team=='amber'
    if available:
        actor.locator('#cancel-return').click()
        actor.wait_for_function("qa.read().enabled&&qa.read().joinReady")
        assert actor.evaluate("gate.signal.aborted && document.activeElement.id==='reconnect-game'")
        assert actor.evaluate(PROOF)==old[-1] and peer.evaluate(HELD)
        assert actor.locator('#cancel-return').is_hidden()
        assert ui(actor)['opens']==start['opens']
        assert actor.evaluate("gate.calls===1")
        button.click()
        actor.wait_for_function("gate.calls===2 && qa.welcome?.returned")
    actor.evaluate("expired=>{gate.expired=expired;gate.send()}",expired)
    actor.wait_for_function('gate.releases===1')
    restored(actor,peer,old,other)
    actor.wait_for_timeout(300)
    assert actor.evaluate("document.getElementById('match').hidden===false")
    assert actor.evaluate('qa.ammo(qa.me)')==peer.evaluate('qa.ammo(qa.peer)')==ammo
    assert actor.evaluate(SETTINGS)==peer.evaluate(SETTINGS)==DEFAULT
    assert actor.locator('#cancel-return').is_hidden()
    end=ui(actor)
    result=dict(team=team,width=width,available=available,lateUnauthorized=expired,
                sameSeat=True,sound=DEFAULT,ammo=ammo,images=images,
                lookups=actor.evaluate('gate.calls'),opens=end['opens']-start['opens'],
                actions=end['actions']-start['actions'],returnClicks=end['clicks']-start['clicks'])
    print(team,width,'cancel',available,'late 401',expired,'opens',result['opens'],flush=True)
    return result


def verify(data, folder):
    baseline=data['commit']==PREVIOUS
    assert data['world']=='harbor'
    assert [r['team'] for r in data['rows']]==['cyan','amber']
    for i,r in enumerate(data['rows']):
        assert r['width']==[320,1360][i] and r['available'] is not baseline
        assert r['lateUnauthorized']==(not baseline and i==1)
        assert r['opens']==1 and r['actions']==0 and r['sameSeat']
        assert r['ammo']==[11,24,1] and r['sound']==DEFAULT
        assert r['returnClicks']==r['lookups']==(1 if baseline else 2)
        assert set(r['images'])==({'return'} if baseline else {'return','cancel'})
        for name,digest in r['images'].items():
            file=folder/(r['team']+'-'+name+'.png')
            assert stamp(file)==digest
            raw=file.read_bytes()
            assert raw[:8]==b'\x89PNG\r\n\x1a\n' and int.from_bytes(raw[20:24],'big')>=44
    return dict(cancelButtons=0 if baseline else 2,restored=2,unwantedActions=0)


def run(game, receipt, out):
    from playwright.sync_api import sync_playwright
    from foyer_room import WORLD
    from verify_web_package import hashes, local_game, environment
    manifest=game/'SHA256SUMS'
    assert stamp(manifest)==receipt['inventorySha256']
    assert hashes(game)==dict({s[66:]:s[:64] for s in manifest.read_text('utf8').splitlines()},
                              SHA256SUMS=receipt['inventorySha256'])
    out.mkdir(exist_ok=False,parents=True)
    errors=[]
    with TemporaryDirectory() as tmp, sync_playwright() as pw:
        work=Path(tmp)
        with local_game(work,game,environment(work)) as server, pw.chromium.launch(
                channel='chrome',args=['--mute-audio']) as browser:
            url=f'http://127.0.0.1:{server.port}'
            room='PC-'+token_hex(4)
            pages=[open_seat(browser,url,room,host,errors)[0] for host in (True,False)]
            wait_pair(*pages)
            for page in pages:
                assert page.evaluate('qa.first.revision')==receipt['worlds'][WORLD]
            rows=[exercise(p,pages[1-i],out,receipt['commit']==PREVIOUS,[320,1360][i])
                  for i,p in enumerate(pages)]
            for p in pages:
                p.context.close()
            assert not errors
            return dict(commit=receipt['commit'],archiveSha256=receipt['sha256'],serverSha256=receipt['serverSha256'],
                        world=WORLD,worldRevision=receipt['worlds'][WORLD],chrome=browser.version,rows=rows)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for name in ('game','receipt','out'):
        parser.add_argument(name,type=Path)
    args=parser.parse_args()
    if not __debug__ or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Use a new output directory and enable assertions.')
    data=run(args.game.resolve(),json.loads(args.receipt.read_bytes()),args.out.resolve())
    print(verify(data,args.out))
    (args.out/'summary.json').write_bytes((json.dumps(data,indent=2)+'\n').encode())
