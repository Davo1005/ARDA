"""Verify the Twinfoil comparison from disk on desktop and narrow layouts."""
from hashlib import sha256
import gzip
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/twinfoil'
FILES=('index.html','twinfoil.css','twinfoil.js','samples.js')

def prepare():
    raw=json.loads(gzip.decompress((ROOT/'posts/frames.json.gz').read_bytes()))
    visits=json.loads((ROOT/'tour/tour.json').read_bytes())['loops']
    report=dict(visits={r['width']:r['visits'] for r in visits},photos={},turns={})
    left,right=[raw[tag]['fixed']['records'] for tag in ('before','after')]
    for mode,shots in left.items():
        selected=report['photos'][mode]={}
        for key in ('post-north','post-south','ab-a8-aim-42','ab-c8-aim-42','ab-a8-aim-44'):
            old=shots[key]['30']
            selected[key]=[old[k] for k in ['cx','cy','range','width','split']]+[right[mode][key]['30']['split']]
    for mode,shots in raw['before']['turn']['records'].items():
        groups=[k.split('/')[0] for k in list(shots)[::17]]
        labels=[k.replace('-aim-',' · ').replace('-',' ').upper() for k in groups]
        assert report.setdefault('seats',labels)==labels
        rows=report['turns'][mode]=[]
        for i,k in enumerate(groups):
            pair=[]
            for tag in ['before','after']:
                frame=raw[tag]['turn']['records'][mode]
                keys=[f'{k}/{n}' for n in range(-8,9)]
                assert list(frame)[i*17:i*17+17]==keys
                pair.append([int(bool(frame[label]['30']['split'])) for label in keys])
            rows.append(pair)
    (ROOT/'samples.js').write_bytes(('const ledger='+json.dumps(report,ensure_ascii=False)+';\n').encode())


CHECK="""async ()=>{
  const check=(ok,msg)=>{if(!ok)throw Error(msg)};
  const pics=new Set();
  let comparisons=0, samples=0;
  const select=(id,value)=>{
    el(id).value=value;
    el(id).dispatchEvent(new Event('change'));
  };
  for(const tab of ['posts','play']){
    document.querySelector('[data-page="'+tab+'"]').click();
    for(const op of el('mode').options){
      select('mode',op.value);
      for(const place of el('eye').options){
        const point=place.value;
        select('eye',point);
        const [w,h]=dims[op.value];
        for(const side of ['before','after']){
          const img=el(side);
          await img.decode();
          const expected=tab==='play'?'tour/'+side+'-'+point+'-'+w+'.jpg':
            'posts/'+side+'-'+op.value+'-'+point+'.png';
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
  check(comparisons===48 && pics.size===96,'missing cases');
  document.querySelector('[data-page=turn]').click();
  let before=0,after=0;
  const file=location.protocol==='file:';
  const draws={};
  for(const c of ['left','right']){
    const ctx=el(c).getContext('2d'),draw=ctx.drawImage.bind(ctx);
    ctx.drawImage=(img,...coords)=>{draws[c]=[img,...coords];draw(img,...coords)};
  }
  const source=document.createElement('canvas');
  source.width=289;source.height=156;
  const ctx=source.getContext('2d',{willReadFrequently:true});
  for(const mode of el('surface').options){
    select('surface',mode.value);
    for(const [index,c] of ['left','right'].entries()){
      const img=pictures[mode.value][index];
      await img.decode();
      check(img.naturalWidth===289&&img.naturalHeight===156,'strip size');
      ctx.drawImage(img,0,0);
      for(const op of el('seat').options){
        select('seat',op.value);
        for(let i=0;i<17;i++){
          el('tick').value=i-8;
          el('tick').dispatchEvent(new Event('input'));
          const [actual,...coords]=draws[c];
          check(actual===img&&coords.join()===[i*17,+op.value*13,17,13,0,0,17,13].join(),'crop coordinates');
          if(!file){
          const original=ctx.getImageData(i*17,+op.value*13,17,13).data;
          const crop=el(c).getContext('2d').getImageData(0,0,17,13).data;
          check(original.every((v,j)=>v===crop[j]),'wrong crop');
          }
          check(el('lost').textContent==='0','loss');
          if(index===0){
            samples++;
            before+=+(el('outA').textContent==='Առանձին');
            after+=+(el('outB').textContent==='Առանձին');
          }
        }
      }
    }
    check(document.documentElement.scrollWidth<=innerWidth,'crop overflow');
  }
  check(samples===612&&before===374&&after===462,'wrong split count');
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
        page.route('https://twinfoil.test/**',local)
        page.goto('https://twinfoil.test/index.html')
        pixels=page.evaluate(CHECK)
        page.close()
        report=dict(pixelReadback=pixels,browser=browser.version,results=results,
                    files={f:sha256((ROOT/f).read_bytes()).hexdigest() for f in FILES})
    (ROOT/'viewer.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())


if __name__=='__main__':
    verify()
