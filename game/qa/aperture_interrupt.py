"""Interrupt a real M4A4 reload with the pistol shortcut and compare rotated and fixed-size clients."""
from argparse import ArgumentParser
from base64 import b64decode
import json
from pathlib import Path
import re
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0,str(Path(__file__).resolve().parent))
from roundtrip_series import TEAMS,digest,focus,join,setup
from lastseat_browser import DEFAULT,SETTINGS

PORTRAIT=dict(width=832,height=1440)
LANDSCAPE=dict(width=1440,height=832)
COLUMNS=['slot','equip','pulse','loaded','reserve','reloading','started','completed']

# Keep identifiers in memory. Log the active browser's draw calls after the
# original paint, so inspection cannot warm the held or magazine surfaces.
WATCH="""async()=>{
  const {ArenaView}=await import('/arena.js');
  const {HeldDeviceView}=await import('/loadout-view.js');
  const {selectedProp,skinForPlayerDevice}=await import('/loadout-model.js');
  const {heldFirearm}=await import('/assets/arda/devices/held-firearm.js');
  const c=document.getElementById('arena-view');
  const scale=()=>Math.min(c.width*.48,c.height*.76)<400?512:720;
  const source=p=>[p.activeSlot,p.equipSequence,p.pulseSequence,p.longAmmo.loaded,p.longAmmo.reserve,p.longAmmo.reloading,
                   p.longAmmo.reloadStartedSequence,p.longAmmo.reloadCompletedSequence];
  const record=(arr,item)=>{if(JSON.stringify(arr.at(-1))!==JSON.stringify(item))arr.push(item)};
  let q,painted,shots,surfaces,versions,pending=0;
  const rightTeam=()=>audit.state.players.find(p=>p.team===q.team);
  window.arm=team=>{
    shots={};surfaces=new Map();versions=[];
    q=window.interrupt={team,frames:0,errors:0,empty:0,wrong:0,cues:[],wire:[],draws:[],first:[],photos:{},jobs:[]};
    audit.sent=[];
    record(q.wire,source(rightTeam()));
  };
  window.quiet=()=>pending===0;
  window.WebSocket=class extends WebSocket{
    constructor(...args){
      super(...args);
      this.addEventListener('message',e=>{
        if(!q||!e.isTrusted)return;
        if(audit.state.phase!=='playing'||audit.state.players.length!==2||audit.state.players.some(p=>p.isBot))
          q.errors++;
        const p=rightTeam();
        if(p.longAmmo.reloading&&p.longAmmo.reloadStartedSequence===1){
          q.started??=audit.state.inputTimeMs;
          q.duration=p.longAmmo.reloadDurationMs;
        }
        if(p.activeSlot===18&&q.started!=null)q.cancelled??=audit.state.inputTimeMs;
        record(q.wire,source(p));
      });
    }
  };
  addEventListener('prism:audio-cue',({detail:d})=>{
    if(q)q.cues.push([d.cue,d.slot,d.pulseSequence,d.actorId===rightTeam().id]);
  });
  window.Worker=class extends Worker{
    constructor(url,...rest){
      super(url,...rest);
      const file=new URL(url,location.href).pathname.split('/').at(-1);
      if(!['reload-worker.js','equip-worker.js'].includes(file))return;
      this.kind=file.split('-')[0];
      this.addEventListener('message',e=>this.finish(e.data?'reply':'empty'));
    }
    postMessage(data,...rest){
      if(this.kind){
        pending++;
        this.active=true;
        if(q&&audit.me.team===q.team){
          this.job=[this.kind,data.slot,data.scale,scale(),q.frames];
          q.jobs.push(this.job);
        }
      }
      return super.postMessage(data,...rest);
    }
    finish(result){
      if(!this.active)return;
      pending--;
      this.active=false;
      if(this.job)this.job.push(result,q.frames,scale());
      this.job=null;
    }
    terminate(){
      this.finish('cancel');
      return super.terminate();
    }
  };
  const proto=HeldDeviceView.prototype,draw=proto.draw,render=ArenaView.prototype.render;
  proto.draw=function(ctx,p,t,light,motion,f){
    if(!q||q.team!==p.team||ctx.canvas!==c)return draw.apply(this,arguments);
    const calls=[],original=ctx.drawImage;
    ctx.drawImage=function(...args){calls.push(args);return original.apply(this,args)};
    try{draw.apply(this,arguments)}finally{ctx.drawImage=original}
    const n=calls.length,m=p.longAmmo;
    if(!n||!f){q.empty++;return}
    if(!f.motion||f.sprite.scale!==scale()||skinForPlayerDevice(p)!==null||
       JSON.stringify(source(p))!==JSON.stringify(source(audit.me)))q.wrong++;
    // Inspect the real painted layers after draw. Looking them up earlier
    // would warm the split reload and mask problems on the first frame.
    let split=null;
    if(n===3&&m.reloading&&p.activeSlot===19){
      const {magazine,receiver,support}=f.sprite.reloadLayers();
      split=[magazine,receiver,support];
      if(!split.every((s,i)=>s===calls[i][0]))q.wrong++;
    }else if(n!==1||calls[0][0]!==f.sprite.surface)q.wrong++;
    let id=surfaces.get(f.sprite.surface);
    if(id===undefined){
      id=versions.length;
      versions.push({slot:p.activeSlot,size:scale(),surface:f.sprite.surface,team:p.team,split});
      surfaces.set(f.sprite.surface,id);
    }
    const saved=versions[id];
    if(saved.slot!==p.activeSlot||saved.size!==scale())q.wrong++;
    if(split){
      if(saved.split&&!split.every((s,i)=>s===saved.split[i]))q.wrong++;
      saved.split=split;
    }
    painted={id,layers:n,left:m.reloading?m.reloadRemainingMs:null,
             magazineY:split?Math.round(1000*(calls[0][2]-calls[1][2])/f.unit):null};
  };
  ArenaView.prototype.render=function(p,others,yaw,t,active){
    if(!q||!active||q.team!==p.team||this.canvas!==c)return render.apply(this,arguments);
    painted=null;
    const start=performance.now();
    const result=render.apply(this,arguments);
    const us=Math.round((performance.now()-start)*1000);
    q.frames++;
    if(!painted){q.empty++;return result}
    if(this.scoped)q.wrong++;
    record(q.draws,source(p));
    const event=q.draws.length-1,previous=q.first.at(-1);
    const row={frame:q.frames,event,scale:scale(),width:c.width,height:c.height,us,...painted};
    if(!previous||previous.event!==event||previous.scale!==row.scale)q.first.push(row);
    const capture=name=>{
      if(shots[name])return;
      const snap=document.createElement('canvas'),ratio=570/Math.max(c.width,c.height);
      snap.width=Math.round(c.width*ratio);snap.height=Math.round(c.height*ratio);
      snap.getContext('2d').drawImage(c,0,0,snap.width,snap.height);
      shots[name]=snap;
      q.photos[name]=row;
    };
    if(painted.layers===3){
      // Wait for a visible drop from the seated position (.375 units)
      // on both clients. Resizing itself is driven by the paint, not a timer.
      if(p.longAmmo.reloadStartedSequence===1){
        if(painted.magazineY>=475)capture('before');
        if(q.photos.before&&q.photos.before.scale!==scale())capture('turned');
      }else{
        if(painted.magazineY>=475)capture('fresh');
        if(q.photos.fresh&&q.photos.fresh.scale!==scale())capture('restored');
      }
    }
    if(p.activeSlot===18&&p.pulseSequence===1)capture('pistol');
    if(p.activeSlot===19&&p.pulseSequence===2)capture('back');
    if(p.activeSlot===19&&p.pulseSequence===4)capture('fired');
    return result;
  };
  async function digest(images){
    const bytes=images.map(s=>s.getContext('2d').getImageData(0,0,s.width,s.height).data);
    const hash=await crypto.subtle.digest('SHA-256',await new Blob(bytes).arrayBuffer());
    return [...new Uint8Array(hash)].map(n=>n.toString(16).padStart(2,'0')).join('');
  }
  window.finishTest=async()=>{
    const report=q;
    q=null;
    report.sent=audit.sent.filter(s=>['equip','pulse','reload'].includes(s[1])).map(s=>s.slice(1,3));
    report.hashes=[];
    for(const {slot,size,surface,team,split} of versions){
      const fresh=heldFirearm(selectedProp(slot,null),slot,team,size);
      const expected=[fresh.surface],actual=[surface];
      if(split){
        const {magazine,receiver,support}=fresh.reloadLayers();
        expected.push(magazine,receiver,support);
        actual.push(...split);
      }
      report.hashes.push([slot,size,!!split,await digest(actual),await digest(expected)]);
    }
    return report;
  };
  window.photos=()=>Object.fromEntries(Object.entries(shots).map(([name,s])=>
    [name,s.toDataURL('image/webp',.82).split(',')[1]]));
}"""


def exercise(tabs,side,rotate,out):
    actor,peer=tabs[side],tabs[1-side]
    team=TEAMS[side]
    name=('turn-' if rotate else 'fixed-')+team
    sizes=(PORTRAIT,LANDSCAPE) if side==0 else (LANDSCAPE,PORTRAIT)
    focus(actor)
    for p in tabs:
        p.wait_for_function('quiet()')
        p.evaluate('arm',team)

    def ready(event):
        actor.wait_for_function('n=>interrupt.draws.length>n&&audit.me.weaponReady',arg=event,polling=8)
        peer.wait_for_function('n=>interrupt.wire.length>n',arg=event,polling=8)

    def split(tag):
        actor.wait_for_function('k=>!!interrupt.photos[k]&&audit.me.longAmmo.reloading',arg=tag,polling=6)

    ready(0)
    actor.keyboard.press('Space')
    ready(1)
    actor.keyboard.press('r')
    split('before')
    if rotate:
        actor.set_viewport_size(sizes[1])
        split('turned')
    actor.keyboard.press('2')
    ready(3)
    actor.keyboard.press('Space')
    ready(4)
    actor.keyboard.press('1')
    ready(5)
    # The cancelled reload must not credit any ammo after its original deadline.
    for p in tabs:
        p.wait_for_function('audit.state.inputTimeMs>interrupt.started+interrupt.duration')
        p.evaluate('()=>{interrupt.elapsed=audit.state.inputTimeMs-interrupt.started;interrupt.deadline=interrupt.wire.at(-1)}')
    actor.keyboard.press('Space')
    ready(6)
    actor.keyboard.press('r')
    split('fresh')
    if rotate:
        actor.set_viewport_size(sizes[0])
        split('restored')
    ready(8)
    actor.keyboard.press('Space')
    ready(9)
    actor.wait_for_function('quiet()&&!!interrupt.photos.fired')
    row=actor.evaluate('finishTest()')
    observer=peer.evaluate('finishTest()')
    assert actor.evaluate(SETTINGS)==peer.evaluate(SETTINGS)==DEFAULT
    row.update(name=name,peer={k:observer[k] for k in (
        'wire','cues','errors','started','duration','cancelled','elapsed','deadline','sent')},images={})
    print(name,'frames',row['frames'],'errors',row['errors'],row['empty'],row['wrong'],
          'cancel ms',row['cancelled']-row['started'],'wire',len(row['wire']),'cues',len(row['cues']),flush=True)
    for key,raw in actor.evaluate('photos()').items():
        file=out/f'{name}-{key}.webp'
        file.write_bytes(b64decode(raw))
        row['images'][file.name]=digest(file)
    return row


def room(browser,url,out,receipt,rotate):
    errors=[]
    tabs=setup(browser,url,errors)
    for p,view in zip(tabs,(PORTRAIT,LANDSCAPE)):
        p.set_viewport_size(view)
        p.evaluate(WATCH)
    join(tabs,'casual','AI-'+token_hex(4))
    for p in tabs:
        assert p.evaluate('audit.state.mapRevision')==receipt['worlds']['depot']
    rows=[exercise(tabs,side,rotate,out) for side in (0,1)]
    for p in tabs:
        p.context.close()
    assert not errors
    return rows


def verify(data,folder):
    """Check stored state, cues, worker jobs and images without Playwright."""
    if not __debug__:
        raise RuntimeError('Enable assertions for verification')
    folder=Path(folder)
    assert data['columns']==COLUMNS and data['loopbackOnly'] and data['world']=='depot' and data['sound']==DEFAULT
    assert not re.search(r'https?://|wss?://|@|returnProof|resumeProof|profileId|127[.]0[.]0[.]1|password|localhost|AI-[0-9a-f]{8}',
                         json.dumps(data),re.I)
    assert [r['name'] for r in data['rows']]==[k+t for k in ('turn-','fixed-') for t in TEAMS]
    states=[
        [19,0,0,12,24,False,0,0],
        [19,0,1,11,24,False,0,0],
        [19,0,1,11,24,True,1,0],
        [18,1,1,10,20,False,0,0],
        [18,1,2,9,20,False,0,0],
        [19,2,2,11,24,False,1,0],
        [19,2,3,10,24,False,1,0],
        [19,2,3,10,24,True,2,0],
        [19,2,3,12,22,False,2,1],
        [19,2,4,11,22,False,2,1],
    ]
    sent=[['pulse',None],['reload',None],['equip',18],['pulse',None],
          ['equip',19],['pulse',None],['reload',None],['pulse',None]]
    cues=[['pulse',19,1,True],['swap',18,1,True],['pulse',18,2,True],['swap',19,2,True],
          ['pulse',19,3,True],['long-reload-complete',19,3,True],['pulse',19,4,True]]
    hashes={}
    frames=jobs=late=images=0
    for i,row in enumerate(data['rows']):
        rotate=i<2
        team=TEAMS[i%2]
        peer=row['peer']
        assert row['team']==team and row['errors']==row['empty']==row['wrong']==peer['errors']==0
        assert row['sent']==sent and peer['sent']==[]
        assert row['wire']==peer['wire']==row['draws']==states
        assert row['cues']==peer['cues']==cues
        for client in (row,peer):
            assert 0<client['cancelled']-client['started']<client['duration']==1200
            assert client['elapsed']>client['duration'] and client['deadline']==states[5]
        frames+=row['frames']
        initial=512 if team=='cyan' else 720
        other=1232-initial if rotate else initial
        first=row['first']
        expected=[(j,initial if j<=2 or j>=8 else other) for j in range(10)]
        if rotate:
            expected.insert(3,(2,other))
            expected.insert(9,(7,initial))
        assert [(s['event'],s['scale']) for s in first]==expected
        assert first[0]['frame']==1 and first[-1]['frame']<=row['frames']
        assert all(a['frame']<b['frame'] for a,b in zip(first,first[1:]))
        assert {s['id'] for s in first}==set(range(len(row['hashes'])))
        for slot,size,split,actual,reference in row['hashes']:
            assert slot in (18,19) and size in (512,720) and split==(slot==19)
            assert re.fullmatch('[0-9a-f]{64}',actual)
            assert actual==reference==hashes.setdefault((team,size,slot),reference)
        pictures=dict(before=2,pistol=3,back=5,fresh=7,fired=9)
        if rotate:
            pictures.update(turned=2,restored=7)
        assert set(row['photos'])==set(pictures)
        assert len(row['images'])==len(pictures)
        for key,event in pictures.items():
            shot=row['photos'][key]
            assert shot['event']==event
            if key in ('before','fresh'):
                assert shot['layers']==3 and shot['magazineY']>=475
            else:
                assert shot in first
            name=f"{row['name']}-{key}.webp"
            file=folder/name
            assert digest(file)==row['images'][name] and file.read_bytes()[8:12]==b'WEBP'
            images+=1
        for s in [*first,*row['photos'].values()]:
            w,h=s['width'],s['height']
            scale=s['scale']
            assert scale==(512 if min(w*.48,h*.76)<400 else 720)
            assert (w<h)==(scale==512)
            state=states[s['event']]
            assert row['hashes'][s['id']][:2]==[state[0],scale]
            assert s['us']>=0 and s['layers'] in (1,3)
            if state[5]:
                assert 0<s['left']<=1200
                if s in row['photos'].values():
                    assert s['layers']==3
            else:
                assert s['left'] is None and s['layers']==1
            assert (s['magazineY'] is None)==(s['layers']==1)
        warm=data['commit']!='f020edaab717d668e23e51bcbe6d239480a1c8b8'
        assert any(job[0]=='equip' for job in row['jobs'])==rotate
        if warm:
            spare,=[job for job in row['jobs'] if job[0]=='reload']
            assert spare[2]+initial==1232 and spare[3]==initial
            assert spare[4]+1==first[2]['frame'] and spare[5]=='reply'
        else:
            assert bool(row['jobs'])==rotate
        for kind,slot,scale,atPost,start,result,end,atFinish in row['jobs']:
            assert kind in ('equip','reload') and result in ('reply','cancel')
            assert 1<=start<=end<=row['frames']
            if not (warm and kind=='reload'):
                assert scale==atPost
            assert atFinish in (512,720) and 18<=slot<=35
            if kind=='reload':
                assert slot==19
            jobs+=1
            late+=int(result=='reply' and atFinish!=scale and not (warm and kind=='reload'))
    return dict(rooms=2,frames=frames,jobs=jobs,lateReplies=late,images=images,
                interrupted=4,completed=4,shots=16,swaps=8)


def run(game,receipt,out):
    from playwright.sync_api import sync_playwright
    from verify_web_package import environment,local_game,hashes
    inventory=game/'SHA256SUMS'
    assert digest(inventory)==receipt['inventorySha256']
    assert digest(game/'PrismYard.Server.dll')==receipt['serverSha256']
    assert hashes(game)==dict({s[66:]:s[:64] for s in inventory.read_text('utf8').splitlines()},
                              SHA256SUMS=receipt['inventorySha256'])
    out.mkdir(exist_ok=False,parents=True)
    with TemporaryDirectory(dir=out) as tmp,sync_playwright() as pw:
        work=Path(tmp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(channel='chrome',args=['--mute-audio','--disable-background-networking']) as browser:
            rows=[]
            for rotate in (True,False):
                rows+=room(browser,f'http://127.0.0.1:{server.port}',out,receipt,rotate)
            return dict(columns=COLUMNS,sound=DEFAULT,commit=receipt['commit'],archiveSha256=receipt['sha256'],serverSha256=receipt['serverSha256'],
                        loopbackOnly=True,world='depot',worldRevision=receipt['worlds']['depot'],
                        chrome=browser.version,rows=rows)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for arg in ('game','receipt','out'):
        parser.add_argument(arg,type=Path)
    args=parser.parse_args()
    if not __debug__ or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and use an unused output directory.')
    report=run(args.game.resolve(),json.loads(args.receipt.read_bytes()),args.out.resolve())
    print(verify(report,args.out))
    (args.out/'summary.json').write_bytes((json.dumps(report,separators=(',',':'))+'\n').encode())
