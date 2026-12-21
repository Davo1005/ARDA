"""Keep the Cerulean Lift controls and camera as a reference for the next parcel pass."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/quillmark/lift'
STEPS=('hook','half','top','half','hook','half','top','sent')
WIDTHS=(320,1120)
PIXELS="""async()=> {
    const c=document.querySelector('#inspect-view'), ctx=c.getContext('2d');
    const rgba=ctx.getImageData(0,0,c.width,c.height).data;
    const hash=await crypto.subtle.digest('SHA-256',rgba);
    const digest=Array.from(new Uint8Array(hash),n=>n.toString(16).padStart(2,'0')).join('');
    return {digest,width:c.width,height:c.height,
        load:getComputedStyle(document.querySelector('#inspect-haul .haul-load')).transform,
        grip:getComputedStyle(document.querySelector('#inspect-haul .haul-grip')).transform};
}"""


def capture(url,folder):
    from playwright.sync_api import expect,sync_playwright
    from platform_tour_check import OBSERVE
    import handline_tour_check as original
    folder.mkdir(exist_ok=True,parents=True)
    rows=[]
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        for w in WIDTHS:
            touch=w==320
            full=original.check(browser,url,folder,touch)
            assert not full['errors'] and len(full['visits'])==27
            page=browser.new_page(viewport=dict(width=w,height=full['height']),
                                  is_mobile=touch,has_touch=touch,reduced_motion='reduce')
            errors=[]
            page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto(url.rstrip('/')+'/?world=lisbon',wait_until='domcontentloaded')
            page.locator('#arda-intro-skip').click()
            page.evaluate(OBSERVE)
            def press(control,label=None):
                button=page.locator('#inspect-'+control)
                if label:
                    expect(button).to_have_text(label)
                button.tap() if touch else button.press('Enter')
                page.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
            press('lobby')
            page.wait_for_function("window.arena?.world==='lisbon' && window.visit?.zoom===false")
            rev=page.evaluate('arena.mapRevision')
            start=page.evaluate('visit')
            press('story','Carry supplies')
            press('story-other','Take stairs')
            press('story','Follow tiles')
            samples=[]
            for i,(step,label) in enumerate(zip(STEPS,['Hook sling','Pull rope','Pull rope','Lower',
                                                       'Lower','Pull rope','Pull rope','Hand over'],strict=True)):
                press('story-other' if label=='Lower' else 'story',label)
                stage=original.STOPS[step][-1]
                expect(page.locator('#inspect-haul')).to_have_attribute('data-stage',stage)
                row=page.evaluate(PIXELS)
                row.update(stage=stage,step=step,camera=page.evaluate('visit'))
                if i in (0,1,2,7):
                    file=f'{step}-{w}.jpg'
                    page.screenshot(path=folder/file,quality=94)
                    row.update(file=file,sha256=sha256((folder/file).read_bytes()).hexdigest())
                samples.append(row)
            press('frontline','Return to start')
            assert start==page.evaluate('visit') and not errors
            page.close()
            rows.append(dict(width=w,revision=rev,restored=True,fullVisits=len(full['visits']),samples=samples))
            print(w,[(s['stage'],s['load'],s['digest'][:7]) for s in samples],flush=True)
    (folder/'route.json').write_bytes((json.dumps(rows,indent=2)+'\n').encode())


def verify(folder):
    data=json.loads((folder/'route.json').read_bytes())
    revision=json.loads((ROOT.parent/'release.json').read_bytes())['worlds']['lisbon']
    assert [r['width']for r in data]==list(WIDTHS)
    for r in data:
        assert r['revision']==revision and r['restored'] and r['fullVisits']==27
        rows=r['samples']
        assert tuple(s['step']for s in rows)==STEPS
        assert len({s['load'] for s in rows[:3]})==len({s['grip']for s in rows[:3]})==3
        for s in rows:
            assert s['camera']==rows[0]['camera']
            if 'file' in s:
                assert sha256((folder/s['file']).read_bytes()).hexdigest()==s['sha256']
    print('Two parcel journeys and their eight reference photos passed.')


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('source',help='verify or server URL')
    parser.add_argument('folder',type=Path,nargs='?')
    args=parser.parse_args()
    if args.source=='verify':
        verify(ROOT)
    else:
        capture(args.source,args.folder)
        verify(args.folder)
