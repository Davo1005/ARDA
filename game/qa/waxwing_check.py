"""Compare the Coil mail route and check the envelope, feed and perforated proof."""
import argparse
import base64
from pathlib import Path

from playwright.sync_api import sync_playwright

from frontline_render_check import write
from icewire_check import PAIR
from lampline_check import OPEN
from vellum_check import SETUP

ROUTE = """async ()=>{
    const {crewView,machineLog,coverView,platformViews,returnCrossing,fieldStory}=
        await import('/frontline-tour.js');
    const w='tokyo', scene=view.scene;
    const van=crewView(w,scene), cover=coverView(w,scene), machine=machineLog(w,scene);
    const panels=platformViews(w,scene,returnCrossing(w,scene),false);
    const routes=[van,van.alternate,cover,machine,machine.alternate,...panels];
    const story=fieldStory(w,van,cover,machine,panels);
    const key=({x,z,yaw,name,detailHeight,lowPanel})=>({x,z,yaw,name,
        height:detailHeight??0,low:lowPanel??(name===van.name || name===machine.name)});
    const lookup=rows=>Object.fromEntries(rows.map(p=>[p.name,key(p)]));
    return {routes:lookup(routes),stops:lookup(story?.views??[]),
        van:story?.views[0] && key(story.views[0]), stamp:story?.views[2] && key(story.views[2]),
        stages:story?.views.map(v=>v.waxwing).filter(Boolean)??[]};
}"""

# Inspect the actual faces supplied to the renderer. An intentionally stale
# offer, send, or receipt must never reach a match or the reverse reader.
INSTRUMENT = """()=>{
    const hook=view.scene.viewFaces;
    window.frameFaces=[];
    view.scene={...view.scene,viewFaces(...args){
        const result=hook?.(...args);
        window.frameFaces=result??[];
        return result;
    }};
    window.layers=async count=>{
        const n=count??frameFaces.length;
        const bytes=new TextEncoder().encode(JSON.stringify(frameFaces.slice(0,n)));
        const digest=await crypto.subtle.digest('SHA-256',bytes);
        return {count:n,hash:Array.from(new Uint8Array(digest)).join('.')};
    };
    window.delivery=(camera,active,stage,elapsed,still)=>{
        const player={...camera,waxwing:{stage,elapsed,still}};
        const args={now:4500,yaw:camera.yaw,players:[],active,canvas:view.canvas};
        const call=p=>hook?.(camera,boardingEyeHeight(camera),{...args,player:p})??[];
        const base=call(camera), actual=call(player);
        if(JSON.stringify(base)!==JSON.stringify(actual.slice(0,base.length)))throw Error('Changed scene layers');
        return actual.slice(base.length);
    };
}"""
DRAW = """()=>{
    const baseDraw=draw;
    window.draw=q=>{
        const camera={...q.camera,y:q.height};
        if(q.mail)camera.waxwing=q.mail;
        if(q.active){
            view.exploreMagnified=false;
            view.render({...camera,team:'cyan',modelId:'fitter',activeSlot:19},[],camera.yaw,q.timeMs,true);
        }else baseDraw({...q,camera});
    };
}"""
SCORE = """({key,count})=>{
    const {shift,changed}=deltas[key];
    let visible=0,strong=0,x0=1280,y0=720,x1=-1,y1=-1;
    for(let i=0;i<shift.length;i++){
        if(shift[i])visible++;
        if(shift[i]<32)continue;
        const x=i%1280,y=(i-x)/1280;
        x0=Math.min(x,x0);x1=Math.max(x,x1);y0=Math.min(y,y0);y1=Math.max(y,y1);
        if(shift[i]>=72)strong++;
    }
    delete deltas[key];
    const result={changed,visible,distinct:changed,strong,retained:count,faces:frameFaces.length-count,
        bounds:changed?[x0,y0,x1,y1]:null};
    if(key==='receipt-2x'){
        // The upper bar of 7 is full width. Underneath it the left side
        // must stay paper-coloured and the diagonal must stay inked.
        const rgb=view.ctx.getImageData(0,0,1280,720).data;
        const dark=(x,y)=>rgb[(1280*y+x)*4]<100;
        result.seven=[dark(659,420),dark(659,434),dark(678,434)];
    }
    return result;
}"""


def cameras(route):
    stops, retained = route['stops'], route['routes']
    assert route['stages'] == ['offer', 'send', 'receipt']
    poses, details = {}, {}

    def add(key, pose, zoom=False, stage=None, elapsed=0, still=False, active=False):
        camera = dict(id='waxwing-camera', x=pose['x'], z=pose['z'], y=0, yaw=pose['yaw'],
                      crouching=bool(zoom and pose['low']), magnify=zoom)
        height = pose['height'] if zoom else 0
        mail = dict(stage=stage, elapsed=elapsed, still=still) if stage else None
        poses[key] = dict(camera=camera, actors=[], timeMs=4500, height=height, mail=mail, active=active)
        details[key] = dict(site=pose['name'], zoom=2 if zoom else 1, stage=stage, elapsed=elapsed,
                            reduced=still, active=active)

    add('van', route['van'])
    add('stamp-2x', route['stamp'], True)
    for key, site in [('courier-lockers', 'Courier lockers'),
                      ('letters', 'Two letters'), ('paper-crane', 'Paper crane'), ('wing-scan', 'Wing scan'),
                      ('wing', 'Hand slot'), ('optic', 'Sorter'), ('canopy', 'Umbrella stall'),
                      ('kite', 'Kite stall'), ('parcel-hold', 'Parcel hold'), ('sorting-tray', 'Sorting tray'),
                      ('locker-row', 'Locker row'), ('sealed-letter', 'Sealed letter')]:
        pose = stops.get(site) or retained[site]
        add(key, pose)
        if key in ('letters', 'paper-crane', 'wing-scan', 'wing', 'optic', 'canopy', 'kite', 'sealed-letter'):
            add(key+'-2x', pose, True)
    add('gate', dict(name='Dispatch gate', x=0, z=-16, yaw=0))
    add('letters-north', dict(name='Other side', x=3.93, z=-13.51, yaw=3.141592653589793))
    slot = stops['Hand slot']
    for key, stage, elapsed in [('offer', 'offer', 0), ('send-700', 'send', 700),
                                ('send-1600', 'send', 1600), ('receipt', 'receipt', 2100)]:
        for zoom in (False, True):
            add(key+('-2x' if zoom else ''), slot, zoom, stage, elapsed)
    add('reduced-send', slot, False, 'send', 700, still=True)
    add('match', slot, False, 'offer', active=True)
    assert len(poses) == 34
    return poses, details


def verify_hooks(page, poses):
    controls = page.evaluate("""({wing,optic})=>{
        const at=(stage,elapsed,still=false)=>delivery(wing,false,stage,elapsed,still);
        const result={};
        for(const stage of ['offer','send','receipt']){
            result['active-'+stage]=delivery(wing,true,stage,700,false).length;
            result['reverse-'+stage]=delivery(optic,false,stage,700,false).length;
        }
        const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
        result.still=same(at('send',700,true),at('receipt',0));
        result.offered=same(at('offer',0),at('offer',300,true));
        result.complete=same(at('send',2100),at('receipt',0));
        return result;
    }""", dict(wing=poses['wing']['camera'], optic=poses['optic']['camera']))
    for name, result in controls.items():
        assert result == (0 if '-' in name else True), (name, result)
    return controls


def compare(pages, mode, report, output, singles):
    old, new = pages
    scores = report['renders'][mode] = {}
    for page in pages:
        page.evaluate('gpu=>setPass(gpu)', mode == 'WebGL')
    for key, pose in report['poses'].items():
        detail = report['details'][key]
        name = mode.lower() + '-' + key + '.jpg'
        title = f'{mode} · {key.upper().replace("-", " ")}'
        if key in ('reduced-send', 'match'):
            for page in pages:
                page.emulate_media(reduced_motion='reduce' if detail['reduced'] else 'no-preference')
        before = old.evaluate("q=>{draw(q);return view.canvas.toDataURL()}", {**pose, 'mail': None})
        pair = new.evaluate(PAIR, dict(q=pose, prior=before, key=key, title=title))
        (output / name).write_bytes(base64.b64decode(pair))
        report['photos'].append(name)
        if singles:
            photo = new.evaluate("()=>view.canvas.toDataURL('image/jpeg',.94).split(',')[1]")
            (singles / name).write_bytes(base64.b64decode(photo))
        layers = old.evaluate('()=>layers()')
        if not layers['count'] or layers != new.evaluate('n=>layers(n)', layers['count']):
            report['issues'].append(f'{mode} {key} changed existing scene layers')
        row = scores[key] = new.evaluate(SCORE, dict(key=key, count=layers['count']))
        if detail['stage'] and not detail['active']:
            if not row['faces'] or row['distinct'] < 128 or row['strong'] < 32:
                report['issues'].append(f'{mode} {key} missing mail')
        elif row['faces'] or row['changed']:
            report['issues'].append(f'{mode} {key} changed')
    if scores['receipt-2x']['seven'] != [True, False, True]:
        report['issues'].append(f'{mode} unreadable 7')
    print(mode, len(scores), 'views', report['issues'], flush=True)


def check(before, after, output, singles):
    output.mkdir(parents=True, exist_ok=True)
    if singles:
        singles.mkdir(parents=True, exist_ok=True)
    report = dict(issues=[], photos=[], renders={}, method=(
        'Matched 1280 × 720 views. The 2× shots use the Explore lens and low-panel or height adjustment. '
        'The baseline has no delivery state. Visible, distinct and strong count full-frame pixels with '
        'an RGB channel shift of 1, 32 and 72. Changed uses the distinct threshold. '
        'The match deliberately receives an offer to check that the moving paper stays out of play.'))
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        pages = [browser.new_page(viewport=dict(width=1280, height=720)) for _ in range(2)]
        for edition, page, url in zip(('before', 'after'), pages, (before, after), strict=True):
            page.goto(url.rstrip('/') + '/health')
            report[edition] = page.evaluate(OPEN.replace('gyumri', 'tokyo'))
            route = page.evaluate(ROUTE)
            assert report.setdefault('retained', route['routes']) == route['routes']
        poses, details = cameras(route)
        report.update(poses=poses, details=details)
        for edition, page in zip(('before', 'after'), pages, strict=True):
            page.evaluate(INSTRUMENT)
            report[edition+'Art'] = page.evaluate(SETUP.replace('/* REGION */', '()=>null'), dict(
                poses=poses, world='tokyo', ids=[], prefix='', labels=[], existing={}))
            page.evaluate(DRAW)
        assert report['beforeArt'] == report['afterArt']
        report['checks'] = verify_hooks(pages[1], poses)
        for mode in ('WebGL', 'Canvas'):
            compare(pages, mode, report, output, singles)
    write(output / 'waxwing.json', report)
    assert len(report['photos']) == 68 and not report['issues'], report['issues']


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('output', type=Path)
    parser.add_argument('--singles', type=Path, help='Optional separate directory for full-size final shots')
    args = parser.parse_args()
    check(args.before, args.after, args.output, args.singles)
