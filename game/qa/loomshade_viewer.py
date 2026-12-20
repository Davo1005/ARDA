"""Verify the Loomshade comparison from disk on desktop and narrow layouts."""
from hashlib import sha256
import gzip
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/loomshade'
FILES=('index.html','loomshade.css','loomshade.js','samples.js')

def prepare():
    def read(name):
        return json.loads((ROOT/(name+'.json')).read_bytes())
    raw=json.loads(gzip.decompress((ROOT/'edge/records.json.gz').read_bytes()))
    edge={}
    for key in raw['before']['records']:
        record=edge[key]={}
        for name in ('before','chalk'):
            sample=raw[name]['records'][key]
            def stats(i):
                result=[]
                for row in sample['rows']:
                    values=row['series'][i]
                    result.append([len(values),max([v[2] for v in values]+[0])])
                return result
            record[name]=dict(filled=stats(0),solo=stats(1),file=sample['file'])
    visits=read('tour/tour')['loops']
    report=dict(visits={r['width']:r['visits'] for r in visits},frames=read('signal/comparison')['result'],
                hits=[x['actual'] for x in read('routes/comparison')['edge']['trace']['standing']],edge=edge)
    (ROOT/'samples.js').write_bytes(('const ledger='+json.dumps(report,ensure_ascii=False)+';\n').encode())


CHECK="""async ()=>{
  const check=(ok,msg)=>{if(!ok)throw Error(msg)};
  const pics=new Set();
  let comparisons=0, samples=0;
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
        for(const [j,tick] of (tab==='play'?[0]:[0,9,14,19,25,44,120]).entries()){
          el('phase').value=j;
          el('phase').dispatchEvent(new Event('input'));
          if(tab==='signal')check(el('markers').textContent===String(tick),'wrong time');
        for(const side of ['before','after']){
          const img=el(side);
          await img.decode();
          const expected=tab==='play'?'tour/'+side+'-'+point+'-'+w+'.jpg':
            'signal/'+side+'-'+op.value+'-'+(point==='near'?2:1)+'-'+tick+'.png';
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
  check(comparisons===74&&pics.size===148,'missing cases');
  document.querySelector('[data-page=edge]').click();
  const file=location.protocol==='file:';
  const draws={};
  for(const c of ['left','right']){
    const ctx=el(c).getContext('2d'),draw=ctx.drawImage.bind(ctx);
    ctx.drawImage=(img,...coords)=>{draws[c]=[img,...coords];draw(img,...coords)};
  }
  const source=document.createElement('canvas');
  source.width=672;source.height=96;
  const ctx=source.getContext('2d',{willReadFrequently:true});
  for(const key in pictures){
    const [mode,seat,angle]=key.split('-');
    select('surface',mode);select('seat',seat);select('angle',angle);
    for(const [index,c] of ['left','right'].entries()){
      const img=pictures[key][index];
      await img.decode();
      check(img.naturalWidth===672&&img.naturalHeight===96,'strip size');
      ctx.drawImage(img,0,0);
      for(const part of [0,2]){
        select('cast',String(part));
        for(let i=0;i<21;i++){
          el('tick').value=i+102;
          el('tick').dispatchEvent(new Event('input'));
          const [actual,...coords]=draws[c];
          check(actual===img&&coords.join()===[i*32,part*24,32,24,0,0,32,24].join(),'crop coordinates');
          if(!file){
            const original=ctx.getImageData(i*32,part*24,32,24).data;
            const crop=el(c).getContext('2d').getImageData(0,0,32,24).data;
            check(original.every((v,j)=>v===crop[j]),'wrong crop');
          }
          if(i===10){
            check(el('lost').textContent==='C3','wrong recipient');
            if(mode==='narrow'&&angle==='7')
              check(el('held').textContent===(part?'23 → 30':'1 → 1'),'colour control');
          }
          if(!index)samples++;
        }
      }
    }
    check(document.documentElement.scrollWidth<=innerWidth,'crop overflow');
  }
  check(samples===336,'edge samples');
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
            assert page.locator('#divider').input_value()=='21'
            result=page.evaluate(CHECK)
            assert not errors,errors
            print(result,flush=True)
            results.append(result)
            page.close()
        # file:// permits drawing, but does not allow canvas readback.
        # Serve the very same bytes from one intercepted origin to compare RGBA.
        page=browser.new_page()
        def local(route):
            path=route.request.url.split('test/',1)[-1]
            asset=(ROOT/path).resolve()
            assert asset.is_relative_to(ROOT)
            if asset.is_file():
                route.fulfill(path=asset)
            else:
                route.fulfill(status=404,body='missing')
        page.route('https://loomshade.test/**',local)
        page.goto('https://loomshade.test/index.html')
        pixels=page.evaluate(CHECK)
        page.close()
        report=dict(pixelReadback=pixels,browser=browser.version,results=results,
                    files={f:sha256((ROOT/f).read_bytes()).hexdigest() for f in FILES})
    (ROOT/'viewer.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())


if __name__=='__main__':
    verify()
