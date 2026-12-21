"""Verify opening the picker, selecting and using 21 items in two real desktop rooms."""
from argparse import ArgumentParser
from base64 import b64decode
import json
from pathlib import Path
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0,str(Path(__file__).resolve().parent))
from relaykeys_number import SLOTS
from roundtrip_series import TEAMS,digest,focus,join,save,setup

VIEW="""team=>{
    const p=audit.state.players.find(p=>p.team===team&&!p.isBot);
    return [p.activeSlot,p.equipSequence,p.pulseSequence,p.longAmmo?.loaded??null];
}"""
PICKED="""slot=>audit.me.activeSlot===slot&&audit.me.weaponReady&&
    document.activeElement===document.getElementById('arena-view')&&
    document.getElementById('loadout').dataset.open==='false'&&
    document.getElementById('released').hidden"""


def inspect(actor,peer,out):
    focus(actor)
    team=actor.evaluate('audit.me.team')
    actor.locator('#round-start').wait_for(state='hidden')
    canvas=actor.locator('#arena-view')
    rows=[]
    for slot in range(18,39):
        actor.locator('#loadout-toggle').click()
        actor.wait_for_function("document.getElementById('loadout-options').contains(document.activeElement)")
        actor.evaluate('audit.sent=[]')
        if slot in SLOTS:
            command=str(1+SLOTS.index(slot))
            actor.keyboard.press(command)
        else:
            command='wheel'
            box=canvas.bounding_box()
            actor.mouse.move(box['x']+.9*box['width'],box['y']+.6*box['height'])
            actor.mouse.wheel(0,120)
        actor.wait_for_function(PICKED,arg=slot)
        peer.wait_for_function('([t,s])=>audit.state.players.some(p=>p.team===t&&p.activeSlot===s)',arg=[team,slot])
        actor.wait_for_timeout(340)
        start=actor.evaluate(VIEW,team)
        assert start==peer.evaluate(VIEW,team)
        title=actor.locator('.loadout-current span').inner_text()
        frame=out/f'{team}-{slot}.webp'
        # Read only the game canvas. The DOM overlay also contains the private room code.
        frame.write_bytes(b64decode(canvas.evaluate("c=>c.toDataURL('image/webp',.96).split(',')[1]")))
        assert frame.read_bytes()[8:12]==b'WEBP'
        if slot<35:
            actor.keyboard.press('Space')
            for page in (actor,peer):
                page.wait_for_function('([t,n])=>audit.state.players.some(p=>p.team===t&&p.pulseSequence===n)',
                                       arg=[team,start[2]+1])
            actor.wait_for_function(PICKED,arg=slot)
        state=actor.evaluate(VIEW,team)
        observer=peer.evaluate(VIEW,team)
        assert state==observer
        commands=actor.evaluate('audit.sent.map(c=>c.slice(1,3))')
        rows.append(dict(slot=slot,team=team,name=title,key=command,commands=commands,
                         start=start,actor=state,observer=observer,picture=frame.name,sha256=digest(frame)))
        print(team,slot,title,state,flush=True)
    return rows


def verify(data,out):
    assert data['loopbackOnly'] and data['world']=='depot'
    assert [(r['team'],r['slot']) for r in data['rows']]==[(t,s) for t in TEAMS for s in range(18,39)]
    for r in data['rows']:
        s=r['slot']
        assert r['key']==(str(1+SLOTS.index(s)) if s in SLOTS else 'wheel')
        assert r['commands']==[['equip',s]]+([['pulse',None]] if s<35 else [])
        ammo=r['start'][3]
        assert (ammo is not None and ammo>0 if s<35 else ammo is None)
        assert r['start']==[s,s-17,min(s-18,17),ammo]
        assert r['actor']==r['observer']==[s,s-17,min(s-17,17),ammo-1 if s<35 else None]
        assert r['picture']==f"{r['team']}-{s}.webp"
        assert digest(out/r['picture'])==r['sha256']
    return dict(selections=len(data['rows']),shots=34,rooms=2)


def run(game,receipt,out):
    from playwright.sync_api import sync_playwright
    from verify_web_package import environment,local_game,hashes
    inventory=game/'SHA256SUMS'
    assert digest(inventory)==receipt['inventorySha256']
    assert hashes(game)==dict({s[66:]:s[:64] for s in inventory.read_text('utf8').splitlines()},
                              SHA256SUMS=receipt['inventorySha256'])
    out.mkdir(exist_ok=False,parents=True)
    rows=[]
    errors=[]
    with TemporaryDirectory() as tmp,sync_playwright() as pw:
        work=Path(tmp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(channel='chrome') as browser:
            for seat in (0,1):
                tabs=setup(browser,f'http://127.0.0.1:{server.port}',errors)
                join(tabs,'casual','RK-'+token_hex(4).upper())
                for p in tabs:
                    assert p.evaluate('audit.state.mapRevision')==receipt['worlds']['depot']
                rows+=inspect(tabs[seat],tabs[1-seat],out)
                for p in tabs:
                    p.close()
                assert not errors
            return dict(commit=receipt['commit'],archiveSha256=receipt['sha256'],serverSha256=receipt['serverSha256'],
                        loopbackOnly=True,world='depot',worldRevision=receipt['worlds']['depot'],
                        chrome=browser.version,rows=rows)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for arg in ('game','receipt','out'):
        parser.add_argument(arg,type=Path)
    args=parser.parse_args()
    if not __debug__ or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and use an unused output directory.')
    report=run(args.game.resolve(),json.loads(args.receipt.read_bytes()),args.out.resolve())
    print(verify(report,args.out))
    save(args.out/'summary.json',report)
