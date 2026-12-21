"""Select and use every equipment slot by touch in actual two-player matches."""
from argparse import ArgumentParser
from pathlib import Path
from secrets import token_hex
from tempfile import TemporaryDirectory
import json

from playwright.sync_api import sync_playwright
from frontdoor_lobby import member, lobby, choose, menu
from shoulder_room import WATCH, wait, digest
from verify_web_package import local_game, environment, require


def exercise(browser,url,out,side):
    errors=[]
    pages=[]
    room='QB-'+token_hex(3)
    for index in range(2):
        p=member(browser,url,errors,True)
        p.add_init_script('('+WATCH+')(0)')
        p.goto(url+'/?world=harbor',wait_until='domcontentloaded')
        lobby(p)
        p.locator('#player-name').fill(('Cedar','Dawn')[index])
        p.locator('#team-size').select_option('1')
        choose(p,True,'casual')
        menu(p,True,False)
        p.locator('#room-code').fill(room)
        if index:
            p.locator('#arda-room-settings').wait_for(state='hidden')
        p.locator('#join').tap()
        p.wait_for_function("window.scene?.mode==='casual'")
        pages.append(p)
    actor,peer=pages[side],pages[1-side]
    actor.bring_to_front()
    width,height=[(568,320),(320,568)][side]
    actor.set_viewport_size(dict(width=width,height=height))
    for p in pages:
        wait(p,'scene.active===2&&scene.phase==="playing"')
    actor.wait_for_timeout(300)
    team=actor.evaluate('qa.me.team')
    scroll=actor.evaluate('scrollY')
    actor.evaluate("""()=>{
      window.trusted=[];
      for(const id of ['loadout-toggle','use-device','loadout-options']){
        document.getElementById(id).addEventListener('click',e=>{
          if(e.isTrusted)trusted.push(e.target.closest('button').dataset.slot||id);
        });
      }
    }""")
    rows=[]
    for slot in range(18,39):
        actor.wait_for_timeout(200)
        actor.locator('#loadout-toggle').tap()
        tile=actor.locator(f'#loadout-options [data-slot="{slot}"]')
        name=tile.get_attribute('aria-label').split(', ',1)[1].split(',')[0]
        actor.wait_for_timeout(110)
        if not tile.is_visible():
            print('Rack closed before selection',slot,actor.evaluate('[trusted.slice(-4),document.activeElement.id,qa.me.feedback,qa.me.hp,qa.me.x,qa.me.z,scene.phase]'),flush=True)
        tile.tap(timeout=3000)
        wait(actor,f"qa.me.activeSlot==={slot}&&qa.me.weaponReady")
        wait(peer,f"qa.peer.activeSlot==={slot}")
        actor.locator('#loadout-options').wait_for(state='hidden')
        assert actor.evaluate("trusted.slice(-2)")==['loadout-toggle',str(slot)]
        seq,loaded=actor.evaluate('[qa.me.pulseSequence,qa.me.longAmmo?.loaded??null]')
        assert seq==min(slot-18,17)
        # Let the authoritative equip pose settle before capturing it.
        actor.wait_for_timeout(250)
        frame=out/f'{team}-{slot}.jpg'
        actor.screenshot(path=frame,quality=94,mask=[actor.locator('#room-display')],mask_color='#263440')
        action=actor.locator('#use-device')
        assert action.text_content()==('Fire' if slot<35 else 'Strike')
        if slot>=35:
            assert actor.evaluate('qa.me.expansionStatus')=='needsOpponent'
        start=actor.evaluate('qa.received')
        action.tap()
        if slot<35:
            wait(actor,f'qa.me.pulseSequence==={seq+1}&&qa.me.weaponReady')
            wait(peer,f'qa.peer.pulseSequence==={seq+1}')
        else:
            # Both players stay at their spawns. Out-of-range knife taps
            # must leave the pulse count unchanged across fresh snapshots.
            wait(actor,f'qa.received>={start+5}')
            assert actor.evaluate('qa.me.expansionStatus')=='needsOpponent'
        state=actor.evaluate('[qa.me.activeSlot,qa.me.pulseSequence,qa.me.longAmmo?.loaded??null]')
        assert state==peer.evaluate('[qa.peer.activeSlot,qa.peer.pulseSequence,qa.peer.longAmmo?.loaded??null]')
        assert state==[slot,seq+int(slot<35),loaded-1 if slot<35 else None]
        assert actor.evaluate("trusted.slice(-3)")==['loadout-toggle',str(slot),'use-device']
        assert not errors and actor.evaluate('scrollY')==scroll
        print(team,slot,name,loaded,state,flush=True)
        rows.append(dict(slot=slot,team=team,name=name,loaded=loaded,observed=state,
                         viewport=[width,height],picture=frame.name,digest=digest(frame)))
    assert actor.evaluate('trusted.length')==63
    for p in pages:
        p.context.close()
    return rows


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('game',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--receipt',type=Path,required=True)
    args=parser.parse_args()
    game,out=args.game.resolve(),args.out.resolve()
    require(__debug__ and not out.is_relative_to(game),'Use assertions and a separate output folder')
    record=json.loads(args.receipt.read_bytes())
    assert digest(game/'SHA256SUMS')==record['inventorySha256']
    for line in (game/'SHA256SUMS').read_text('utf8').splitlines():
        expected,name=line.split('  ',1)
        assert (game/name).resolve().is_relative_to(game) and digest(game/name)==expected
    out.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory() as tmp,sync_playwright() as pw:
        work=Path(tmp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
            rows=[]
            for index in (0,1):
                rows.extend(exercise(browser,f'http://127.0.0.1:{server.port}',out,index))
            assert len({(r['team'],r['slot']) for r in rows})==42
            data=dict(commit=record['commit'],archiveSha256=record['sha256'],chrome=browser.version,rows=rows)
    (out/'results.json').write_bytes((json.dumps(data,indent=2)+'\n').encode())


if __name__=='__main__':
    main()
