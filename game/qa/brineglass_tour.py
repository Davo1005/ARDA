"""Replay Breakwater's five timers, two pilot routes and wide pump views."""
from argparse import ArgumentParser
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import json

from PIL import Image
from playwright.sync_api import expect, sync_playwright
from platform_tour_check import OBSERVE
from sounding_tour_check import check as pennant
from watchglass_tour_check import check as timers
from tuglight_tour import compare as compare_flags

ROOT = Path(__file__).resolve().parents[1]/'verification/arda-worlds/brineglass/story'


def read(path):
    return json.loads(path.read_bytes())


def write(path,data):
    path.write_bytes((json.dumps(data,indent=2,ensure_ascii=False)+'\n').encode())


def wide(browser,url,folder,touch):
    w,h = (320,568) if touch else (1120,790)
    page = browser.new_page(viewport=dict(width=w,height=h),is_mobile=touch,has_touch=touch)
    errors, stops = [], []
    page.on('pageerror',lambda error:errors.append(str(error)))
    page.goto(url.rstrip('/')+'/?world=harbor',wait_until='domcontentloaded')
    page.locator('#arda-intro-skip').click()
    page.evaluate(OBSERVE)
    expect(page.locator('#inspect-lobby')).to_have_attribute('data-world-key','harbor',timeout=18000)

    def press(key,label=None):
        button=page.locator('#inspect-'+key)
        if label:
            expect(button).to_have_text(label)
        if touch:
            button.tap()
        else:
            button.press('Enter')

    def capture(name):
        page.wait_for_function('!visit.zoom && !visit.crouch && Math.abs(visit.x+3.529)<1e-5')
        file=f'wide-{w}-{name}.jpg'
        stops.append(dict(file=file,camera=page.evaluate('visit')))
        page.screenshot(path=folder/file,quality=92)

    press('lobby')
    page.wait_for_function("window.arena?.world==='harbor' && window.visit?.zoom===false")
    origin=page.evaluate('visit')
    press('story','Follow the sand')
    page.wait_for_function('visit.zoom && visit.crouch')
    press('magnify')
    capture('tug')
    press('story-other','Signal tug')
    press('story-other','Fish')
    press('story','Tug glass')
    capture('pump')
    press('story','Raise flag')
    press('story','Lower flag')
    expect(page.locator('#inspect-arrival-text')).to_contain_text('Flag stowed')
    press('frontline')
    page.wait_for_function("""p => Object.keys(p).every(k =>
      k === 'yaw' ? Math.abs(p[k]-visit[k]) < 1e-10 : p[k] === visit[k])""",arg=origin)
    page.close()
    assert not errors
    return stops


def record(url,folder,touches):
    folder.mkdir(exist_ok=True,parents=True)
    results=[]
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for touch in touches:
            row=dict(wide=wide(browser,url,folder,touch),sand=timers(browser,url,folder,touch),
                     flag=pennant(browser,url,folder,touch))
            results.append(row)
            print(url,touch,len(row['flag']['visits']),flush=True)
    return results


def compare(first,second):
    a,b=deepcopy(first),deepcopy(second)
    result=compare_flags(a.pop('flag'),b.pop('flag'))
    assert a['sand']['restoredAt']==[1,5] and not a['sand']['errors']
    assert len(a['sand']['stops'])==5 and len(a['wide'])==2
    def poses(run):
        return [run['sand']['origin']]+[r['camera'] for r in run['sand']['stops']+run['wide']]
    for left,right in zip(poses(a),poses(b),strict=True):
        assert abs(left['yaw']-right['yaw'])<1e-10
        left['yaw']=right['yaw']
    assert a==b
    return result


def seal(work):
    ROOT.mkdir(exist_ok=True,parents=True)
    builds, photos={},{}
    for tag in ('before','after'):
        folder=work/('story-'+tag)
        builds[tag]=runs=read(folder/'records.json')
        assert [run['flag']['width'] for run in runs]==[1120,320]
        for run in runs:
            for row in run['sand']['stops']+run['wide']+run['flag']['visits']:
                if 'file' not in row:
                    continue
                name=row['file']
                with Image.open(folder/name) as im:
                    assert im.size==(run['flag']['width'],run['flag']['height'])
                raw=(folder/name).read_bytes()
                photos.setdefault(name,{})[tag]=sha256(raw).hexdigest()
                (ROOT/(tag+'-'+name)).write_bytes(raw)
    matches=[compare(a,b) for a,b in zip(builds['before'],builds['after'],strict=True)]
    write(ROOT/'tour.json',dict(builds=builds,photos=photos,matches=matches))


def verify():
    data=read(ROOT/'tour.json')
    assert len(data['photos'])==28
    for name,pair in data['photos'].items():
        for tag in ('before','after'):
            assert sha256((ROOT/(tag+'-'+name)).read_bytes()).hexdigest()==pair[tag]
    assert data['matches']==[compare(a,b) for a,b in zip(*data['builds'].values(),strict=True)]
    print('Verified 10 timer stops, 38 flag choices, four wide views and 28 photo pairs.')


def live(url,touch,folder):
    run,=record(url,folder,[touch])
    ref=read(ROOT/'tour.json')['builds']['after'][int(touch)]
    result=compare(ref,run)
    return dict(result,timers=5,wide=2,browserErrors=[],sameAsPreview=True,restored=True)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('action',help='URL for a recording, seal or verify')
    ap.add_argument('folder',type=Path,nargs='?')
    args=ap.parse_args()
    if args.action=='seal':
        seal(args.folder)
        verify()
    elif args.action=='verify':
        verify()
    else:
        runs=record(args.action,args.folder,[False,True])
        write(args.folder/'records.json',runs)
