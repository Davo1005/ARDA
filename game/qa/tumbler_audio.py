"""Verify real saved sound choices in two tabs, through a two-player return in Yerevan."""
from argparse import ArgumentParser
import json
from pathlib import Path
from secrets import token_hex
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright
from frontline_load_check import register
from lastseat_browser import DEFAULT, SETTINGS, ACTIVATION, IDENTITY, WATCH, digest
from safestop_audio import READ, settings, skip, volume, walk
from verify_web_package import environment, local_game, require


def exercise(browser,url,out,reference):
    errors=[]
    room='TA-'+token_hex(4)
    players=[]
    reports=[]
    identities=[]
    profiles=[[40,False,True,False],[70,False,False,True]]
    for i,alias in enumerate(['Mallow','Fern']):
        page=browser.new_context(viewport=dict(width=1200,height=780)).new_page()
        page.set_default_timeout(12000)
        page.on('pageerror',lambda e:errors.append(str(e)))
        register(page,url)
        page.add_init_script('('+WATCH+')()')
        other=page.context.new_page()
        for p in [page,other]:
            p.goto(url+'/?world=yerevan',wait_until='domcontentloaded')
            skip(p)
            p.locator('[data-pane="settings"]').click()
            assert p.evaluate(SETTINGS)==DEFAULT
        # One tab changes mute and ambience. In the other, adjust only
        # volume and footsteps. Both preferences must survive a reload.
        other.locator('#lobby-mute').check()
        other.locator('#sector-bed').check()
        page.wait_for_timeout(220)
        received=page.evaluate(SETTINGS)
        volume(page,'#lobby-volume',profiles[i][0])
        page.locator('#sector-steps').check()
        page.wait_for_timeout(220)
        peer=other.evaluate(SETTINGS)
        other.close()
        page.reload(wait_until='domcontentloaded')
        skip(page)
        page.locator('[data-pane="settings"]').click()
        saved=page.evaluate(SETTINGS)
        print(alias,received,peer,saved,flush=True)
        assert received==(DEFAULT if reference else [65,True,True,False])
        assert saved==[profiles[i][0],not reference,not reference,True]
        assert peer==([65,True,True,False] if reference else saved)
        photo=out/f'profile-{i}.png'
        page.locator('#panorama-settings').screenshot(path=photo)
        report=dict(received=received,peer=peer,saved=saved,images={photo.name:digest(photo)},states={})
        settings(page,*profiles[i][2:],gain=profiles[i][0])
        page.evaluate(ACTIVATION)
        page.locator('[data-pane="play"]').click()
        page.locator('#player-name').fill(alias)
        page.locator('#team-size').select_option('1')
        page.locator('#room-code').fill(room)
        page.locator('#join').click()
        if not i:
            page.locator('#inspect-waiting').wait_for(state='visible')
        players.append(page)
        reports.append(report)

    def check(step):
        for i,p in enumerate(players):
            p.wait_for_function("window.state?.phase==='playing' && state.activeCount===2 && mine && rival")
            p.wait_for_function("qaAudio?.context?.state==='running' && qaAudio.longEmitterCues")
            assert p.evaluate('state.roomConfig.world')=='yerevan'
            identity=p.evaluate(IDENTITY)
            if step=='start':
                identities.append(identity)
                reports[i]['team']=identity[3]
            assert identities[i]==identity
            p.bring_to_front()
            p.wait_for_function('qaAudio.environment.nodes.length>0')
            r=p.evaluate(READ)
            print(step,identity[3],r['actual'],r['gain'],r['bedSources'],flush=True)
            assert r['actual']==r['ui']==profiles[i] and r['manual']==profiles[i][:2]
            assert r['bedSources']==(0 if i else 3) and r['gain']==profiles[i][0]
            reports[i]['states'][step]=[r['actual'],r['gain'],r['bedSources']]
    check('start')
    for i,p in enumerate(players):
        p.bring_to_front()
        walk(p,bool(i))
        p.evaluate('ws.close()')
        p.locator('#reconnect-game').wait_for(state='visible')
        p.wait_for_function('qaAudio.environment.nodes.length===0')
        players[1-i].wait_for_function('state.heldCount===1')
        p.reload(wait_until='domcontentloaded')
        skip(p)
        p.locator('#reconnect-game').wait_for(state='visible')
        assert p.evaluate(SETTINGS)==profiles[i]
        p.evaluate(ACTIVATION)
        p.locator('#reconnect-game').click()
        check('return-'+str(i))
    for i,p in enumerate(players):
        p.bring_to_front()
        walk(p,bool(i))
        record=reports[i]
        record['sameSeats']=True
        record['steps']=p.evaluate('qaAudio.environment.stride>0')
        assert record['steps']==bool(i)
        photo=out/(record['team']+'-return.png')
        p.screenshot(path=photo,mask=[p.locator('#room-display')],mask_color='#18212b')
        record['images'][photo.name]=digest(photo)
        # The second tab changes only mute during live play. The main
        # tab must obey it and restore the same mix when unmuted.
        other=p.context.new_page()
        other.goto(url+'/?world=yerevan',wait_until='domcontentloaded')
        skip(other)
        other.locator('[data-pane="settings"]').click()
        live=[]
        for muted in (True,False):
            other.locator('#lobby-mute').set_checked(muted)
            p.bring_to_front()
            p.wait_for_timeout(300)
            mix=p.evaluate(READ)
            print('Live',record['team'],muted,mix['actual'],mix['gain'],mix['nodes'],flush=True)
            expected=profiles[i].copy()
            expected[1]=muted and not reference
            assert mix['actual']==mix['ui']==expected and mix['manual']==expected[:2]
            assert mix['gain']==(0 if expected[1] else expected[0])
            assert (mix['nodes']==0)==expected[1]
            live.append([mix['actual'],mix['gain'],mix['bedSources'],mix['nodes']>0])
        record['live']=live
        other.close()
    assert not errors,errors
    for p in players:p.context.close()
    return reports


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('game',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--receipt',type=Path,required=True)
    parser.add_argument('--reference',action='store_true')
    args=parser.parse_args()
    game,out=args.game.resolve(),args.out.resolve()
    require(__debug__ and not out.is_relative_to(game),'Use assertions and a separate output folder')
    receipt=json.loads(args.receipt.read_bytes())
    assert digest(game/'SHA256SUMS')==receipt['inventorySha256']
    for line in (game/'SHA256SUMS').read_text('utf8').splitlines():
        stamp,name=line.split('  ',1)
        assert (game/name).resolve().is_relative_to(game) and digest(game/name)==stamp
    out.mkdir(exist_ok=False,parents=True)
    with TemporaryDirectory() as tmp,sync_playwright() as pw:
        work=Path(tmp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
            rows=exercise(browser,f'http://127.0.0.1:{server.port}',out,args.reference)
            result=dict(commit=receipt['commit'],archiveSha256=receipt['sha256'],chrome=browser.version,
                        reference=args.reference,world='yerevan',rows=rows,sound=DEFAULT)
    (out/'summary.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())


if __name__=='__main__':
    main()
