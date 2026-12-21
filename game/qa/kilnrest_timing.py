"""Time public Explore from activation to the callback after the first scene render."""
from argparse import ArgumentParser
import json
from pathlib import Path
from statistics import median

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/kilnrest'
ORDER=('before','after')
SAMPLES={'canvas':12,'webgl':8}

INSTALL="""async()=>{
  const {ArenaView}=await import('/arena.js');
  performance.setResourceTimingBufferSize(4096);
  const view=ArenaView.prototype, set=view.setArena, draw=view.render;
  const request=window.fetch, dialog=HTMLDialogElement.prototype.showModal;
  const target='/api/arena?world=seoul', url=new URL(target,location).href;
  let trace=null,scene=null;
  function moment(name){
    trace[name]=performance.now()-trace.start;
  }
  window.fetch=function(input,...args){
    if(trace && input===target){
      trace.requests++;
      moment('request');
    }
    return request.call(this,input,...args);
  };
  HTMLDialogElement.prototype.showModal=function(){
    if(trace && this.id==='inspect-panel')moment('dialog');
    return dialog.call(this);
  };
  view.setArena=function(...args){
    if(!trace || this.canvas.id!=='inspect-view')return set.apply(this,args);
    moment('prepare');
    const done=set.apply(this,args);
    done.then(()=>moment('ready'));
    return done;
  };
  view.render=function(...args){
    if(!trace || this.canvas.id!=='inspect-view'||trace.render!=null)return draw.apply(this,args);
    moment('render');
    const result=draw.apply(this,args);
    moment('drawn');
    scene=this;
    return result;
  };
  const tick=()=>new Promise(r=>requestAnimationFrame(()=>r(performance.now())));
  const click=id=>document.getElementById(id).click();
  window.timeVisit=async()=>{
    const start=await tick();
    trace={start,requests:0};
    click('inspect-lobby');
    moment('handler');
    for(let i=0;i<150;i++){
      await tick();
      if('drawn' in trace)break;
    }
    if(!scene || !trace.drawn)throw Error('Timed out before first scene');
    moment('end');
    const t=trace;
    trace=null;
    const resources=performance.getEntriesByName(url).filter(e=>e.startTime>=start && e.initiatorType==='fetch');
    if(resources.length!==1)throw Error('Expected one fresh arena request, got '+resources.length);
    const r=resources[0];
    t.fetchStart=r.startTime-start;
    t.firstByte=r.responseStart-start;
    t.received=r.responseEnd-start;
    delete t.start;
    for(const k of Object.keys(t))t[k]=+t[k].toFixed(3);
    const info={canvas:!scene.depot,revision:scene.layout.mapRevision,bytes:r.decodedBodySize,
      faces:scene.scene.meshes.find(m=>m.id==='frontline-salvage').faces.length};
    click('inspect-close');
    if(scene.tray || scene.software || scene.trayMeshes || scene.depot?.tray || scene.ready)
      throw Error('The closed inspection retained a mesh or view');
    scene=null;
    return {info,t};
  };
}"""


def visit(browser,url,delay):
    page=browser.new_page(viewport={'width':1120,'height':790},reduced_motion='reduce')
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(url.rstrip('/')+'/?world=seoul',wait_until='domcontentloaded')
    page.locator('#arda-intro-skip').press('Enter')
    page.wait_for_function("!document.querySelector('#inspect-lobby').disabled")
    page.evaluate(INSTALL)
    if delay:
        session=page.context.new_cdp_session(page)
        session.send('Network.enable')
        session.send('Network.emulateNetworkConditions',dict(offline=False,latency=delay,
                      downloadThroughput=-1,uploadThroughput=-1))
    result=[page.evaluate('timeVisit()') for _ in range(2)]
    assert not errors,errors
    page.close()
    return result


def collect(mode,urls,count):
    from playwright.sync_api import sync_playwright
    flags=['--mute-audio']+(['--disable-webgl'] if mode=='canvas' else [])
    rows=[]
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=flags) as browser:
        for i in range(count):
            delay=0 if i<count-4 else 80
            order=ORDER if i%2 else ORDER[::-1]
            pair={k:visit(browser,urls[k],delay) for k in order}
            rows.append(dict(delay=delay,pair=pair))
            print(mode,i,[pair[k][0]['t']['end'] for k in ORDER],flush=True)
        return dict(version=browser.version,rows=rows)


def phases(t):
    return dict(request=t['request'],handler=t['handler'],transfer=t['received']-t['fetchStart'],
                beforeSetup=t['prepare']-t['handler'],setup=t['ready']-t['prepare'],
                untilRender=t['render']-t['ready'],draw=t['drawn']-t['render'],
                afterDraw=t['end']-t['drawn'],total=t['end'])


def summarize(groups):
    result={}
    for mode,rows in groups.items():
        by_delay={}
        for i,row in enumerate(rows['rows']):
            pair=row['pair']
            assert tuple(pair)==(ORDER if i%2 else ORDER[::-1])
            assert row['delay']==(0 if i<SAMPLES[mode] else 80)
            for stage,both in pair.items():
                assert len(both)==2
                for item in both:
                    info,t=item['info'],item['t']
                    assert info['canvas']==(mode=='canvas') and info['faces']==621 and info['bytes']>0
                    assert t['requests']==1 and 0<=t['request']<=t['handler']
                    assert (t['request']<t['dialog'])==(stage=='after')
                    assert 0<=t['fetchStart']<=t['firstByte']<=t['received']<=t['prepare']+.2
                    assert all(v>=0 for v in phases(t).values()),t
            assert pair['before'][0]['info']==pair['after'][0]['info']
            by_delay.setdefault(row['delay'],[]).append(pair)
        assert {k:len(v) for k,v in by_delay.items()}=={0:SAMPLES[mode],80:4}
        for delay,pairs in by_delay.items():
            for index,label in enumerate(('first','repeat')):
                out=result[f'{mode}-{delay}-{label}']={'count':len(pairs)}
                for metric in phases(pairs[0]['before'][index]['t']):
                    a,b=[[phases(p[stage][index]['t'])[metric] for p in pairs] for stage in ORDER]
                    diffs=[y-x for x,y in zip(a,b)]
                    out[metric]=dict(before=round(median(a),2),after=round(median(b),2),
                                     paired=round(median(diffs),2),faster=sum(d<0 for d in diffs))
    return result


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('task',choices=['capture','verify'])
    parser.add_argument('--before',default='http://127.0.0.1:5081')
    parser.add_argument('--after',default='http://127.0.0.1:7303')
    args=parser.parse_args()
    path=ROOT/'timing.json'
    if args.task=='capture':
        groups={mode:collect(mode,vars(args),count+4) for mode,count in SAMPLES.items()}
        report=dict(groups=groups,summary=summarize(groups))
        path.write_bytes((json.dumps(report,separators=(',',':'))+'\n').encode())
    data=json.loads(path.read_bytes())
    assert set(data['groups'])==set(SAMPLES) and summarize(data['groups'])==data['summary']
    print('Verified 112 openings, including 32 with simulated network delay.')
