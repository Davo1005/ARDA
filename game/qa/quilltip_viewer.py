"""Verify the Quilltip comparison from disk on desktop and narrow layouts."""
from hashlib import sha256
from base64 import b64decode
import gzip
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/quilltip'
FILES=('index.html','quilltip.css','quilltip.js','samples.js')

def prepare():
    def read(name):
        return json.loads((ROOT/(name+'.json')).read_bytes())
    data=read('cut/comparison')
    samples=json.loads(gzip.decompress((ROOT/'cut/tiles.json.gz').read_bytes()))
    cut={}
    for key,rig in data['rig'].items():
        x,y,w,h=rig['box']
        masks=[]
        for stage in ('before','after'):
            a,b=[b64decode(samples[stage]['tiles'][key][k])for k in ('whole','blank')]
            assert len(a)==len(b)==w*h*3
            pixels=sorted({i//3 for i,(v,t)in enumerate(zip(a,b))if abs(v-t)>=32})
            assert len(pixels)==data[stage]['tests'][key]['strong']['pixels']
            masks.append([(x+i%w,y+i//w)for i in pixels])
        xx,yy=zip(*(masks[0]+masks[1]))
        box=[min(xx),min(yy),max(xx)+1,max(yy)+1]
        cut[key]=dict(box=box,masks=[[[a-box[0],b-box[1]] for a,b in pts]for pts in masks],
                      old=data['before']['tests'][key]['strong'],current=data['after']['tests'][key]['strong'])
    report=dict(cut=cut,views=read('views/comparison')['changes'])
    (ROOT/'samples.js').write_bytes(('const ledger='+json.dumps(report,ensure_ascii=False)+';\n').encode())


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
    const walk=tabName==='play',mail=tabName==='mail';
    for(const op of el('mode').options){
      select('mode',op.value);
      for(const place of el('eye').options){
        select('eye',place.value);
        const [w,h]=dims[op.value];
        const steps=walk?(place.value==='gate'?17:45):mail?1:4;
        for(let j=0;j<steps;j++){
          let key;
          if(walk){
            const pos=place.value==='gate'?j-8:j+(place.value==='back'?41:474);
            el('phase').value=j;
            el('phase').dispatchEvent(new Event('input'));
            key=place.value+'-'+Number(op.value==='smooth')+'-'+pos;
            check(el('pulse').textContent===(ledger.cut[key].current.v?'Հստակ է':'Ձուլվում է'),'tip');
          }else if(!mail){
            const stance=el('stance').options[j].value;
            select('stance',stance);
            key=op.value+'-'+place.value+'-'+stance;
            check(el('markers').textContent===String(ledger.views[key].pixels),'pixels');
          }
          for(const side of ['before','after']){
            const img=el(side);
            await img.decode();
            const expected=mail?'story/'+side+'-'+place.value+'-'+w+'.jpg':
              (walk?'cut/':'views/')+side+'-'+key+'.webp';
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
          check(el('window').classList.contains('close'),'zoom');
          el('zoom').click();
          check(document.documentElement.scrollWidth<=innerWidth,'overflow '+innerWidth);
          comparisons++;
        }
      }
    }
    if(walk){
      el('miss').click();
      check(el('after').src.endsWith('after-walk-1-475.webp')&&el('pulse').textContent==='Հստակ է','475');
      el('next').click();
      check(el('after').src.endsWith('after-walk-1-476.webp')&&el('pulse').textContent==='Հստակ է','476');
      el('back').click();
      check(el('phase').value==='1','previous');
      el('later').click();
      check(el('after').src.endsWith('after-walk-1-477.webp')&&el('pulse').textContent==='Հստակ է','477');
      el('homeward').click();
      check(el('after').src.endsWith('after-back-1-83.webp')&&el('pulse').textContent==='Հստակ է','83');
      check(el('oldTip').textContent.includes('ձուլվում')&&el('newTip').textContent.includes('հստակ'),'comparison');
    }
  }
  check(comparisons===336&&pics.size===672,'missing cases');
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
