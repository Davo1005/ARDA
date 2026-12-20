"""Verify the pottery replay with networking disabled."""
from pathlib import Path
import json
import hashlib
import argparse

from playwright.sync_api import sync_playwright


ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/bluewire/oblique'


def check(browser,width,out):
    errors=[]
    page=browser.new_page(offline=True,viewport=dict(width=width,height=940))
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('requestfailed',lambda req:errors.append(req.url))
    page.goto((ROOT/'index.html').as_uri())
    readings=json.loads((ROOT/'frames.json').read_bytes())
    assert page.evaluate('readings')==readings
    for label,samples in readings.items():
        page.locator(f'[data-val="{label}"]').click()
        for mode in ('webgl','canvas'):
            page.locator(f'[data-val="{mode}"]').click()
            page.locator('#closed').click()
            assert page.locator('#prev').is_disabled()
            for i,step in enumerate(samples):
                data=step[mode]
                if i:
                    page.locator('#tick').press('ArrowRight')
                actual=page.evaluate("""async()=>{
                  const el=id=>document.getElementById(id);
                  await Promise.all([...document.images].map(p=>p.decode()));
                  if(el("crop").src!==el("scene").src || el('scene').naturalWidth!==480 ||
                     document.documentElement.scrollWidth>innerWidth)throw Error("Bad image or overflow");
                  return [el('scene').getAttribute('src'),+el('tick').value,+el('pixels').textContent,
                          el('middle').textContent,el("edge").textContent];
                }""")
                hit=lambda yes:'Դիպավ' if yes else 'Փակ է'
                assert actual==['frames/'+data['file'],i,data['changed'],hit(step['centre']),hit(step['shot'])]
                assert hashlib.sha256((ROOT/actual[0]).read_bytes()).hexdigest()==data['sha256']
                if i==4 and label=='north' and mode=='webgl' and out:
                    out.mkdir(parents=True,exist_ok=True)
                    page.screenshot(path=str(out/f'rose-{width}.png'),full_page=True)
            assert page.locator('#next').is_disabled()
            for id,n in [('peek',3),('direct',7 if label=='north' else 10),('closed',0),('next',1),('prev',0)]:
                page.locator('#'+id).click()
                assert page.locator('#tick').input_value()==str(n)
    assert not errors,errors
    print(width,'52 frames',flush=True)
    page.close()


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path)
    args=parser.parse_args()
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio','--disable-gpu']) as browser:
        for w in (1220,320):
            check(browser,w,args.output)
