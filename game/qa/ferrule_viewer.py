"""Exercise the local Frostwheel gallery and verify each archived image."""
import argparse
import math
import hashlib
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]/'verification'/'arda-worlds'/'ferrule'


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
    assert len(paths)==168
    hits={}
    angles=json.loads((ROOT/'checks/angles.json').read_bytes())
    poses=json.loads((ROOT/'checks/angle-views.json').read_bytes())['rows']
    for key,row in proof['editions']['after']['shots'].items():
        if not row.get('shot'):
            continue
        ref=angles[row['shot']]
        assert math.isclose(ref['yaw'],row['yaw']) and row['clear']==(ref['wall'] is None)
        assert min(poses[row['shot']]['after'])>0
        x,y,z=ref['start']
        assert (x,z)==(row['x'],row['z']) and math.isclose(y,1.25-.38*row['crouch'])
        if row['clear']:
            # Arena.TryTargetDistance uses the near edge of the cylinder.
            dx,dz=row['tx']-x,row['tz']-z
            sn,cs=math.sin(row['yaw']),math.cos(row['yaw'])
            distance=dx*sn+dz*cs-math.sqrt(.45**2-(dx*cs-dz*sn)**2)
        else:
            px,py,pz=ref['wall']
            assert math.isclose(py,y) and ref['mesh']
            distance=math.hypot(px-x,pz-z)
        # arena.js projects the eye at 1.33 m. Both actors have equal
        # stance so the horizontal game trace starts 8 cm below that.
        focal=min(640*.77,360*1.25)*row['zoom']
        height=100*(.5+focal*.08/(distance*360))
        assert 0<height<100
        hits[key]=dict(clear=row['clear'],repaired=ref['kind']=='gap',
                       offset=round(row['offset']*1000),metres=round(distance,5),
                       height=round(height,4))
    assert len(hits)==24
    data='const impacts = '+json.dumps(hits,indent=2)+';\n'
    if refresh:
        (ROOT/'angles.js').write_bytes(data.encode())
    assert (ROOT/'angles.js').read_text()==data
    return paths


def review(browser,width,output,paths):
    page=browser.new_page(viewport={'width':width,'height':840},has_touch=width==320)
    errors=[]
    page.on('pageerror',lambda exc:errors.append(str(exc)))
    page.on('requestfailed',lambda q:errors.append(q.url))
    page.goto((ROOT/'index.html').as_uri())
    click=page.tap if width==320 else page.click
    page.locator('#nowImg').evaluate('i=>i.decode()')
    page.screenshot(path=output/f'{width}.png',full_page=True)
    assert page.locator('.actions button').evaluate_all("bs=>bs.every(b=>b.clientWidth>=b.scrollWidth)")
    for pair in ['lip','back','rim']:
        page.select_option('#test',pair)
        assert page.input_value('#view')==pair
        assert page.is_visible('#halo')
        click('#far' if pair=='rim' else '#near')
        assert page.input_value('#view')==pair+'-open'
        assert page.inner_text('#tag')=='Հասնում է թիրախին'
        click('#near' if pair=='rim' else '#far')
    click('#spot')
    assert page.is_hidden('#halo')
    click('#spot')
    assert page.is_visible('#halo')
    click('#past')
    assert page.input_value('#split')=='100'
    click('#both')
    page.locator('#split').press('ArrowRight')
    assert page.input_value('#split')=='51'
    click('#now')
    click('#canvas')
    assert '/canvas/' in page.locator('#nowImg').get_attribute('src')
    click('#prev')
    assert page.input_value('#view')=='exit' and not page.is_disabled('#canvas')
    click('#canvas')
    assert '/canvas/' not in page.locator('#nowImg').get_attribute('src')
    click('#next')
    click('#strip button:nth-child(2)')
    assert page.input_value('#view')=='rim-open'
    frames=page.evaluate("""async()=>{
      const names=[];
      const each=async()=>{
        for(let i=0;i<2;i++){
          for(let j=0;j<($('canvas').ariaPressed==='true'?1:2);j++){
            for (const img of [$('old'),$('nowImg')]){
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
    parser.add_argument('--refresh',action='store_true',help='Recalculate the displayed contacts from the measured angles')
    args=parser.parse_args()
    args.output.mkdir(exist_ok=True,parents=True)
    paths=inputs(args.refresh)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome') as chrome:
        report=[review(chrome,w,args.output,paths) for w in (1120,320)]
    (args.output/'viewer.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
    print(report)
