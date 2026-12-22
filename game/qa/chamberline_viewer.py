"""Exercise the Armenian firearm gallery and its links to the local 3D viewer."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/chamberline'
SIZES=(1366,768,320)


def check(data,root=ROOT):
    assert data['widths']==list(SIZES)
    assert data['gallery']==sha256((root/'index.html').read_bytes()).hexdigest()
    assert data['views']==108 and data['modelSlots']==list(range(18,35))
    assert data['errors']==0 and data['external']==0 and data['images']==140


def await_images(tab):
    return tab.evaluate("""async()=>{
        const rendered=[...document.querySelectorAll('figure img')];
        await Promise.all(rendered.map(i=>i.decode()));
        return rendered.length===2 && rendered.every(i=>i.naturalWidth>0);
    }""")


def run():
    from playwright.sync_api import sync_playwright
    seen,models=set(),set()
    errors,external=[],[]
    views=0
    uri=(ROOT/'index.html').as_uri()
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as b:
        for width in SIZES:
            p=b.new_page(viewport=dict(width=width,height=920))
            p.set_default_timeout(9000)
            p.context.on('request',lambda r:external.append('external') if r.url.startswith(('http:','https:')) else None)
            p.on('pageerror',lambda _:errors.append('script'))
            p.goto(uri+'#amber/awp')
            assert p.locator('h1').inner_text()=='AWP' and p.locator('#amber').get_attribute('aria-pressed')=='true'
            p.locator('summary').click()
            p.locator('#prev').click()
            assert p.locator('h1').inner_text()=='M4A4'
            p.locator('#next').click()
            p.keyboard.press('ArrowRight')
            assert p.locator('h1').inner_text()=='AUG'
            p.keyboard.press('ArrowLeft')
            assert p.locator('h1').inner_text()=='AWP'
            buttons=p.locator('#rack button')
            assert buttons.count()==18
            for team in ('amber','cyan'):
                p.locator('#'+team).click()
                for i in range(18):
                    button=buttons.nth(i)
                    button.click()
                    assert button.get_attribute('aria-pressed')=='true'
                    assert p.locator('#rack button[aria-pressed=true]').count()==1
                    assert p.locator('h1').inner_text()==button.inner_text()
                    state=p.evaluate("""async()=>{
                        await Promise.all([...document.images].map(i=>i.decode()));
                        return [location.hash,document.documentElement.scrollWidth<=innerWidth,
                            [...document.images].filter(i=>!i.closest('#rack')&&i.getClientRects().length)
                            .map(i=>i.src.split('/chamberline/').pop())];
                    }""")
                    fragment,fit,images=state
                    assert fragment.startswith('#'+team+'/') and fit
                    assert p.locator('#'+team).get_attribute('aria-pressed')=='true'
                    assert len(images)==(2 if i==17 else 4)
                    assert all(team in name for name in images)
                    seen.update(images)
                    views+=1
                    link=p.locator('#model')
                    slot=int(link.get_attribute('href').split('#')[-1])
                    if i<17:
                        assert all(f'/{slot}-{team}' in name for name in images)
                    else:
                        assert slot==27 and all(name.startswith('scope/') for name in images)
                    if width==SIZES[0] and team=='amber' and i<17:
                        with p.expect_popup() as opened:
                            link.click()
                        tab=opened.value
                        tab.on('pageerror',lambda _:errors.append('model'))
                        tab.wait_for_function("s=>document.getElementById('view')?.dataset.ready===s",arg=f'{slot}-0',timeout=9000)
                        assert tab.locator('[aria-pressed="true"][data-slot="'+str(slot)+'"]').count()==1
                        assert await_images(tab)
                        models.add(slot)
                        tab.close()
            p.reload()
            assert p.locator('h1').inner_text()=='AWP 3×'
            p.context.close()
            print(width,views,len(seen),len(models),flush=True)
        return dict(chrome=b.version,widths=list(SIZES),views=views,modelSlots=sorted(models),
                    images=len(seen),errors=len(errors),external=len(external),
                    gallery=sha256((ROOT/'index.html').read_bytes()).hexdigest())


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('out',type=Path)
    args=parser.parse_args()
    if not __debug__ or args.out.exists():
        parser.error('Enable assertions and use an unused output file.')
    result=run()
    check(result)
    args.out.write_bytes((json.dumps(result,indent=2)+'\n').encode())
