"""Two fresh browser profiles on an isolated local test server with loopback mail."""
import argparse
import json
from pathlib import Path
import secrets
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright, expect

from frontline_load_check import register


OBSERVE = """() => {
    window.track=[];
    window.WebSocket=class extends WebSocket {
        constructor(...args) {
            super(...args);
            this.addEventListener('message',event=>{
                const packet=JSON.parse(event.data);
                if(packet.type==='welcome') window.seat=packet.id;
                if(packet.type!=='state'||packet.phase!=='playing') return;
                window.teamSize=packet.roomConfig.teamSize;
                window.me=packet.players.find(p=>p.id===window.seat);
                window.other=packet.players.find(p=>p.id!==window.seat);
                if(window.me) track.push([me.grounded,me.landingSequence,me.y]);
            });
        }
    };
}"""


def wait(page, condition):
    page.wait_for_function("() => window.me && window.other && ("+condition+")", timeout=8500)


def run(browser,url,folder):
    room='STRIDE-'+secrets.token_hex(4)
    pages=[browser.new_page(viewport={'width':1120,'height':750}) for _ in range(2)]
    errors=[]
    for page,alias in zip(pages,('Gold','Silver')):
        page.on("pageerror",lambda error:errors.append(str(error)))
        page.add_init_script("("+OBSERVE+")()")
        register(page,url)
        page.goto(url+'/?world=tokyo',wait_until='domcontentloaded')
        if page.locator('#arda-intro-skip').is_visible():
            page.locator('#arda-intro-skip').click()
        expect(page.locator('#world')).to_have_value('tokyo')
        page.locator('#player-name').fill(alias)
        # The invitation hides the guest's setup controls after the room lookup.
        if page==pages[0]:
            page.locator('#team-size').select_option("1")
        page.locator('#room-code').fill(room)
        if page==pages[1]:
            expect(page.locator('#arda-room-settings')).to_be_hidden()
        page.locator('#join').click()
        if page==pages[0]:
            expect(page.locator('#inspect-waiting')).to_be_visible()
    peer,page=pages
    wait(page,'me.activeSlot===19 && me.team!==other.team')
    wait(peer,'me.id!==other.id')
    assert all(tab.evaluate('teamSize===1') for tab in pages)
    page.bring_to_front()
    canvas=page.locator('#arena-view')
    expect(canvas).to_be_visible()
    if page.locator('#resume').is_visible():
        page.locator('#resume').click()
    canvas.focus()
    keys=page.keyboard
    results={}
    def both(expr):
        wait(page,expr)
        wait(peer,expr.replace('me.', 'other.'))
    def record(label):
        results[label]=page.evaluate("""() => {
            const {team,activeSlot,sprinting,crouching,grounded,landingSequence,moveScale,longAmmo}=me;
            return {team,activeSlot,sprinting,crouching,grounded,landingSequence,moveScale,
                loaded:longAmmo?.loaded,reserve:longAmmo?.reserve,reloading:longAmmo?.reloading};
        }""")
        print(label,results[label],flush=True)
    both('me.grounded && me.longAmmo.loaded===me.longAmmo.capacity')
    record('start')
    keys.down('Shift')
    keys.down('w')
    keys.press('k')
    both('me.sprinting && me.activeSlot===35 && me.moveScale===1.18')
    record('sprintKnife')
    keys.down('c')
    both('me.crouching && !me.sprinting')
    record('crouchWins')
    keys.up('c')
    keys.up('w')
    keys.up('Shift')
    both('!me.sprinting && !me.crouching')
    keys.press('1')
    both('me.activeSlot===19')
    keys.down('Control')
    both('me.crouching')
    page.wait_for_timeout(190)
    canvas.screenshot(path=folder/'crouch.png')
    before=page.evaluate("me.landingSequence")
    keys.press('j')
    both('me.crouching && !me.grounded')
    record('jump')
    keys.press('j')
    keys.up('Control')
    both('me.grounded && !me.crouching && me.landingSequence==='+str(before+1))
    record('touchdown')
    keys.press('Space')
    both('me.longAmmo.loaded===me.longAmmo.capacity-1')
    keys.down('Shift')
    keys.press('r')
    both('me.longAmmo.reloading')
    record('reload')
    keys.press('k')
    both('me.activeSlot===35')
    keys.up('Shift')
    keys.press('1')
    both('me.activeSlot===19 && !me.longAmmo.reloading && me.longAmmo.loaded===me.longAmmo.capacity-1')
    record('cancelled')
    keys.press('r')
    both('me.longAmmo.reloading')
    page.wait_for_timeout(420)
    canvas.screenshot(path=folder/'reload.png')
    both('!me.longAmmo.reloading && me.longAmmo.loaded===me.longAmmo.capacity')
    record('loaded')
    assert results['start']['reserve']==results['loaded']['reserve']+1
    keys.down('Shift')
    keys.down('w')
    both('me.sprinting')
    keys.press('Escape')
    both('!me.sprinting && !me.crouching')
    keys.up('w')
    keys.up('Shift')
    expect(page.locator('#resume')).to_be_visible()
    record('release')
    assert page.evaluate('me.landingSequence')==before+1
    for tab in pages:
        tab.close()
    assert not errors,errors
    return results


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('url')
    p.add_argument('out',type=Path)
    args=p.parse_args()
    if urlsplit(args.url).hostname!='127.0.0.1':
        p.error('Use a disposable loopback instance with an empty test data directory.')
    args.out.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        evidence=run(browser,args.url.rstrip('/'),args.out)
    (args.out/'match.json').write_bytes((json.dumps(evidence,indent=2)+'\n').encode())
