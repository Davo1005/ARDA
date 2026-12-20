"""Build and test the self-contained Sunplume comparison, including all 48 pairs."""
import argparse
import hashlib
import json
from pathlib import Path

from playwright.sync_api import sync_playwright


ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/sunplume'


def build():
    v=json.loads((ROOT/'views/visibility.json').read_bytes())
    data={}
    for key in v['views']:
        rows=[]
        for era in ('before','after'):
            row=v['editions'][era]['shots'][key]
            p=ROOT/'views'/era/(key+'.webp')
            assert row['photo'] and hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256']
            rows.append(row)
        assert all(rows[0][k]==rows[1][k] for k in ('x','z','yaw','zoom','crouch'))
        item={k:round(row[k],2) for k in ('x','z')}
        for name in ('yard','ramp','copper','key','bowl'):
            item[name]=[r[name]['strong'] for r in rows]+[r['plain'][name]['strong'] for r in rows]
        data[key]=item
    assert len(data)==48
    return 'const shots='+json.dumps(data,separators=(',',':'))+';\n'


def check(browser,output,width):
    shots=json.loads(build()[len('const shots='):-2])
    page=browser.new_page(viewport={'width':width,'height':880},reduced_motion='reduce')
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('request',lambda r:errors.append(r.url) if not r.url.startswith('file:') else None)
    page.goto((ROOT/'index.html').as_uri())
    page.set_default_timeout(6500)

    def photo(name):
        page.evaluate('()=>document.getElementById("photo").decode()')
        assert page.locator('#photo').get_attribute('src')==f'film/{name}.webp'
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')

    photo('seal')
    for name in ('before-jar','before-rack','whole','seal'):
        page.locator(f'#gallery [data-id="{name}"]').click()
        photo(name)
    page.locator('#lock').click()
    photo('choose')
    page.screenshot(path=output/f'shop-{width}.png',full_page=True)
    page.locator('#left').click()
    photo('one')
    page.keyboard.press('1')
    page.locator('#right').click()
    photo('two')
    page.locator('#picks button').first.click()
    page.locator('#middle').click()
    photo('whole')
    page.locator('#picks button').first.click()
    page.evaluate('()=>Promise.all([$("old").decode(),$("new").decode()])')
    assert page.locator('#n1').inner_text()==str(shots['turn-s-2x']['yard'][1])
    page.screenshot(path=output/f'path-{width}.png',full_page=True)
    for side,n in [('before','100'),('after','0')]:
        page.locator('#'+side).click()
        assert page.locator('#slider').input_value()==n
    page.locator('#split').click()
    assert abs(int(page.locator('#slider').input_value())-50)<=1
    page.locator('#back').click()
    assert page.locator('#point').input_value()=='corridor'
    page.locator('#next').click()
    count=page.evaluate("""async()=>{
      let n=0;
      for(const [key,data] of Object.entries(shots)){
        const [tag,poseId,zoomId]=key.match(/^(.*)-([sc])-([12]x)$/).slice(1);
        point.value=tag;
        point.onchange();
        for(const [group,id] of Object.entries({pose:poseId,zoom:zoomId}))
          document.querySelector('#'+group+' [data-id="'+id+'"]').click();
        for(const name of ['yard','ramp','copper','key','bowl']){
          $('object').value=name;$('object').onchange();
          for(const i of [0,1])if(Number($('n'+i).textContent)!==data[name][i])throw Error(key);
        }
        for(const [id,era] of [['old','before'],['new','after']]){
          const img=$(id);
          await img.decode();
          if(!img.src.endsWith('/'+era+'/'+key+'.webp')||img.naturalWidth!==640||img.naturalHeight!==360)
            throw Error('Image '+key);
          n++;
        }
        if(document.documentElement.scrollWidth>innerWidth)throw Error('Layout '+key);
      }
      return n;
    }""")
    assert count==96 and not errors,errors
    page.locator('#tabs button').first.click()
    page.locator('#film').click()
    photo('sunplume')
    page.emulate_media(reduced_motion='no-preference')
    page.locator('#restart').click()
    page.keyboard.press('Digit1')
    page.keyboard.press('Digit2')
    photo('sunplume')
    page.locator('#picks button').first.click()
    photo('whole')
    page.close()
    assert not errors,errors
    return dict(width=width,photos=count,pairs=count//2,errors=errors)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    parser.add_argument('--refresh',action='store_true')
    opts=parser.parse_args()
    opts.output.mkdir(parents=True,exist_ok=True)
    script=build()
    if opts.refresh:
        (ROOT/'frames.js').write_bytes(script.encode())
    assert (ROOT/'frames.js').read_text()==script
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--disable-gpu']) as browser:
        rows=[check(browser,opts.output,width) for width in (320,1120)]
    print(rows)
    (opts.output/'viewer.json').write_bytes((json.dumps(rows,indent=2)+'\n').encode())
