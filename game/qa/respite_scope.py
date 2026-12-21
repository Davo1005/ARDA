"""Check that cancelling a room return preserves the AWP and releases old controls."""
from argparse import ArgumentParser
from base64 import b64decode
import json
import math
from pathlib import Path
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0,str(Path(__file__).resolve().parent))
from carryover_scope import OBSERVE
from changeover_retry import PROOF, HELD, drop, restored, seat, stamp, wait_pair
from lastseat_browser import DEFAULT, SETTINGS
from respite_expiry import join, page


def trial(actor,observer,out):
    from shoulder_room import focus
    wait_pair(actor,observer)
    actor.evaluate(OBSERVE)
    focus(actor)
    actor.locator('#round-start').wait_for(state='hidden')
    old,other=seat(actor),seat(observer)
    team=old[3]
    frames={}
    keys=actor.keyboard

    def capture(name,slot,scoped):
        actor.evaluate("t=>{optic.target=t}",dict(slot=slot,scoped=scoped,photo=True,
                                              sequence=actor.evaluate('qa.me.pulseSequence')))
        actor.wait_for_function('!optic.target')
        assert bool(actor.locator('#stage[data-scoped]').count())==scoped
        frame=actor.evaluate('optic.saved')
        file=out/(team+'-'+name+'.jpg')
        file.write_bytes(b64decode(actor.evaluate('optic.photo'),validate=True))
        frames[name]={k:frame[k] for k in ('slot','draws','cross','size','focal','sequence')}
        frames[name]['image']=stamp(file)

    def aim():
        actor.locator('#arena-view').hover()
        actor.mouse.down(button='right')
        actor.wait_for_function("document.getElementById('stage').hasAttribute('data-scoped')")

    actor.locator('#loadout-toggle').click()
    actor.locator('#loadout-options [data-slot="27"]').click()
    actor.wait_for_function('qa.me.activeSlot===27&&qa.me.weaponReady')
    focus(actor)
    keys.down('c')
    observer.wait_for_function('qa.peer.crouching&&qa.peer.activeSlot===27')
    aim()
    capture('held',27,True)
    drop(actor,observer)
    assert actor.locator('#stage[data-scoped]').count()==0
    keys.up('c')
    actor.mouse.up(button='right')
    opens=actor.evaluate("qa.opens")
    failed=[]
    # Keep the actual browser request pending until the actor presses Cancel.
    actor.on('requestfailed',lambda r:failed.append(r) if r.url.endswith('/api/identity/me') else None)
    routes=[]
    actor.route('**/api/identity/me',lambda route:routes.append(route),times=1)
    with actor.expect_request('**/api/identity/me') as event:
        actor.locator('#reconnect-game').click()
    actor.locator('#cancel-return').click()
    actor.wait_for_function('qa.read().enabled&&qa.read().joinReady')
    assert len(routes)==1 and actor.evaluate(PROOF)==old[-1] and observer.evaluate(HELD)
    routes[0].continue_()
    actor.locator('#reconnect-game').click()
    restored(actor,observer,old,other)
    focus(actor)
    assert actor.evaluate("qa.opens")==opens+1
    assert event.value in failed
    actor.wait_for_function('qa.me.activeSlot===27&&qa.me.weaponReady&&!qa.me.crouching&&!qa.me.sprinting')
    capture('back',27,False)
    assert actor.evaluate('qa.actions')==['equip']
    first=actor.evaluate('qa.ammo(qa.me)')
    aim()
    capture('aim',27,True)
    keys.press('Space')
    actor.wait_for_function('qa.me.pulseSequence===1&&qa.me.weaponReady')
    observer.wait_for_function('qa.peer.pulseSequence===1')
    second=actor.evaluate('qa.ammo(qa.me)')
    assert second==observer.evaluate('qa.ammo(qa.peer)')
    actor.mouse.up(button='right')
    keys.press('k')
    actor.wait_for_function('qa.me.activeSlot===35')
    keys.down('Shift')
    keys.down('w')
    observer.wait_for_function('qa.peer.activeSlot===35&&qa.peer.sprinting')
    keys.up('w')
    keys.up('Shift')
    observer.wait_for_function('!qa.peer.sprinting')
    capture('knife',35,False)
    assert actor.evaluate(SETTINGS)==observer.evaluate(SETTINGS)==DEFAULT
    print(team,'cancelled, scoped, fired and sprinted',first,second,flush=True)
    return dict(team=team,frames=frames,ammo=[first,second],sameSeat=True,aborted=True,
                stopped=True,actions=actor.evaluate('qa.actions'))


def verify(data,folder):
    assert data['sound']==DEFAULT and data['world']=='harbor'
    assert [r['team'] for r in data['rows']]==['cyan','amber']
    for r in data['rows']:
        assert r['sameSeat'] and r['aborted'] and r['stopped']
        assert r['ammo']==[[5,10,0],[4,10,1]] and r['actions']==['equip','pulse','equip']
        assert set(r['frames'])=={'held','back','aim','knife'}
        for name,f in r['frames'].items():
            assert f['image']==stamp(folder/(r['team']+'-'+name+'.jpg'))
            w,h=f['size']
            x,y,radius=w/2,h/2,min(w,h)*.47
            scoped=name in ('held','aim')
            assert f['slot']==(35 if name=='knife' else 27)
            assert f['draws']==int(not scoped) and f['sequence']==int(name=='knife')
            assert f['cross']==([[x-radius,y],[x+radius,y],[x,y-radius],[x,y+radius]] if scoped else [])
            assert math.isclose(f['focal'],min(.77*w,1.25*h)*(3 if scoped else 1))
    return dict(aborts=2,shots=2,sprints=2,frames=8)


def run(game,receipt,out):
    from playwright.sync_api import sync_playwright
    from foyer_room import WORLD
    from verify_web_package import environment, hashes, local_game
    manifest=game/'SHA256SUMS'
    assert stamp(manifest)==receipt['inventorySha256']
    assert hashes(game)==dict({s[66:]:s[:64] for s in manifest.read_text('utf8').splitlines()},
                              SHA256SUMS=receipt['inventorySha256'])
    out.mkdir(exist_ok=False,parents=True)
    with TemporaryDirectory() as tmp,sync_playwright() as pw:
        work=Path(tmp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(
                channel='chrome',args=['--mute-audio']) as browser:
            url=f'http://127.0.0.1:{server.port}'
            errors=[]
            room='SC-'+token_hex(4)
            pages=[page(browser,url,alias,errors) for alias in ('Cloud','Copper')]
            join(pages[0],room)
            pages[0].locator('#inspect-waiting').wait_for(state='visible')
            join(pages[1],room)
            rows=[trial(p,pages[1-i],out) for i,p in enumerate(pages)]
            for p in pages:
                assert p.evaluate('qa.first.revision')==receipt['worlds'][WORLD]
                p.context.close()
            assert not errors
            return dict(commit=receipt['commit'],archiveSha256=receipt['sha256'],
                        serverSha256=receipt['serverSha256'],chrome=browser.version,sound=DEFAULT,
                        world=WORLD,worldRevision=receipt['worlds'][WORLD],rows=rows)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for name in ('game','receipt','out'):
        parser.add_argument(name,type=Path)
    args=parser.parse_args()
    if not __debug__ or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Use a fresh output directory with assertions enabled.')
    data=run(args.game.resolve(),json.loads(args.receipt.read_bytes()),args.out.resolve())
    print(verify(data,args.out))
    (args.out/'summary.json').write_bytes((json.dumps(data,indent=2)+'\n').encode())
