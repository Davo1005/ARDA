"""Hold actual state packets on one mobile client, then drain and re-aim on each team."""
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
from changeover_tabs import picture
from remainder_scope import DEFAULT,WORLD,digest
from verify_web_package import environment,hashes,local_game

# Install before the game or observer attaches its listeners. Only the actor
# queues genuine inbound states. Preserve their bodies, order and multiplicity.
GATE="""()=>{
  window.WebSocket=class extends WebSocket{
    constructor(...args){
      super(...args);
      const queue=[];
      let started=null,frozen;
      const ms=()=>Math.round(performance.now()-started);
      this.addEventListener('message',e=>{
        if(started===null||!e.isTrusted||JSON.parse(e.data).type!=='state')return;
        e.stopImmediatePropagation();
        queue.push(new MessageEvent('message',{data:e.data,origin:e.origin}));
      });
      window.freeze=()=>{
        frozen=qa.state;
        started=performance.now();
        const stage=document.getElementById('stage');
        const low=document.getElementById('touch-crouch');
        const observer=new MutationObserver(()=>{
          if(!stage.hasAttribute('data-scoped')&&low.getAttribute('aria-pressed')==='false'){
            qa.dropped=ms();
            observer.disconnect();
          }
        });
        observer.observe(stage,{attributes:true,attributeFilter:['data-scoped']});
        observer.observe(low,{attributes:true,attributeFilter:['aria-pressed']});
      };
      window.drain=()=>{
        const out={queued:queue.length,duration:ms(),dropped:qa.dropped,
                   unchanged:qa.state===frozen,delivered:0,wrong:0};
        started=null;
        for(const packet of queue.splice(0)){
          const prior=qa.state;
          this.dispatchEvent(packet);
          if(qa.state!==prior)out.delivered++;
          if(qa.me.activeSlot!==27||qa.me.pulseSequence!==0||qa.state.activeCount!==2||
             qa.state.heldCount||qa.me.sprinting)out.wrong++;
        }
        return out;
      };
    }
  };
}"""

AUDIT="""()=>{
  const q=qa.sample={commands:[],cues:[],stances:[],edges:[]};
  const send=WebSocket.prototype.send;
  WebSocket.prototype.send=function(raw){
    const m=JSON.parse(raw);
    if(['pulse','reload','equip','jump'].includes(m.type))q.commands.push([m.type,m.seenSlot]);
    if(m.type==='input'&&q.stances.at(-1)!==!!m.crouch)q.stances.push(!!m.crouch);
    return send.call(this,raw);
  };
  addEventListener('prism:audio-cue',({detail:d})=>{
    if(['pulse','long-reload-complete','long-empty'].includes(d.cue))
      q.cues.push([d.cue,d.slot,d.pulseSequence,d.actorId===qa.me.id]);
  });
  for(const t of ['pointerdown','pointerup','pointercancel']){
    addEventListener(t,e=>{
      const id=e.target.closest('button')?.id;
      if(['touch-crouch','touch-scope','use-device'].includes(id))
        q.edges.push([t,id,e.isTrusted&&e.pointerType==='touch']);
    },true);
  }
}"""
PHOTO="""()=>{
  const src=document.getElementById('arena-view'),copy=document.createElement('canvas');
  const scale=Math.min(1,760/Math.max(src.width,src.height));
  copy.width=Math.round(src.width*scale);copy.height=Math.round(src.height*scale);
  copy.getContext('2d').drawImage(src,0,0,copy.width,copy.height);
  return copy.toDataURL('image/webp',.91).split(',')[1];
}"""


def join(browser,url,room,name,size,errors):
    from deckview_rotate import INPUT,WATCH,register,skip
    p=browser.new_page(viewport=dict(width=size[0],height=size[1]),is_mobile=True,has_touch=True)
    p.set_default_timeout(10500)
    p.on('pageerror',lambda _:errors.append('page'))
    p.on('response',lambda r:errors.append('server') if r.status>=500 else None)
    register(p,url)
    p.add_init_script(f'({GATE})();({WATCH})(false);({INPUT})()')
    p.goto(url+'/?world='+WORLD,wait_until='domcontentloaded')
    skip(p)
    p.wait_for_function("document.getElementById('world').value==='depot'")
    p.locator('#player-name').fill(name)
    p.locator('#team-size').select_option('1')
    p.locator('#room-code').fill(room)
    p.locator('#join').tap()
    if name=='Cloud':
        p.locator('#inspect-waiting').wait_for(state='visible')
    return p


def trial(actor,peer,out):
    from carryover_scope import OBSERVE
    from deckview_rotate import PAIR,SEAT,wait
    from eyepiece_touch import READ
    from lastseat_browser import SETTINGS
    from sidestep_motion import Fingers,point
    actor.bring_to_front()
    actor.evaluate(OBSERVE)
    team=actor.evaluate('qa.me.team')
    hand=Fingers(actor)
    hand.tap('loadout-toggle')
    actor.locator('#loadout-options [data-slot="27"]').tap()
    wait(actor,'qa.me.activeSlot===27&&qa.me.weaponReady')
    wait(peer,'qa.peer.activeSlot===27')
    seats=[p.evaluate(SEAT) for p in (actor,peer)]
    for p in (actor,peer):
        p.evaluate(AUDIT)
    views={}
    images={}

    def save(tag,photo=False):
        r=actor.evaluate(READ)
        view={k:r[k] for k in ('slot','sequence','pressed','mag','draws','projection','reticle','ammo')}
        view.update(delayed='connection delayed' in r['hint'].lower(),
                    low=actor.evaluate("document.getElementById('touch-crouch').getAttribute('aria-pressed')==='true'"),
                    held=actor.evaluate('qa.pressed.size'),
                    crouched=actor.evaluate('qa.me.crouching'),remote=peer.evaluate('qa.peer.crouching'))
        views[tag]=view
        if photo:
            name=f'{team}-{tag}.webp'
            images[name]=picture(out,name,actor.evaluate(PHOTO))

    hand.tap('touch-crouch')
    wait(actor,'qa.me.crouching')
    wait(peer,'qa.peer.crouching')
    hand.tap('touch-scope')
    wait(actor,'optic.last?.cross.length===4')
    save('before',True)
    actor.evaluate('freeze()')
    actor.wait_for_timeout(940)
    wait(actor,'qa.dropped&&optic.last?.cross.length===0')
    wait(peer,'!qa.peer.crouching')
    # Try to fire during the outage. Keep the same physical finger down
    # until after recovery, then release it without issuing a new press.
    x,y,_=point(actor,'use-device')
    hand.event('Start',1,x,y)
    save('stalled')
    gap=actor.evaluate('drain()')
    wait(actor,'!qa.me.crouching&&optic.last?.cross.length===0')
    actor.evaluate('()=>new Promise(ok=>requestAnimationFrame(()=>requestAnimationFrame(()=>ok())))')
    save('restored',True)
    actor.wait_for_timeout(380)
    save('held')
    hand.event('End',1,x,y)
    actor.wait_for_timeout(220)
    save('released')
    for p in (actor,peer):
        assert p.evaluate('!qa.sample.commands.length&&!qa.sample.cues.length')
    hand.tap('touch-scope')
    wait(actor,'optic.last?.cross.length===4')
    save('fresh',True)
    hand.tap('use-device')
    wait(actor,'qa.me.pulseSequence===1&&qa.me.weaponReady&&optic.last?.sequence===1')
    wait(peer,'qa.peer.pulseSequence===1&&qa.peer.weaponReady')
    save('shot')
    for p,seat in zip((actor,peer),seats):
        assert p.evaluate(SEAT)==seat and p.evaluate(SETTINGS)==DEFAULT
        assert p.evaluate(PAIR+'&&qa.welcomes===1')
    assert peer.evaluate('qa.ammo(qa.peer)')==views['shot']['ammo']
    return dict(team=team,viewport=actor.evaluate('[innerWidth,innerHeight]'),gap=gap,views=views,
                images=images,actor=actor.evaluate('qa.sample'),observer=peer.evaluate('qa.sample'),
                sameSeats=True,quietThroughRelease=True)


def verify(data,folder):
    """Replay the checks using only the standard library and saved canvases."""
    if not __debug__:
        raise RuntimeError('Enable assertions')
    folder=Path(folder)
    assert not re.search(r'https?://|wss?://|@|returnProof|resumeProof|profileId|127[.]0[.]0[.]1|password|localhost|cookie|token|GS-[0-9a-f]{8}',json.dumps(data),re.I)
    assert re.fullmatch('[0-9a-f]{40}',data['commit'])
    assert re.fullmatch(r'\d+(?:\.\d+){3}',data['chrome'])
    for k in ('archiveSha256','serverSha256','inventorySha256','revision'):
        assert re.fullmatch('[0-9a-f]{64}',data[k])
    assert data['world']==WORLD=='depot' and data['sound']==DEFAULT==[65,False,False,False]
    assert [(r['team'],r['viewport']) for r in data['rows']]==[('cyan',[320,568]),('amber',[568,320])]
    keys=['touch-crouch','touch-scope','use-device','touch-scope','use-device']
    edges=[[kind,button,True] for button in keys for kind in ('pointerdown','pointerup')]
    stages=['before','stalled','restored','held','released','fresh','shot']
    totals=0
    delays=[]
    resets=[]
    for row in data['rows']:
        gap=row['gap']
        assert gap['duration']>=850 and 0<gap['dropped']<gap['duration']
        assert gap['unchanged'] and gap['queued']==gap['delivered']>=2 and gap['wrong']==0
        totals+=gap['delivered']
        delays.append(gap['duration'])
        resets.append(gap['dropped'])
        assert row['sameSeats'] and row['quietThroughRelease']
        assert row['actor']==dict(commands=[['pulse',27]],cues=[['pulse',27,1,True]],
                                  stances=[True,False],edges=edges)
        assert row['observer']==dict(commands=[],cues=[['pulse',27,1,False]],stances=[],edges=[])
        assert set(row['views'])==set(stages)
        for tag in stages:
            scoped=tag in ('before','fresh','shot')
            seq=int(tag=='shot')
            # Only the frozen snapshot can still show the pre-gap crouch.
            # Both control state and the peer have already seen the release.
            expected=dict(slot=27,sequence=seq,pressed=str(scoped).lower(),mag=3 if scoped else 1,
                          draws=int(not scoped),projection=True,reticle=True,ammo=[5-seq,10,seq],
                          delayed=tag=='stalled',low=tag=='before',held=int(tag in ('stalled','restored','held')),
                          crouched=tag in ('before','stalled'),remote=tag=='before')
            assert row['views'][tag]==expected,(row['team'],tag)
        names={row['team']+'-'+tag+'.webp' for tag in ('before','restored','fresh')}
        assert set(row['images'])==names and len(set(row['images'].values()))==3
        for name,stamp in row['images'].items():
            path=folder/name
            assert digest(path)==stamp and path.read_bytes()[8:12]==b'WEBP'
    return dict(gapsMs=delays,resetMs=resets,delivered=totals,shots=2,staleCues=0,images=6)


def run(game,receipt,out):
    from playwright.sync_api import sync_playwright
    from deckview_rotate import PAIR,wait
    inventory=game/'SHA256SUMS'
    assert digest(inventory)==receipt['inventorySha256']
    assert digest(game/'PrismYard.Server.dll')==receipt['serverSha256']
    assert hashes(game)==dict({s[66:]:s[:64] for s in inventory.read_text('utf8').splitlines()},
                              SHA256SUMS=receipt['inventorySha256'])
    out.mkdir(exist_ok=False,parents=True)
    with TemporaryDirectory(prefix='arda-gap-') as tmp,sync_playwright() as pw:
        work=Path(tmp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(
                channel='chrome',args=['--mute-audio','--disable-background-networking']) as browser:
            url=f'http://127.0.0.1:{server.port}'
            errors=[]
            room='GS-'+token_hex(4)
            tabs=[join(browser,url,room,name,size,errors)
                  for name,size in [('Cloud',(320,568)),('Copper',(568,320))]]
            for p in tabs:
                wait(p,PAIR+'&&qa.me.weaponReady')
                assert p.evaluate('qa.first.revision')==receipt['worlds'][WORLD]
            rows=[trial(tabs[i],tabs[1-i],out) for i in range(2)]
            for p in tabs:
                p.context.close()
            assert not errors
            return dict(commit=receipt['commit'],archiveSha256=receipt['sha256'],chrome=browser.version,
                        serverSha256=receipt['serverSha256'],inventorySha256=receipt['inventorySha256'],
                        sound=DEFAULT,world=WORLD,revision=receipt['worlds'][WORLD],rows=rows)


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
        (args.out/'summary.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
    except Exception as error:
        frames=[f'{Path(f.filename).name}:{f.lineno}' for f in traceback.extract_tb(error.__traceback__)
                if Path(f.filename).parent==QA]
        sys.exit(f'Gap check failed ({type(error).__name__}) at {" > ".join(frames)}')
