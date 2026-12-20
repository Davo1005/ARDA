"""Check the Drawell offline reader against the archived pictures and room replay."""
import argparse
import hashlib
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1] / 'verification/arda-worlds/drawell'


def read(path):
    return json.loads((ROOT/path).read_bytes())


def frames():
    data = read('sight/sight.json')
    shots = {(s['policy'],s['tick']):s['occupied'] for s in read('rooms/reopening.json')['samples']
             if s['cyan']==5 and s['amber']==2 and s['marks']=='BA'}
    images = {}
    for key, row in data['after']['rows'].items():
        policy, seat, tick = key.split('-')
        expected = shots['release' if policy=='released' else 'parked',int(tick)]
        assert row['victim']==expected['amberRecipient' if seat=='a2' else 'cyanRecipient']
        for era in ('before','after'):
            digest = hashlib.sha256((ROOT/f'sight/{era}/{key}.webp').read_bytes()).hexdigest()
            assert digest==data[era]['rows'][key]['sha256']==row['sha256']
        masks = {}
        y = 185 if seat=='a2' else 118
        for actor, values in row['modes']['webgl-640'].items():
            masks[actor] = {}
            for mode in ('body','full'):
                pixels = values[mode+'Mask']
                assert len(set(pixels))==values[mode]==len(pixels)
                assert all(272<=p%640<368 and y<=p//640<y+80 for p in pixels)
                masks[actor][mode] = pixels
        images[key] = dict(hit=row['victim'],masks=masks)
    assert len(images)==20
    return 'const images='+json.dumps(images,separators=(',',':'))+';\n'


def check(browser, out, width):
    page = browser.new_page(viewport=dict(width=width,height=850), reduced_motion='reduce')
    errors=[]
    page.on('pageerror',lambda msg:errors.append(str(msg)))
    page.on('requestfailed',lambda r:errors.append(r.url))
    page.on('request',lambda r:errors.append(r.url) if not r.url.startswith('file:') else None)
    page.goto((ROOT/'index.html').as_uri())
    page.set_default_timeout(4500)

    def pick(group, key):
        page.locator(f'#{group} [data-id="{key}"]').click()

    def fits():
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')

    for photo in ['before-well','packets','wheel','harvest']:
        pick('story',photo)
        page.evaluate('()=>document.querySelector("#scene").decode()')
        assert page.locator('#scene').get_attribute('src')=='film/'+photo+'.webp'
        fits()
    page.screenshot(path=out/f'orchard-{width}.png',full_page=True)
    page.locator('#play').click()
    page.evaluate('()=>document.querySelector("#scene").decode()')
    assert page.locator('#scene').get_attribute('src')=='film/orchard.webp'
    pick('tabs','lab')
    page.wait_for_selector('#zoom[data-ready="released-a2-312-after-full"]')
    page.screenshot(path=out/f'shelf-{width}.png',full_page=True)
    # Exercise both local images for every recorded pose and draw both masks.
    checks = page.evaluate("""async()=>{
        const click=(group,value)=>document.querySelector('#'+group+' [data-id="'+value+'"]').click();
        let frames=0;
        for(const key of Object.keys(images)){
            const [policy,seat,tick]=key.split('-');
            click('method',policy);click('seat',seat);click('tick',tick);
            for(const era of ['before','after']){
                click('era',era);
                const img=document.getElementById('frame');
                await img.decode();
                if(img.naturalWidth!==640 || img.naturalHeight!==360 || !img.src.endsWith('/'+era+'/'+key+'.webp'))
                    throw Error('Wrong photo '+img.src);
                for(const mode of ['off','body','full']){
                    click('markers',mode);
                    await img.decode();
                    await new Promise(requestAnimationFrame);
                    const label=key+'-'+era+'-'+mode;
                    if(document.getElementById('zoom').dataset.ready!==label)throw Error(label);
                    const result=document.getElementById('outcome').textContent;
                    if(!result.includes(images[key].hit?.toUpperCase()??'ոչ մեկին'))throw Error(result);
                    if(document.documentElement.scrollWidth>innerWidth)throw Error('View overflows');
                    frames++;
                }
            }
        }
        return frames;
    }""")
    pick('tabs','grove')
    assert page.locator('#scene').get_attribute('src')=='film/harvest.webp'
    assert checks==120 and not errors,errors
    page.close()
    return dict(width=width,photoViews=40,overlayChecks=checks,errors=errors)


if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('output',type=Path)
    args.add_argument('--refresh',action='store_true',help='Rebuild frames.js from checked sight data')
    opts=args.parse_args()
    opts.output.mkdir(exist_ok=True,parents=True)
    script=frames()
    if opts.refresh:
        (ROOT/'frames.js').write_bytes(script.encode())
    assert (ROOT/'frames.js').read_text()==script
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--disable-gpu']) as browser:
        reports=[check(browser,opts.output,width) for width in (320,1120)]
    print(reports)
    (opts.output/'viewer.json').write_bytes((json.dumps(reports,indent=2)+'\n').encode())
