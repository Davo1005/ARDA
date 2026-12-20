"""Exercise both art choices, download, timing controls and photos on the offline page."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/imprint'


def test(browser,folder,width):
    touch=width==320
    page=browser.new_page(viewport=dict(width=width,height=820),has_touch=touch,
                          reduced_motion='reduce' if touch else 'no-preference')
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('requestfailed',lambda r:errors.append(r.url))
    page.goto((ROOT/'index.html').as_uri())
    click=page.tap if touch else page.click
    def check(stage):
        page.wait_for_function('s=>current===s',arg=stage,timeout=9000)
        size=page.locator('#press').evaluate('async img=>{await img.decode();return img.naturalWidth}')
        assert size==960
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        if stage in ('choose','proof'):
            page.screenshot(path=folder/f'{width}-{stage}.png',full_page=True)
    check('choose')
    click('#h0')
    check('mint')
    click('#primary')
    click('#h1')
    check('red')
    page.keyboard.press('Digit1')
    check('choose')
    click('#h2')
    check('ready')
    click('#arm')
    if not touch:
        check('print')
    check('proof')
    with page.expect_download(timeout=7000) as info:
        click('#save')
    download=info.value
    digest=hashlib.sha256(download.path().read_bytes()).hexdigest()
    assert digest==hashlib.sha256((ROOT/'story/webgl-1120-motion-proof.png').read_bytes()).hexdigest()
    click('#primary')
    if not touch:
        check('print')
        click('#primary')
    check('proof')
    click('#reset')
    page.keyboard.press('Digit3')
    check('ready')
    click('#reset')
    photos=page.evaluate("""async()=>{
      const files=new Set();
      function verify(a,b){
        if(document.documentElement.scrollWidth>innerWidth)throw Error('Horizontal overflow');
        return Promise.all([a,b].map(async id=>{
          const image=document.getElementById(id);
          await image.decode();
          if(!image.naturalWidth)throw Error('Missing photo');
          files.add(image.src);
        }));
      }
      for(const opt of document.querySelector('#view').options){
        const select=document.querySelector('#view');
        select.value=opt.value;
        select.dispatchEvent(new Event('change'));
        await verify('before','after');
      }
      for(let i=0;i<6;i++){
        const range=document.querySelector('#moment');
        range.value=i;
        range.dispatchEvent(new Event('input'));
        await verify('oldWalk','newWalk');
      }
      return files.size;
    }""")
    assert photos==28,photos
    click('#prev')
    assert page.input_value('#moment')=='4'
    click('#next')
    assert page.input_value('#moment')=='5'
    page.close()
    assert not errors,errors
    return dict(width=width,reduced=touch,photos=photos,postcardSha256=digest,errors=errors)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('output',type=Path)
    cli.add_argument('--refresh',action='store_true',help='Refresh the offline copy of the verified desktop postcard')
    args=cli.parse_args()
    # Local file URLs can be treated as separate origins for downloads.
    source=(ROOT/'story/webgl-1120-motion-proof.png').read_bytes()
    script=b'document.getElementById("save").href="data:image/png;base64,'+base64.b64encode(source)+b'";\n'
    if args.refresh:
        (ROOT/'postcard.js').write_bytes(script)
    assert (ROOT/'postcard.js').read_bytes()==script
    args.output.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome') as browser:
        result=[test(browser,args.output,w) for w in (320,1120)]
    (args.output/'viewer.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
    print(result)
