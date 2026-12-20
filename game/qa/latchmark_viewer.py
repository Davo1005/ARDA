"""Verify the Latchmark comparison from disk on desktop and narrow layouts."""
from hashlib import sha256
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/latchmark'
FILES=('index.html','latchmark.css','latchmark.js','ledger.js','routes/frames.js')
CHECK="""async ()=>{
  const check=(ok,msg)=>{if(!ok)throw Error(msg)};
  const choosePage=key=>document.querySelector('[data-page="'+key+'"]').click();
  const select=(id,key)=>{
    el(id).value=key;
    el(id).dispatchEvent(new Event('change'));
  };
  const fit=()=>check(document.documentElement.scrollWidth<=innerWidth,'overflow');
  const seen=new Set();
  let total=0;
  async function photo(key,mode,version='after'){
    const name=mode+'-'+key+'.webp';
    const data=ledger.pictures[version][name];
    await Promise.all(['before','after'].map(async side=>{
      const picture=el(side);
      await picture.decode();
      const dir=side==='after'?version:side;
      check(picture.getAttribute('src')==='views/'+dir+'/'+name,'file '+name);
      check(picture.naturalWidth===dims[mode][0]&&picture.naturalHeight===dims[mode][1],'size');
    }));
    check(el('arch').textContent===data.before+' → '+data.after+' պիքսել','shackle');
    if(window.latchmarkRoutes[mode][key]){
      const actor=window.latchmarkRoutes[mode][key];
      const n=data.body??actor.after;
      check(el('bodyCount').textContent===actor.before+' → '+n+' պիքսել','actor');
      if(section==='pass')check(el('pulse').textContent===(actor.clear?'Բաց է':'Փակ է'),'sight');
    }
    seen.add(version+'/'+name);
    total++;
    if (data.bounds) {
      el('zoom').click();
      check(el('window').classList.contains('close'),'zoom');
      el('zoom').click();
    }else check(el('zoom').disabled,'unchanged image');
    fit();
  }
  for(const mode of ['webgl','narrow','canvas']){
    choosePage('pass');
    select('mode',mode);
    for(const assignment of ['ab','ba'])for(const eye of ['a8','c7'])for(const path of ['aim','parked']){
      select('assignment',assignment);
      select('eye',eye);
      select('path',path);
      for(const button of el('ticks').children)if(!button.hidden){
        button.click();
        await photo([assignment,eye,path,button.value].join('-'),mode);
      }
    }
    choosePage('banks');
    for(const option of el('eye').options){
      select('eye',option.value);
      await photo(option.value,mode);
    }
    choosePage('trials');
    for(const eye of ['a8','c7'])for(const option of el('model').options){
      select('eye',eye);
      select('model',option.value);
      await photo('ab-'+eye+'-aim-320',mode,option.value);
    }
    for(const button of all('[data-position]')){
      button.click();
      check(el('divider').value===button.dataset.position,'drag');
      check(el('boundary').hidden===(button.dataset.position!=='50'),'bar');
    }
  }
  check(seen.size===114 && total===120,'counts');
  choosePage('salt');
  let samples=0;
  for(const button of all('[data-case]')){
    button.click();
    const data=ledger.focus[+button.dataset.case];
    check(el('plot').querySelectorAll('path').length===2,'traces');
    check(+el('time').max===data.values.length-1,'duration');
    for(const [index,[time,a,b]] of data.values.entries()){
      el('time').value=index;
      el('time').dispatchEvent(new Event('input'));
      check(el('gap').textContent===(100*a).toFixed(2)+' → '+(100*b).toFixed(2)+' սմ','spacing');
      check(el('now').value===time.toFixed(2)+' մվ','clock');
      check(Math.abs(+el('needle').getAttribute('x1')-xAt(time))<.001,'needle');
      samples++;
    }
    fit();
  }
  for(const option of el('slip').options){
    select('slip',option.value);
    for(const id of ['current','trial']){
      await el(id).decode();
      check(el(id).naturalWidth===640 && el(id).getAttribute('src')==='slip/'+id+'-'+option.value+'.webp','cabinet');
    }
    fit();
  }
  choosePage('pass');
  await el('after').decode();
  return {width:innerWidth, comparisons:seen.size, states:total, cabinet:el('slip').options.length, samples};
}"""


def verify():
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
