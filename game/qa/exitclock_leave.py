"""Trace held touch fire through a peer exit on two real Chrome clients."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
import json
from pathlib import Path
from secrets import token_hex
from tempfile import TemporaryDirectory

from lastseat_browser import DEFAULT, SETTINGS
from verify_web_package import environment, hashes, local_game

# Capture transport arrivals before Chrome delivers them to the app. In the
# delayed case queue original frames in order from the third ready state on.
# Both clients still use the normal room, input, weapon and server paths.
TRACK="""()=>{
  const now=()=>Math.round(performance.timeOrigin+performance.now());
  let id,held=false,active=false,side,delayed,waiting=false,queued=false,socket;
  const frames=[],photos={};
  const log={sent:[],seen:[],wire:[],touch:[],cues:[],leave:[],arrival:0,delivered:0};
  const q=window.trace={log,arm:(team,delay)=>{side=team;delayed=delay;active=true}};
  q.save=tag=>{
    const c=document.querySelector('#arena-view'),p=document.createElement('canvas');
    p.width=c.width;p.height=c.height;
    p.getContext('2d').drawImage(c,0,0);
    photos[tag]=p;
  };
  q.picture=tag=>photos[tag].toDataURL('image/webp',.88).split(',')[1];
  for(const name of ['pointerdown','pointercancel','pointerup','click']){
    addEventListener(name,e=>{
      if(!active)return;
      const b=e.target.closest('button')?.id;
      if(b!=='use-device'&&b!=='leave')return;
      if(!e.isTrusted)throw Error('expected browser input');
      if(b==='leave'){
        if(name==='click')log.leave.push(now());
      }else{
        if(name!=='click')held=name==='pointerdown';
        log.touch.push([now(),name]);
      }
    },true);
  }
  addEventListener('prism:audio-cue',({detail:d})=>{
    if(active&&d.cue==='pulse')log.cues.push([now(),d.slot,d.pulseSequence]);
  });
  const observe=(s,p,list)=>{
    if(s.phase!=='playing'||!p)return;
    if(p.activeSlot!==33||p.longAmmo.reloading||p.isBot)throw Error('changed player state');
    if(p.pulseSequence>(list.at(-1)?.[2]??0))
      list.push([now(),s.inputTimeMs,p.pulseSequence,p.longAmmo.loaded,p.longAmmo.reserve]);
  };
  window.WebSocket=class extends WebSocket{
    constructor(...args){
      super(...args);
      socket=this;
      this.addEventListener('message',e=>{
        const s=JSON.parse(e.data);
        if(s.type==='welcome')id=s.id;
        if(s.type!=='state'||!active)return;
        const p=s.players.find(x=>x.team===side);
        if(e.isTrusted){
          observe(s,p,log.wire);
          if(s.phase==='waiting'&&!log.arrival){
            log.arrival=now();
            log.departure=[s.inputTimeMs,s.activeCount,s.heldCount];
          }
          if(!queued&&delayed&&s.phase==='playing'&&p?.id===id&&
              p.pulseSequence===3&&p.weaponReady){
            queued=true;
            log.ready=now();
          }
          if(queued){
            frames.push(e.data);
            e.stopImmediatePropagation();
            return;
          }
        }
        observe(s,p,log.seen);
        if(s.phase==='waiting'&&!waiting){
          waiting=true;
          log.delivered=now();
        }
      },true);
    }
    send(raw){
      const c=JSON.parse(raw);
      if(active&&c.type==='pulse'){
        log.sent.push([now(),c.seenTimeMs,c.seenSlot,held,!!log.arrival,waiting]);
      }
      return super.send(raw);
    }
    close(...args){
      if(active&&args[1]==='Left room.')log.close=now();
      return super.close(...args);
    }
  };
  q.drain=untilWaiting=>{
    while(frames.length){
      if(untilWaiting&&JSON.parse(frames[0]).phase==='waiting')break;
      socket.dispatchEvent(new MessageEvent('message',{data:frames.shift()}));
    }
    if(!untilWaiting)queued=false;
  };
}"""


class InstrumentedBrowser:
    def __init__(self,browser):
        self.browser=browser

    def new_page(self,**kw):
        page=self.browser.new_page(**kw)
        page.add_init_script(f'({TRACK})()')
        return page


def relative(log,base):
    for key in ['arrival','delivered','ready','close']:
        if log.get(key):
            log[key]-=base
    log['leave']=[t-base for t in log['leave']]
    for key in ['sent','seen','wire','touch','cues']:
        for row in log[key]:
            row[0]-=base
    return log


def trial(browser,url,side,mode,out):
    from deckview_rotate import PAIR, join, wait
    from eyepiece_rapid import choose
    from shoulder_room import focus
    from sidestep_fire import center
    errors=[]
    room='EC-'+token_hex(4)
    tabs=[join(InstrumentedBrowser(browser),url,room,alias,errors,(568,320)) for alias in ('Cloud','Copper')]
    actor,peer=tabs[side],tabs[1-side]
    for p in tabs:
        wait(p,PAIR)
    focus(actor)
    actor.locator('#round-start').wait_for(state='hidden')
    choose(actor,33)
    team=actor.evaluate('qa.me.team')
    for p in tabs:
        p.wait_for_function("""t=>qa.state.players.some(x=>x.team===t&&x.activeSlot===33&&
            x.longAmmo.loaded===12&&x.pulseSequence===0&&x.weaponReady)""",arg=team)
        p.evaluate('([team,delay])=>trace.arm(team,delay)',[team,mode=='queued' and p==actor])
        assert p.evaluate(SETTINGS)==DEFAULT
    assert actor.evaluate('qa.me.longAmmo.cadenceMs')==250
    cdp=actor.context.new_cdp_session(actor)
    cdp.send('Input.dispatchTouchEvent',dict(type='touchStart',touchPoints=[center(actor,'#use-device',2)]))
    actor.wait_for_function('trace.log.seen.length>=2',polling=6)
    actor.evaluate("trace.save('held')")
    if mode=='third':
        actor.wait_for_function('trace.log.seen.length>=3',polling=6)
    if mode=='queued':
        actor.wait_for_function('!!trace.log.ready',polling=6)
    peer.locator('#leave').tap()
    actor.wait_for_function('!!trace.log.arrival',polling=6)
    if mode=='queued':
        actor.evaluate('trace.drain(true)')
        actor.wait_for_function('trace.log.sent.length===4',polling=6,timeout=1500)
        actor.evaluate('trace.drain(false)')
    actor.wait_for_function("qa.state.phase==='waiting'&&trace.log.delivered>0")
    at_exit=actor.evaluate('trace.log.sent.length')
    actor.wait_for_timeout(750)
    assert actor.evaluate('trace.log.sent.length')==at_exit
    cdp.send('Input.dispatchTouchEvent',dict(type='touchCancel',touchPoints=[]))
    actor.wait_for_timeout(350)
    cdp.detach()
    assert actor.evaluate("qa.state.phase==='waiting'&&qa.state.activeCount===1&&!qa.state.heldCount")
    actor.evaluate("trace.save('waiting')")
    logs=[p.evaluate('trace.log') for p in (actor,peer)]
    start=logs[0]['touch'][0][0]
    pictures={}
    for tag in ('held','waiting'):
        name=f'{team}-{mode}-{tag}.webp'
        image=b64decode(actor.evaluate('tag=>trace.picture(tag)',tag))
        (out/name).write_bytes(image)
        pictures[name]=sha256(image).hexdigest()
    assert not errors
    for p in tabs:
        assert p.evaluate(SETTINGS)==DEFAULT
        p.context.close()
    actor_log,peer_log=[relative(log,start) for log in logs]
    print(team,mode,'sent',actor_log['sent'],'seen',actor_log['seen'],'peer',peer_log['seen'],
          'exit',peer_log['leave'],actor_log['arrival'],actor_log['delivered'],flush=True)
    return dict(team=team,mode=mode,actor=actor_log,peer=peer_log,images=pictures,commandsAtExit=at_exit)


def verify(data,folder):
    assert data['world']=='harbor' and data['sound']==DEFAULT==[65,False,False,False]
    plan=[(t,m) for m in ('second','third','queued') for t in ('cyan','amber')]
    assert [(r['team'],r['mode']) for r in data['rows']]==plan
    sent=shots=queued=0
    for row in data['rows']:
        team,mode=row['team'],row['mode']
        a,b=row['actor'],row['peer']
        count=2 if mode=='second' else 3
        delayed=mode=='queued'
        assert len(a['sent'])==row['commandsAtExit']==count+int(delayed)
        assert not b['sent'] and not b['touch'] and not a['leave']
        assert [e[1] for e in a['touch']]==['pointerdown','pointercancel']
        assert a['touch'][0][0]==0 and a['touch'][1][0]-a['delivered']>=740
        assert len(b['leave'])==1 and b['wire'][-1][0]<=b['leave'][0]<=b['close']
        assert a['departure'][1:]==[1,0] and b['close']<=a['arrival']+2
        assert a['arrival']<=a['delivered'] and a['departure'][0]>=a['wire'][-1][1]
        assert all(cmd[2:]==[33,True,delayed and i==3,False]
                   for i,cmd in enumerate(a['sent']))
        assert all(0<=cmd[0]<=a['delivered'] for cmd in a['sent'])
        assert all(x[0]<y[0] and x[1]<y[1] for x,y in zip(a['sent'],a['sent'][1:]))
        if delayed:
            assert a['wire'][-1][0]<a['ready']<=a['arrival']<=a['sent'][-1][0]
            assert a['sent'][-1][1]<=a['departure'][0]
        else:
            assert 'ready' not in a
        for log in (a,b):
            assert [e[2:] for e in log['wire']]==[[i,12-i,24] for i in range(1,count+1)]
            assert [e[1:] for e in log['wire']]==[e[1:] for e in log['seen']]
            assert [e[1:] for e in log['cues']]==[[33,i] for i in range(1,count+1)]
            assert all(cmd[1]<=received[1] for cmd,received in zip(a['sent'],log['wire']))
        assert [e[1:] for e in a['wire']]==[e[1:] for e in b['wire']]
        assert set(row['images'])=={f'{team}-{mode}-{tag}.webp' for tag in ('held','waiting')}
        for name,digest in row['images'].items():
            raw=(folder/name).read_bytes()
            assert raw[8:12]==b'WEBP' and sha256(raw).hexdigest()==digest
        sent+=len(a['sent'])
        shots+=count
        queued+=int(delayed)
    return dict(sent=sent,shots=shots,queued=queued,postTransition=0,images=2*len(plan))


def run(game,receipt,out):
    from playwright.sync_api import sync_playwright
    manifest=game/'SHA256SUMS'
    assert hashes(game)==dict({s[66:]:s[:64] for s in manifest.read_text('utf8').splitlines()},
                              SHA256SUMS=receipt['inventorySha256'])
    out.mkdir(parents=True,exist_ok=False)
    with TemporaryDirectory() as tmp,sync_playwright() as pw:
        work=Path(tmp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(
                channel='chrome',args=['--mute-audio']) as browser:
            url=f'http://127.0.0.1:{server.port}'
            rows=[trial(browser,url,i,mode,out) for mode in ('second','third','queued') for i in (0,1)]
            return dict(commit=receipt['commit'],archiveSha256=receipt['sha256'],
                        serverSha256=receipt['serverSha256'],chrome=browser.version,sound=DEFAULT,
                        world='harbor',revision=receipt['worlds']['harbor'],rows=rows)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for name in ('game','receipt','out'):
        parser.add_argument(name,type=Path)
    args=parser.parse_args()
    if not __debug__ or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and use a new folder outside the package.')
    data=run(args.game.resolve(),json.loads(args.receipt.read_bytes()),args.out.resolve())
    (args.out/'summary.json').write_bytes((json.dumps(data,indent=2)+'\n').encode())
    print(verify(data,args.out))
