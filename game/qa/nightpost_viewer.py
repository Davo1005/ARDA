"""Verify the Nightpost comparison from disk on desktop and narrow layouts."""
from hashlib import sha256
from base64 import b64decode
import gzip
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/nightpost'
FILES=('../quilltip/quilltip.css','index.html','nightpost.css','nightpost.js','samples.js')

def prepare():
    def read(name):
        return json.loads((ROOT/(name+'.json')).read_bytes())
    report=dict(views=read('views/comparison')['changes'],point=read('point/comparison')['photos'])
    (ROOT/'samples.js').write_bytes(('const ledger='+json.dumps(report,ensure_ascii=False,separators=(',',':'))+';\n').encode())


CHECK="""async ()=>{
  const check=(ok,msg)=>{if(!ok)throw Error(msg)};
  const pics=new Set();
  let comparisons=0;
  const select=(id,value)=>{
    el(id).value=value;
    el(id).dispatchEvent(new Event('change'));
  };
  for(const tabName of ['signal','play','mail']){
    document.querySelector('[data-page="'+tabName+'"]').click();
    const point=tabName==='play',mail=tabName==='mail';
    if(tabName==='signal'){
      for(const b of all('[data-pick]')){
        b.click();
        check(el('eye').value===b.dataset.pick,'wrong end');
      }
    }
    for(const mode of point?['narrow']:Array.from(el('mode').options,o=>o.value)){
      select('mode',mode);
      for(const place of el('eye').options){
        select('eye',place.value);
        const [w,h]=dims[el('mode').value];
        for(let j=0;j<(point||mail?1:4);j++){
          if(!point&&!mail)select('stance',el('stance').options[j].value);
          const key=mode+'-'+place.value+'-'+el('stance').value;
          if(point){
            check(el('pixels').textContent===tip(ledger.point[place.value].readings.after.v),'tip');
          }else if(!mail){
            check(el('pixels').textContent===String(ledger.views[key].pixels),'pixels');
          }
          for(const side of ['before','after']){
            const img=el(side);
            await img.decode();
            const expected=mail?'story/'+side+'-'+place.value+'-'+w+'.jpg':
              point?'point/'+side+'-'+place.value+'.webp':'views/'+side+'-'+key+'.webp';
            check(img.src.endsWith(expected),'incorrect picture '+img.src);
            pics.add(img.src);
            check(img.naturalWidth===w&&img.naturalHeight===h,'dimensions');
          }
          for(const b of all('[data-position]')){
            b.click();
            check(el('divider').value===b.dataset.position,'divider');
            check(el('boundary').hidden===(b.dataset.position!=='50'),'bar');
          }
          el('zoom').click();
          check(el('window').classList.contains('close')!==point,'zoom');
          el('zoom').click();
          check(document.documentElement.scrollWidth<=innerWidth,'overflow '+innerWidth);
          comparisons++;
        }
      }
    }
  }
  check(comparisons===191&&pics.size===382,'missing cases');
  return {width:innerWidth,comparisons,pictures:pics.size};
}"""


def verify():
    prepare()
    results=[]
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for width in (1280,760,390,320):
            page=browser.new_page(viewport=dict(width=width,height=850))
            errors=[]
            page.on('pageerror',lambda err:errors.append(str(err)))
            page.on('requestfailed',lambda r:errors.append(r.url))
            page.goto((ROOT/'index.html').as_uri())
            page.locator('#divider').focus()
            page.keyboard.press('ArrowRight')
            assert page.locator('#divider').input_value()=='1'
            result=page.evaluate(CHECK)
            assert not errors,errors
            print(result,flush=True)
            results.append(result)
            page.close()
        report=dict(browser=browser.version,results=results,
                    files={f:sha256((ROOT/f).read_bytes()).hexdigest() for f in FILES})
    (ROOT/'viewer.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())


if __name__=='__main__':
    verify()
