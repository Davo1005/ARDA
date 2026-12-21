"""Compare the public Parallax walk across the Daypost camera change."""
from argparse import ArgumentParser
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
from urllib.request import urlopen
import json

from PIL import Image
from playwright.sync_api import expect, sync_playwright

from platform_tour_check import OBSERVE
from sunletter_tour_check import check

ROOT = Path(__file__).resolve().parents[1]/'verification/arda-worlds/daypost'
STAGES = ('before','after')


def read(path):
    return json.loads(path.read_bytes())


def save(path, data):
    path.write_bytes((json.dumps(data,indent=2,ensure_ascii=False)+'\n').encode())


def compare(prior, current, changed):
    """Allow only first entries, a successful return and the repeat entry to widen."""
    a, b = deepcopy(prior), deepcopy(current)
    delta = []
    for index, (old, new) in enumerate(zip(a['visits'],b['visits'],strict=True)):
        left, right = old['camera'], new['camera']
        assert abs(left['yaw']-right['yaw'])<1e-10
        left['yaw'] = right['yaw']
        if changed and old['step'] in ('letter','clear') and left['zoom']:
            delta.append(dict(index=index,stop=new['step']))
            assert left['crouch'] and not right['crouch'] and not right['zoom']
            left.update(crouch=False,zoom=False)
        assert old==new, (index,old,new)
    assert a==b and not b['errors']
    assert len(b['visits'])==56
    assert [x['stop'] for x in delta]==(['letter','clear','letter'] if changed else [])
    return delta


def seal(work):
    folder = ROOT/'photos'
    folder.mkdir(exist_ok=True,parents=True)
    data = dict(builds={},photoPairs={},framing=[])
    for tag in STAGES:
        directory = work/('story-'+tag)
        runs = read(directory/'sunletter.json')
        data['builds'][tag] = dict(runs=runs)
        assert [r['width'] for r in runs]==[1120,320]
        for run in runs:
            for row in run['visits']:
                if 'file' not in row:
                    continue
                name = row['file']
                with Image.open(directory/name) as image:
                    assert image.size==(run['width'],run['height'])
                raw = (directory/name).read_bytes()
                data['photoPairs'].setdefault(name,{})[tag] = sha256(raw).hexdigest()
                (folder/(tag+'-'+name)).write_bytes(raw)
    for old,new in zip(*(data['builds'][t]['runs'] for t in STAGES), strict=True):
        data['framing'].append(compare(old,new,True))
    save(ROOT/'tour.json',data)


def verify():
    data = read(ROOT/'tour.json')
    assert len(data['photoPairs'])==62
    for name, hashes in data['photoPairs'].items():
        for tag in STAGES:
            assert sha256((ROOT/'photos'/(tag+'-'+name)).read_bytes()).hexdigest()==hashes[tag]
    runs = [data['builds'][tag]['runs'] for tag in STAGES]
    assert [compare(old,new,True) for old,new in zip(*runs,strict=True)]==data['framing']
    for run in runs[1]:
        names = {row['step'] for row in run['visits']}
        assert {f'aim{i}' for i in range(1,13)} <= names
        assert {f'miss{i}' for i in range(2,13)} <= names and 'miss1' not in names
    print('112 paired states, six wider visits, 62 photo pairs')


def branches(browser,url,touch):
    """Exercise every Check radio path and the saved zoom on leaving the overview."""
    w,h = (320,568) if touch else (1120,790)
    page = browser.new_page(viewport=dict(width=w,height=h),is_mobile=touch,has_touch=touch,
                            reduced_motion='reduce')
    errors, visits = [], []
    page.on('pageerror', lambda error:errors.append(str(error)))
    page.goto(url.rstrip('/')+'/?world=observatory',wait_until='domcontentloaded')
    page.locator('#arda-intro-skip').click()
    page.evaluate(OBSERVE)
    expect(page.locator('#inspect-lobby')).to_have_attribute('data-world-key','observatory',timeout=18000)

    def hit(name):
        button = page.locator('#inspect-'+name)
        if touch:
            button.tap()
        else:
            button.press('Enter')

    def zoom(on):
        hit('magnify')
        page.wait_for_function('on=>visit.zoom===on',arg=on)

    def stop(label,stage,on,other=False):
        key = 'story-other' if other else 'story'
        expect(page.locator('#inspect-'+key)).to_have_text(label)
        hit(key)
        expect(page.locator('#inspect-sun')).to_have_attribute('data-stage',stage)
        page.wait_for_function('on=>visit.zoom===on',arg=on)
        if stage in ('letter','clear'):
            page.wait_for_function('!visit.crouch && !visit.zoom && Math.abs(visit.x-8.018)<1e-5')
        visits.append([label,stage,on])

    hit('lobby')
    page.wait_for_function("window.arena?.world==='observatory' && window.visit?.zoom===false")
    origin = page.evaluate('visit')
    stop('Send a letter','letter',False)
    stop('Follow trail','lane',True)
    zoom(False)
    stop('Check radio','letter',False,True)
    stop('Follow trail','lane',False)
    stop('Check radio','letter',False,True)
    zoom(True)
    stop('Follow trail','lane',True)
    for via_chart, restart in ((False,True),(True,True),(True,False)):
        stop('Find mirrors','wax',True)
        stop('Centre','sweep',True)
        if via_chart:
            stop('Read dial','chart',True)
        if not restart:
            break
        stop('Check radio','letter',False,True)
        stop('Follow trail','lane',True)
    stop('Fit mirror','aim',True)
    for _ in range(3):
        stop('Turn +1','aim',True)
    stop('Send','sent',True,True)
    stop('Check radio','clear',False)
    stop('New letter','letter',False)
    stop('Follow trail','lane',True)
    hit('frontline')
    page.wait_for_function("""p=>Object.keys(p).every(k=>k==='yaw' ?
        Math.abs(p[k]-visit[k])<1e-10 : visit[k]===p[k])""",arg=origin)
    assert not errors
    page.close()
    return visits


def live(url,folder,touch):
    folder.mkdir(exist_ok=True,parents=True)
    reference = read(ROOT/'tour.json')['builds']['after']['runs'][int(touch)]
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        visits = branches(browser,url,touch)
        run = check(browser,url,folder,touch,radio_overview=True)
    compare(reference,run,False)
    digest = sha256(urlopen(url.rstrip('/')+'/frontline-tour.js',timeout=8).read()).hexdigest()
    return dict(input='touch' if touch else 'keyboard',browserErrors=run['errors'],branches=visits,
                visits=len(run['visits']),sameAsPreview=True,restored=True,script=digest)


if __name__=='__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('seal','verify','branches'))
    parser.add_argument('--work',type=Path)
    parser.add_argument('--url')
    args = parser.parse_args()
    if args.action=='branches':
        with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
            for touch in (False,True):
                print(touch,len(branches(browser,args.url,touch)))
    else:
        if args.action=='seal':
            seal(args.work)
        verify()
