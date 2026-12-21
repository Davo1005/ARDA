"""Compare the shipped tug close-up and wide view to a browser-only framing trial."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json

from playwright.sync_api import expect, sync_playwright
from platform_tour_check import OBSERVE

ROOT = Path(__file__).resolve().parents[1]/'verification/arda-worlds/brineglass/framing'
SIZES = [(320,568),(390,844),(412,915),(768,1024),(844,390),(1120,790),(1366,768),(1920,1080)]
BOUNDS = """async () => {
    const {eyeHeight}=await import('/movement-stance.js');
    const {x,z,yaw,crouch,zoom}=visit;
    const eye=eyeHeight({y:visit.y,crouching:crouch});
    const canvas=document.querySelector('#inspect-view'),box=canvas.getBoundingClientRect();
    const {width:w,height:h}=canvas;
    const f=Math.min(w*.77,h*1.25)*(zoom?2:1);
    const id='frontline-salvage',mesh=tugScene.meshes.find(m=>m.id===id);
    const kit=tugScene.instances.find(p=>p.mesh===id);
    if(kit.rotationY!==0)throw Error('Pump turned');
    const parts={gauge:[],paint:[],high:[],low:[],fish:[]};
    for(const face of mesh.faces){
        const local=face.indices.map(i=>mesh.vertices[i].map((n,j)=>n*kit.scale[j]));
        let group;
        if(local.every(([u,v,d])=>Math.hypot(u+.5607,v-1.25895)<.205 && d<-.456 && d>-.465)){
            group=parts.gauge;
        }else if(face.material.startsWith('sn') && local.every(([u,v,d])=>d<-.429 && d>-.431)){
            group=parts.fish;
        }else if(local.every(([u,v,d])=>Math.abs(u-.764)<.11&&Math.abs(v-.664)<.17&&d<-.4289&&d>-.4301)){
            group=parts.low;
        }else if(local.every(([u,v,d])=>Math.abs(u-.655)<.055&&Math.abs(v-1.247)<.17&&d<-.3401&&d>-.3413)){
            group=parts.high;
        }else continue;
        const paint=group===parts.gauge && local.every(([u,v,d])=>
            d<-.4579 && d>-.4601 && Math.hypot(u+.5607,v-1.25895)<.168);
        for(const [u,v,d] of local){
            const dx=u+kit.position[0]-x,dz=d+kit.position[2]-z;
            const depth=dz*Math.cos(yaw)+dx*Math.sin(yaw);
            const px=w/2+f*(dx*Math.cos(yaw)-dz*Math.sin(yaw))/depth;
            const py=h/2+f*(eye-v-kit.position[1])/depth;
            const pt=[box.left+box.width*px/w,box.top+box.height*py/h];
            group.push(pt);
            if(paint)
                parts.paint.push(pt);
        }
    }
    const result={zoom,canvas:[w,h],eye,yaw:+yaw.toFixed(8),parts:{}};
    const action=document.querySelector('#inspect-expand').getBoundingClientRect();
    for(const [name,vertices] of Object.entries(parts)){
        const xs=vertices.map(v=>v[0]),ys=vertices.map(v=>v[1]);
        const left=Math.min(...xs),top=Math.min(...ys),right=Math.max(...xs),bottom=Math.max(...ys);
        const margin=Math.min(left-Math.max(0,box.left),top-Math.max(0,box.top),
            Math.min(box.right,innerWidth)-right,Math.min(box.bottom,innerHeight)-bottom);
        const overlap=action.width>0 && action.left<right && action.right>left &&
            action.top<bottom && action.bottom>top;
        result.parts[name]={vertices:vertices.length,margin:+margin.toFixed(2),overlap,
            width:+(right-left).toFixed(2),height:+(bottom-top).toFixed(2)};
    }
    return result;
}"""


def capture(browser,url,w,h,trial):
    touch=min(w,h)<=390 or w<=768
    page=browser.new_page(viewport=dict(width=w,height=h),is_mobile=touch,has_touch=touch,
                          reduced_motion='reduce')
    page.set_default_timeout(9000)
    errors=[]
    page.on('pageerror',lambda error:errors.append(str(error)))
    if trial:
        def adjust(route):
            response=route.fetch()
            text=response.text()
            start='    const pump=flag(crew,"ready",'
            assert text.count(start)==1
            # Reuse one object for the timer list, choices and replay link.
            text=text.replace(start,'    crew={...crew,yaw:.026,detailHeight:-.34};\n'+start)
            route.fulfill(response=response,body=text)
        page.route('**/frontline-tour.js*',adjust)
    page.goto(url.rstrip('/')+'/?world=harbor',wait_until='domcontentloaded')
    page.locator('#arda-intro-skip').click()
    page.evaluate(OBSERVE.replace('window.visit =','window.tugScene=this.scene; window.visit ='))
    expect(page.locator('#inspect-lobby')).to_have_attribute('data-world-key','harbor',timeout=18000)

    def press(key,label=None):
        button=page.locator('#inspect-'+key)
        if label:
            expect(button).to_have_text(label)
        if touch:
            button.tap()
        else:
            button.press('Enter')

    def measure(stage,zoom):
        page.wait_for_function('zoom=>visit.zoom===zoom&&Math.abs(visit.x+3.529)<1e-5',arg=zoom)
        page.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
        result=page.evaluate(BOUNDS)
        if w in (320,390,1120):
            name=('trial' if trial else 'close' if zoom else 'wide')+f'-{w}-{stage}.jpg'
            raw=page.screenshot(path=ROOT/name,quality=92)
            result['file']=name
            result['sha256']=sha256(raw).hexdigest()
        return result

    press('lobby')
    page.wait_for_function("window.arena?.world==='harbor' && window.visit?.zoom===false")
    press('story','Follow the sand')
    data={}
    for stage in ('start','ready'):
        if stage=='ready':
            press('story-other','Signal tug')
            press('story-other','Fish')
            press('story','Tug glass')
        data[stage]=measure(stage,True)
        if not trial:
            press('magnify')
            data[stage+'Wide']=measure(stage,False)
            press('magnify')
            page.wait_for_function('visit.zoom')
    page.close()
    assert not errors,errors
    return data


def fits(part):
    return part['margin']>=0 and not part['overlap']


def report(rows):
    assert [tuple(row['screen']) for row in rows]==SIZES
    summary={}
    for mode in ('close','wide','trial'):
        records=[row['trial' if mode=='trial' else 'player'][key+('Wide' if mode=='wide' else '')]
                 for row in rows for key in ('start','ready')]
        for record in records:
            assert record['zoom']==(mode!='wide')
            assert record['parts']['paint']['vertices']==120
            assert all(p['vertices'] and p['width']>0 and p['height']>0 for p in record['parts'].values())
            if 'file' in record:
                assert record['sha256']==sha256((ROOT/record['file']).read_bytes()).hexdigest()
        summary[mode]={k:sum(fits(r['parts'][k]) for r in records) for k in records[0]['parts']}
        summary[mode]['all']=sum(all(fits(v) for v in r['parts'].values()) for r in records)
    return summary


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--url',help='Capture from this server. Omit to verify the saved comparison.')
    args=parser.parse_args()
    file=ROOT/'comparison.json'
    if args.url:
        ROOT.mkdir(exist_ok=True,parents=True)
        rows=[]
        with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
            for w,h in SIZES:
                player=capture(browser,args.url,w,h,False)
                trial=capture(browser,args.url,w,h,True)
                rows.append(dict(screen=[w,h],player=player,trial=trial))
                print(w,h,player['start']['parts']['paint'],flush=True)
        data=dict(rows=rows,summary=report(rows))
        file.write_bytes((json.dumps(data,indent=2)+'\n').encode())
    data=json.loads(file.read_bytes())
    assert data['summary']==report(data['rows'])
    print(data['summary'])
