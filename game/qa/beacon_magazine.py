"""Check the last partial magazine, dry trigger and both HUDs on the installed game."""
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import beacon_input as harness


def trial(page,peer,team,out):
    page.bring_to_front()
    page.locator('#arena-view').focus()
    if page.locator('#resume').is_visible():
        page.locator('#resume').click()
    images={}
    observations=[]
    button=page.locator('#reload-device')
    def observe(tag,photo=False):
        read="""p=>[p.activeSlot,p.pulseSequence,p.longAmmo.loaded,p.longAmmo.reserve,
            p.longAmmo.reloadStartedSequence,p.longAmmo.reloadCompletedSequence,
            p.longAmmo.emptySequence,p.longAmmo.reloading]"""
        data=page.evaluate('('+read+')(mine)')
        assert data==peer.evaluate('('+read+')(rival)')
        observations.append(dict(tag=tag,state=data,peerMatched=True,hud=button.inner_text(),
                             disabled=button.get_attribute('aria-disabled'),
                             marked=button.get_attribute('data-empty') is not None))
        if photo:
            file=out/f'{team}-{tag}.png'
            page.screenshot(path=file,mask=[page.locator('#room-display')],mask_color='#18212b')
            images[file.name]=harness.digest(file)
    def both(test):
        page.wait_for_function(test.replace('actor','mine'),timeout=5000)
        peer.wait_for_function(test.replace('actor','rival'),timeout=5000)
    observe('start')
    for volley in range(1,37):
        page.wait_for_function('mine.weaponReady',timeout=3000)
        page.keyboard.press('Space')
        both(f'actor.pulseSequence==={volley}')
        observe(f'shot-{volley}',volley==27)
        if volley in (9,18,27):
            page.keyboard.press('r')
            both('actor.longAmmo.reloading')
            if volley==27:
                observe('loading',True)
            both(f'actor.longAmmo.reloadCompletedSequence==={volley//9}')
            observe(f'load-{volley}',volley==27)
    # A disabled reload and one fresh empty tap must keep the shot counter at 36.
    page.wait_for_timeout(350)
    page.keyboard.press('r')
    page.keyboard.press('Space')
    both('actor.longAmmo.emptySequence===1')
    page.wait_for_timeout(400)
    observe('dry',True)
    print(team,len(observations),observations[-1],flush=True)
    return dict(team=team,observations=observations,images=images)


def verify(report):
    assert report['sound']==harness.DEFAULT and report['world']==harness.WORLD
    assert sorted(r['team'] for r in report['rows'])==['amber','cyan']
    for row in report['rows']:
        assert row['sameSeats']
        assert set(row['images'])=={row['team']+'-'+k+'.png' for k in ('shot-27','loading','load-27','dry')}
        observations=iter(row['observations'])
        def check(tag,shots,reserve,reloads,loading=False,dry=False):
            item=next(observations)
            loaded=36-shots-reserve
            assert item['tag']==tag and item['peerMatched']
            assert item['state']==[19,shots,loaded,reserve,reloads+int(loading),reloads,int(dry),loading]
            assert item['marked']==(loaded==0)
            assert item['disabled']==('true' if loading or not reserve or loaded==12 else 'false')
            action='Reloading' if loading else 'Reload'
            assert item['hud'].startswith(f'{action} · {loaded}/12 +{reserve} · Auto')
        check('start',0,24,0)
        for volley in range(1,37):
            reloads=(volley-1)//9
            check(f'shot-{volley}',volley,[24,15,6,0][reloads],reloads)
            if volley==27:
                check('loading',27,6,2,loading=True)
            if volley in (9,18,27):
                check(f'load-{volley}',volley,[15,6,0][reloads],reloads+1)
        check('dry',36,0,3,dry=True)
        assert next(observations,None) is None


if __name__=='__main__':
    harness.main(trial,verify,__doc__)
