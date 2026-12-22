"""Separate stale local touch suppression from an expired command on loopback."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from secrets import token_hex
from tempfile import TemporaryDirectory

from lastseat_browser import DEFAULT, SETTINGS
from verify_web_package import environment, hashes, local_game


# Queue original snapshots in order, or delay a single outbound pulse. No
# packet fields, player state, timestamps or game clocks are rewritten.
TRACK="""()=>{
  let socket,queue=null,packet=null,when,received=0,active=false;
  const log={down:[],sent:[],release:[],shots:[],cues:[]};
  const now=()=>performance.now();
  const q=window.delayTest={log};
  q.arm=()=>{active=true};
  q.pause=()=>{queue=[]};
  q.resume=()=>{
    const saved=queue;
    queue=null;
    for(const data of saved)socket.dispatchEvent(new MessageEvent('message',{data}));
    return saved.length;
  };
  q.delay=()=>{packet=true};
  q.flush=()=>{
    const data=packet;
    packet=null;
    log.release.push([Math.round(now()-when),qa.state.inputTimeMs-JSON.parse(data).seenTimeMs]);
    socket.release(data);
  };
  addEventListener('pointerdown',e=>{
    if(active&&e.target.closest('#use-device')){
      if(!e.isTrusted||e.pointerType!=='touch')throw Error('expected native touch');
      log.down.push(Math.round(now()-received));
    }
  },true);
  addEventListener('prism:audio-cue',({detail:d})=>{
    if(active&&d.cue==='pulse')log.cues.push([d.slot,d.pulseSequence]);
  });
  window.WebSocket=class extends WebSocket{
    constructor(...args){
      super(...args);
      socket=this;
      this.addEventListener('message',e=>{
        const s=JSON.parse(e.data);
        if(s.type!=='state')return;
        if(queue&&e.isTrusted){
          queue.push(e.data);
          e.stopImmediatePropagation();
          return;
        }
        received=now();
        if(!active)return;
        const p=s.players.find(p=>p.team===q.team);
        if(p.pulseSequence>(log.shots.at(-1)?.[0]??0)){
          log.shots.push([p.pulseSequence,p.activeSlot,p.longAmmo.loaded,p.longAmmo.reserve]);
        }
      },true);
    }
    release(raw){super.send(raw)}
    send(raw){
      const c=JSON.parse(raw);
      if(active&&c.type==='pulse'){
        log.sent.push([log.down.length,c.seenSlot,c.seenTimeMs]);
        if(packet===true){
          packet=raw;
          when=now();
          return;
        }
      }
      return super.send(raw);
    }
  };
}"""


class Browser:
    def __init__(self,browser):
        self.browser=browser

    def new_page(self,**kw):
        p=self.browser.new_page(**kw)
        p.add_init_script(f'({TRACK})()')
        return p


def trial(browser,url,side,slot):
    from deckview_rotate import PAIR, join, wait
    from eyepiece_rapid import choose
    from shoulder_room import focus
    room='EG-'+token_hex(4)
    errors=[]
    tabs=[join(Browser(browser),url,room,n,errors,(568,320)) for n in ('Cloud','Copper')]
    actor,peer=tabs[side],tabs[1-side]
    for p in tabs:
        wait(p,PAIR)
    focus(actor)
    actor.locator('#round-start').wait_for(state='hidden')
    choose(actor,slot)
    team=actor.evaluate('qa.me.team')
    for p in tabs:
        assert p.evaluate(SETTINGS)==DEFAULT
        p.wait_for_function('s=>qa.state.players.some(x=>x.activeSlot===s&&x.weaponReady)',arg=slot)
        p.evaluate('t=>{delayTest.team=t;delayTest.arm()}',team)
    button=actor.locator('#use-device')
    # With the last delivered snapshot older than 500 ms, no command should leave.
    actor.evaluate('delayTest.pause()')
    actor.wait_for_timeout(600)
    button.tap()
    sent=actor.evaluate('delayTest.log.sent.length')
    buffered=actor.evaluate('delayTest.resume()')
    assert not sent and buffered>0
    # The local state is current, but delivery to the server is delayed.
    for age in (140,780):
        actor.evaluate('delayTest.delay()')
        button.tap()
        actor.wait_for_function("""age=>qa.state.inputTimeMs-delayTest.log.sent.at(-1)[2]>=age""",arg=age)
        actor.evaluate('delayTest.flush()')
        if age==140:
            for p in tabs:
                p.wait_for_function('delayTest.log.shots.length===1')
            actor.wait_for_function('qa.me.weaponReady')
        else:
            actor.wait_for_function('t=>qa.state.inputTimeMs-t>250',arg=actor.evaluate('qa.state.inputTimeMs'))
            assert actor.evaluate('qa.me.pulseSequence')==peer.evaluate('qa.peer.pulseSequence')==1
    button.tap()
    for p in tabs:
        p.wait_for_function('delayTest.log.shots.length===2&&delayTest.log.cues.length===2')
    actor.wait_for_function('qa.me.weaponReady')
    assert not errors
    assert actor.evaluate('qa.ammo(qa.me)')==peer.evaluate('qa.ammo(qa.peer)')
    row=dict(team=team,slot=slot,buffered=buffered,actor=actor.evaluate('delayTest.log'),
             peer=peer.evaluate('delayTest.log'))
    print(team,slot,row['actor'],row['peer'],flush=True)
    for p in tabs:
        p.context.close()
    return row


def verify(data,folder):
    assert data['sound']==DEFAULT and data['world']=='harbor'
    assert [(r['team'],r['slot']) for r in data['rows']]==[('cyan',24),('amber',27)]
    for r in data['rows']:
        slot=r['slot']
        cap={24:18,27:5}[slot]
        a,b=r['actor'],r['peer']
        assert r['buffered']>1 and len(a['down'])==4
        assert a['down'][0]>=500 and all(0<=t<500 for t in a['down'][1:])
        assert [c[:2] for c in a['sent']]==[[i,slot] for i in (2,3,4)]
        assert len(a['release'])==2 and 140<=a['release'][0][1]<650 and a['release'][1][1]>=780
        assert b['sent']==b['down']==b['release']==[]
        assert a['shots']==b['shots']==[[n,slot,cap-n,cap*2] for n in (1,2)]
        assert a['cues']==b['cues']==[[slot,n] for n in (1,2)]
    return dict(taps=8,suppressed=2,expired=2,accepted=4)


def run(game,receipt,out):
    from playwright.sync_api import sync_playwright
    manifest=game/'SHA256SUMS'
    assert hashes(game)==dict({s[66:]:s[:64] for s in manifest.read_text('utf8').splitlines()},
                              SHA256SUMS=receipt['inventorySha256'])
    assert sha256((game/'PrismYard.Server.dll').read_bytes()).hexdigest()==receipt['serverSha256']
    out.mkdir(parents=True,exist_ok=False)
    with TemporaryDirectory() as tmp,sync_playwright() as pw:
        work=Path(tmp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(
                channel='chrome',args=['--mute-audio']) as browser:
            url=f'http://127.0.0.1:{server.port}'
            rows=[trial(browser,url,side,slot) for side,slot in enumerate((24,27))]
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
