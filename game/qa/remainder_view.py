"""Validate the offline model viewer with real rendering, captures and inputs."""
from argparse import ArgumentParser
import json
from pathlib import Path

SAMPLE="""async ()=>{
  const c=document.createElement('canvas');
  c.width=384;c.height=192;
  const ctx=c.getContext('2d');
  ctx.drawImage(canvas,0,0,c.width,c.height);
  const data=ctx.getImageData(0,0,c.width,c.height).data;
  let ink=0,edge=0;
  for(let i=3;i<data.length;i+=4){
    if(data[i]<100)continue;
    ink++;
    const n=(i-3)/4,x=n%c.width,y=n/c.width|0;
    if(x===0||x===c.width-1||!y||y===c.height-1)edge++;
  }
  const hash=await crypto.subtle.digest("SHA-256",data);
  return [ink,edge,gl.getError(),Array.from(new Uint8Array(hash),n=>n.toString(16).padStart(2,'0')).join("")];
}"""


def verify(result):
    assert result['webgl']==2 and not result['external'] and result['fallback']
    assert result['interactions']==['turn','flip','pan','reset','keyboard']
    assert result['widths']==[320,390,568,1024,1366] and result['pictures']==66
    assert len(result['variants'])==187
    assert len({row[-1] for row in result['variants']})==187
    assert result['extremeAngles']==34
    pairs=set()
    for slot,finish,pixels,border,error,stamp in result['variants']:
        assert pixels>1000 and border==error==0 and len(stamp)==64
        pairs.add((slot,finish))
    assert pairs=={(slot,finish) for slot in range(18,35) for finish in range(11)}


def run(page,uri):
    errors=[]
    external=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
    page.on('request',lambda r:external.append(r.url) if not r.url.startswith('file:') else None)
    page.set_default_timeout(6500)
    page.goto(uri)
    def wait(slot,finish):
        page.wait_for_function("k=>canvas.dataset.ready===k",arg=f'{slot}-{finish}')
        assert not errors,errors
    def frame():
        page.evaluate("()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(()=>resolve(true))))")
        return page.evaluate(SAMPLE)[-1]
    wait(33,0)
    original=frame()
    box=page.locator('#view').bounding_box()
    def drag():
        x,y=box['x']+box['width']/2,box['y']+box['height']/2
        page.mouse.move(x,y)
        page.mouse.down()
        page.mouse.move(x+83,y+32,steps=3)
        page.mouse.up()
    drag()
    turned=frame()
    assert turned!=original
    page.locator('#flip').click()
    assert frame()!=turned
    page.locator('#plus').click()
    zoomed=frame()
    page.locator('#pan').click()
    drag()
    assert frame()!=zoomed
    page.locator('#reset').click()
    assert frame()==original
    page.locator('#view').focus()
    page.keyboard.press('ArrowLeft')
    assert frame()!=original
    page.keyboard.press('Home')
    assert frame()==original
    rows=[]
    pictures=0
    for slot in range(18,35):
        page.locator(f'[data-slot="{slot}"]').click()
        wait(slot,0)
        for finish in range(11):
            if finish:
                page.locator('#finish').select_option(str(finish))
                wait(slot,finish)
            pixels,border,error,stamp=page.evaluate(SAMPLE)
            assert pixels>1000 and not border and not error,(slot,finish,pixels,border,error)
            rows.append([slot,finish,pixels,border,error,stamp])
        for pitch in (1.54,-1.54):
            page.evaluate("b=>reset(1.57,b)",pitch)
            frame()
            pixels,border,error,_=page.evaluate(SAMPLE)
            assert pixels>100 and border==error==0,(slot,pitch,pixels,border,error)
        for choice in page.locator('#scene option').evaluate_all('list=>list.map(o=>o.value)'):
            page.locator('#scene').select_option(choice)
            page.evaluate("()=>Promise.all([...document.querySelectorAll('figure img')].map(i=>i.decode()))")
            pictures+=2
        print('Model',slot,'views',len(rows),'photos',pictures,flush=True)
    widths=[320,390,568,1024,1366]
    for width in widths:
        page.set_viewport_size(dict(width=width,height=740 if width!=568 else 320))
        for slot in range(18,35):
            page.evaluate('slot=>select(slot)',slot)
            wait(slot,0)
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"),(width,slot)
    page.add_init_script("""const get=HTMLCanvasElement.prototype.getContext;
        HTMLCanvasElement.prototype.getContext=function(k,...a){return k==='webgl2'?null:get.call(this,k,...a)}""")
    page.reload()
    page.locator('#still img').evaluate('i=>i.decode()')
    page.locator('#finish').select_option('10')
    assert page.locator('#still').is_visible() and not page.locator('#view').is_visible()
    assert not errors and not external,(errors,external)
    report=dict(webgl=2,extremeAngles=34,interactions=['turn','flip','pan','reset','keyboard'],widths=widths,
                variants=rows,pictures=pictures,external=False,fallback=True)
    verify(report)
    return report


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('out',type=Path)
    args=parser.parse_args()
    if not __debug__ or args.out.exists():
        parser.error('Use assertions and a fresh file.')
    from playwright.sync_api import sync_playwright
    uri=(Path(__file__).resolve().parents[1]/'verification/arda-worlds/remainder/index.html').as_uri()
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--disable-background-networking']) as browser:
        report=run(browser.new_page(viewport={'width':1240,'height':820}),uri)
        report.update(chrome=browser.version)
    args.out.parent.mkdir(parents=True,exist_ok=True)
    with args.out.open('x',encoding='utf8',newline='\n') as out:
        json.dump(report,out,indent=2)
        out.write('\n')
    print('Verified 187 offline models, rotation, pan, fallback and five viewport widths.')
