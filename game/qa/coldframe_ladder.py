"""Capture the first rendered Gun Game weapon after each promotion and respawn."""
from argparse import ArgumentParser
from base64 import b64decode
import json
from math import sin
from pathlib import Path
import re
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0,str(Path(__file__).resolve().parent))
from roundtrip_series import TEAMS,center,digest,focus,join,save,setup

BASELINE='d4ffac68db1a57b553e54b8e6e07f1fd4a3262d7'
# Observe requests, not expected priority lists. The lobby may prepare
# the starter for both teams before either human claims their seat.
WORKERS="""()=>{
  window.jobs=[];
  window.Worker=class extends Worker{
    constructor(url,...rest){
      super(url,...rest);
      this.equip=new URL(url,location.href).pathname.endsWith('/equip-worker.js');
    }
    postMessage(payload,...rest){
      super.postMessage(payload,...rest);
      if(this.equip)jobs.push([window.audit?.state?.phase??'lobby',payload.slot,payload.team]);
    }
  };
}"""

# Measure the real draw and retain the submitted source for an independent
# synchronous render after play. Saving the canvas avoids any room labels.
WATCH="""async()=>{
  const {ArenaView}=await import('/arena.js');
  const {HeldDeviceView}=await import('/loadout-view.js');
  const {selectedProp,skinForPlayerDevice}=await import('/loadout-model.js');
  const {heldFirearm}=await import('/assets/arda/devices/held-firearm.js');
  const draw=HeldDeviceView.prototype.draw,render=ArenaView.prototype.render;
  const q=window.cold={steps:[],images:[],frames:0,wrong:0};
  let phase,painted,last;
  const sources=[];
  HeldDeviceView.prototype.draw=function(ctx,p,t,light,motion,frame){
    if(ctx.canvas.id==='arena-view'&&frame?.sprite?.gun)painted={slot:p.activeSlot,sprite:frame.sprite};
    return draw.apply(this,arguments);
  };
  ArenaView.prototype.render=function(p,others,yaw,t,active){
    if(!active||this.canvas.id!=='arena-view'||audit.state?.phase!=='playing')
      return render.apply(this,arguments);
    const key=[p.activeSlot,p.spawnSequence].join('/');
    painted=null;
    const start=performance.now();
    const result=render.apply(this,arguments);
    const us=Math.round((performance.now()-start)*1000);
    q.frames++;
    if(!painted||this.scoped||painted.slot!==p.activeSlot)q.wrong++;
    if(key!==phase){
      phase=key;
      last=painted?.sprite.surface;
      const row={slot:p.activeSlot,finish:skinForPlayerDevice(p),spawn:p.spawnSequence,ammo:[p.longAmmo.loaded,p.longAmmo.reserve,p.pulseSequence],
        ready:p.weaponReady,stage:document.getElementById('gun-stage').textContent,
        name:document.querySelector('.loadout-current span').textContent,us};
      q.steps.push(row);
      q.images.push(this.canvas.toDataURL('image/webp',.82).split(',')[1]);
      if(painted)sources.push([row,painted.sprite.surface,p.activeSlot,skinForPlayerDevice(p),p.team,painted.sprite.scale]);
    }
    if(last!==painted?.sprite.surface||q.steps.at(-1).finish!==skinForPlayerDevice(p))q.wrong++;
    return result;
  };
  q.read=async()=>{
    async function digest(canvas){
      const raw=canvas.getContext('2d').getImageData(0,0,canvas.width,canvas.height).data;
      const hash=await crypto.subtle.digest('SHA-256',raw);
      return [...new Uint8Array(hash)].map(v=>v.toString(16).padStart(2,'0')).join('');
    }
    for(const [row,surface,slot,skin,team,scale] of sources){
      const expected=heldFirearm(selectedProp(slot,skin),slot,team,scale).surface;
      row.actual=await digest(surface);
      row.expected=await digest(expected);
    }
    return {jobs:window.jobs,equips:audit.sent.filter(s=>s[1]==='equip').length,steps:q.steps,frames:q.frames,wrong:q.wrong,cues:track.cues,phase:audit.state.phase,
            winner:audit.state.winner,packets:track.packets??0,delayMs:Math.round(track.ms)};
  };
}"""

STATE="""team=>{
  const p=audit.state.players.find(p=>p.team===team);
  return [p.activeSlot,p.spawnSequence,p.longAmmo.loaded,p.longAmmo.reserve,p.pulseSequence,
    p.weaponReady,p.longAmmo.reloadCompletedSequence,p.yaw];
}"""


def trial(browser,url,out,receipt,side,delay):
    from hinge_ladder import prepare
    from lastseat_browser import DEFAULT,SETTINGS
    errors=[]
    def observe(page,site):
        page.add_init_script('('+WORKERS+')()')
        prepare(page,site)

    tabs=setup(browser,url,errors,observe)
    for p in tabs:
        p.evaluate(WATCH)
    join(tabs,'gun-game','CL-'+token_hex(4))
    for p in tabs:
        assert p.evaluate('audit.state.mapRevision')==receipt['worlds']['depot']
        assert p.evaluate('audit.state.gunGame.slots')==[19,18,33]
        assert p.evaluate('audit.state.players.length===2&&audit.state.players.every(p=>!p.isBot)')
    a,b=tabs[side],tabs[1-side]
    team=TEAMS[side]
    assert a.evaluate('audit.me.team')==team
    center(a)
    if delay:
        a.evaluate('d=>{track.expect=true;track.delay=d}',delay)
    checkpoints=[]
    for j,shots in enumerate(((1,2,3),(4,5,6,7),(8,9,10))):
        center(b)
        if j==2:
            # Turn the opponent rapidly during setup for the final duel.
            focus(b)
            turns=[]
            for key in ('ArrowRight','ArrowLeft','ArrowRight'):
                old=b.evaluate('track.raw.yaw')
                b.keyboard.down(key)
                b.wait_for_function('y=>Math.abs(Math.sin(track.raw.yaw-y))>.23',arg=old,polling=10)
                b.keyboard.up(key)
                b.wait_for_timeout(140)
                turns.append([p.evaluate('team=>audit.state.players.find(p=>p.team===team).yaw',TEAMS[1-side]) for p in (a,b)])
        focus(a)
        a.keyboard.down('c')
        a.wait_for_function('track.raw.crouching&&track.raw.weaponReady')
        # Manual selection must not skip the forced order or change the finish.
        a.keyboard.press('k')
        a.keyboard.press('1')
        for n in shots:
            a.keyboard.press('Space')
            if n==10:
                break
            a.wait_for_function(f'track.raw.pulseSequence==={n}&&track.raw.weaponReady',polling=10)
            if n==8:
                a.keyboard.press('r')
                a.wait_for_function('track.raw.longAmmo.reloading')
                a.wait_for_function('track.raw.longAmmo.reloadCompletedSequence===1')
        a.keyboard.up('c')
        if j<2:
            for p in tabs:
                p.wait_for_function('n=>cold.steps.length>=n',arg=j+2)
            a.wait_for_timeout(180)
            states=[[p.evaluate(STATE,t) for t in (team,TEAMS[1-side])] for p in (a,b)]
            print(team,delay,'promotion',j+1,states[0][0][:5],flush=True)
            checkpoints.append(states)
        else:
            for p in tabs:
                p.wait_for_function("audit.state.phase==='finished'")
    a.wait_for_timeout(350)
    result=dict(team=team,delay=delay,checkpoints=checkpoints,turns=turns,sound=DEFAULT)
    for role,p in zip(('actor','peer'),(a,b)):
        row=result[role]=p.evaluate('cold.read()')
        print(team,delay,role,row['frames'],'frames,',row['wrong'],'wrong,',row['winner'],'won, worker slots',sorted({s for _,s,_ in row['jobs']}),flush=True)
        assert p.evaluate(SETTINGS)==DEFAULT
        for i,raw in enumerate(p.evaluate('cold.images')):
            path=out/f'{team}-{delay}-{role}-{i}.webp'
            path.write_bytes(b64decode(raw))
            row['steps'][i].update(image=path.name,sha256=digest(path))
    for p in tabs:
        p.context.close()
    assert not errors
    return result


def verify(data,folder):
    if not __debug__:
        raise RuntimeError('Enable assertions for evidence verification')
    folder=Path(folder)
    assert data['loopbackOnly'] and data['world']=='depot'
    assert not re.search(r'https?://|@|returnProof|resumeProof|profileId|127[.]0[.]0[.]1|password|localhost|CL-[0-9a-f]{8}',
                         json.dumps(data),re.I)
    assert [(r['team'],r['delay']) for r in data['rows']]==[(t,d) for d in (0,245) for t in TEAMS]
    weapons=[(19,'M4A4',[12,24,0]),(18,'Five-SeveN',[10,20,3]),(33,'AK-47',[12,24,7])]
    cues=[['pulse',slot,n] for n,slot in enumerate([19]*3+[18]*4+[33]*3,1)]
    cues.insert(8,['long-reload-complete',33,8])
    frames=0
    sprites={}
    allowed={19,35,18,33,27,24,26,30,25} if data['commit']==BASELINE else {19,18,33}
    worker_slots=set()
    for r in data['rows']:
        team,delay=r['team'],r['delay']
        victim=TEAMS[1-TEAMS.index(team)]
        assert r['sound']==[65,False,False,False]
        assert len(r['checkpoints'])==2 and len(r['turns'])==3
        yaw=r['checkpoints'][-1][0][1][-1]
        for sign,(a,b) in zip((1,-1,1),r['turns']):
            assert a==b and sign*sin(a-yaw)>.15
            yaw=b
        for role in ('actor','peer'):
            row=r[role]
            actor=role=='actor'
            assert row['frames']>0 and row['wrong']==row['equips']==0
            frames+=row['frames']
            for phase,slot,owner in row['jobs']:
                assert phase in ('lobby','waiting','playing') and owner in TEAMS
                assert slot in allowed and (slot==19 if phase=='lobby' else owner==(team if actor else victim))
            slots={s for _,s,_ in row['jobs']}
            assert {18,33}<=slots
            worker_slots.update(slots)
            assert row['phase']=='finished' and row['winner']==team and row['cues']==cues
            if actor and delay:
                assert row['packets']>0 and row['delayMs']>=delay-2
            else:
                assert row['packets']==row['delayMs']==0
            assert len(row['steps'])==3
            initial=row['steps'][0]['spawn']
            for i,s in enumerate(row['steps']):
                stage=i if actor else 0
                slot,name,ammo=weapons[stage]
                assert (s['slot'],s['name'],s['ammo'])==(slot,name,ammo)
                assert s['stage']==f'{stage+1}/3' and s['finish'] is None
                assert s['spawn']==initial+(0 if actor else i)
                assert isinstance(s['ready'],bool) and (s['ready'] or stage>0)
                assert s['us']>=0 and re.fullmatch('[0-9a-f]{64}',s['actual'])
                key=(team if actor else victim,slot)
                assert s['expected']==s['actual']==sprites.setdefault(key,s['actual'])
                assert s['image']==f'{team}-{delay}-{role}-{i}.webp'
                file=folder/s['image']
                assert digest(file)==s['sha256'] and file.read_bytes()[8:12]==b'WEBP'
                if i:
                    local,remote=r['checkpoints'][i-1]
                    assert local==remote
                    assert local[0 if actor else 1][:-1]==[slot,s['spawn'],*ammo,True,0]
    assert len(set(sprites.values()))==6
    assert worker_slots==allowed
    return dict(workerSlots=sorted(worker_slots),rooms=4,firstFrames=24,frames=frames,promotions=8,respawns=8,shots=40,turns=12)


def run(game,receipt,out):
    from playwright.sync_api import sync_playwright
    from verify_web_package import environment,local_game,hashes
    inventory=game/'SHA256SUMS'
    assert digest(inventory)==receipt['inventorySha256']
    assert digest(game/'PrismYard.Server.dll')==receipt['serverSha256']
    assert hashes(game)==dict({s[66:]:s[:64] for s in inventory.read_text('utf8').splitlines()},
                              SHA256SUMS=receipt['inventorySha256'])
    out.mkdir(exist_ok=False,parents=True)
    rows=[]
    with TemporaryDirectory(dir=out) as tmp,sync_playwright() as pw:
        work=Path(tmp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(channel='chrome',args=['--mute-audio','--disable-background-networking']) as browser:
            for delay in (0,245):
                for side in (0,1):
                    rows.append(trial(browser,f'http://127.0.0.1:{server.port}',out,receipt,side,delay))
            return dict(commit=receipt['commit'],archiveSha256=receipt['sha256'],serverSha256=receipt['serverSha256'],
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
    save(args.out/'summary.json',report)
