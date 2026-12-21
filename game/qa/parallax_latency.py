"""Measure first reload work in a fresh Chrome hand view, then compare exact RGBA poses."""
from argparse import ArgumentParser
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
import json

from playwright.sync_api import sync_playwright
import verify_web_package as package


# Only count the worker's input/output events. Do not retain the messages,
# replace their handlers or change the game clock. Exercise actual cached draws.
SETUP = """async () => {
  const observed={starts:0, sent:0, received:0, errors:0, turnaroundMs:[]};
  const ms=n=>Math.round(n*100)/100;
  window.Worker=class extends Worker {
    constructor(...args){
      super(...args);
      observed.starts++;
      this.times=[];
      this.addEventListener('message',()=>{
        observed.received++;
        const start=this.times.shift();
        if(start!==undefined)observed.turnaroundMs.push(ms(performance.now()-start));
      });
      this.addEventListener('error',()=>observed.errors++);
    }
    postMessage(...args){
      observed.sent++;
      this.times.push(performance.now());
      return super.postMessage(...args);
    }
  };
  const {HeldDeviceView}=await import('/loadout-view.js');
  const {playableTiles}=await import('/assets/loadout/ui/device-tiles.js');
  const {finishFamily}=await import('/assets/arda/devices/finishes/registry.js');
  const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
  const view=new HeldDeviceView(), canvas=document.createElement('canvas');
  document.body.replaceChildren(canvas);
  const ctx=canvas.getContext('2d'), captures=document.createElement('canvas');
  const read=captures.getContext('2d',{willReadFrequently:true});
  const frame=()=>new Promise(resolve=>requestAnimationFrame(()=>resolve(performance.now())));
  const phases={ready:-1,reach:.22,remove:.31,out:.44,seat:.62,return:.78,cancel:-1};
  let slot,player,time=0,scale,origin;
  async function select([width,s,painted]){
    slot=s; scale=width===640 ? 512 : 720;
    canvas.width=captures.width=width;
    canvas.height=captures.height=width*9/16;
    view.observe(null,0);
    const tile=playableTiles.find(t=>t.slot===slot);
    const id=painted ? finishFamily(tile.key).finishes[0].id : tile.key+'-base';
    player={id:'C',team:slot===19?'cyan':'amber',modelId:'fitter',activeSlot:slot,deviceKey:tile.key,
      activeSkinId:id,spawnSequence:1,pulseSequence:0,lastLongUse:null,x:0,y:0,z:0,grounded:true};
    origin={...observed};
    await frame();
    return {width,scale,slot,id,painted,reduced};
  }
  function draw(target,phase){
    const duration=slot===19?1200:1350;
    time+=2000;
    const p={...player,longAmmo:{capacity:12,loaded:11,reserve:24,reloading:phase>=0,
      reloadDurationMs:duration,reloadRemainingMs:phase<0?0:Math.round(duration*(1-phase))}};
    target.clearRect(0,0,canvas.width,canvas.height);
    const t=performance.now();
    const kick=view.observe(p,time), state=view.frame(target,p,time,1,kick);
    const prepared=performance.now();
    view.draw(target,p,time,1,kick,state);
    const end=performance.now();
    if(state.sprite.scale!==scale||!target.getTransform().isIdentity)throw Error('unexpected frame');
    return {prepareMs:ms(prepared-t),drawMs:ms(end-prepared),totalMs:ms(end-t)};
  }
  async function sample(phase){
    const before=await frame();
    const result=draw(ctx,phase);
    result.gapMs=ms(await frame()-before);
    return result;
  }
  function events(){
    const delta={turnaroundMs:observed.turnaroundMs.slice(origin.received)};
    for(const key of ['sent','received','starts','errors'])delta[key]=observed[key]-origin[key];
    return delta;
  }
  async function poses(){
    // Capture in the same task, before the worker can answer an instant reload.
    const images=[];
    for(const [pose,phase] of Object.entries(phases)){
      draw(read,phase);
      const rgba=read.getImageData(0,0,canvas.width,canvas.height).data;
      images.push([pose,crypto.subtle.digest('SHA-256',rgba)]);
    }
    const result={};
    for(const [pose,digest] of images)
      result[pose]=Array.from(new Uint8Array(await digest),n=>n.toString(16).padStart(2,'0')).join('');
    return result;
  }
  window.measure={select,sample,events,poses};
  await frame();
}"""


CASES = [(width,slot,painted) for width in (1280,640) for painted in (False,True) for slot in (19,33)]


def open_page(browser, url, reduced, main_thread=False):
    page = browser.new_page(viewport=dict(width=1280, height=720),
                            reduced_motion='reduce' if reduced else 'no-preference')
    page.goto(url+'/health')
    page.evaluate(SETUP)
    if main_thread:
        # Trigger the real fallback before any weapon is selected.
        page.evaluate("window.Worker=undefined")
    return page


def timed(page, cdp, phase):
    # Renderer main-thread CPU over the measurement interval includes Chrome's
    # own frame work, including browser startup activity on the first equip.
    # The narrower prepare/draw times are synchronous wall times.
    def cpu():
        metrics = cdp.send('Performance.getMetrics')['metrics']
        return next(m['value'] for m in metrics if m['name']=='ThreadTime')

    before = cpu()
    data = page.evaluate('phase => measure.sample(phase)',phase)
    data['threadMs'] = round(1000*(cpu()-before),3)
    return data


def run_trial(browser, url, cases, reduced, capture, main_thread=False):
    page = open_page(browser,url,reduced,main_thread)
    cdp = page.context.new_cdp_session(page)
    cdp.send('Performance.enable')
    trial = []
    for case in cases:
        row = page.evaluate('s=>measure.select(s)',case)
        row['equip'] = timed(page,cdp,-1)
        page.wait_for_timeout(1000)
        row['worker'] = page.evaluate('measure.events()')
        row['first'] = timed(page,cdp,.06)
        row['warm'] = timed(page,cdp,.12)
        if capture:
            row['pixels'] = page.evaluate('measure.poses()')
        trial.append(row)
    cdp.detach()
    page.close()
    return trial


def verify_pixels(browser, url, trial, reduced, main_thread=False):
    page = open_page(browser,url,reduced,main_thread)
    for case,row in zip(CASES,trial,strict=True):
        page.evaluate('s=>measure.select(s)',case)
        immediate = page.evaluate('measure.poses()')
        assert row['pixels']==immediate,(case,'immediate versus delayed pixels')
        assert immediate['ready']==immediate['cancel'],case
        assert len(set(immediate.values()))==(1 if reduced else 6),case
    page.close()


def rollup(trials):
    result = {}
    for scale in (720,512):
        rows = [r for trial in trials for r in trial if r['scale']==scale]
        stats = {'samples':len(rows)}
        for phase in ('equip','first','warm'):
            stats[phase] = {key:round(median(r[phase][key] for r in rows),3) for key in rows[0][phase]}
        delays = [t for r in rows for t in r['worker']['turnaroundMs']]
        if delays:
            stats['workerMedianMs'] = round(median(delays),3)
            stats['workerMaxMs'] = max(delays)
        result[str(scale)] = stats
    return result


def run(game, out, compare, trials, main_thread=False):
    out.mkdir(parents=True,exist_ok=False)
    web = game/'wwwroot'
    report = dict(server=package.sha((game/package.DLL).read_bytes()),
                  client=package.sha((web/'loadout-view.js').read_bytes()),
                  firearm=package.sha((web/'assets/arda/devices/held-firearm.js').read_bytes()),
                  waitMs=1000,reference=not compare)
    if main_thread:
        report['mainThread']=True
    with TemporaryDirectory() as temp:
        work = Path(temp)
        with package.local_game(work,game,package.environment(work)) as server:
            url = 'http://127.0.0.1:'+str(server.port)
            with sync_playwright() as pw,pw.chromium.launch(channel='chrome') as browser:
                report['chrome'] = browser.version
                report['trials'] = []
                for i in range(trials):
                    ordered = CASES if i%2==0 else CASES[::-1]
                    trial = run_trial(browser,url,ordered,False,i==0,main_thread)
                    report['trials'].append(trial)
                    print('Finished timing trial',i+1,flush=True)
                report['reduced'] = run_trial(browser,url,CASES,True,True,main_thread)
                verify_pixels(browser,url,report['trials'][0],False,main_thread)
                verify_pixels(browser,url,report['reduced'],True,main_thread)
    report['median'] = rollup(report['trials'])
    for a,b in zip(report['trials'][0],report['reduced'],strict=True):
        assert a['pixels']['ready']==b['pixels']['ready']
    for row in report['reduced']:
        assert not any(row['worker'].values()),row['worker']
    for trial in report['trials']:
        for i,row in enumerate(trial):
            worker = row['worker']
            if compare:
                assert worker['starts']==int(i==0) and not worker['errors'],worker
                assert worker['received']==worker['sent']==len(worker['turnaroundMs'])==1,worker
            else:
                assert not any(worker.values()),worker
    if compare:
        old = json.loads((compare/'results.json').read_bytes())
        assert old['reference'] and old['waitMs']==report['waitMs']
        for past,now in [(old['trials'][0],report['trials'][0]),(old['reduced'],report['reduced'])]:
            for a,b in zip(past,now,strict=True):
                assert a['id']==b['id'] and a['scale']==b['scale'] and a['pixels']==b['pixels'],b['id']
    (out/'results.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
    print(json.dumps(report['median'],indent=2))


if __name__=='__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('game',type=Path)
    parser.add_argument('out',type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--compare',type=Path)
    mode.add_argument('--main-thread',action='store_true',
                      help='Create reference images with the current art and workers unavailable')
    parser.add_argument('--trials',type=int,default=3)
    args = parser.parse_args()
    package.require(__debug__ and 1<=args.trials<=10,'Enable assertions and use 1 to 10 timing trials')
    run(args.game.resolve(),args.out.resolve(),args.compare,args.trials,args.main_thread)
