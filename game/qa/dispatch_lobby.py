"""Compare fresh lobby visits from two trusted archives without retaining account state."""
from argparse import ArgumentParser
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright, expect
from dispatch_stage import reopen
from trigger_upgrade import extract
from verify_web_package import environment, local_game, sha


def visit(browser, folder, result, portable):
    with TemporaryDirectory() as temp:
        work=Path(temp).resolve()
        game=work/'extracted'
        if portable:
            report,_=extract(folder.resolve()/'verification.json',game)
            assert report['checkpoint']=='safestop'
        else:
            report,_=reopen(folder.resolve(),work)
        errors=[]
        with local_game(work,game,environment(work)) as connection:
            url=f'http://127.0.0.1:{connection.port}/?world=yerevan'
            trials=[]
            for width,height in [(1440,990),(390,844)]:
                page=browser.new_page(viewport={'width':width,'height':height})
                page.on('pageerror',lambda _:errors.append(True))
                videos=[]
                page.on('request',lambda r:videos.append(True) if 'trailer' in r.url.lower() else None)
                page.goto(url,wait_until='domcontentloaded')
                pick=page.locator
                if portable:
                    pick('#arda-intro-skip').click()
                    expect(pick('#arda-intro-replay')).to_be_visible()
                    assert videos
                else:
                    assert not videos and pick('#arda-intro,#arda-intro-replay').count()==0
                expect(pick('#world')).to_have_value('yerevan')
                expect(pick('#lobby-register')).to_be_visible()
                expect(pick('#lobby-signin')).to_be_visible()
                pick('#player-name').fill('Copper')
                pick('#lobby-account').scroll_into_view_if_needed()
                page.mouse.move(1,1)
                page.wait_for_timeout(300)
                label=('portable' if portable else 'server')+'-'+str(width)
                image=page.screenshot(path=result/(label+'.jpg'),type='jpeg',quality=87)
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
                page.reload(wait_until='domcontentloaded')
                assert not pick('#arda-intro').is_visible()
                expect(pick('#lobby-register')).to_be_visible()
                if not portable:
                    assert not videos
                assert not errors
                trials.append(dict(width=width,height=height,hasOpening=portable,photo=label+'.jpg',
                                   sha256=sha(image),reload=True))
                page.close()
        return dict(archive=report['sha256'],trials=trials)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for name in ('portable','server','output'):
        parser.add_argument(name,type=Path)
    args=parser.parse_args()
    if not __debug__:
        parser.error('Enable assertions')
    args.output.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        result=dict(portable=visit(browser,args.portable,args.output,True),
                    server=visit(browser,args.server,args.output,False))
    (args.output/'lobby.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
    print('Verified both lobbies, reload and 390/1440 widths.')
