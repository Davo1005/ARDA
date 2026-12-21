"""Rotate two live Chrome clients during weapon preparation, then equip and fire the MAC-10."""
from argparse import ArgumentParser
from base64 import b64decode
import json
from pathlib import Path
import re
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0,str(Path(__file__).resolve().parent))
from roundtrip_series import TEAMS,digest,focus,setup
from lastseat_browser import DEFAULT,SETTINGS

BASELINE='57f172e74750b86bd45fc4562ce5d25f9d67fda3'
PORTRAIT=dict(width=832,height=1440)
LANDSCAPE=dict(width=1440,height=832)

# Tag each transferred pixel buffer in memory so a cache hit proves that
# the first frame actually used this worker reply. Never delay the worker.
WATCH="""async()=>{
  const {ArenaView}=await import('/arena.js');
  const {HeldDeviceView}=await import('/loadout-view.js');
  const {selectedProp,skinForPlayerDevice}=await import('/loadout-model.js');
  const {heldFirearm}=await import('/assets/arda/devices/held-firearm.js');
  const q=window.turn={frames:0,errors:0,steps:[],workers:[],cues:[],stale:0};
  const buffers=new WeakMap(),surfaces=new WeakMap(),shots=[],sources=[];
  const target=document.getElementById('arena-view');
  const scale=c=>Math.min(c.width*.48,c.height*.76)<400?512:720;
  const put=CanvasRenderingContext2D.prototype.putImageData;
  CanvasRenderingContext2D.prototype.putImageData=function(image){
    const job=buffers.get(image.data.buffer);
    if(job)surfaces.set(this.canvas,job);
    return put.apply(this,arguments);
  };
  let current;
  window.Worker=class extends Worker{
    constructor(url,...args){
      super(url,...args);
      if(!new URL(url,location.href).pathname.endsWith('/equip-worker.js'))return;
      const info=this.info={phase:audit.state?.phase??'lobby',slots:[],posted:[],replies:[],closed:false};
      q.workers.push(info);
      this.addEventListener('message',e=>{
        if(!e.data?.image||info.closed){q.errors++;return}
        const slot=info.slots.at(-1);
        info.replies.push(slot);
        buffers.set(e.data.image.pixels.buffer,[slot,info.scale]);
      });
    }
    postMessage(data,...rest){
      if(this.info){
        const w=this.info;
        w.scale??=data.scale;
        if(w.closed||w.scale!==data.scale||w.slots.length!==w.replies.length)q.errors++;
        w.slots.push(data.slot);
        w.posted.push(q.frames);
        if(q.steps.length>=2&&data.scale!==scale(target))q.stale++;
        current=w;
      }
      return super.postMessage(data,...rest);
    }
    terminate(){
      if(this.info){
        this.info.closed=true;
        this.info.atFrame=q.frames;
      }
      return super.terminate();
    }
  };
  addEventListener('prism:audio-cue',({detail:d})=>{
    if(d.cue==='pulse')q.cues.push([d.slot,d.pulseSequence,d.listenerId===d.actorId]);
  });
  const draw=HeldDeviceView.prototype.draw,render=ArenaView.prototype.render;
  let painted,last;
  HeldDeviceView.prototype.draw=function(ctx,p,t,light,motion,frame){
    if(ctx.canvas===target&&frame?.sprite?.gun)painted={slot:p.activeSlot,sprite:frame.sprite};
    return draw.apply(this,arguments);
  };
  ArenaView.prototype.render=function(p,others,yaw,t,active){
    if(!active||this.canvas!==target||audit.state?.phase!=='playing')return render.apply(this,arguments);
    painted=null;
    const start=performance.now();
    const result=render.apply(this,arguments);
    const us=Math.round((performance.now()-start)*1000);
    q.frames++;
    const s=scale(target),slot=p.activeSlot,skin=skinForPlayerDevice(p);
    if(!painted||this.scoped||painted.slot!==slot||painted.sprite.scale!==s||skin!==null){
      q.errors++;
      return result;
    }
    const surface=painted.sprite.surface;
    const key=[slot,s,p.pulseSequence].join('/');
    if(last?.key!==key){
      last={key,surface};
      const row={slot,scale:s,dimensions:[target.width,target.height],pulse:p.pulseSequence,
        job:surfaces.get(surface)??null,drawUs:us,frame:q.frames};
      q.steps.push(row);
      sources.push([row,surface,skin,p.team]);
      const snap=document.createElement('canvas');
      const ratio=Math.min(1,760/Math.max(target.width,target.height));
      snap.width=Math.round(target.width*ratio);snap.height=Math.round(target.height*ratio);
      snap.getContext('2d').drawImage(target,0,0,snap.width,snap.height);
      shots.push(snap);
    }
    if(last.surface!==surface)q.errors++;
    return result;
  };
  q.arm=()=>{
    if(!current||current.closed||current.phase!=='playing'||q.steps.length!==1)return false;
    q.cut=[q.workers.indexOf(current),current.slots.length,current.replies.length,q.frames];
    return true;
  };
  q.idle=()=>q.workers.length&&q.workers.every(w=>w.closed);
  q.read=async()=>{
    async function digest(c){
      const bytes=c.getContext('2d').getImageData(0,0,c.width,c.height).data;
      const raw=await crypto.subtle.digest('SHA-256',bytes);
      return [...new Uint8Array(raw)].map(n=>n.toString(16).padStart(2,'0')).join('');
    }
    for(const [row,surface,skin,team] of sources){
      const expected=heldFirearm(selectedProp(row.slot,skin),row.slot,team,row.scale).surface;
      row.actual=await digest(surface);row.expected=await digest(expected);
    }
    const {frames,errors,steps,workers,cues,stale,cut}=q;
    return {frames,errors,steps,workers,cues,stale,cut,
      sent:audit.sent.filter(s=>['equip','pulse'].includes(s[1])).map(s=>s.slice(1,3))};
  };
  q.photo=i=>shots[i].toDataURL('image/webp',.87).split(',')[1];
}"""

STATE="""team=>{
  const p=audit.state.players.find(p=>p.team===team);
  return [p.activeSlot,p.equipSequence,p.pulseSequence,p.longAmmo.loaded,p.longAmmo.reserve,p.weaponReady];
}"""


def join_and_rotate(tabs):
    # Do not wait for the usual post-join settling time. Observe both first
    # pictures and rotate while each player still has a pending worker job.
    code='XT-'+token_hex(4)
    sizes=[PORTRAIT,LANDSCAPE]
    for i,p in enumerate(tabs):
        p.set_viewport_size(sizes[i])
        p.evaluate(WATCH)
        p.locator('#room-code').fill(code)
    host,guest=tabs
    pick=host.locator('[name="gameMode"][value="casual"]')
    if not pick.is_visible():
        host.locator('#panorama-mode-menu summary').click()
    pick.check()
    host.locator('#team-size').select_option('1')
    host.locator('#join').click()
    host.locator('#inspect-waiting').wait_for(state='visible')
    guest.locator('#join').click()
    for i,p in enumerate(tabs):
        p.wait_for_function('turn.arm()',polling=6,timeout=4000)
        p.set_viewport_size(sizes[1-i])
    # A small follow-up reflow stays in the new resolution bucket.
    for i,p in enumerate(tabs):
        p.wait_for_function('turn.steps.length===2')
        view=sizes[1-i]
        p.set_viewport_size(dict(view,width=view['width']-6))
    for p in tabs:
        p.wait_for_function('turn.steps.length>=2&&turn.idle()',timeout=10000)
        print('Drained',p.evaluate('()=>[audit.me.team,turn.stale,turn.workers.map(w=>[w.phase,w.scale,w.slots.length,w.replies.length])]'),flush=True)


def exercise(tabs,folder,receipt):
    rows=[]
    for p in tabs:
        assert p.evaluate('audit.state.mapRevision')==receipt['worlds']['depot']
        assert p.evaluate("audit.state.phase==='playing'&&audit.state.roomConfig.mode==='casual'")
        assert p.evaluate('audit.state.players.length===2&&audit.state.players.every(p=>!p.isBot)')
    for i,p in enumerate(tabs):
        team=TEAMS[i]
        assert p.evaluate('audit.me.team')==team
        focus(p)
        p.locator('#loadout-toggle').click()
        p.locator('#loadout-options [data-slot="34"]').click()
        p.wait_for_function("audit.me.activeSlot===34&&audit.me.weaponReady&&turn.steps.length>=3")
        before=p.evaluate(STATE,team)
        p.keyboard.press('Space')
        p.wait_for_function('turn.steps.length>=4&&audit.me.weaponReady')
        for tab in tabs:
            tab.wait_for_function('t=>audit.state.players.some(p=>p.team===t&&p.weaponReady&&p.pulseSequence===1)',arg=team)
        after=[tab.evaluate(STATE,team) for tab in tabs]
        print(team,before,after,flush=True)
        rows.append(dict(team=team,before=before,after=after))
    for row,p in zip(rows,tabs):
        assert p.evaluate(SETTINGS)==DEFAULT
        row.update(p.evaluate('turn.read()'))
        print(row['team'],'MAC-10',row['steps'][2],'cues',row['cues'],'errors',row['errors'],flush=True)
        for i,step in enumerate(row['steps']):
            path=folder/f"{row['team']}-{i}.webp"
            path.write_bytes(b64decode(p.evaluate('turn.photo('+str(i)+')')))
            step.update(image=path.name,sha256=digest(path))
    return rows


def verify(data,folder):
    """Check archived observations and canvas files without launching a browser."""
    if not __debug__:
        raise RuntimeError('Enable assertions for verification')
    folder=Path(folder)
    assert data['loopbackOnly'] and data['world']=='depot' and data['sound']==DEFAULT
    assert not re.search(r'https?://|@|returnProof|resumeProof|profileId|127[.]0[.]0[.]1|password|localhost|XT-[0-9a-f]{8}',
                         json.dumps(data),re.I)
    assert [r['team'] for r in data['rows']]==list(TEAMS)
    baseline=data['commit']==BASELINE
    stale=hits=frames=0
    times=[]
    for i,r in enumerate(data['rows']):
        assert r['before']==[34,1,0,17,34,True]
        assert r['after']==[[34,1,1,16,34,True]]*2
        assert r['sent']==[['equip',34],['pulse',None]]
        assert r['cues']==[[34,1,i==0],[34,1,i==1]]
        assert r['errors']==0 and len(r['steps'])==4
        frames+=r['frames']
        scales=(720,512) if i else (512,720)
        for j,s in enumerate(r['steps']):
            width,height=s['dimensions']
            assert s['scale']==(512 if min(width*.48,height*.76)<400 else 720)==scales[int(j>0)]
            assert (width<height)==(s['scale']==512)
            assert s['slot']==(19 if j<2 else 34) and s['pulse']==int(j==3)
            assert s['frame']<=r['frames'] and s['frame']>(r['steps'][j-1]['frame'] if j else 0)
            assert s['expected']==s['actual'] and re.fullmatch('[0-9a-f]{64}',s['actual'])
            assert s['drawUs']>=0 and s['image']==f"{r['team']}-{j}.webp"
            assert s['job'] is None or s['job']==[s['slot'],s['scale']]
            image=folder/s['image']
            assert digest(image)==s['sha256'] and image.read_bytes()[8:12]==b'WEBP'
        initial,turned,equip,fire=r['steps']
        assert initial['actual']!=turned['actual']!=equip['actual']==fire['actual']
        assert equip['job']==fire['job']==(None if baseline else [34,scales[1]])
        assert turned['dimensions'][0]!=equip['dimensions'][0]
        hits+=int(equip['job'] is not None)
        times.append(equip['drawUs'])
        index,sent,replied,frame=r['cut']
        assert initial['frame']<=frame<turned['frame'] and sent==replied+1
        workers=r['workers']
        assert 0<=index<len(workers)
        old=workers[index]
        assert old['phase']=='playing' and old['scale']==scales[0] and len(old['slots'])>=sent
        count=0
        for w in workers:
            assert w['closed'] and w['phase'] in ('waiting','playing')
            assert w['scale'] in scales and w['atFrame']<equip['frame']
            assert len(w['slots'])==len(w['posted']) and w['posted']==sorted(w['posted'])
            assert w['replies']==w['slots'][:len(w['replies'])]
            assert 0<=len(w['slots'])-len(w['replies'])<=1
            count+=sum(n>=turned['frame'] and w['scale']!=scales[1] for n in w['posted'])
        assert r['stale']==count
        stale+=count
        if baseline:
            assert count>0 and old['atFrame']>turned['frame']
            assert workers[-1]==old and old['replies'][-1]==34
        else:
            assert not count and old['atFrame']==turned['frame']
            assert len(old['slots'])==len(old['replies'])+1
            assert len(workers)==index+2
            new=workers[-1]
            assert new['phase']=='playing' and new['scale']==scales[1]
            assert new['posted'][0]==turned['frame'] and 34 in new['replies']
            assert new['replies']==new['slots']
    return dict(frames=frames,staleJobs=stale,prepared=hits,firstDrawUs=times,shots=2,images=8)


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
            errors=[]
            tabs=setup(browser,f'http://127.0.0.1:{server.port}',errors)
            join_and_rotate(tabs)
            rows=exercise(tabs,out,receipt)
            for p in tabs:
                p.context.close()
            assert not errors
            return dict(sound=DEFAULT,commit=receipt['commit'],archiveSha256=receipt['sha256'],serverSha256=receipt['serverSha256'],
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
