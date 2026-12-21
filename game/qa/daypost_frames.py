"""Check the visible radio window against the model used by Explore."""
from argparse import ArgumentParser
from pathlib import Path
import json

from playwright.sync_api import expect, sync_playwright
from platform_tour_check import OBSERVE

ROOT = Path(__file__).resolve().parents[1]/'verification/arda-worlds/daypost'
SIZES = [(320,568),(390,844),(412,915),(768,1024),(844,390),(1120,790),(1366,768),(1920,1080)]
BOUNDS = """async () => {
    const {eyeHeight}=await import('/movement-stance.js');
    const {x,z,yaw,crouch,zoom}=visit;
    const eye=eyeHeight({y:visit.y,crouching:crouch});
    const canvas=document.querySelector('#inspect-view'),box=canvas.getBoundingClientRect();
    const {width:w,height:h}=canvas;
    const f=Math.min(w*.77,h*1.25)*(zoom?2:1);
    const id='frontline-salvage',mesh=radioScene.meshes.find(m=>m.id===id);
    const kit=radioScene.instances.find(p=>p.mesh===id);
    if(kit.rotationY!==0)throw Error('Radio turned');
    const parts={badge:[],dial:[]};
    for(const [a,b,c] of mesh.vertices){
        const [u,v,d]=[a,b,c].map((n,i)=>n*kit.scale[i]);
        let group;
        if(Math.abs(u+.59535)<.223&&Math.abs(v-1.395)<.238&&d<-.404&&d>-.417)
            group=parts.badge;
        else if(Math.abs(u-.225)<.235&&Math.abs(v-1.37)<.235&&d<=-.369&&d>-.38)
            group=parts.dial;
        else continue;
        const dx=u+kit.position[0]-x,dz=d+kit.position[2]-z;
        const depth=dz*Math.cos(yaw)+dx*Math.sin(yaw);
        const px=w/2+f*(dx*Math.cos(yaw)-dz*Math.sin(yaw))/depth;
        const py=h/2+f*(eye-v-kit.position[1])/depth;
        group.push([box.left+box.width*px/w,box.top+box.height*py/h]);
    }
    const result={zoom,canvas:[w,h]};
    const action=document.querySelector('#inspect-expand').getBoundingClientRect();
    for(const [name,vertices] of Object.entries(parts)){
        const xs=vertices.map(v=>v[0]),ys=vertices.map(v=>v[1]);
        const extent=[Math.min(...xs),Math.min(...ys),Math.max(...xs),Math.max(...ys)];
        const [left,top,right,bottom]=extent;
        const margin=Math.min(left-Math.max(0,box.left),top-Math.max(0,box.top),
            Math.min(box.right,innerWidth)-right,Math.min(box.bottom,innerHeight)-bottom);
        const overlap=action.width>0 && action.left<right && action.right>left &&
            action.top<bottom && action.bottom>top;
        result[name]={vertices:vertices.length,margin:+margin.toFixed(2),overlap,
            width:+(right-left).toFixed(2),height:+(bottom-top).toFixed(2)};
    }
    return result;
}"""


def capture(browser,url,w,h):
    touch = min(w,h)<=390 or w<=768
    page=browser.new_page(viewport=dict(width=w,height=h),is_mobile=touch,has_touch=touch,
                          reduced_motion='reduce')
    page.set_default_timeout(8500)
    errors=[]
    page.on('pageerror',lambda error:errors.append(str(error)))
    page.goto(url.rstrip('/')+'/?world=observatory',wait_until='domcontentloaded')
    page.locator('#arda-intro-skip').click()
    page.evaluate(OBSERVE.replace('window.visit =','window.radioScene=this.scene; window.visit ='))
    expect(page.locator('#inspect-lobby')).to_have_attribute('data-world-key','observatory',timeout=18000)

    def press(key):
        button=page.locator('#inspect-'+key)
        if touch:
            button.tap()
        else:
            button.press('Enter')

    def measure(stage):
        page.wait_for_function('!visit.zoom && !visit.crouch && Math.abs(visit.x-8.018)<1e-5')
        page.wait_for_function("document.querySelector('#inspect-sun').dataset.stage==='"+stage+"'")
        page.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
        return page.evaluate(BOUNDS)

    press('lobby')
    page.wait_for_function("window.arena?.world==='observatory' && window.visit?.zoom===false")
    press('story')
    letter=measure('letter')
    press('magnify')
    page.wait_for_function('visit.zoom && visit.crouch')
    detail=page.evaluate(BOUNDS)
    for _ in range(8):
        press('story')
    press('story-other')
    press('story')
    clear=measure('clear')
    page.close()
    assert not errors,errors
    return dict(screen=[w,h],touch=touch,letter=letter,manual=detail,clear=clear)


def verify(rows):
    assert [tuple(row['screen']) for row in rows]==SIZES
    for row in rows:
        for name in ('badge','dial'):
            for step in ('letter','clear'):
                part=row[step][name]
                assert part['vertices']>80 and min(part['width'],part['height'])>10
                assert part['margin']>0 and not part['overlap'],(row['screen'],step,name,part)
        assert row['manual']['zoom'] and not row['clear']['zoom'] and not row['letter']['zoom']


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--url',help='Capture on this server. Omit to verify the saved file.')
    args=parser.parse_args()
    file=ROOT/'frames.json'
    if args.url:
        rows=[]
        with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
            for w,h in SIZES:
                row=capture(browser,args.url,w,h)
                print(w,h,row['letter']['badge'],row['clear']['dial'],flush=True)
                rows.append(row)
        verify(rows)
        file.write_bytes((json.dumps(rows,indent=2)+'\n').encode())
    verify(json.loads(file.read_bytes()))
    print('Radio bounds verified on eight browser sizes.')
