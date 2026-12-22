"""Hold a real Chrome touch trigger across queued snapshots in a two-human room."""
from argparse import ArgumentParser
import json
from pathlib import Path
import re
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory
import traceback

QA=Path(__file__).resolve().parent
sys.path.insert(0,str(QA))
from roundtrip_series import TEAMS,digest
from verify_web_package import environment,hashes,local_game

from changeover_tabs import picture

# Only the actor's incoming state delivery is gated. Pass through shot two
# before holding subsequent packets, so its cue cannot be mistaken for a retry.
WATCH="""()=>{
  const stamp=()=>Math.round(performance.now()-begin);
  let team,owner,socket,begin,held=false,active=false,blocking=false,started=false,log,previous;
  const queue=[];
  const q=window.gap={};
  q.start=(side,actor)=>{
    team=side;owner=actor;begin=performance.now();active=true;
    started=blocking=held=false;
    q.log=log={wire:[],seen:[],sent:[],cues:[],touch:[],stops:[],heldAtFlush:false};
    previous=null;
  };
  const hint=()=>document.querySelector('#control-hint').textContent.includes('Connection delayed');
  q.flush=()=>{
    if(!blocking||!hint())throw Error('expected delayed state');
    log.flush=stamp();
    log.heldAtFlush=held;
    log.buffered=queue.length;
    log.replayed=0;
    blocking=false;
    for(const data of queue)socket.dispatchEvent(new MessageEvent('message',{data}));
    queue.length=0;
    log.resumed=!hint();
  };
  q.ready=()=>blocking&&stamp()-log.block>=920&&hint();
  q.end=()=>{
    active=false;
    return {...log,end:stamp(),pressed:qa.pressed.size,welcomes:qa.welcomes,
      focus:document.activeElement.id==='arena-view',held};
  };
  q.snap=()=>{
    const canvas=document.querySelector('#arena-view'),image=document.createElement('canvas');
    image.width=700;image.height=Math.round(canvas.height*image.width/canvas.width);
    image.getContext('2d').drawImage(canvas,0,0,image.width,image.height);
    return image.toDataURL('image/webp',.87).split(',')[1];
  };
  for(const kind of ['pointerdown','pointerup','pointercancel'])addEventListener(kind,e=>{
    if(!active)return;
    if(!e.isTrusted||e.pointerType!=='touch'||!e.target.closest('#use-device'))throw Error('touch');
    held=kind==='pointerdown';
    log.touch.push([stamp(),kind]);
  },true);
  addEventListener('prism:audio-cue',({detail:d})=>{
    if(active)log.cues.push([stamp(),d.cue,qa.state.players.find(x=>x.id===d.actorId)?.team,d.slot,d.pulseSequence]);
  });
  const track=(p,rows)=>{
    const a=p.longAmmo;
    if(p.activeSlot!==19||!a.automatic||a.reloading||p.isBot)throw Error('weapon');
    if(rows.at(-1)?.[1]!==p.pulseSequence)
      rows.push([stamp(),p.pulseSequence,a.loaded,a.reserve,p.lastLongUse?.outcome??null]);
  };
  window.WebSocket=class extends WebSocket{
    constructor(...args){
      super(...args);
      socket=this;
      this.addEventListener('message',e=>{
        if(!active)return;
        const s=JSON.parse(e.data);
        if(s.type!=='state')return;
        if(s.phase!=='playing'||s.activeCount!==2||s.heldCount)throw Error('round');
        const p=s.players.find(x=>x.team===team);
        if(e.isTrusted){
          track(p,log.wire);
          if(blocking){
            queue.push(e.data);
            e.stopImmediatePropagation();
            return;
          }
        }
        if(!e.isTrusted&&e.data!==queue[log.replayed++])throw Error('unexpected delivery');
        if(previous!==null&&s.inputTimeMs<previous)throw Error('out of order');
        previous=s.inputTimeMs;
        track(p,log.seen);
        if(owner&&!started&&p.pulseSequence===2){
          started=blocking=true;
          log.block=stamp();
        }
      },true);
    }
    send(raw){
      const c=JSON.parse(raw);
      if(active&&c.type==='pulse')log.sent.push([stamp(),c.seenSlot,held]);
      if(active&&blocking&&c.type==='input'&&!c.forward&&!c.strafe)log.stops.push(stamp());
      return super.send(raw);
    }
  };
}"""


class Instrumented:
    def __init__(self,browser):
        self.browser=browser

    def new_page(self,**options):
        page=self.browser.new_page(**options)
        page.add_init_script('('+WATCH+')()')
        return page


def exercise(actor,peer,side,out):
    from shoulder_room import focus,wait
    from sidestep_fire import center
    focus(actor)
    team=TEAMS[side]
    images={}
    def shot(stage):
        name=f'{team}-{stage}.webp'
        images[name]=picture(out,name,actor.evaluate('gap.snap()'))

    wait(actor,'qa.me.weaponReady&&qa.me.activeSlot===19&&qa.me.pulseSequence===0')
    cadence=actor.evaluate('qa.me.longAmmo.cadenceMs')
    for p in (peer,actor):
        p.evaluate('([t,a])=>gap.start(t,a)',[team,p is actor])
        p.wait_for_function('gap.log.wire.length>0')
    session=actor.context.new_cdp_session(actor)
    try:
        session.send('Input.dispatchTouchEvent',dict(type='touchStart',touchPoints=[center(actor,'#use-device',2)]))
        actor.wait_for_function('gap.ready()')
        shot('delayed')
        actor.evaluate('gap.flush()')
        actor.wait_for_timeout(3*cadence)
        shot('returned')
        session.send('Input.dispatchTouchEvent',dict(type='touchEnd',touchPoints=[]))
        actor.wait_for_timeout(cadence+100)
        before=actor.evaluate('[qa.me.pulseSequence,qa.me.longAmmo.loaded,qa.pressed.size]')
        actor.locator('#use-device').tap()
        actor.wait_for_timeout(3*cadence)
        shot('fresh')
    finally:
        session.detach()
    client,observer=(p.evaluate('gap.end()') for p in (actor,peer))
    return dict(team=team,cadence=cadence,before=before,actor=client,peer=observer,images=images)


def verify(data,folder):
    """Replay the checks offline with the standard library."""
    if not __debug__:
        raise RuntimeError('Enable assertions')
    folder=Path(folder)
    assert not re.search(r'https?://|wss?://|@|returnProof|resumeProof|profileId|127[.]0[.]0[.]1|password|localhost|cookie|token|GF-[0-9a-f]{8}',json.dumps(data),re.I)
    assert re.fullmatch('[0-9a-f]{40}',data['commit'])
    assert re.fullmatch('[0-9a-f]{64}',data['archiveSha256'])
    assert re.fullmatch(r'\d+(?:\.\d+){3}',data['chrome']) and data['loopbackOnly']
    assert data['sound']==[65,False,False,False] and len(data['rows'])==2
    gaps=[]
    for team,row in zip(TEAMS,data['rows']):
        cadence=row['cadence']
        assert team==row['team'] and cadence==220 and row['before']==[2,10,0]
        actor,peer=row['actor'],row['peer']
        assert not peer['sent'] and not peer['touch'] and not peer['stops']
        assert actor['heldAtFlush'] and actor['resumed']
        assert actor['buffered']==actor['replayed']>=2
        assert actor['flush']-actor['block']>=850
        gaps.append(actor['flush']-actor['block'])
        assert len(actor['stops'])==1
        assert actor['block']<actor['stops'][0]<actor['flush']
        assert [kind for _,kind in actor['touch']]==['pointerdown','pointerup']*2
        down,up,fresh,release=[ms for ms,_ in actor['touch']]
        assert up-actor['flush']>=2*cadence and fresh-up>=cadence
        assert fresh<=release<=actor['end']-2*cadence
        assert [s[1:] for s in actor['sent']]==[[19,True]]*3
        a,b,c=[s[0] for s in actor['sent']]
        assert down<=a<b<=actor['block'] and fresh<=c<=release
        assert actor['cues'][1][0]<actor['flush'] and actor['cues'][2][0]>=c
        assert actor['focus']
        for client in (actor,peer):
            assert not client['held'] and not client['pressed'] and client['welcomes']==1
            assert [x[1:] for x in client['cues']]==[['pulse',team,19,i] for i in (1,2,3)]
            for name in ('wire','seen'):
                rows=client[name]
                assert [r[1:4] for r in rows]==[[i,12-i,24] for i in range(4)]
                assert rows[0][-1] is None and all(r[-1] in ('miss','hit') for r in rows[1:])
                assert [r[1:] for r in rows]==[r[1:] for r in actor['wire']]
                assert [r[0] for r in rows]==sorted(r[0] for r in rows)
        assert set(row['images'])=={f'{team}-{tag}.webp' for tag in ('delayed','returned','fresh')}
        for name,expected in row['images'].items():
            path=folder/name
            assert path.read_bytes()[8:12]==b'WEBP' and digest(path)==expected
    return dict(teams=2,gapsMs=gaps,shots=6,unrequested=0,duplicateCues=0,images=6)


def run(game,receipt,out):
    from playwright.sync_api import sync_playwright
    inventory=game/'SHA256SUMS'
    assert digest(inventory)==receipt['inventorySha256']
    assert digest(game/'PrismYard.Server.dll')==receipt['serverSha256']
    assert hashes(game)==dict({s[66:]:s[:64] for s in inventory.read_text('utf8').splitlines()},
                              SHA256SUMS=receipt['inventorySha256'])
    out.mkdir(exist_ok=False,parents=True)
    with TemporaryDirectory(prefix='arda-gapreset-') as tmp,sync_playwright() as pw:
        work=Path(tmp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(
                channel='chrome',args=['--mute-audio','--disable-background-networking']) as browser:
            url=f'http://127.0.0.1:{server.port}'
            from deckview_rotate import join
            from turnback_room import PAIR,wait
            from lastseat_browser import DEFAULT,SETTINGS
            errors,rows=[],[]
            room='GF-'+token_hex(4)
            tabs=[join(Instrumented(browser),url,room,name,errors,(568,320)) for name in ('Cloud','Copper')]
            for p in tabs:
                wait(p,PAIR)
            for i in range(2):
                rows.append(exercise(tabs[i],tabs[1-i],i,out))
            assert not errors and all(p.evaluate(SETTINGS)==DEFAULT for p in tabs)
            return dict(commit=receipt['commit'],archiveSha256=receipt['sha256'],chrome=browser.version,
                        loopbackOnly=True,sound=DEFAULT,rows=rows)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for arg in ('game','receipt','out'):
        parser.add_argument(arg,type=Path)
    args=parser.parse_args()
    if not __debug__ or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and use an unused output directory.')
    try:
        report=run(args.game.resolve(),json.loads(args.receipt.read_bytes()),args.out.resolve())
        print(verify(report,args.out))
        (args.out/'summary.json').write_bytes((json.dumps(report,separators=(',',':'))+'\n').encode())
    except Exception as error:
        frames=[f'{Path(f.filename).name}:{f.lineno}' for f in traceback.extract_tb(error.__traceback__)
                if Path(f.filename).parent==QA]
        sys.exit(f'Touch gap failed ({type(error).__name__}) at {" > ".join(frames)}')
