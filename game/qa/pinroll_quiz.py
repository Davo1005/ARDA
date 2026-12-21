"""Verify the silent five-note exercise across 16 captured camera settings."""
from hashlib import sha256
import json
from pathlib import Path
from playwright.sync_api import sync_playwright


ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/pinroll'
OUT=ROOT/'heads'
TEST="""async () => {
  const check=(cond,name)=>{if(!cond)throw Error(name)};
  let cases=0;
  for(const size of el('size').options){
    el('size').value=size.value;
    el('size').dispatchEvent(new Event('change'));
    for(const face of group('[data-side]')){
      face.click();
      for(const power of group('[data-z]')){
        power.click();
        for(const prior of [false,true]){
          if(prior!==past)el('past').click();
          const name=[size.value,face.dataset.side,power.dataset.z].join('-');
          const img=el('frame');
          await img.decode();
          check(img.src.endsWith((prior?'before-':'after-')+name+'.webp'),name);
          check(img.naturalWidth===images[name].size[0]&&img.naturalHeight===images[name].size[1],name);
          for(const [i,answer] of ['up','down','up','down'].entries()){
            const focus=el('cursor').getBoundingClientRect();
            const rect=img.getBoundingClientRect(),[x,y]=row().centres[i+1];
            const a=rect.x+(x+.5)*rect.width/img.naturalWidth,b=rect.y+(y+.5)*rect.height/img.naturalHeight;
            check(a>focus.left&&a<focus.right&&b>focus.top&&b<focus.bottom,'marker '+name);
            el(answer==='up'?'down':'up').click();
            check(wrong&&note===i+1&&el('cursor').classList.contains('miss'),'wrong '+name);
            el(answer).click();
            check(!wrong&&note===i+2,'right '+name);
            check(document.documentElement.scrollWidth<=innerWidth,'overflow '+name);
          }
          check(el('up').disabled&&el('down').disabled&&el('cursor').hidden&&group('i.on').length===5,'finish');
          el('again').click();
          check(!wrong&&note===1&&!el('up').disabled&&!el('cursor').hidden,'replay');
        }
        cases++;
      }
    }
  }
  return cases;
}"""


def notes():
    evidence=json.loads((OUT/'report.json').read_bytes())['measurements']
    data={}
    for key,sides in evidence.items():
        size={'smooth-288':[288,136],'smooth-360':[360,204],
              'webgl-800':[800,450],'canvas-640':[640,360]}['-'.join(key.split('-')[:2])]
        data[key]=dict(size=size)
        for tag,shot in sides.items():
            data[key][tag]=dict(centres=shot['centres'],boxes=shot['boxes'][:5])
    return data


if __name__=='__main__':
    report=dict(results=[],files={})
    expected=notes()
    (OUT/'notes.js').write_bytes(('const images='+json.dumps(expected,separators=(',',':'))+';\n').encode())
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for width in (320,390,760,1280):
            page=browser.new_page(viewport=dict(width=width,height=800))
            errors=[]
            page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto((ROOT/'index.html').as_uri())
            page.locator('#mono').click()
            assert 'grayscale' in page.locator('#window').evaluate('node=>getComputedStyle(node).filter')
            page.locator('a[href="heads/index.html"]').click()
            assert page.evaluate('images')==expected
            count=page.evaluate(TEST)
            assert not errors and count==16,errors
            report['results'].append(dict(width=width,cases=count))
            page.close()
    for name in ('index.html','notes.js'):
        report['files'][name]=sha256((OUT/name).read_bytes()).hexdigest()
    (OUT/'browser.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
    print(report['results'])
