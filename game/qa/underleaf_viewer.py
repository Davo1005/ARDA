"""Verify the offline story viewer and all displayed positions on the corner."""
import argparse
import hashlib
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/underleaf'


def build():
    data=json.loads((ROOT/'sight/sight.json').read_bytes())
    samples={}
    for key,row in data['after']['rows'].items():
        m=row['modes']['webgl-360']
        for era in ['before','after']:
            pic=ROOT/f'sight/{era}/{key}.webp'
            assert hashlib.sha256(pic.read_bytes()).hexdigest()==row['sha256']==data[era]['rows'][key]['sha256']
        record=dict(hit=row['pulse'],patch=m['square'],rgb=m['rgb'],shadow=m.get('noBootRgb')==0,
                    lag=abs(row['lagMm'])/10)
        for name in ['body','full','strong']:
            mask=m[name+'Mask']
            assert len(set(mask))==len(mask)==m[name]
            assert all(164<=i%360<196 and 88<=i//360<116 for i in mask)
            record[name]=m[name]
            record[name+'Mask']=mask
        samples[key]=record
    assert len(samples)==184
    return 'const samples='+json.dumps(samples,separators=(',',':'))+';\n'


def check(browser,output,width):
    page=browser.new_page(viewport={'width':width,'height':880},reduced_motion='reduce')
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('request',lambda r:errors.append(r.url) if not r.url.startswith('file:') else None)
    page.goto((ROOT/'index.html').as_uri())
    page.set_default_timeout(6000)

    def photo(name):
        page.evaluate('()=>document.getElementById("scene").decode()')
        assert page.locator('#scene').get_attribute('src')==f'film/{name}.webp'
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')

    photo('bed')
    page.screenshot(path=output/f'bed-{width}.png',full_page=True)
    for name in ['before-pocket','shutters','bed','lock0']:
        page.locator(f'#sceneSteps [data-id="{name}"]').click()
        photo(name)
    page.keyboard.press('1')
    photo('wrong')
    page.keyboard.press('3')
    photo('lock1')
    page.keyboard.press('Numpad1')
    photo('lock2')
    page.locator('#keys button').nth(4).click()
    photo('bed')
    page.locator('#film').click()
    photo('underleaf')
    page.locator('#restart').click()
    photo('lock0')
    page.locator('#tabs [data-id="lab"]').click()
    page.wait_for_selector('#zoom[data-ready="a7-forward-blend-15-after-body"]')
    page.screenshot(path=output/f'peek-{width}.png',full_page=True)
    page.locator('#ruler button').nth(14).click()
    page.wait_for_selector('#zoom[data-ready="a7-forward-blend-14-after-body"]')
    assert 'ստվեր' in page.locator('#headline').inner_text()
    page.locator('#prev').click()
    page.wait_for_selector('#zoom[data-ready="a7-forward-blend-13-after-body"]')
    page.locator('#next').click()
    page.wait_for_selector('#zoom[data-ready="a7-forward-blend-14-after-body"]')
    page.locator('#time').press('ArrowRight')
    page.wait_for_selector('#zoom[data-ready="a7-forward-blend-15-after-body"]')
    n=page.evaluate("""async()=>{
        let n=0;
        const image=document.getElementById('frame');
        const option=async (group,value)=>{
            if(state[group]===value)return;
            document.querySelector('#'+group+' [data-id="'+value+'"]').click();
            await image.decode();
        };
        for(const era of ['before','after']){
            await option('era',era);
            for(const k of Object.keys(samples)){
                const [seat,step,policy,tick]=k.split('-');
                await option('seat',seat);await option('step',step);await option('policy',policy);
                document.getElementById('time').value=tick;
                const mode=['full','off','strong','body'][n%4];
                if(mode!==state.mask)await option('mask',mode);
                else await frame();
                await image.decode();
                if(!image.src.endsWith('/'+era+'/'+k+'.webp')||image.naturalWidth!==360||image.naturalHeight!==204)
                    throw Error('Missing '+k);
                if(document.getElementById('zoom').dataset.ready!==k+'-'+era+'-'+mode)throw Error('Crop '+k);
                if(!document.querySelector('#ruler button[aria-pressed=true]').textContent.startsWith(tick))
                    throw Error('Timeline '+k);
                if(document.documentElement.scrollWidth>innerWidth)throw Error('Layout '+k);
                n++;
            }
        }
        return n;
    }""")
    assert n==368 and not errors,errors
    page.close()
    return dict(width=width,photos=n,tracks=8,errors=errors)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    parser.add_argument('--refresh',action='store_true')
    opts=parser.parse_args()
    opts.output.mkdir(parents=True,exist_ok=True)
    script=build()
    if opts.refresh:
        (ROOT/'frames.js').write_bytes(script.encode())
    assert (ROOT/'frames.js').read_text()==script
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--disable-gpu']) as browser:
        rows=[check(browser,opts.output,width) for width in (320,1120)]
    print(rows)
    (opts.output/'viewer.json').write_bytes((json.dumps(rows,indent=2)+'\n').encode())
