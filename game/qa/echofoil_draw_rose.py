"""Diagnose Rosevault draw splits with the existing 20-frame camera driver."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json

from echofoil_draw import CHECK, IMAGES, OPEN, WAIT, sync_playwright, write

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/echofoil/render'
SCRATCH=Path('.local-check/echofoil-render')
CONTROL=ROOT.parents[1]/'turnleaf/checks/regression.json'
KEY='yerevan'
DETAILS=('house-rose.jpg','house-plank.jpg','house-linen.jpg')
# Observe genuine image events. For the controlled visits, wait only on the
# subset that the test lets through the browser's request queue.
WATCH=IMAGES.replace('const images=new Map();','const images=new Map();window.finished=new Set();').replace(
    "resolve(this.naturalWidth>0)","(finished.add(absolute),resolve(this.naturalWidth>0))").replace(
    "const pending=tiles.flatMap(url=>{","const pending=tiles.filter(url=>!blocked.includes(url.split('/').pop())).flatMap(url=>{")

SAMPLE="""const measuredAt=performance.now();
    const residency=input.timer ? await new Promise(resolve=>setTimeout(resolve,120))
        : await materialReady(view.scene,key);
    const elapsedMs=+(performance.now()-measuredAt).toFixed(2);
    const materials=Object.values(view.scene.materials).map(m=>m.surface?.tileUrl).filter(Boolean);
    const tiles=[...new Set([view.scene.surfaceAtlas.url,...materials])].sort();
    const missing=tiles.filter(url=>!finished.has(url)).map(url=>url.split('/').pop());
    const visible=!document.hidden,focused=document.hasFocus();
    if(!visible||!focused)throw Error('Camera test needs the active page');
    if(!window.baseScene)window.baseScene=view.scene;
    if(view.scene!==window.baseScene)throw Error('Replaced scene');
    const dep=view.depot;
    const groups=[], records=[], prior=dep.drawRanges;
    const last=window.previousImages;
    window.previousImages=[];
    dep.drawRanges=function(n){
        groups.push(Array.from(this.rangeStarts.slice(0,n),(x,j)=>[x,this.rangeCounts[j]]));
        prior.call(this,n);
    };
"""
RECORD="""groups.length=0;
            const after=frame(view.depot,1,pose,lens,tier);
            // Record the actual visible API spans, including intentionally bridged gaps.
            const commands=groups.splice(0), spans=commands.flat();
            const total=spans.reduce((n,[x,c])=>n+c,0);
            const adjacent=[];
            for(const [start,count] of spans){
                const tail=adjacent.at(-1);
                if(tail && tail[0]+tail[1]===start)tail[1]+=count;
                else adjacent.push([start,count]);
            }
            const slotGroups=commands.map(ranges=>{
                const slots=new Set();
                for(const [start,count] of ranges)
                    for(const b of dep.batches)
                        if(b.first>=start && b.first<start+count)slots.add(b.slot);
                return [...slots];
            });
            let changed=0;
            if(last)for(let j=0;j<after.length;j++)changed+=after[j]!==last[records.length][j];
            window.previousImages.push(after);
            records.push({camera:i,lens,tier,draws:commands.length,ranges:spans.length,vertices:total,
                adjacent,slotGroups,changed});
"""
END="""dep.drawRanges=prior;
    if(document.hidden||!document.hasFocus())throw Error('Lost foreground');
    const hash=async data=>[...new Uint8Array(await crypto.subtle.digest('SHA-256',data))]
        .map(v=>v.toString(16).padStart(2,'0')).join('');
    const pixels=await Promise.all(previousImages.map(p=>hash(p.buffer)));
    const {sceneSurfaces}=await import('/world-surfaces.js');
    const slots={}, seen=new Set();
    let next=5;
    for(const [id,finish] of sceneSurfaces(view.scene,null)){
        if(seen.has(finish))continue;
        seen.add(finish);
        const url=view.scene.materials[id].surface?.tileUrl;
        if(url){
            slots[next]={id,file:url.split('/').pop(),strength:finish.strength,
                roughness:finish.roughness,specular:finish.specular};
            if(dep.batches.some(b=>b.slot===next&&b.finish?.tile!==finish.tile))throw Error('Wrong slot '+next);
        }
        next++;
    }
    return {records,slots,pixels,visible,focused,tiles:tiles.map(url=>url.split('/').pop()),
        elapsedMs,missing,name:view.scene.atmosphere.name"""
DRIVER=CHECK.replace(WAIT,SAMPLE).replace('const after=frame(view.depot,1,pose,lens,tier);',RECORD).replace(
    'return {name:view.scene.atmosphere.name',END)


def fingerprint(value):
    return sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def reference():
    return json.loads(CONTROL.read_bytes())['rendering']['rosevault']


def measure(browser,url,count,delayed):
    page=browser.new_page()
    errors=[]
    page.on('pageerror',lambda exc:errors.append(str(exc)))
    page.goto(url+'/health')
    page.bring_to_front()
    waiting={}
    for name in delayed:
        page.route('**/'+name,lambda route:waiting.update({route.request.url.split('/')[-1]:route}))
    page.evaluate(WATCH)
    page.evaluate(OPEN)
    steps=[]
    queue=list(delayed)
    while True:
        page.evaluate('s=>window.blocked=s',queue)
        result=page.evaluate(DRIVER,dict(key=KEY,returnCameras=True,timer=(not delayed and not steps)))
        result['mode']='timer' if not delayed and not steps else 'held' if queue else 'ready'
        assert result['visible'] and result['focused'] and not errors
        assert result['differences']==0 and result['frames']==20 and result['multiDraw']
        assert result['reference']==result['candidate']
        if result['mode']!='timer':
            assert set(result['missing'])==set(queue)==set(waiting)
        steps.append(result)
        print(count,result['mode'],result['candidate'],result['missing'],flush=True)
        if queue:
            waiting.pop(queue.pop(0)).continue_()
        elif result['mode']=='ready':
            break
    page.close()
    return steps


UI="""async()=>{
    const {DepotRenderer}=await import('/depot-renderer.js');
    const proto=DepotRenderer.prototype,draw=proto.draw,submit=proto.drawRanges;
    window.tour=[];
    let row=null;
    proto.drawRanges=function(n){
        if(row){
            row.draws++;
            row.ranges+=n;
            row.vertices+=this.rangeCounts.subarray(0,n).reduce((a,b)=>a+b,0);
        }
        return submit.call(this,n);
    };
    proto.draw=function(...args){
        const [ctx,camera,,yaw,,focal,eye]=args;
        if(this.world!=='yerevan'||ctx.canvas.id!=='inspect-view')return draw.apply(this,args);
        window.tourScene=this.scene;
        const {x,z}=camera;
        row={x,z,yaw,eye,focal,frame:[ctx.canvas.width,ctx.canvas.height],draws:0,ranges:0,vertices:0,
            visible:!document.hidden,focused:document.hasFocus()};
        const result=draw.apply(this,args);
        if(row.draws)tour.push(row);
        row=null;
        return result;
    };
}"""


def public(browser,url,folder):
    page=browser.new_page(viewport={'width':1120,'height':790},reduced_motion='reduce')
    errors=[]
    page.on('pageerror',lambda exc:errors.append(str(exc)))
    page.add_init_script('('+IMAGES+')()')
    page.goto(url+'/?world='+KEY,wait_until='domcontentloaded')
    page.bring_to_front()
    page.locator('#arda-intro-skip').press('Enter')
    page.wait_for_function("!document.querySelector('#inspect-lobby').disabled")
    page.evaluate(UI)
    page.locator('#inspect-lobby').click()
    page.wait_for_function('window.tourScene')
    ready=page.evaluate("materialReady(tourScene,'yerevan')")
    cameras=reference()['cross']['afterCameras']
    shots=[]
    for index in range(3):
        for i,camera in enumerate(cameras[:3]):
            page.evaluate('tour.length=0')
            page.locator('#inspect-frontline').click()
            page.wait_for_function('c=>tour.some(r=>Math.abs(r.x-c.x)<.001&&Math.abs(r.z-c.z)<.001)',arg=camera)
            row=page.evaluate('tour.at(-1)')
            assert row['visible'] and row['focused']
            assert abs(row['yaw']-camera['yaw'])<.001
            if i==1 and not index:
                page.screenshot(path=folder/'crossing.jpg',quality=88)
            shots.append(row)
        page.locator('#inspect-frontline').click()
    page.locator('#inspect-close').click()
    assert not errors
    page.close()
    assert shots[:3]==shots[3:6]==shots[6:9]
    return dict(residency=ready,cameras=shots[:3],tours=3)


def collect(url,folder):
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        browser_info=browser.version
        trials=[measure(browser,url,i,delay) for i,delay in enumerate(((),(),(),(),DETAILS,DETAILS,
                                                                     ('house-rose.jpg','house-walnut.jpg')))]
        ui=public(browser,url,folder)
    write(folder/'observed.json',dict(browser=browser_info,trials=trials,public=ui))


def compact(step):
    records=step['records']
    for k in ('draws','ranges','vertices'):
        assert step['candidate'][k]==sum(row[k] for row in records)
    assert len(records)==20 and all(len(r['slotGroups'])==r['draws']for r in records)
    return dict(phase=step['mode'],missing=step['missing'],wait=step['elapsedMs'],
                visible=step['visible'],focused=step['focused'],frames=step['frames'],
                pairedDifferences=step['differences'],
                direct=step['candidate'],fallback=step['fallback'],pixels=fingerprint(step['pixels']),
                changedSincePrevious=sum(r['changed']for r in records),
                spanHash=fingerprint([r['adjacent']for r in records]),
                drawHash=fingerprint([r['slotGroups']for r in records]))


def summaries(folder,side):
    from shutil import copyfile
    directory=folder/side
    data=json.loads((directory/'observed.json').read_bytes())
    prior=reference()
    golden=prior['repeat']
    normal=data['trials'][0][-1]
    samples=[]
    assert len(data['trials'])==7
    for i,trial in enumerate(data['trials']):
        assert len(trial)==(2 if i<4 else 4 if i<6 else 3)
        for s in trial:
            assert s['revision']==normal['revision'] and s['name']==golden['name']
            assert s['cameras']==prior['cross']['afterCameras'] and s['tiles']==normal['tiles']
            assert len(s['tiles'])==8 and s['visible'] and s['focused']
            assert s['multiDraw'] and s['frames']==20 and not s['differences'] and s['reference']==s['candidate']
            assert s['slots']==normal['slots']
            if not s['missing']:
                assert s['pixels']==normal['pixels']
                assert s['candidate']==golden['candidate'] and s['fallback']==golden['fallback']
                for row,ref in zip(s['records'],normal['records'],strict=True):
                    assert row['adjacent']==ref['adjacent'] and row['slotGroups']==ref['slotGroups']
        assert trial[-1]['mode']=='ready' and not trial[-1]['missing']
        samples.append([compact(s)for s in trial])
    for trial in data['trials'][4:6]:
        first,second=trial[:2]
        for k in ('candidate','fallback'):
            assert first[k]==prior['earlierPair'][k] and second[k]==golden[k]
        assert set(first['missing'])==set(DETAILS)
        assert set(second['missing'])==set(DETAILS[1:])
        for old,new in zip(first['records'],second['records'],strict=True):
            assert old['adjacent']==new['adjacent']
            split=old['camera'] in (1,3)
            assert old['draws']+(2 if split else 0)==new['draws']
            assert old['ranges']+(2 if split else 0)==new['ranges']
            groups=old['slotGroups'].copy()
            if split:
                pos=groups.index([245,246,247,248,249])
                groups[pos:pos+1]=[[245],[246],[247,248,249]]
            assert groups==new['slotGroups']
    negative=data['trials'][6][0]['candidate']
    assert negative['draws']==prior['earlierPair']['candidate']['draws']
    assert negative['vertices']!=prior['earlierPair']['candidate']['vertices']
    first,second=data['trials'][4][:2]
    frames=[]
    for a,b in zip(first['records'],second['records']):
        frames.append({k:b[k]for k in ('camera','lens','tier','vertices','changed')}|
                      dict(draws=[a['draws'],b['draws']],ranges=[a['ranges'],b['ranges']]))
    photo=side+'-crossing.jpg'
    copyfile(directory/'crossing.jpg',ROOT/photo)
    return dict(revision=normal['revision'],browser=data['browser'],frames=frames,trials=samples,
                tiles=normal['tiles'],slots={i:normal['slots'][str(i)]for i in range(245,250)},
                public=data['public'],photo=photo,sha256=sha256((ROOT/photo).read_bytes()).hexdigest())

def verify():
    report=json.loads((ROOT/'rosevault.json').read_bytes())
    prior=reference()
    assert report['cameras']==prior['cross']['afterCameras']
    assert report['before']['revision']==prior['repeat']['revision']
    for edition in ('before','after'):
        data=report[edition]
        assert len(data['trials'])==7 and len(data['frames'])==20
        assert sha256((ROOT/data['photo']).read_bytes()).hexdigest()==data['sha256']
        for i,trial in enumerate(data['trials']):
            assert all(r['visible'] and r['focused'] and r['frames']==20 and not r['pairedDifferences']for r in trial)
            assert trial[-1]['phase']=='ready' and not trial[-1]['missing']
            assert trial[-1]['direct']==prior['repeat']['candidate']
            assert trial[-1]['fallback']==prior['repeat']['fallback']
            for k in ('spanHash','drawHash','pixels'):
                assert trial[-1][k]==report['before']['trials'][0][-1][k]
            if i in (4,5):
                assert trial[0]['direct']==prior['earlierPair']['candidate']
                assert trial[0]['fallback']==prior['earlierPair']['fallback']
                assert set(trial[0]['missing'])==set(DETAILS)
                assert trial[0]['spanHash']==trial[1]['spanHash']==trial[-1]['spanHash']
                assert trial[0]['drawHash']!=trial[1]['drawHash']==trial[-1]['drawHash']
                assert trial[1]['changedSincePrevious']==sum(r['changed']for r in data['frames'])
        for index,expected in enumerate(('earlierPair','repeat')):
            for metric in ('draws','ranges'):
                assert sum(s[metric][index]for s in data['frames'])==prior[expected]['candidate'][metric]
        assert sum(s['vertices']for s in data['frames'])==prior['repeat']['candidate']['vertices']
        assert all(frame['draws'][1]-frame['draws'][0]==(2 if frame['camera'] in (1,3) else 0)
                   for frame in data['frames'])
        assert len(data['tiles'])==8 and sorted(data['slots'])==['245','246','247','248','249']
        assert data['public']['tours']==3 and len(data['public']['cameras'])==3
        assert data['public']['residency']['focused'] and data['public']['residency']['visible']
    assert sum(len(trial)for edition in ('before','after')for trial in report[edition]['trials'])==38
    for k in ('frames','tiles','slots'):
        assert report['before'][k]==report['after'][k]
    assert report['before']['public']['cameras']==report['after']['public']['cameras']
    print('Verified 760 foreground static frames and six three-stop Explore tours')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('action',choices=['before','after','seal','verify'])
    p.add_argument('--url')
    p.add_argument('--folder',type=Path,default=SCRATCH)
    args=p.parse_args()
    if args.action in ('before','after'):
        if not args.url:
            p.error('Supply --url to collect observations')
        collect(args.url.rstrip('/'),args.folder/args.action)
    else:
        if args.action=='seal':
            ROOT.mkdir(exist_ok=True,parents=True)
            content={side:summaries(args.folder,side)for side in ('before','after')}
            content['cameras']=reference()['cross']['afterCameras']
            write(ROOT/'rosevault.json',content)
        verify()
