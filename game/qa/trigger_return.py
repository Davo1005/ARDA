"""Reload the local client during a held burst and during reload in a disposable 1v1 room."""
from argparse import ArgumentParser
import json
from pathlib import Path

from playwright.sync_api import sync_playwright, expect

from frontline_load_check import local_build
from trigger_room import connect


def check(browser,url):
    errors=[]
    shooter,peer=connect(browser,url,0,errors)
    def both(test):
        for page in (shooter,peer):
            page.wait_for_function('()=>window.current && ('+test+')',timeout=9000)

    def resume():
        shooter.bring_to_front()
        if shooter.locator('#resume').is_visible():
            shooter.locator('#resume').click()
        shooter.locator('#arena-view').focus()

    def snapshot():
        return shooter.evaluate("""() => {
            const {team,pulseSequence,activeSlot,sprinting,crouching,mag}=current;
            const {loaded,reserve,reloading}=mag;
            return {team,pulseSequence,activeSlot,sprinting,crouching,loaded,reserve,reloading};
        }""")

    def reconnect(in_flight=False):
        shooter.reload(wait_until='domcontentloaded')
        if in_flight:
            shooter.keyboard.up('Space')
        if shooter.locator('#arda-intro-skip').is_visible():
            shooter.locator('#arda-intro-skip').click()
        expect(shooter.locator('#reconnect-game')).to_be_visible()
        shooter.locator('#reconnect-game').click()
        both('current.activeSlot===19 && current.weaponReady && !current.mag.reloading')
        resume()

    both('current.activeSlot===19 && current.mag.loaded===12')
    resume()
    initial=snapshot()
    shooter.keyboard.down('Space')
    both('current.pulseSequence>=2')
    reconnect(True)
    recovered=snapshot()
    shooter.wait_for_timeout(800)
    assert snapshot()==recovered
    assert recovered['team']==initial['team'] and recovered['pulseSequence']>=2
    assert recovered['loaded']==12-recovered['pulseSequence'] and recovered['reserve']==24
    shooter.keyboard.press('r')
    both('current.mag.reloading')
    reconnect()
    shooter.wait_for_timeout(1300)
    assert snapshot()==recovered
    shooter.keyboard.press('r')
    both('current.mag.reloading')
    both('current.mag.loaded===12 && !current.mag.reloading')
    end=snapshot()
    assert end['pulseSequence']==recovered['pulseSequence']
    assert end['reserve']==24-recovered['pulseSequence']
    both('current.mag.reserve==='+str(end['reserve']))
    assert not errors,errors
    for page in (shooter,peer):
        page.close()
    return dict(start=initial,afterBurst=recovered,afterInterruptedReload=recovered,afterReload=end)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('package',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    with local_build(args.package) as url,sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        report=check(browser,url)
        print(report)
        args.output.write_bytes((json.dumps(report,indent=2)+'\n').encode())
