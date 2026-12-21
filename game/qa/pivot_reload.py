"""Exercise real M4A4 split-magazine reloads through four live viewport changes."""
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

BASELINE='dbd8768a3e7d4a1a680c10c1d3c8505e48d2c002'
PORTRAIT=dict(width=832,height=1440)
LANDSCAPE=dict(width=1440,height=832)
COLUMNS=['frame','width','height','scale','reloadPercent','layers','arenaUs','composeUs','paintUs','magazineY']

# Keep identifiers in memory. Log the active browser's draw calls after the
# original paint, so inspection cannot warm the held or magazine surfaces.
WATCH="""async()=>{
  const {ArenaView}=await import('/arena.js');
  const {HeldDeviceView}=await import('/loadout-view.js');
  const {selectedProp,skinForPlayerDevice}=await import('/loadout-model.js');
  const {heldFirearm}=await import('/assets/arda/devices/held-firearm.js');
  const c=document.getElementById('arena-view');
  const scale=()=>Math.min(c.width*.48,c.height*.76)<400?512:720;
  const source=p=>[p.activeSlot,p.pulseSequence,p.longAmmo.loaded,p.longAmmo.reserve,p.longAmmo.reloading,
                   p.longAmmo.reloadStartedSequence,p.longAmmo.reloadCompletedSequence];
  const record=(arr,item)=>{if(JSON.stringify(arr.at(-1))!==JSON.stringify(item))arr.push(item)};
  let q,painted,composeUs,last,shots,surfaces,versions,pending=0;
  const rightTeam=()=>audit.state.players.find(p=>p.team===q.team);
  window.arm=team=>{
    last=null;shots=[];surfaces=new Map();versions=[];
    q=window.reloadTest={team,frames:0,errors:0,cues:[],wire:[],draws:[],sizes:[],samples:[],jobs:[]};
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
        record(q.wire,source(rightTeam()));
      });
    }
  };
  addEventListener('prism:audio-cue',({detail:d})=>{
    if(q&&d.actorId===rightTeam().id)q.cues.push([d.cue,d.slot,d.pulseSequence]);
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
  const proto=HeldDeviceView.prototype,frame=proto.frame,draw=proto.draw,render=ArenaView.prototype.render;
  const micro=start=>Math.round(1000*(performance.now()-start));
  proto.frame=function(){
    const start=performance.now(),f=frame.apply(this,arguments);
    composeUs=micro(start);
    return f;
  };
  proto.draw=function(ctx,p,t,light,motion,f){
    if(!q||q.team!==p.team||ctx.canvas!==c)return draw.apply(this,arguments);
    const calls=[],original=ctx.drawImage;
    ctx.drawImage=function(...args){calls.push(args);return original.apply(this,args)};
    const start=performance.now();
    try{draw.apply(this,arguments)}finally{ctx.drawImage=original}
    const us=micro(start),n=calls.length,m=p.longAmmo;
    const pct=m.reloading?Math.round(100*(1-m.reloadRemainingMs/m.reloadDurationMs)):null;
    if(!f||!f.motion||f.sprite.scale!==scale()||p.activeSlot!==19||skinForPlayerDevice(p)!==null||
       m.reloadDurationMs!==1200||JSON.stringify(source(p))!==JSON.stringify(source(audit.me)))q.errors++;
    record(q.draws,source(p));
    let y=null;
    const layers=[f.sprite.surface];
    if(n===3&&m.reloading){
      const {magazine,receiver,support}=f.sprite.reloadLayers();
      layers.push(magazine,receiver,support);
      y=Math.round(1000*(calls[0][2]-calls[1][2])/f.unit);
    }else if(n!==1)q.errors++;
    if(!calls.every(([surface],i)=>surface===layers[n===3?i+1:0]))q.errors++;
    const size=scale();
    let entry=surfaces.get(size);
    if(!entry||entry.layers[0]!==layers[0]){
      entry={frame:q.frames+1,size,layers:[layers[0]]};
      surfaces.set(size,entry);
      versions.push(entry);
    }
    if(n===3){
      if(entry.layers.length===4&&!layers.every((s,i)=>s===entry.layers[i]))q.errors++;
      entry.layers=layers;
    }
    painted=[pct,n,composeUs,us,y];
  };
  ArenaView.prototype.render=function(p,others,yaw,t,active){
    if(!q||!active||p.team!==q.team||this.canvas!==c)return render.apply(this,arguments);
    const start=performance.now();
    painted=null;
    const result=render.apply(this,arguments);
    const arenaUs=micro(start);
    if(!painted||this.scoped)q.errors++;
    if(!painted)return result;
    const [pct,n,frameUs,paintUs,y]=painted;
    const sample=[++q.frames,c.width,c.height,scale(),pct,n,arenaUs,frameUs,paintUs,y];
    if(pct!==null)q.samples.push(sample);
    const dimension=c.width+'/'+c.height;
    const recovered=p.longAmmo.reloadCompletedSequence===1&&p.pulseSequence===3;
    if(last!==dimension||recovered&&!q.recovered){
      last=dimension;
      if(recovered)q.recovered=true;
      q.sizes.push(sample);
      const photo=document.createElement('canvas'),ratio=540/Math.max(c.width,c.height);
      photo.width=Math.round(c.width*ratio);photo.height=Math.round(c.height*ratio);
      photo.getContext('2d').drawImage(c,0,0,photo.width,photo.height);
      shots.push(photo);
    }
    return result;
  };
  async function digest(images){
    const bytes=images.map(s=>s.getContext('2d').getImageData(0,0,s.width,s.height).data);
    const raw=await new Blob(bytes).arrayBuffer();
    const hash=await crypto.subtle.digest('SHA-256',raw);
    return [...new Uint8Array(hash)].map(n=>n.toString(16).padStart(2,'0')).join('');
  }
  window.finishTest=async()=>{
    const report=q;
    q=null;
    report.sent=audit.sent.filter(s=>['equip','pulse','reload'].includes(s[1])).map(s=>s[1]);
    report.hashes=[];
    const hashes=new Map();
    for(const {frame,size,layers} of versions){
      if(layers.length!==4)report.errors++;
      if(!hashes.has(size)){
        const fresh=heldFirearm(selectedProp(19,null),19,report.team,size);
        const {magazine,receiver,support}=fresh.reloadLayers();
        hashes.set(size,await digest([fresh.surface,magazine,receiver,support]));
      }
      report.hashes.push([frame,size,await digest(layers),hashes.get(size)]);
    }
    return report;
  };
  window.photos=()=>shots.map(s=>s.toDataURL('image/webp',.81).split(',')[1]);
}"""


def reload_case(tabs,side,rotate,out):
    actor,peer=tabs[side],tabs[1-side]
    team=TEAMS[side]
    name=('turn-' if rotate else 'steady-')+team
    sizes=(PORTRAIT,LANDSCAPE) if side==0 else (LANDSCAPE,PORTRAIT)
    focus(actor)
    for p in tabs:
        p.wait_for_function('quiet()')
        p.evaluate('arm',team)
    actor.wait_for_function('reloadTest.frames>0')
    actor.keyboard.down('Space')
    actor.wait_for_function('audit.me.pulseSequence===2',polling=6)
    actor.keyboard.up('Space')
    actor.wait_for_function('audit.me.weaponReady')
    actor.keyboard.press('r')
    for i,target in enumerate((10,29,48,67)):
        actor.wait_for_function('n=>reloadTest.samples.at(-1)?.[4]>=n',arg=target,polling=6)
        if i%2:
            size=sizes[0]
        elif rotate:
            size=sizes[1]
        else:
            size=dict(sizes[0],width=sizes[0]['width']-6)
        actor.set_viewport_size(size)
        actor.wait_for_function('n=>reloadTest.sizes.length>=n',arg=i+2,polling=6)
    actor.wait_for_function('reloadTest.draws.at(-1)?.[6]===1&&audit.me.weaponReady')
    actor.keyboard.press('Space')
    actor.wait_for_function('reloadTest.recovered&&quiet()')
    for p in tabs:
        p.wait_for_function('t=>audit.state.players.some(p=>p.team===t&&p.pulseSequence===3&&p.weaponReady)',arg=team)
        assert p.evaluate(SETTINGS)==DEFAULT
    row=actor.evaluate('finishTest()')
    observer=peer.evaluate('finishTest()')
    row.update(name=name,peer={k:observer[k] for k in ('wire','cues','errors')},images={})
    print(name,'first draws (us)',[s[6] for s in row['sizes'][1:5]],
          'surfaces',[(f,s) for f,s,_,_ in row['hashes']],'workers',len(row['jobs']),
          'errors',row['errors'],flush=True)
    for i,raw in enumerate(actor.evaluate('photos()')):
        file=out/f'{name}-{i}.webp'
        file.write_bytes(b64decode(raw))
        row['images'][file.name]=digest(file)
    return row


def room(browser,url,out,receipt,rotate):
    errors=[]
    tabs=setup(browser,url,errors)
    for p,view in zip(tabs,(PORTRAIT,LANDSCAPE)):
        p.set_viewport_size(view)
        p.evaluate(WATCH)
    join(tabs,'casual','PR-'+token_hex(4))
    for p in tabs:
        assert p.evaluate('audit.state.mapRevision')==receipt['worlds']['depot']
    rows=[reload_case(tabs,side,rotate,out) for side in (0,1)]
    for p in tabs:
        p.context.close()
    assert not errors
    return rows


def verify(data,folder,*,warm_resident=False):
    """Verify both wire streams, observed paints and the first-frame WebPs offline."""
    if not __debug__:
        raise RuntimeError('Enable assertions for verification')
    folder=Path(folder)
    assert data['columns']==COLUMNS and data['loopbackOnly'] and data['world']=='depot' and data['sound']==DEFAULT
    assert not re.search(r'https?://|wss?://|@|returnProof|resumeProof|profileId|127[.]0[.]0[.]1|password|localhost|PR-[0-9a-f]{8}',
                         json.dumps(data),re.I)
    assert [r['name'] for r in data['rows']]==[k+t for k in ('turn-','steady-') for t in TEAMS]
    wire=[[19,0,12,24,False,0,0],[19,1,11,24,False,0,0],[19,2,10,24,False,0,0],
          [19,2,10,24,True,1,0],[19,2,12,22,False,1,1],[19,3,11,22,False,1,1]]
    cues=[['pulse',19,1],['pulse',19,2],['long-reload-complete',19,2],['pulse',19,3]]
    hashes={}
    rebuilt=reloads=cancelled=late=0
    visits=[]
    for i,row in enumerate(data['rows']):
        rotate=i<2
        team=TEAMS[i%2]
        assert row['team']==team and row['errors']==row['peer']['errors']==0
        assert row['wire']==row['peer']['wire']==row['draws']==wire
        assert row['cues']==row['peer']['cues']==cues
        assert row['sent']==['pulse','pulse','reload','pulse']
        initial=512 if team=='cyan' else 720
        other=1232-initial if rotate else initial
        sizes=row['sizes']
        assert [s[3] for s in sizes]==[initial,other,initial,other,initial,initial]
        assert sizes[0][1:3]==sizes[2][1:3]==sizes[4][1:3]==sizes[5][1:3]
        assert sizes[1][1:3]==sizes[3][1:3]!=sizes[0][1:3]
        assert sizes[0][4:6]==sizes[-1][4:6]==[None,1]
        assert sizes[0][0]==1 and sizes[-1][0]<=row['frames']
        assert all(a[0]<b[0] for a,b in zip(sizes,sizes[1:]))
        for s in sizes[1:5]:
            assert s in row['samples'] and s[5]==3
        if rotate:
            visits.append([s[6] for s in sizes[2:5]])
        samples=row['samples']
        assert 0<=samples[0][4]<=15 and 80<=samples[-1][4]<=100
        assert all(a[0]+1==b[0] and a[4]<=b[4] for a,b in zip(samples,samples[1:]))
        def visible(frame):
            return next(s for s in reversed(sizes) if s[0]<=frame)
        offsets=[]
        for sample in samples+sizes:
            frame,w,h,scale,pct,n,arena,compose,paint,offset=sample
            assert [w,h,scale]==visible(frame)[1:4]
            assert scale==(512 if min(w*.48,h*.76)<400 else 720)
            assert min(arena,compose,paint)>=0 and n in (1,3)
            if n==3:
                assert pct is not None and isinstance(offset,int)
                offsets.append(offset)
            else:
                assert offset is None and (pct is None or pct<12 or pct>76)
        assert max(offsets)-min(offsets)>100
        assert {s[0] for s in row['hashes']}<={s[0] for s in sizes[:5]}
        assert {s[1] for s in row['hashes']}=={initial,other}
        for frame,scale,actual,expected in row['hashes']:
            assert visible(frame)[3]==scale and re.fullmatch('[a-f0-9]{64}',actual)
            assert actual==expected==hashes.setdefault((team,scale),expected)
        extra=len(row['hashes'])-len({initial,other})
        if not rotate:
            assert not extra
            if warm_resident:
                assert all(job[0]=='reload' for job in row['jobs'])
            else:
                assert not row['jobs']
        if warm_resident:
            # One matching, already resident hand per player. Its layers
            # must be requested during this reload, before the first resize.
            warm,=[job for job in row['jobs'] if job[0]=='reload']
            assert warm[2]+initial==1232 and warm[3]==initial
            assert samples[0][0]==warm[4]+1<sizes[1][0]
        rebuilt+=extra
        for kind,slot,scale,atPost,start,result,end,atFinish in row['jobs']:
            assert kind in ('equip','reload') and result in ('reply','cancel')
            assert 1<=start<=end<=row['frames']
            assert atPost==visible(start+int(kind=='reload'))[3]
            if not (kind=='reload' and warm_resident):
                assert scale==atPost
            assert visible(end)[3]==atFinish
            if result=='cancel':
                assert kind=='equip' and atFinish!=scale
                cancelled+=1
            if kind=='reload':
                assert slot==19 and result=='reply'
                reloads+=1
            if result=='reply' and atFinish!=scale and not (kind=='reload' and warm_resident):
                late+=1
        assert len(row['images'])==6
        for j in range(6):
            name=f"{row['name']}-{j}.webp"
            file=folder/name
            assert digest(file)==row['images'][name] and file.read_bytes()[8:12]==b'WEBP'
    assert len(set(hashes.values()))==4
    if data['commit']==BASELINE:
        assert rebuilt>0
    else:
        assert rebuilt==0
    return dict(rooms=2,shots=12,reloads=4,images=24,rebuilt=rebuilt,reloadJobs=reloads,
                cancelled=cancelled,lateReplies=late,returnDrawUs=visits)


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
    parser.add_argument('--warm-resident',action='store_true',
                        help='Require the other cached size to start preparation on the first reload frame')
    args=parser.parse_args()
    if not __debug__ or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and use an unused output directory.')
    report=run(args.game.resolve(),json.loads(args.receipt.read_bytes()),args.out.resolve())
    print(verify(report,args.out,warm_resident=args.warm_resident))
    (args.out/'summary.json').write_bytes((json.dumps(report,separators=(',',':'))+'\n').encode())
