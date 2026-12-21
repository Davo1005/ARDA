"""Attribute time from Glaze scene preparation to the next inspection draw."""
from argparse import ArgumentParser
import json
from pathlib import Path
from statistics import median
from playwright.sync_api import sync_playwright

from kilnrest_timing import INSTALL
from echofoil_draw_rose import SCRATCH,ROOT

HELPER="""const stages=[];
  let activity=[],tasks=[],lost=false;
  for(const event of ['blur','visibilitychange'])window.addEventListener(event,()=>{
    if(trace&&(document.hidden||!document.hasFocus()))lost=true;
  });
  const observer=new PerformanceObserver(list=>tasks.push(...list.getEntries()));
  observer.observe({type:'longtask',buffered:true});
  const preview=view.render;
  const schedule=window.requestAnimationFrame;
  window.requestAnimationFrame=function(callback){
    if(!trace || trace.ready==null || trace.render!=null)return schedule.call(this,callback);
    const start=performance.now()-trace.start;
    const e={start,kind:String(new Error().stack).includes('/client.js')?'inspect':'clock'};
    activity.push(e);
    return schedule.call(this,function(timestamp){
        e.invoked=performance.now()-trace.start;
        e.frame=timestamp-trace.start;
        return callback.call(this,timestamp);
    });
  };
  view.render=function(...args){
    const thumb=this.canvas.classList.contains('stage-viewport');
    if(!thumb)return preview.apply(this,args);
    const t=trace;
    const target={start:performance.now(),dialog:document.getElementById('inspect-panel').open,
      width:this.canvas.clientWidth,height:this.canvas.clientHeight};
    if(trace)target.path=String(new Error().stack).includes('ResizeObserver')?'observer':'preview';
    const result=preview.apply(this,args);
    target.end=performance.now();
    if(t)stages.push(target);
    (window.completedPreviews??=[]).push(target);
    return result;
  };
"""
START="""activity=[];stages.length=0;window.completedPreviews=[];
    trace={start,requests:0,visible:+!document.hidden,focused:+document.hasFocus(),
      animations:document.getAnimations().filter(a=>a.playState==='running').length};"""
END="""const events=activity;activity=[];
    const lobby=stages.map(({start:a,end:b,...rest})=>({start:a-start,end:b-start,...rest}));
    const tasksAtEnd=tasks.concat(observer.takeRecords()).map(e=>[e.startTime-start,e.duration]).filter(([s,d])=>s+d>=0);
    const visible=!lost&&t.visible&&t.focused&&!document.hidden&&document.hasFocus();
    if(!visible)throw Error('Lost foreground');
    return {info,t,events,lobby,tasksAtEnd,visible};"""
RUN=INSTALL.replace('  const tick=()',HELPER+'  const tick=()').replace('trace={start,requests:0};',START).replace(
    'return {info,t};',END).replace("done.then(()=>moment('ready'));",
    "done.then(()=>{moment('ready');window.releasePreview?.()});")


def gated_script(route):
    """Hold only the completed lobby layout until Explore reaches scene readiness."""
    source=route.fetch()
    js=source.text()
    anchor='await arena.setArena(layout);'
    assert js.count(anchor)==1
    route.fulfill(body=js.replace(anchor,anchor+'window.previewTestArmed=true;await window.previewTestGate;'),content_type='text/javascript')


def visit(browser,url,motion='reduce',gated=False):
    page=browser.new_page(viewport={'width':1120,'height':790},reduced_motion=motion)
    errors=[]
    page.on('pageerror',lambda exc:errors.append(str(exc)))
    if gated:
        page.add_init_script('window.previewTestGate=new Promise(done=>window.releasePreview=done)')
        page.route('**/assets/lobby-look/world-stage.js',gated_script)
    page.goto(url+'/?world=seoul',wait_until='domcontentloaded')
    page.bring_to_front()
    page.locator('#arda-intro-skip').press('Enter')
    page.wait_for_function("!document.querySelector('#inspect-lobby').disabled")
    if gated:
        page.wait_for_function("window.previewTestArmed===true")
    page.evaluate(RUN)
    results=[]
    for _ in range(2):
        data=page.evaluate('timeVisit()')
        page.wait_for_function("!document.getElementById('inspect-panel').open")
        if gated and not results:
            page.wait_for_function("window.completedPreviews?.length>0",timeout=6000)
        data['afterClose']=page.evaluate("""async()=>{
            for(let i=0;i<2;i++)await new Promise(r=>requestAnimationFrame(r));
            const draws=window.completedPreviews?.splice(0)??[];
            return draws.filter(e=>!e.dialog).map(e=>+(e.end-e.start).toFixed(3));
        }""")
        results.append(data)
    assert not errors,errors
    page.close()
    return results


SIDES=('before','after')


def capture(urls,folder):
    folder.mkdir(exist_ok=True,parents=True)
    rows=[]
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--disable-webgl','--mute-audio']) as browser:
        for i in range(8):
            motion='reduce' if i%4<2 else 'no-preference'
            gated=i>=4
            order=SIDES if i%2==0 else SIDES[::-1]
            pair={}
            for side in order:
                visits=visit(browser,urls[side],motion,gated)
                pair[side]=visits
                item=visits[0]
                print(i,side,round(item['t']['render']-item['t']['ready'],2),item['afterClose'],flush=True)
            rows.append(dict(gated=gated,motion=motion,pair=pair))
            (folder/'paired.json').write_text(json.dumps(dict(browser=browser.version,rows=rows)),encoding='utf-8')


def values(item):
    t=item['t']
    assert item['info']['canvas'] and item['info']['faces']==621 and t['requests']==1
    assert item['visible'] and t['focused'] and t['visible']
    active,=[e for e in item['events']if e['kind']=='inspect']
    registered=active['start']
    callback=active['invoked']
    assert t['ready']<=registered+.01<=callback+.01<=t['render']+.02
    start,end=t['ready'],t['render']
    work=sum(max(0,min(end,r['end'])-max(start,r['start']))for r in item['lobby'])
    assert 0<=work<=end-start+.01
    assert all(r['dialog'] for r in item['lobby'])
    return dict(received=t['received'],ready=start,setup=registered-start,raf=callback-registered,
                toDraw=end-start,previewWithin=work,draw=t['drawn']-end,total=t['end'],onReturn=sum(item['afterClose']))


def summarize(data):
    assert len(data['rows'])==8
    groups={}
    revisions={side:set()for side in SIDES}
    for i,record in enumerate(data['rows']):
        gated=record['gated']
        assert gated==(i>=4) and tuple(record['pair'])==(SIDES if i%2==0 else SIDES[::-1])
        assert record['motion']==('reduce' if i%4<2 else 'no-preference')
        for side,visits in record['pair'].items():
            assert len(visits)==2
            for j,visit in enumerate(visits):
                stats=values(visit)
                revisions[side].add(visit['info']['revision'])
                if side=='after':
                    assert not visit['lobby']
                if gated and not j:
                    if side=='before':
                        assert stats['previewWithin']>0
                    else:
                        assert stats['onReturn']>0
                key=('held' if gated else 'ordinary')+('-repeat' if j else '-first')
                groups.setdefault(key,{}).setdefault(side,[]).append(stats)
    assert all(len(v)==1 for v in revisions.values()) and revisions['before']!=revisions['after']
    result={}
    for key,pair in groups.items():
        result[key]={}
        for side,rows in pair.items():
            result[key][side]={k:round(median(r[k]for r in rows),2) for k in rows[0]}
    return result


def clean(data):
    if isinstance(data,float):
        return round(data,3)
    if isinstance(data,list):
        return [clean(r) for r in data]
    if isinstance(data,dict):
        return {k:clean(v)for k,v in data.items()}
    return data


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('capture','seal','verify'))
    parser.add_argument('--before',default='http://127.0.0.1:5081')
    parser.add_argument('--after',default='http://127.0.0.1:7332')
    parser.add_argument('--folder',type=Path,default=SCRATCH)
    args=parser.parse_args()
    if args.action=='capture':
        capture(vars(args),args.folder)
    else:
        path=ROOT/'glaze.json'
        if args.action=='seal':
            info=clean(json.loads((args.folder/'paired.json').read_bytes()))
            info['mediansMs']=summarize(info)
            ROOT.mkdir(exist_ok=True,parents=True)
            path.write_bytes((json.dumps(info,separators=(',',':'))+'\n').encode())
        report=json.loads(path.read_bytes())
        assert summarize(report)==report['mediansMs']
        print('Verified 32 foreground Canvas visits',report['mediansMs'])
