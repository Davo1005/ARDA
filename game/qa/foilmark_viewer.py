"""Verify the Foilmark comparison from disk on desktop and narrow layouts."""
from hashlib import sha256
import json
import gzip
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/foilmark'
FILES=('index.html','foilmark.css','foilmark.js','samples.js')

def prepare():
    o=ROOT
    shots=json.loads((o/'views/capture.json').read_bytes())['views']
    data=json.loads(gzip.decompress((o/'salt/plot.json.gz').read_bytes()))
    def item(r):
     a,b=r['original'],r['gated']
     assert (r["departureMs"]>=2251)==r["applied"]
     assert all(.55<item['minimum']<.8 for item in (a,b))
     return [round(n,5) for n in [100*a['minimum'],100*b['minimum'],a['totalMs'],b['totalMs'],a['arrivalMs']-b['arrivalMs'],100*r['predicted']]]+[int(r['applied'])]
    bursts=[[],[1,100,1,100],[100,1,100,1],[3,71,36,99,5,43,2,54],[54,2,43,5,99,36,71,3]]
    def values(order,burst):
     group=sorted((r for r in data if r['order']==order and r['burstMs']==burst),key=lambda r:r['departureMs'])
     assert [r['departureMs']for r in group]==list(range(2100,2301))
     return [item(r)for r in group]
    trials=[[values(order,burst)for burst in bursts]for order in ('a1First','allyFirst')]

    content='// Generated from views/capture.json and salt/plot.json.gz by foilmark_viewer.py.\nconst ledger='+json.dumps(dict(views=shots,trials=trials),separators=(',',':'))+';'
    (o/'samples.js').write_bytes((content+'\n').encode())


CHECK="""async ()=>{
  const check=(ok,msg)=>{if(!ok)throw Error(msg)};
  const choosePage=key=>document.querySelector('[data-page="'+key+'"]').click();
  const select=(id,key)=>{
    el(id).value=key;
    el(id).dispatchEvent(new Event('change'));
  };
  const fit=()=>check(document.documentElement.scrollWidth<=innerWidth,'overflow '+innerWidth);
  const pics=new Set();
  let comparisons=0, samples=0;
  for(const section of ['slip','tabs']){
    choosePage(section);
    for(const mode of Object.keys(dims)){
      select('mode',mode);
      for(const option of el('eye').options){
        select('eye',option.value);
        for(const side of ['before','after']){
          const img=el(side);
          await img.decode();
          const tag=side==='after'?'after':section==='slip'?'before':'paper';
          check(img.src.endsWith([mode,tag,option.value].join('-')+'.webp'),'wrong picture');
          pics.add(img.src);
          check(img.naturalWidth===dims[mode][0]&&img.naturalHeight===dims[mode][1],'size');
        }
        check(el('pixels').textContent===(frame.pixels+''),'count');
        for(const b of all('[data-position]')){
          b.click();
          check(el('divider').value===b.dataset.position,'divider');
          check(el('boundary').hidden===(b.dataset.position!=='50'),'bar');
        }
        if(frame.pixels){
          el('zoom').click();
          check(el('window').classList.contains('close'),'zoom');
          el('zoom').click();
        }else check(el('zoom').disabled,'identical');
        fit();comparisons++;
      }
    }
  }
  choosePage('salt');
  for(let a=0;a<2;a++)for(let b=0;b<5;b++){
    el('order').selectedIndex=a; el('burst').selectedIndex=b;
    el('burst').dispatchEvent(new Event('change'));
    check(el('plot').querySelectorAll('polyline').length===2,'chart');
    for(const [i,[x,y]] of ledger.trials[a][b].entries()){
      el('time').value=2100+i;
      el('time').dispatchEvent(new Event('input'));
      check(el('gap').textContent===x.toFixed(2)+' → '+y.toFixed(2)+' սմ','gap');
      check(Math.abs(+el('needle').getAttribute('x1')-xAt(i+2100))<.001,'needle');
      samples++;
    }
    fit();
  }
  el('edge').click();
  check(el('gap').textContent==='70.28 → 58.08 սմ','worst');
  choosePage('slip');
  await el('after').decode();
  check(comparisons===42 && pics.size===63 && samples===2010,'incomplete');
  return {width:innerWidth,comparisons,pictures:pics.size,samples};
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
            assert page.locator('#divider').input_value()=='41'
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
