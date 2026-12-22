"""Delay a real dry fire across a Chrome tab switch, then press again with no reserve."""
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

WATCH="""async()=>{
  const {ArenaView}=await import('/arena.js');
  const {HeldDeviceView}=await import('/loadout-view.js');
  const hand=HeldDeviceView.prototype.draw,render=ArenaView.prototype.render;
  let waiting=false,hold=[],first,tracking=false,pose,shot;
  const q=window.dry={empty:[],hits:[],errors:0};
  window.snaps={};
  window.ammo=p=>[p.pulseSequence,p.longAmmo.loaded,p.longAmmo.reserve,p.longAmmo.emptySequence,
                  p.longAmmo.reloadStartedSequence,p.longAmmo.reloadCompletedSequence,p.longAmmo.reloading];
  window.armDry=()=>{waiting=true};
  window.WebSocket=class extends WebSocket{
    constructor(...args){
      super(...args);
      this.addEventListener('message',e=>{
        if(!waiting||!e.isTrusted)return;
        const s=JSON.parse(e.data);
        if(s.type!=='state')return;
        const p=s.players.find(x=>x.id===mine.id);
        if(!hold.length&&!p.longAmmo.emptySequence)return;
        if(!hold.length){first=performance.now();q.arrival=ammo(p)}
        hold.push(e.data);e.stopImmediatePropagation();
      },true);
    }
  };
  window.releaseDry=()=>{
    q.delay=Math.floor(performance.now()-first);q.held=hold.length;
    waiting=false;tracking=true;
    for(const data of hold.splice(0))ws.dispatchEvent(new MessageEvent('message',{data}));
  };
  addEventListener('prism:audio-cue',({detail:d})=>{
    if(d.cue==='long-empty')q.empty.push([d.actorId===d.listenerId,d.slot,d.pulseSequence]);
    if(d.cue==='pulse'||d.cue==='long-reload-complete')
      q.hits.push([d.cue,d.actorId===d.listenerId,d.slot,d.pulseSequence]);
  });
  HeldDeviceView.prototype.draw=function(ctx,player,now,light,motion,frame){
    if(!tracking||ctx.canvas.id!=='arena-view')return hand.apply(this,arguments);
    const rotate=ctx.rotate;
    pose=0;
    ctx.rotate=function(angle){
      pose+=angle;
      return rotate.apply(this,arguments);
    };
    try{return hand.apply(this,arguments)}
    finally{delete ctx.rotate}
  };
  ArenaView.prototype.render=function(p,others,yaw,t,active){
    pose=null;
    const result=render.apply(this,arguments);
    if(!active||!tracking||this.canvas.id!=='arena-view'||document.hidden||p.id!==mine.id)return result;
    const n=p.longAmmo.emptySequence;
    if(n>0){
      if(pose===null)q.errors++;
      const entry=(q.poses??={})[n]??={frames:0,angles:[]};
      entry.frames++;
      if(pose)entry.angles.push(Math.round(pose*1e6));
      if(!snaps[n])snaps[n]=this.canvas.toDataURL('image/webp',.93).split(',')[1];
    }
    return result;
  };
}"""


def exercise(game,away,peer,out):
    from anchor_tabs import key

    def press(code):
        key(game,code)
        key(game,code,False)

    for p in (game,peer):
        if p.read("!document.getElementById('released').hidden"):
            p.click('resume')
        p.read("document.getElementById('arena-view').focus()")
        p.wait("document.activeElement.id==='arena-view'&&mine.weaponReady")
        p.read('resetChecks();dry.empty=[];dry.hits=[]')
    team=game.read('mine.team')
    stages=[]

    def both(expression):
        for p,who in ((game,'mine'),(peer,'rival')):
            p.wait(expression.replace('@',who))
        pair=[game.read('ammo(mine)'),peer.read('ammo(rival)')]
        stages.append(pair)
        print(team,pair,flush=True)

    for i in range(3):
        if i:
            for down in (True,False):
                game.send('Input.dispatchKeyEvent',type='keyDown' if down else 'keyUp',
                          code='KeyR',key='r',windowsVirtualKeyCode=82,nativeVirtualKeyCode=82,
                          text='r' if down else '')
            both(f'@.longAmmo.reloadCompletedSequence==={i}&&@.weaponReady')
        key(game,'Space')
        both(f'@.pulseSequence==={(i+1)*12}&&!@.longAmmo.loaded')
        key(game,'Space',False)
        sleep(.34)
    game.read('armDry()')
    press('Space')
    game.wait('dry.arrival')
    away.send('Page.bringToFront')
    game.wait('document.hidden')
    peer.wait('rival.longAmmo.emptySequence===1')
    sleep(1.1)
    game.send('Page.bringToFront')
    game.wait("!document.hidden&&document.getElementById('control-hint').textContent.includes('Connection delayed')")
    game.read('releaseDry()')
    both('@.longAmmo.emptySequence===1')
    game.wait('snaps[1]')
    sleep(.28)
    game.click('resume')
    game.wait("document.getElementById('released').hidden")
    press('Space')
    both('@.longAmmo.emptySequence===2')
    game.wait('snaps[2]')
    sleep(.35)
    assert all(p.read('('+SETTINGS+')()')==DEFAULT and not p.read('trialErrors') for p in (game,peer))
    report=game.read('({team:mine.team,visibility,actions,actor:dry})')
    report.update(stages=stages,images={},peer=peer.read('dry'))
    for seq,body in game.read('snaps').items():
        path=out/f'{team}-{seq}.webp'
        path.write_bytes(b64decode(body))
        report['images'][path.name]=digest(path)
    print(team,report['actor']['poses'],report['actor']['empty'],report['peer']['empty'],flush=True)
    return report


def verify(data,folder,receipt,reference):
    if not __debug__:
        raise RuntimeError('Enable assertions')
    assert data['reference'] is reference
    assert data['commit']==receipt['commit'] and data['archiveSha256']==receipt['sha256']
    assert data['revision']==receipt['worlds']['yerevan']
    assert not re.search(r'@|https?://|wss?://|cookie|profileId|password|token|resumeProof|SA-[0-9a-f]{8}',
                         json.dumps(data),re.I)
    assert [r['team'] for r in data['rows']]==['cyan','amber']
    intervals=[]
    empty=[36,0,0,1,2,2,False]
    stages=[[12,0,24,0,0,0,False],[12,12,12,0,1,1,False],[24,0,12,0,1,1,False],
            [24,12,0,0,2,2,False],[36,0,0,0,2,2,False],empty,[36,0,0,2,2,2,False]]
    for r in data['rows']:
        assert r['stages']==[[s,s] for s in stages] and r['visibility']==[True,False]
        assert r['actions']==([['pulse',19]]*12+[['reload',19]])*2+[['pulse',19]]*14
        for role in ('actor','peer'):
            side=r[role]
            own=role=='actor'
            cues=[]
            for n in range(1,37):
                cues.append(['pulse',own,19,n])
                if n in (12,24):
                    cues.append(['long-reload-complete',own,19,n])
            assert side['hits']==cues and not side['errors']
            assert side['empty']==[[own,19,36]]*(1 if own else 2)
        a=r['actor']
        assert a['arrival']==empty and a['delay']>=1000 and a['held']>=2
        intervals.append(a['delay'])
        assert set(a['poses'])=={'1','2'}
        for num,pose in a['poses'].items():
            angles=pose['angles']
            assert pose['frames']>=2 and bool(angles)==(reference or num=='2')
            if angles:
                assert angles[0]==26000 and angles==sorted(angles,reverse=True) and min(angles)>=0
        assert set(r['images'])=={f"{r['team']}-{i}.webp" for i in (1,2)}
        for file,checksum in r['images'].items():
            assert digest(folder/file)==checksum and (folder/file).read_bytes()[8:12]==b'WEBP'
    return dict(teams=2,shots=72,reloads=4,dryPresses=4,oldTilts=2*int(reference),
                freshTilts=2,delayMs=intervals,images=4)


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
    result=run(args.game.resolve(),receipt,args.reference,observe=WATCH,
               exercise=lambda *players:exercise(*players,args.out))
    print(verify(result,args.out,receipt,args.reference))
    (args.out/'summary.json').write_bytes((json.dumps(result,separators=(',',':'))+'\n').encode())
