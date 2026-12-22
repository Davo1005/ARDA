"""Defeat during reload, spend a fresh round before the old deadline and reload the same M4A4."""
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
from coldframe_respawn import PHOTO
from lastseat_browser import DEFAULT,SETTINGS
from roundtrip_series import TEAMS,center,digest,focus,join,setup
from verify_web_package import environment,hashes,local_game

class Touch:
    def __init__(self,browser):
        self.browser=browser

    def new_page(self,**options):
        return self.browser.new_page(has_touch=True,**options)


# Keep only gameplay transitions. Each socket supplies its own reload clock,
# shot and reserve accounting. Both HUDs must follow the local player.
WATCH="""async team=>{
  const {ArenaView}=await import('/arena.js');
  const {HeldDeviceView}=await import('/loadout-view.js');
  const el=id=>document.getElementById(id);
  const canvas=el('arena-view'),button=el('reload-device');
  const q=window.cut={events:[],cues:[],hud:[],frames:0,wrong:0,errors:0,split:[0,0],sent:[]};
  let state=audit.state,started,active=true,painted,first;
  q.done=()=>{active=false;const {done,...result}=q;return result};
  const record=(list,row)=>{
    if(JSON.stringify(list.at(-1))!==JSON.stringify(row))list.push(row);
  };
  const observe=s=>{
    if(!active)return;
    const p=s.players.find(x=>x.team===team),r=s.players.find(x=>x.team!==team);
    if(s.phase!=='playing'||s.activeCount!==2||s.heldCount||!p||!r||p.isBot||r.isBot)
      throw Error('two players expected');
    const a=p.longAmmo;
    first??=p.spawnSequence;
    if(p.activeSlot!==19||r.activeSlot!==19||r.longAmmo.reloading||a.reloadDurationMs!==1200)q.errors++;
    record(q.events,[p.spawnSequence,p.pulseSequence,a.loaded,a.reserve,a.reloading,
      a.reloadStartedSequence,a.reloadCompletedSequence,p.hp,p.armor,r.pulseSequence,r.longAmmo.loaded,
      r.longAmmo.reserve,s.scores[r.team],s.scores[p.team]]);
    if(a.reloading&&started==null){
      started=s.inputTimeMs;
      q.deadline=a.reloadRemainingMs;
    }
    if(started!=null){
      q.elapsed=s.inputTimeMs-started;
      if(p.spawnSequence!==first){
        q.reset??=q.elapsed;
        if(p.pulseSequence===2)q.spent??=q.elapsed;
        if(q.elapsed>=q.deadline)q.expired??=[q.elapsed,a.loaded,a.reserve,a.reloading,a.reloadCompletedSequence];
        if(a.reloading)q.fresh??=q.elapsed;
        if(a.reloadCompletedSequence)q.finished??=q.elapsed;
      }
    }
  };
  observe(state);
  Object.defineProperty(audit,'state',{get(){return state},set(s){state=s;observe(s)}});
  addEventListener('prism:audio-cue',({detail:d})=>{
    if(d.cue==='long-reload-complete')q.heard=q.elapsed;
    q.cues.push([d.cue,state.players.find(p=>p.id===d.actorId)?.team,d.slot,d.pulseSequence,d.spawnSequence]);
  });
  const send=WebSocket.prototype.send;
  WebSocket.prototype.send=function(raw){
    const c=JSON.parse(raw);
    if(['pulse','reload','equip'].includes(c.type))q.sent.push([c.type,c.seenSpawn,c.seenSlot]);
    return send.apply(this,arguments);
  };
  const draw=HeldDeviceView.prototype.draw,render=ArenaView.prototype.render;
  HeldDeviceView.prototype.draw=function(ctx,p,t,light,motion,f){
    if(!active||ctx.canvas!==canvas)return draw.apply(this,arguments);
    const calls=[],image=ctx.drawImage;
    ctx.drawImage=function(surface){calls.push(surface);return image.apply(this,arguments)};
    try{draw.apply(this,arguments)}finally{ctx.drawImage=image}
    painted=calls.length;
    if(!f?.sprite?.gun){q.wrong++;return}
    if(painted===3&&p.longAmmo.reloading){
      const {magazine,receiver,support}=f.sprite.reloadLayers();
      if(![magazine,receiver,support].every((s,i)=>s===calls[i]))q.wrong++;
      q.split[Number(p.spawnSequence!==first)]++;
    }else if(painted!==1||calls[0]!==f.sprite.surface)q.wrong++;
  };
  ArenaView.prototype.render=function(p,others,yaw,t,playing){
    if(!active||!playing||this.canvas!==canvas)return render.apply(this,arguments);
    painted=0;
    const result=render.apply(this,arguments);
    q.frames++;
    if(!painted||p.activeSlot!==19||this.scoped)q.wrong++;
    const m=p.longAmmo,label=m.reloading?'Reloading':'Reload';
    const enabled=button.getAttribute('aria-disabled')==='false';
    const progress=button.style.getPropertyValue('--reload-progress');
    const busy=el('pulse-status').textContent==='Reloading';
    if(!button.checkVisibility()||m.reloading!==busy||m.reloading!==!!progress||
      enabled!==(!m.reloading&&m.loaded<m.capacity)||
      !button.textContent.startsWith(label+' · '+m.loaded+'/12 +'+m.reserve+' · Auto'))q.errors++;
    if(m.reloading&&Math.abs(parseFloat(progress)-100*(1-m.reloadRemainingMs/m.reloadDurationMs))>.01)q.errors++;
    record(q.hud,[p.spawnSequence,m.loaded,m.reserve,busy,enabled]);
    return result;
  };
}"""


def exercise(actor,peer,side,out):
    team=TEAMS[side]
    images={}
    def snap(tag):
        name=f'{team}-{tag}.webp'
        images[name]=picture(out,name,actor.evaluate(PHOTO))

    center(peer)
    center(actor)
    focus(actor)
    actor.keyboard.down('ArrowRight')
    actor.wait_for_timeout(680)
    actor.keyboard.up('ArrowRight')
    actor.wait_for_timeout(160)
    for p in (peer,actor):
        p.evaluate(WATCH,team)
    for p in (peer,actor):
        p.wait_for_function('cut.frames>=2')
    for i in (1,2):
        peer.keyboard.press('Space')
        peer.wait_for_function('n=>audit.me.pulseSequence===n&&audit.me.weaponReady',arg=i)
    actor.wait_for_function('audit.me.hp===50&&audit.me.armor===0')
    actor.keyboard.press('Space')
    actor.wait_for_function('audit.me.pulseSequence===1&&audit.me.weaponReady')
    actor.locator('#reload-device').tap()
    actor.wait_for_function('cut.split[0]>0&&cut.elapsed>=420')
    snap('during')
    peer.keyboard.press('Space')
    actor.wait_for_function('cut.reset!=null&&cut.hud.at(-1)?.[1]===12&&audit.me.weaponReady')
    snap('reset')
    # Spend a round in the new life before the old timer can credit it.
    actor.keyboard.press('Space')
    for p in (actor,peer):
        p.wait_for_function('cut.spent!=null&&cut.elapsed>cut.deadline+250')
    actor.locator('#reload-device').tap()
    actor.wait_for_function('cut.split[1]>0&&cut.elapsed-cut.fresh>=510')
    snap('fresh')
    for p in (actor,peer):
        p.wait_for_function('cut.finished!=null&&cut.elapsed>cut.finished+300')
        assert p.evaluate(SETTINGS)==DEFAULT
    client,observer=(p.evaluate('cut.done()') for p in (actor,peer))
    print(team,client['reset'],client['spent'],client['finished'],flush=True)
    return dict(team=team,actor=client,peer=observer,images=images)


def verify(data,folder):
    """Replay the checks offline with the standard library."""
    if not __debug__:
        raise RuntimeError('Enable assertions')
    folder=Path(folder)
    assert not re.search(r'https?://|wss?://|@|returnProof|resumeProof|profileId|127[.]0[.]0[.]1|password|localhost|cookie|token|RC-[0-9a-f]{8}',json.dumps(data),re.I)
    assert re.fullmatch('[0-9a-f]{40}',data['commit'])
    assert re.fullmatch('[0-9a-f]{64}',data['archiveSha256'])
    assert re.fullmatch(r'\d+(?:\.\d+){3}',data['chrome']) and data['loopbackOnly']
    assert data['sound']==[65,False,False,False] and len(data['rows'])==2
    assert data['world']=='depot' and data['mode']=='casual'
    assert re.fullmatch('[0-9a-f]{64}',data['revision'])
    frames=0
    for i,row in enumerate(data['rows']):
        team,other=TEAMS[i],TEAMS[1-i]
        actor,peer=row['actor'],row['peer']
        assert row['team']==team
        a=actor['events'][0][0]
        b=peer['hud'][0][0]
        c=a+1
        # Life, pulse, magazine, reserve, reload in flight/started/finished,
        # HP, armor, opponent pulse/magazine/reserve, their score, own score.
        events=[
            [a,0,12,24,False,0,0,100,50,0,12,24,0,0],
            [a,0,12,24,False,0,0,100,0, 1,11,24,0,0],
            [a,0,12,24,False,0,0,50, 0, 2,10,24,0,0],
            [a,1,11,24,False,0,0,50, 0, 2,10,24,0,0],
            [a,1,11,24,True, 1,0,50, 0, 2,10,24,0,0],
            [c,1,12,24,False,0,0,100,50,3,9, 24,1,0],
            [c,2,11,24,False,0,0,100,50,3,9, 24,1,0],
            [c,2,11,24,True, 1,0,100,50,3,9, 24,1,0],
            [c,2,12,23,False,1,1,100,50,3,9, 24,1,0]]
        cues=[[kind,other,19,k,b] for k in (1,2) for kind in ('pulse','long-hit')]
        cues.extend([['pulse',team,19,1,a],['pulse',other,19,3,b],['long-hit',other,19,3,b],
                     ['pulse',team,19,2,c],['long-reload-complete',team,19,2,c]])
        assert actor['sent']==[[kind,n,19] for n in (a,c) for kind in ('pulse','reload')]
        assert peer['sent']==[['pulse',b,19]]*3
        assert actor['hud']==[[e[0],e[2],e[3],e[4],e[2]<12 and not e[4]]
                              for e in events[:1]+events[3:]]
        assert peer['hud']==[[b,12-k,24,False,k>0] for k in range(4)]
        assert len(actor['split'])==2 and min(actor['split'])>0 and peer['split']==[0,0]
        for log in (actor,peer):
            assert log['events']==events and log['cues']==cues
            assert log['wrong']==log['errors']==0 and log['frames']>=len(log['hud'])
            assert 0<log['reset']<=log['spent']<log['deadline']==1200
            assert log['expired'][1:]==[11,24,False,0]
            assert log['deadline']<=log['expired'][0]<log['fresh']
            assert log['fresh']>log['deadline']+250
            assert log['finished']==log['heard'] and log['finished']-log['fresh']>=1199
            assert log['elapsed']>log['finished']+300
            frames+=log['frames']
        assert set(row['images'])=={f'{team}-{tag}.webp' for tag in ('during','reset','fresh')}
        for name,expected in row['images'].items():
            path=folder/name
            assert path.read_bytes()[8:12]==b'WEBP' and digest(path)==expected
    return dict(rooms=2,interrupted=2,completed=2,staleCues=0,frames=frames,images=6)


def run(game,receipt,out):
    from playwright.sync_api import sync_playwright
    inventory=game/'SHA256SUMS'
    assert digest(inventory)==receipt['inventorySha256']
    assert digest(game/'PrismYard.Server.dll')==receipt['serverSha256']
    assert hashes(game)==dict({s[66:]:s[:64] for s in inventory.read_text('utf8').splitlines()},
                              SHA256SUMS=receipt['inventorySha256'])
    out.mkdir(exist_ok=False,parents=True)
    with TemporaryDirectory(prefix='arda-reloadcut-') as tmp,sync_playwright() as pw:
        work=Path(tmp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(
                channel='chrome',args=['--mute-audio','--disable-background-networking']) as browser:
            url=f'http://127.0.0.1:{server.port}'
            errors,rows=[],[]
            for side in range(2):
                tabs=setup(Touch(browser),url,errors)
                join(tabs,'casual','RC-'+token_hex(4).upper())
                for p in tabs:
                    assert p.evaluate('audit.state.mapRevision')==receipt['worlds']['depot']
                rows.append(exercise(tabs[side],tabs[1-side],side,out))
                for p in tabs:
                    p.context.close()
            assert not errors
            return dict(commit=receipt['commit'],archiveSha256=receipt['sha256'],chrome=browser.version,
                        mode='casual',world='depot',revision=receipt['worlds']['depot'],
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
        sys.exit(f'Reload defeat failed ({type(error).__name__}) at {" > ".join(frames)}')
