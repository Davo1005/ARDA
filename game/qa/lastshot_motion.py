"""Reproduce a delayed local M4A4 shot on both sides of a real Chrome tab switch."""
from argparse import ArgumentParser
from base64 import b64decode
import json
from pathlib import Path
import re
import sys
from time import sleep

sys.path.insert(0,str(Path(__file__).resolve().parent))
from lastseat_browser import DEFAULT, SETTINGS, digest
from shiftfire_sound import run

# Buffer only incoming states. Nothing is synthesized on the wire. Observe
# recoil via the hand animation and the faces actually submitted to the arena.
WATCH="""async()=>{
  const {LongEmitterFeedback}=await import('/long-emitter-feedback.js');
  const {ArenaView}=await import('/arena.js');
  const {HeldDeviceView}=await import('/loadout-view.js');
  const faces=LongEmitterFeedback.prototype.faces,draw=ArenaView.prototype.render;
  const hand=HeldDeviceView.prototype.observe;
  let pending=[],start,enabled=false,q,photos;
  window.begin=()=>{
    q=window.motion={frames:0,faces:[],kick:[],accepted:[],cue:[],errors:0};
    // Check the exact lifetime on a separate renderer. At 229.75 ms
    // the impact still exists even though rounding gives 230.
    q.boundary=[229.75,230,230.25].map(age=>{
      const shot={sourceId:'probe',pulseSequence:1,born:0,from:[0,0,0],to:[0,0,1],direction:[0,0,1],color:[255,255,255]};
      return [age,faces.call({shots:[shot]},age).length];
    });
    photos=window.photos={};
    start=performance.now();
    enabled=true;
  };
  const ms=()=>Math.round(performance.now()-start);
  addEventListener('prism:audio-cue',({detail:d})=>{
    if(q&&d.actorId===mine.id&&d.cue==='pulse')q.cue.push(d.pulseSequence);
  });
  window.WebSocket=class extends WebSocket{
    constructor(...args){
      super(...args);
      this.addEventListener('message',e=>{
        if(!enabled||!e.isTrusted)return;
        const packet=JSON.parse(e.data);
        if(packet.type!=='state')return;
        const player=packet.players.find(p=>p.id===mine.id);
        if(player.pulseSequence>q.accepted.length)q.accepted.push([player.pulseSequence,ms()]);
        e.stopImmediatePropagation();
        pending.push(e.data);
      },true);
    }
  };
  window.flushShot=()=>{
    enabled=false;
    q.ms=ms();
    q.held=pending.length;
    for(const data of pending.splice(0))ws.dispatchEvent(new MessageEvent('message',{data}));
  };
  LongEmitterFeedback.prototype.faces=function(now){
    const result=faces.apply(this,arguments);
    if(q&&result.length){
      for(const shot of this.shots){
        if(shot.sourceId===mine.id)q.faces.push([shot.pulseSequence,result.length,now-shot.born]);
      }
    }
    return result;
  };
  HeldDeviceView.prototype.observe=function(p){
    const recoil=hand.apply(this,arguments);
    if(q&&p&&p.id===mine.id&&recoil>0)q.kick.push([p.pulseSequence,Math.round(recoil*1000)]);
    return recoil;
  };
  ArenaView.prototype.render=function(p,others,yaw,t,active){
    const result=draw.apply(this,arguments);
    if(!q||!active||document.hidden||this.canvas.id!=='arena-view'||p.id!==mine.id)return result;
    q.frames++;
    const seq=p.pulseSequence;
    if(seq>0&&!photos[seq]){
      q.at??={};
      q.at[seq]??=ms();
      if(ms()-q.at[seq]>=65){
        photos[seq]=this.canvas.toDataURL('image/webp',.92).split(',')[1];
      }
    }
    return result;
  };
}"""


def observe(game,away,peer,out):
    from anchor_tabs import key

    def fire():
        key(game,'Space')
        key(game,'Space',False)

    for p in (game,peer):
        if p.read("!document.getElementById('released').hidden"):
            p.click('resume')
        p.read("document.getElementById('arena-view').focus()")
        p.wait("document.activeElement.id==='arena-view'&&mine.weaponReady")
        p.read('resetChecks()')
    team=game.read('mine.team')
    game.read('begin()')
    fire()
    game.wait('motion.accepted.length===1')
    away.send('Page.bringToFront')
    game.wait('document.hidden')
    peer.wait('rival.pulseSequence===1')
    sleep(1.2)
    game.send('Page.bringToFront')
    game.wait("!document.hidden&&document.getElementById('control-hint').textContent.includes('Connection delayed')")
    game.read('flushShot()')
    game.wait('photos[1]&&mine.weaponReady')
    sleep(.32)
    old=game.read('[mine.pulseSequence,mine.longAmmo.loaded,mine.longAmmo.reserve]')
    game.click('resume')
    game.wait("document.getElementById('released').hidden")
    fire()
    game.wait('photos[2]&&mine.weaponReady')
    peer.wait('rival.pulseSequence===2')
    sleep(.29)
    assert all(p.read('('+SETTINGS+')()')==DEFAULT for p in (game,peer))
    result=game.read('({team:mine.team,motion,visibility,actions,errors:trialErrors})')
    result.update(old=old,images={},final=[p.read(f'[{r}.pulseSequence,{r}.longAmmo.loaded,{r}.longAmmo.reserve]')
                                               for p,r in [(game,'mine'),(peer,'rival')]])
    for seq,body in game.read('photos').items():
        path=out/f'{team}-{seq}.webp'
        path.write_bytes(b64decode(body))
        result['images'][path.name]=digest(path)
    print(team,result,flush=True)
    return result


def verify(data,folder,receipt,reference):
    if not __debug__:
        raise RuntimeError('Enable assertions')
    assert data['reference'] is reference
    assert data['commit']==receipt['commit'] and data['archiveSha256']==receipt['sha256']
    assert data['revision']==receipt['worlds']['yerevan']
    assert not re.search(r'@|https?://|wss?://|cookie|profileId|password|token|resumeProof|SA-[0-9a-f]{8}',
                         json.dumps(data),re.I)
    assert [row['team'] for row in data['rows']]==['cyan','amber']
    delays=[]
    for row in data['rows']:
        assert not row['errors'] and row['visibility']==[True,False]
        assert row['actions']==[['pulse',19]]*2
        assert row['old']==[1,11,24] and row['final']==[[2,10,24]]*2
        motion=row['motion']
        assert len(motion['accepted'])==1
        seq,arrival=motion['accepted'][0]
        delay=motion['ms']-arrival
        assert seq==1 and delay>=1100 and arrival>=0 and motion['held']>=2
        assert motion['frames']>=4 and motion['cue']==[2]
        assert motion['at']['2']>motion['at']['1']>=motion['ms']
        delays.append(delay)
        # Old evidence must show both launches. No delayed frame, flash of
        # recoil, or stale cue may precede the live second shot on the new build.
        for field in ('faces','kick'):
            expected=[1,2] if reference else [2]
            assert list(dict.fromkeys(v[0] for v in motion[field]))==expected
            assert all(v[1]>0 for v in motion[field])
        assert all(age<230 for _,_,age in motion['faces'])
        if 'boundary' in motion:
            assert motion['boundary']==[[229.75,8],[230,0],[230.25,0]]
        assert set(row['images'])=={f"{row['team']}-{seq}.webp" for seq in (1,2)}
        for file,checksum in row['images'].items():
            assert digest(folder/file)==checksum and (folder/file).read_bytes()[8:12]==b'WEBP'
    return dict(teams=2,shots=4,oldRecoil=2*int(reference),oldTraces=2*int(reference),
                freshRecoil=2,freshTraces=2,delayMs=delays,images=4)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--reference',action='store_true')
    for arg in ('game','receipt','out'):
        parser.add_argument(arg,type=Path)
    args=parser.parse_args()
    if not __debug__ or args.out.exists() or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Use an unused folder outside the game and enable assertions.')
    receipt=json.loads(args.receipt.read_bytes())
    args.out.mkdir(parents=True)
    report=run(args.game.resolve(),receipt,args.reference,observe=WATCH,
               exercise=lambda *players:observe(*players,args.out))
    print(verify(report,args.out,receipt,args.reference))
    (args.out/'summary.json').write_bytes((json.dumps(report,separators=(',',':'))+'\n').encode())
