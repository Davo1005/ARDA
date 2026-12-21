"""Measure the first Canvas lobby frame and entry together on a single active tab."""
from argparse import ArgumentParser
import json
from pathlib import Path
from statistics import median

from playwright.sync_api import sync_playwright
from echofoil_draw_glaze import RUN, values

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/foldsignal/render'
SCRATCH=Path('.local-check/foldsignal-render')
SIDES=('before','after')
PROBE=RUN.replace("click('inspect-close');","""
    window.returnStart=performance.now();
    click('inspect-close');
    window.closeMs=performance.now()-returnStart;""").replace(
    "    const result=preview.apply(this,args);","""
    target.prepared=!!this.software;
    const result=preview.apply(this,args);""")
TOOLS="""async()=>{
 const {SoftwareWorld}=await import('/world-renderer.js');
 const proto=SoftwareWorld.prototype, draw=proto.draw;
 window.rasters=[];
 proto.draw=function(ctx,...args){
   if(!ctx.canvas.classList.contains('stage-viewport'))return draw.call(this,ctx,...args);
   const start=performance.now();
   const result=draw.call(this,ctx,...args);
   rasters.push({duration:performance.now()-start,width:this.w,height:this.h});
   return result;
 };
}"""
SUMMARY="""async()=> {
    for(let i=0;i<2;i++)await new Promise(r=>requestAnimationFrame(r));
    const post=completedPreviews.filter(r=>!r.dialog);
    const frames=post.map(r=>({start:r.start-returnStart,end:r.end-returnStart,
        ms:r.end-r.start,prepared:r.prepared,width:r.width,height:r.height}));
    return {frames,rasters:rasters.splice(0),closeMs,afterClose:frames.map(r=>r.ms),
            focused:document.hasFocus(),visible:!document.hidden};
}"""


def gate(route):
    js=route.fetch().text()
    anchor='await arena.setArena(layout);'
    assert js.count(anchor)==1
    js=js.replace(anchor,anchor+'window.lobbyView=arena;await window.previewGate;')
    route.fulfill(body=js,content_type='text/javascript')


def page_for(browser,url,gated,motion='reduce',size=(1120,790),init=None):
    page=browser.new_page(viewport=dict(width=size[0],height=size[1]),reduced_motion=motion)
    errors=[]
    page.on('pageerror',lambda exc:errors.append(str(exc)))
    if gated:
        page.add_init_script('window.previewGate=new Promise(done=>window.releasePreview=done)')
        page.route('**/assets/lobby-look/world-stage.js',gate)
    if init:
        page.add_init_script(init)
    page.goto(url.rstrip('/')+'/?world=seoul',wait_until='domcontentloaded')
    page.bring_to_front()
    page.locator('#arda-intro-skip').press('Enter')
    page.wait_for_function("!document.querySelector('#inspect-lobby').disabled")
    if gated:
        page.wait_for_function("!!window.lobbyView")
    return page,errors


def visit(browser,url,gated,motion):
    page,errors=page_for(browser,url,gated,motion)
    page.evaluate(PROBE)
    page.evaluate(TOOLS)
    results=[]
    for n in range(2):
        row=page.evaluate('timeVisit()')
        if gated and not n:
            page.wait_for_function('completedPreviews.length>0')
        row.update(page.evaluate(SUMMARY))
        if row['frames'] and row['rasters']:
            row['rasters']=row['rasters'][-len(row['frames']):]
        results.append(row)
    assert not errors,errors
    page.close()
    return results


def collect(urls,folder):
    folder.mkdir(exist_ok=True,parents=True)
    rows=[]
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--disable-webgl','--mute-audio']) as browser:
        for i in range(10):
            order=SIDES if i%2==0 else SIDES[::-1]
            gated=i>=4
            motion='reduce' if i%4<2 else 'no-preference'
            pair={}
            for side in order:
                item=visit(browser,urls[side],gated,motion)
                pair[side]=item
                print(i,side,item[0]['frames'][:1],flush=True)
            rows.append(dict(gated=gated,motion=motion,pair=pair))
            (folder/'timing.json').write_text(json.dumps(dict(browser=browser.version,rows=rows)),encoding='utf-8')

def summarize(rows):
    assert len(rows)==10
    metrics={}
    revisions={s:set()for s in SIDES}
    for i,entry in enumerate(rows):
        held=entry['gated']
        assert held==(i>=4) and tuple(entry['pair'])==(SIDES if i%2==0 else SIDES[::-1])
        assert entry['motion']==('reduce' if i%4<2 else 'no-preference')
        for side,samples in entry['pair'].items():
            assert len(samples)==2
            for j,row in enumerate(samples):
                revisions[side].add(row['info']['revision'])
                assert row['visible'] and row['focused'] and not row['lobby']
                result=values(row)
                output=dict(entry=result['total'],readyToDraw=result['toDraw'],draw=result['draw'],
                            closeHandler=row['closeMs'],lobbyDraws=len(row['frames']),onReturn=result['onReturn'])
                label=('held'if held else 'natural')+('-repeat'if j else '-first')
                if held and not j:
                    frame,raster=row['frames'][0],row['rasters'][0]
                    assert [frame['width'],frame['height']]==[1120,726]
                    assert [raster['width'],raster['height']]==[640,415]
                    assert frame['prepared']==(side=='after')
                    output.update(untilPreview=frame['start'],firstPreview=frame['ms'],
                                  closeThroughDraw=frame['end'],raster=raster['duration'],
                                  otherDraw=frame['ms']-raster['duration'])
                metrics.setdefault(label,{}).setdefault(side,[]).append(output)
    assert all(len(s)==1 for s in revisions.values())
    report={}
    for label,pair in metrics.items():
        a,b=pair['before'],pair['after']
        valuesByMetric={}
        for key in a[0]:
            x,y=([r[key]for r in group]for group in (a,b))
            valuesByMetric[key]=dict(before=round(median(x),2),after=round(median(y),2),
                                     pairedDelta=round(median([r-l for l,r in zip(x,y)]),2),
                                     lower=sum(r<l for l,r in zip(x,y)))
        report[label]=dict(pairs=len(a),ms=valuesByMetric)
    return report


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('action',choices=['capture','seal','verify'])
    p.add_argument('--before',default='http://127.0.0.1:5081')
    p.add_argument('--after',default='http://127.0.0.1:7343')
    p.add_argument('--folder',type=Path,default=SCRATCH)
    args=p.parse_args()
    dest=ROOT/'timing.json'
    if args.action=='capture':
        collect(vars(args),args.folder)
    else:
        if args.action=='seal':
            from echofoil_draw_glaze import clean
            data=clean(json.loads((args.folder/'timing.json').read_bytes()))
            data['stats']=summarize(data['rows'])
            ROOT.mkdir(exist_ok=True,parents=True)
            dest.write_bytes((json.dumps(data,separators=(',',':'))+'\n').encode())
        report=json.loads(dest.read_bytes())
        assert summarize(report['rows'])==report['stats']
        print('Verified 40 active Canvas visits',report['stats']['held-first'])
