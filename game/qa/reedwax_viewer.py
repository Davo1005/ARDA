"""Verify the Reedwax comparison from disk on desktop and narrow layouts."""
from hashlib import sha256
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/reedwax'
FILES=('index.html','reedwax.css','reedwax.js','samples.js')

def prepare():
    def read(name):
        return json.loads((ROOT/(name+'.json')).read_bytes())
    data=read('detail/detail')
    detail={k:[{f:row['shots'][k][f] for f in ('arrow','eye','seam')} for row in data.values()]
            for k in data['before']['shots']}
    report=dict(detail=detail,changes=read('views/visibility')['changes'])
    (ROOT/'samples.js').write_bytes(('const ledger='+json.dumps(report,ensure_ascii=False)+';\n').encode())


CHECK="""async ()=>{
  const check=(ok,msg)=>{if(!ok)throw Error(msg)};
  const pics=new Set();
  let comparisons=0;
  const select=(id,value)=>{
    el(id).value=value;
    el(id).dispatchEvent(new Event('change'));
  };
  for(const tab of ['signal','play']){
    document.querySelector('[data-page="'+tab+'"]').click();
    for(const op of el('mode').options){
      select('mode',op.value);
      for(const place of el('eye').options){
        const point=place.value;
        select('eye',point);
        const [w,h]=dims[op.value];
        for(const pose of el('stance').options){
          select('stance',pose.value);
          const key=point+'-'+pose.value;
          if(tab==='signal')check(el('markers').textContent===ledger.detail[op.value+'-'+key]
            .map(r=>r.arrow.strong).join(' → '),'pixel count');
          for(const side of ['before','after']){
            const img=el(side);
            await img.decode();
            const expected=tab==='play'?'views/'+side+'/'+key+'.webp':
              'detail/'+side+'/'+op.value+'-'+key+'.webp';
            check(img.src.endsWith(expected),'incorrect picture for '+point);
            pics.add(img.src);
            check(img.naturalWidth===w&&img.naturalHeight===h,'size '+img.src);
          }
          for(const b of all('[data-position]')){
            b.click();
            check(el('divider').value===b.dataset.position,'divider');
            check(el('boundary').hidden===(b.dataset.position!=='50'),'bar');
          }
          const state=el('window').classList.contains('close');
          el('zoom').click();
          check(el('window').classList.contains('close')!==state,'zoom');
          el('zoom').click();
          check(document.documentElement.scrollWidth<=innerWidth,'overflow '+innerWidth+' '+point);
          comparisons++;
        }
      }
    }
  }
  check(comparisons===80&&pics.size===160,'missing cases');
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
            assert page.locator('#divider').input_value()=='21'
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
