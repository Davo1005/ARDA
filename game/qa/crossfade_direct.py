"""Trace first-second selections in two human Chrome seats at a controlled queue boundary."""
from argparse import ArgumentParser
import json
from pathlib import Path
import re
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0,str(Path(__file__).resolve().parent))
import escapement_swap as swaps
from roundtrip_series import TEAMS, digest, join, save, setup
from lastseat_browser import DEFAULT, SETTINGS

# Fix the number of available jobs instead of racing the operating system.
# Hold a real knife reply for the switch, then allow it and exactly one more
# completion. All room states reach both listeners in order with the same lag.
GATE="""()=>{
  const log=window.gate={jobs:[],pending:null,slot:null,first:0,delayed:[]};
  window.Worker=class extends Worker{
    constructor(...args){
      super(...args);
      if(!new URL(args[0],location.href).pathname.endsWith('/equip-worker.js'))return;
      const send=this.postMessage.bind(this);
      let current,playing;
      const stop=this.terminate.bind(this);
      this.terminate=()=>{if(playing)log.closed=true;stop()};
      this.postMessage=(job,...rest)=>{
        current=job.slot;
        playing=audit.state?.phase==='playing';
        if(playing)log.jobs.push(current);
        return send(job,...rest);
      };
      this.addEventListener('message',e=>{
        if(!e.isTrusted)return;
        if(current===35&&!log.slot){
          e.stopImmediatePropagation();
          if(playing)log.pending=()=>this.onmessage(e);
        }else if(playing&&log.jobs.length>=3&&!log.done){
          e.stopImmediatePropagation();
          log.finish=()=>this.onmessage(e);
        }
      });
    }
  };
  window.WebSocket=class extends WebSocket{
    addEventListener(type,fn,opt){
      if(type!=='message')return super.addEventListener(type,fn,opt);
      return super.addEventListener(type,e=>{
        const t=performance.now(),raw=e.data;
        if(JSON.parse(raw).phase!=='playing')return fn.call(this,e);
        setTimeout(()=>{
          if(!log.first)log.first=performance.now();
          log.delayed.push(Math.round(performance.now()-t));
          fn.call(this,{data:raw,currentTarget:this,target:this});
        },220);
      },opt);
    }
    send(raw){
      const c=JSON.parse(raw);
      super.send(raw);
      if(c.type==='equip'){
        log.slot=c.slot;
        log.sent=Math.round(performance.now()-log.first);
        log.before=log.jobs.slice();
        queueMicrotask(()=>log.pending());
      }
    }
  };
}"""

READ="""async slot=>{
  const q=swapTest,g=gate;
  const limited=g.jobs.slice();
  g.done=true;
  g.finish();
  const ts=performance.now();
  while(!g.closed&&performance.now()-ts<10000)await new Promise(r=>setTimeout(r,20));
  const first=q.first[slot];
  return {limited,closed:g.closed,before:g.before,selectedMs:g.sent,lag:[Math.min(...g.delayed),Math.max(...g.delayed)],
     prepared:q.ready.filter(j=>j[1]===slot).length,errors:q.errors,source:first.origin,
     commands:audit.sent.filter(c=>['pulse','equip','reload'].includes(c[1])).map(c=>c.slice(1,3))};
}"""


def trial(browser,url,side,folder,receipt):
    from frontline_load_check import register
    def prepare(page,route):
        page.add_init_script('('+swaps.INIT+')()')
        register(page,route)

    errors=[]
    tabs=setup(browser,url,errors,prepare)
    actor,peer=tabs[side],tabs[1-side]
    slot=(34,32)[side]
    actor.evaluate(GATE)
    for page in tabs:
        page.evaluate(swaps.WATCH,[slot])
    join(tabs,'casual','CF-'+token_hex(4),settle_ms=0)
    assert actor.evaluate('audit.state.mapRevision')==receipt['worlds']['depot']
    assert actor.evaluate('audit.me.team')==TEAMS[side]
    actor.wait_for_function('gate.pending!==null')
    # The two pages have separate accounts and send one real inventory
    # selection and one shot. Wait for both clients to report the same ammo.
    row=swaps.cycle(actor,peer,slot,folder,{slot:swaps.REMAINING[slot]})
    actor.wait_for_function('!!gate.finish')
    row.update(actor.evaluate(READ,slot))
    print(row['team'],row['selectedMs'],row['limited'],row['origin'],row['prepareUs'],flush=True)
    for page in tabs:
        assert page.evaluate(SETTINGS)==DEFAULT
        assert page.evaluate('audit.state.activeCount===2&&!audit.state.players.some(p=>p.isBot)')
    for page in tabs:
        page.context.close()
    assert not errors
    return row


def run(game,receipt,folder):
    from playwright.sync_api import sync_playwright
    from verify_web_package import environment,local_game
    assert digest(game/'SHA256SUMS')==receipt['inventorySha256']
    assert digest(game/'PrismYard.Server.dll')==receipt['serverSha256']
    for line in (game/'SHA256SUMS').read_text('utf8').splitlines():
        stamp,name=line.split('  ',1)
        assert (game/name).resolve().is_relative_to(game) and digest(game/name)==stamp
    folder.mkdir(exist_ok=False,parents=True)
    with TemporaryDirectory(dir=folder) as tmp,sync_playwright() as pw:
        work=Path(tmp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(
                channel='chrome',args=['--mute-audio','--disable-background-networking']) as browser:
            rows=[trial(browser,f'http://127.0.0.1:{server.port}',i,folder,receipt) for i in (0,1)]
            return dict(commit=receipt['commit'],archiveSha256=receipt['sha256'],serverSha256=receipt['serverSha256'],
                        chrome=browser.version,worldRevision=receipt['worlds']['depot'],rows=rows,sound=DEFAULT)


def verify(data,folder):
    assert __debug__ and data['sound']==DEFAULT
    old=data['commit']=='57f172e74750b86bd45fc4562ce5d25f9d67fda3'
    for team,slot,r in zip(TEAMS,(34,32),data['rows'],strict=True):
        key,cap=swaps.REMAINING[slot]
        assert r['slot']==slot and r['team']==team and r['skin']==key+'-base'
        assert r['before']==[35] and r['limited']==([35,18,33] if old else [35,slot,18])
        assert 0<r['selectedMs']<1000 and 218<=r['lag'][0]<=r['lag'][1]
        assert r['closed'] and r['commands']==[['equip',slot],['pulse',None]]
        assert r['actor']==r['observer']==[[slot,i,cap-i,2*cap,r['skin']] for i in (0,1)]
        assert r['errors']==0 and r['scale'] in (512,720)
        assert r['source']==r['origin']==('sync' if old else [team,slot,r['scale'],key])
        assert r['prepared']==int(not old)
        assert r['prepareUs']>=0 and r['drawUs']>=0 and re.fullmatch('[0-9a-f]{64}',r['surfaceSha256'])
        assert r['image']==f'{team}-{key}.webp' and digest(folder/r['image'])==r['imageSha256']
    return dict(selections=2,workerHits=sum(r['prepared'] for r in data['rows']))


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for arg in ('game','receipt','out'):
        parser.add_argument(arg,type=Path)
    args=parser.parse_args()
    if not __debug__ or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and use a separate unused output folder.')
    report=run(args.game.resolve(),json.loads(args.receipt.read_bytes()),args.out.resolve())
    print(verify(report,args.out))
    save(args.out/'summary.json',report)
