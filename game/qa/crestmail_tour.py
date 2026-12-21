"""Repeat Sunletter on two releases, with normal movement and reduced motion."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright, expect
from platform_tour_check import OBSERVE
from sunletter_tour_check import check

OUT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/crestmail/story'


def focus(browser,url,folder,touch):
    width,height=(320,568) if touch else (1120,790)
    errors=[]
    page=browser.new_page(viewport=dict(width=width,height=height),is_mobile=touch,has_touch=touch)
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(url.rstrip('/')+'/?world=observatory',wait_until='domcontentloaded')
    page.locator('#arda-intro-skip').click()
    page.evaluate(OBSERVE)
    expect(page.locator('#inspect-lobby')).to_have_attribute('data-world-key','observatory',timeout=18000)
    def press(selector):
        button=page.locator('#inspect-'+selector)
        if touch:
            button.tap()
        else:
            button.press('Enter')
    press('lobby')
    page.wait_for_function("window.arena?.world==='observatory' && window.visit?.zoom===false")
    expect(page.locator('#inspect-story')).to_have_text('Send a letter')
    press('story')
    page.wait_for_function("visit.zoom && visit.crouch && Math.abs(visit.x-8.018)<.001")
    press('magnify')
    page.wait_for_function("!visit.zoom && visit.y===0 && !visit.crouch")
    pose=page.evaluate('visit')
    assert abs(pose['x']-8.018)<1e-5 and abs(pose['z']+9.245)<1e-5
    page.screenshot(path=folder/f'sunletter-{width}-wide.jpg',quality=92)
    press('magnify')
    page.wait_for_function("visit.zoom && visit.crouch")
    press('frontline')
    page.wait_for_function("!visit.zoom && visit.y===0")
    assert not errors,errors
    page.close()
    return pose


def same_run(a,b):
    # Turning updates differ in the last bits of the horizontal angle.
    for u,v in zip(a['visits'],b['visits'],strict=True):
        assert abs(u['camera']['yaw']-v['camera']['yaw'])<1e-10
        u['camera']['yaw']=v['camera']['yaw']
    assert a==b


def record(url,folder,touches):
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for touch in touches:
            focus(browser,url,folder,touch)
        return [check(browser,url,folder,touch) for touch in touches]


def seal(work):
    OUT.mkdir(exist_ok=True,parents=True)
    result={'photos':{},'runs':[]}
    for tag in ('before','after'):
        folder=work/('story-'+tag)
        runs=json.loads((folder/'sunletter.json').read_bytes())
        if tag=='before':
            result['runs']=runs
        else:
            for trial,expected in zip(runs,result['runs'],strict=True):
                same_run(trial,expected)
        assert [r['width'] for r in runs]==[1120,320]
        for run in runs:
            steps=[s['step'] for s in run['visits']]
            assert len(steps)==56 and not run['errors']
            assert all('aim'+str(n) in steps for n in range(1,13))
            assert 'miss1' not in steps and all('miss'+str(n) in steps for n in range(2,13))
            assert steps.count('clear')==2 and steps[-3:]==['sent','clear','letter']
            for stop in [*run['visits'],{'file':f"sunletter-{run['width']}-wide.jpg"}]:
                if 'file' not in stop:
                    continue
                name=stop['file']
                with Image.open(folder/name) as im:
                    assert im.size==(run['width'],run['height'])
                raw=(folder/name).read_bytes()
                result['photos'].setdefault(name,{})[tag]=sha256(raw).hexdigest()
                (OUT/(tag+'-'+name)).write_bytes(raw)
    assert len(result['photos'])==64 and all(set(v)=={'before','after'} for v in result['photos'].values())
    (OUT/'tour.json').write_bytes((json.dumps(result,ensure_ascii=False,indent=2)+'\n').encode())
    print('112 matching Sunletter states and 64 photo pairs.')


def live(url,touch,folder):
    run,=record(url,folder,[touch])
    reference=json.loads((OUT/'tour.json').read_bytes())['runs'][int(touch)]
    same_run(run,reference)
    return dict(input='touch' if touch else 'keyboard',browserErrors=run['errors'],
                visits=len(run['visits']),sameAsPreview=True,restored=True)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('url',help='Use seal with the common parent of the two folders after both recordings')
    parser.add_argument('folder',type=Path)
    args=parser.parse_args()
    if args.url=='seal':
        seal(args.folder)
    else:
        runs=record(args.url,args.folder,[False,True])
        (args.folder/'sunletter.json').write_bytes((json.dumps(runs,indent=2,ensure_ascii=False)+'\n').encode())
