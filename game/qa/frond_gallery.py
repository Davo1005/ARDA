"""Check Frond's local comparison and all registered captures without a server."""
import argparse
import hashlib
import json
from pathlib import Path

from playwright.sync_api import sync_playwright
from frontline_render_check import write

ROOT = Path(__file__).resolve().parents[1] / 'verification/arda-worlds/frond'


def expected_files():
    result = set()
    for stage, count in [('before', 64), ('short', 32), ('after', 64)]:
        folder = ROOT / 'photos' / stage
        rows = json.loads((folder / 'poses.json').read_bytes())
        assert len(rows) == count
        for name, entry in rows.items():
            assert hashlib.sha256((folder / name).read_bytes()).hexdigest() == entry['sha256'], name
            result.add(stage + '/' + name)
    return result


DECODE = """async()=>{
    const get=id=>document.getElementById(id);
    const choose=(id,v)=>{
        get(id).value=v;
        get(id).dispatchEvent(new Event('change'));
    };
    const seen=new Set();
    for(const stage of ['before','short']){
        choose('previous',stage);
        for(const opt of get('mode').options){
            if(opt.disabled)continue;
            choose('mode',opt.value);
            for(const place of get('stop').options){
                choose('stop',place.value);
                for(const zoom of [1,2]){
                    document.querySelector('[data-zoom="'+zoom+'"]').click();
                    await Promise.all([...document.images].map(image=>image.decode()));
                    const [a,b]=document.images;
                    const name=place.value+'-'+zoom+'x-'+opt.value+'.webp';
                    if(!a.src.endsWith('/after/'+name)||!b.src.endsWith('/'+stage+'/'+name))
                        throw Error('Different stop or zoom '+name);
                    if(document.documentElement.scrollWidth>innerWidth)throw Error('overflow '+name);
                    if(a.naturalWidth!==b.naturalWidth||a.naturalHeight!==b.naturalHeight)
                        throw Error('Image dimensions '+name);
                    seen.add('after/'+name);seen.add(stage+'/'+name);
                }
            }
        }
    }
    return [...seen];
}"""


def check(browser, width, output, expected):
    page = browser.new_page(viewport=dict(width=width, height=844), has_touch=width==320)
    page.context.set_offline(True)
    errors = []
    page.on('pageerror', lambda exc: errors.append(str(exc)))
    page.goto((ROOT/'index.html').as_uri())
    page.screenshot(path=output/f'frond-{width}.png', full_page=True)
    assert page.locator('#stop').input_value() == 'arch'
    page.locator('#next').click()
    for control, stop in [('overview','overhead'), ('overview','inward'), ('prev','arch')]:
        page.locator('#'+control).click()
        assert page.locator('#stop').input_value() == stop
    page.select_option('#previous','short')
    assert page.locator('#mode').input_value()=='webgl-640'
    assert page.locator('#divider').input_value()=='50'
    for value in (100,50,0):
        page.locator(f'[data-cut="{value}"]').click()
        assert page.locator('#divider').input_value()==str(value)
        assert page.locator('#rail').is_visible()==(value==50)
    page.locator('#divider').press('ArrowRight')
    assert page.locator('#divider').input_value()=='1'
    seen = set(page.evaluate(DECODE))
    assert seen == expected and not errors, (seen ^ expected, errors)
    page.close()
    return dict(width=width, photos=len(seen), comparisonPairs=96, errors=errors)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    expected = expected_files()
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--disable-gpu']) as browser:
        result = [check(browser, width, args.output, expected) for width in (320, 1120)]
    write(args.output/'gallery.json', result)
    print(result)
