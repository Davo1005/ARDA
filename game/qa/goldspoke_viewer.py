"""Exercise the local Frostwheel gallery and verify each archived image."""
import argparse
import gzip
import math
import hashlib
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]/'verification'/'arda-worlds'/'goldspoke'


def inputs(refresh):
    proof=json.loads((ROOT/'views/visibility.json').read_bytes())
    paths=set()
    for phase,edition in proof['editions'].items():
        for name,shot in edition['shots'].items():
            for prefix in ('','canvas/'):
                if prefix and 'canvas' not in shot:
                    continue
                rel=phase+'/'+prefix+name+'.webp'
                paths.add(rel)
                digest=hashlib.sha256((ROOT/'views'/rel).read_bytes()).hexdigest()
                assert digest == (shot['canvas'] if prefix else shot)['sha256']
    assert len(paths)==156
    whole=json.loads(gzip.decompress((ROOT/'routes/after-keyboard.json.gz').read_bytes()))
    trace=[]
    for stop in whole['stops']:
        x,_,z,_=whole['frames'][stop['frame']]
        trace.append([round(x,3),round(z,3)])
    map_file=ROOT.parents[2]/'work/full-game/PrismYard.Server/wwwroot/assets/maps/montreal.json'
    walls=[[b[k] for k in ('x','z','w','d')] for b in json.loads(map_file.read_bytes())['blocks']
           if b['id'].startswith(('transom-','velo-'))]
    cameras={}
    for key,row in proof['editions']['after']['shots'].items():
        if key.endswith('-s-1x'):
            cameras[row['tag']]=[row['x'],row['z'],round(-math.degrees(row['yaw']),3),'canvas' in row]
    data='const route = '+json.dumps(dict(track=trace,walls=walls,views=cameras),indent=2)+';\n'
    if refresh:
        (ROOT/'route.js').write_bytes(data.encode())
    assert (ROOT/'route.js').read_text()==data
    return paths


def review(browser,width,output,paths):
    page=browser.new_page(viewport={'width':width,'height':840},has_touch=width==320)
    errors=[]
    page.on('pageerror',lambda exc:errors.append(str(exc)))
    page.on('requestfailed',lambda q:errors.append(q.url))
    page.goto((ROOT/'index.html').as_uri())
    click=page.tap if width==320 else page.click
    page.locator('#new').evaluate('i=>i.decode()')
    page.screenshot(path=output/f'{width}.png',full_page=True)
    assert page.locator('.tools button').evaluate_all("bs=>bs.every(b=>b.clientWidth>=b.scrollWidth)")
    for tag in ['exit','rail','studio','turn']:
        click(f'[data-go="{tag}"]')
        assert page.input_value('#view')==tag
        assert page.locator('#marker').get_attribute('transform').startswith('translate(')
    click('#past')
    assert page.input_value('#split')=='100'
    click('#both')
    page.locator('#split').press('ArrowRight')
    assert page.input_value('#split')=='51'
    click('#now')
    click('#canvas')
    assert '/canvas/' in page.locator('#new').get_attribute('src')
    click('#prev')
    assert page.input_value('#view')=='home' and not page.is_disabled('#canvas')
    click('#prev')
    assert page.input_value('#view')=='studio' and page.is_disabled('#canvas')
    assert '/canvas/' not in page.locator('#new').get_attribute('src')
    click('#next')
    click('#strip button:nth-child(2)')
    assert page.input_value('#view')=='entry'
    frames=page.evaluate("""async()=>{
      const names=[];
      const each=async()=>{
        for(let i=0;i<2;i++){
          for(let j=0;j<($('canvas').ariaPressed==='true'?1:2);j++){
            for (const img of [$('old'),$('new')]){
              await img.decode();
              if(img.naturalWidth!==640||img.naturalHeight!==360)throw Error('Photo dimensions');
              names.push(img.src.split('/views/')[1]);
            }
            if(document.documentElement.scrollWidth>innerWidth)throw Error('Overflow');
            if ($('canvas').ariaPressed!=='true') $('lens').click();
          }
          $('stance').click();
        }
      };
      for(const b of $('strip').children){
        b.click();
        await each();
        if(!$('canvas').disabled){
          $('canvas').click();
          await each();
          $('canvas').click();
        }
      }
      return names;
    }""")
    assert len(frames)==len(paths) and set(frames)==paths and not errors, errors
    page.close()
    return dict(width=width,photos=len(frames),touchEmulation=width==320,errors=errors)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    parser.add_argument('--refresh',action='store_true',help='Update the map from keyboard stops, room walls and measured cameras')
    args=parser.parse_args()
    args.output.mkdir(exist_ok=True,parents=True)
    paths=inputs(args.refresh)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome') as chrome:
        report=[review(chrome,w,args.output,paths) for w in (1120,320)]
    (args.output/'viewer.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
    print(report)
