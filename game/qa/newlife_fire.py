"""Hold automatic fire and strafe through a real two-human casual combat respawn."""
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

# Observe each receiving socket independently. Timings are relative to the
# test window. Only normalized team and gameplay fields leave the browser.
WATCH="""async team=>{
  const {ArenaView}=await import('/arena.js');
  const {HeldDeviceView}=await import('/loadout-view.js');
  const canvas=document.getElementById('arena-view');
  const q=window.life={keys:[],shots:[],motion:[],cues:[],edges:[],wrong:0,frames:[0,0],blur:0};
  const start=performance.now(),ms=()=>Math.round(performance.now()-start);
  let state=audit.state,prior,spawn,anchor,painted,old,live=true;
  q.end=()=>{live=false;const {end,...result}=q;return result};
  const observe=s=>{
    const me=s.players.find(p=>p.team===team),enemy=s.players.find(p=>p.team!==team);
    if(!live)return;
    if(!me||!enemy||s.phase!=='playing'||s.activeCount!==2||s.heldCount||me.isBot||enemy.isBot)
      throw Error('pair');
    spawn??=me.spawnSequence;
    const row=[me,enemy].map(p=>[p.spawnSequence,p.pulseSequence,p.longAmmo.loaded,
       p.longAmmo.reserve,p.hp,p.armor,p.lastLongUse?.outcome??null]);
    row.push(s.scores[team],s.scores[enemy.team]);
    const value=JSON.stringify(row);
    if(prior!==value)q.edges.push(row);
    prior=value;
    if([me,enemy].some(p=>p.activeSlot!==19||p.longAmmo.reloading||!p.longAmmo.automatic))q.wrong++;
    // Project the old-life displacement onto the local strafe axis.
    // Recoil is along the aim axis and does not count as walking.
    old??=me;
    if(me.spawnSequence===spawn){
      const forwardX=Math.sin(old.yaw),forwardZ=Math.cos(old.yaw);
      const side=(me.x-old.x)*forwardZ-(me.z-old.z)*forwardX;
      q.strafe=Math.max(q.strafe??0,Math.round(-1000*side));
    }else{
      if(!anchor){anchor=me;q.respawn=ms();q.idleDrift=0}
      if(me.pulseSequence===anchor.pulseSequence)
        q.idleDrift=Math.max(q.idleDrift,Math.round(1000*Math.hypot(me.x-anchor.x,me.z-anchor.z)));
      q.drift=Math.max(q.drift??0,Math.round(1000*Math.hypot(me.x-anchor.x,me.z-anchor.z)));
    }
  };
  observe(state);
  Object.defineProperty(audit,'state',{get(){return state},set(value){state=value;observe(value)}});
  const send=WebSocket.prototype.send;
  WebSocket.prototype.send=function(raw){
    const c=JSON.parse(raw),n=audit.me.spawnSequence;
    if(c.type==='pulse')q.shots.push([ms(),n,c.seenSpawn,c.seenSlot]);
    if(c.type==='input')q.motion.push([ms(),n,c.forward,c.strafe]);
    return send.apply(this,arguments);
  };
  addEventListener('blur',()=>q.blur++);
  for(const kind of ['keydown','keyup'])addEventListener(kind,e=>{
    if(!e.isTrusted||e.repeat)q.wrong++;
    q.keys.push([ms(),kind,e.code,audit.me.spawnSequence]);
  },true);
  addEventListener('prism:audio-cue',({detail:d})=>{
    q.cues.push([d.cue,state.players.find(x=>x.id===d.actorId)?.team,d.slot,d.pulseSequence,d.spawnSequence]);
  });
  const draw=HeldDeviceView.prototype.draw,render=ArenaView.prototype.render;
  HeldDeviceView.prototype.draw=function(ctx,p,t,light,motion,f){
    if(ctx.canvas===canvas&&f?.sprite?.gun)painted=true;
    return draw.apply(this,arguments);
  };
  ArenaView.prototype.render=function(p,others,yaw,t,active){
    if(!active||this.canvas!==canvas||p.team!==team)return render.apply(this,arguments);
    painted=false;
    const result=render.apply(this,arguments);
    q.frames[Number(p.spawnSequence!==spawn)]++;
    if(p.activeSlot!==19||!painted||this.scoped||document.activeElement!==canvas)q.wrong++;
    return result;
  };
}"""


def exercise(actor,peer,side,out):
    team=TEAMS[side]
    images={}
    magazines=[]
    def snap(tag):
        name=f'{team}-{tag}.webp'
        image,ammo=actor.evaluate('()=>[('+PHOTO+')(),[audit.me.longAmmo.loaded,audit.me.longAmmo.reserve]]')
        images[name]=picture(out,name,image)
        magazines.append(ammo)

    center(peer)
    center(actor)
    focus(actor)
    actor.keyboard.down('ArrowRight')
    actor.wait_for_timeout(680)
    actor.keyboard.up('ArrowRight')
    actor.wait_for_timeout(160)
    for p in (peer,actor):
        p.evaluate(WATCH,team)
    # The opponent strips armor and half the health. The victim then
    # fires into the side wall, keeping the opponent in place.
    for i in (1,2):
        peer.keyboard.press('Space')
        peer.wait_for_function('n=>audit.me.pulseSequence===n&&audit.me.weaponReady',arg=i)
    actor.wait_for_function('audit.me.hp===50&&audit.me.armor===0')
    actor.keyboard.down('Space')
    actor.wait_for_function('audit.me.pulseSequence>=1')
    snap('before')
    actor.wait_for_function('audit.me.pulseSequence>=2')
    actor.keyboard.down('a')
    actor.wait_for_function('life.strafe>=20',timeout=1000)
    peer.keyboard.press('Space')
    peer.wait_for_function('audit.me.pulseSequence===3')
    actor.wait_for_function('life.frames[1]>0',timeout=2500)
    actor.wait_for_timeout(975)
    snap('after')
    actor.keyboard.up('a')
    actor.keyboard.up('Space')
    actor.wait_for_timeout(300)
    old=actor.evaluate('audit.me.pulseSequence')
    actor.keyboard.press('Space')
    actor.wait_for_function('old=>audit.me.pulseSequence>old&&audit.me.weaponReady',arg=old)
    peer.wait_for_function('old=>audit.state.players.some(p=>p.id!==audit.id&&p.pulseSequence>old)',arg=old)
    actor.wait_for_timeout(410)
    snap('fresh')
    for p in (actor,peer):
        assert p.evaluate(SETTINGS)==DEFAULT
    client,observer=(p.evaluate('life.end()') for p in (actor,peer))
    print(team,client['strafe'],observer['strafe'],client['drift'],client['idleDrift'],flush=True)
    return dict(team=team,actor=client,peer=observer,images=images,magazines=magazines)


def verify(data,folder):
    """Replay the checks offline with the standard library."""
    if not __debug__:
        raise RuntimeError('Enable assertions')
    folder=Path(folder)
    assert not re.search(r'https?://|wss?://|@|returnProof|resumeProof|profileId|127[.]0[.]0[.]1|password|localhost|cookie|token|NF-[0-9a-f]{8}',json.dumps(data),re.I)
    assert re.fullmatch('[0-9a-f]{40}',data['commit'])
    assert re.fullmatch('[0-9a-f]{64}',data['archiveSha256'])
    assert re.fullmatch(r'\d+(?:\.\d+){3}',data['chrome']) and data['loopbackOnly']
    assert data['sound']==[65,False,False,False] and len(data['rows'])==2
    assert data['world']=='depot' and data['mode']=='casual'
    assert re.fullmatch('[0-9a-f]{64}',data['revision'])
    frames=shots=0
    for i,row in enumerate(data['rows']):
        team,other=TEAMS[i],TEAMS[1-i]
        client,peer=row['actor'],row['peer']
        assert row['team']==team
        a,b=[p[0] for p in client['edges'][0][:2]]
        c=a+1
        burst=len(client['shots'])-1
        assert 2<=burst<12
        first,reset,last=row['magazines']
        assert 12-burst<=first[0]<=11 and first[1]==24
        assert reset==[12,24] and last==[11,24]
        assert [s[1:] for s in client['shots']]==[[a,a,19]]*burst+[[c,c,19]]
        assert [s[1:] for s in peer['shots']]==[[b,b,19]]*3
        assert [k[1:] for k in client['keys']]==[
            ['keydown','Space',a],['keydown','KeyA',a],['keyup','KeyA',c],
            ['keyup','Space',c],['keydown','Space',c],['keyup','Space',c]]
        assert [k[1:] for k in peer['keys']]==[['keydown','Space',b],['keyup','Space',b]]*3
        down,walk,stop,up,fresh,lift=[k[0] for k in client['keys']]
        dead=client['respawn']
        assert down<=client['shots'][0][0]<client['shots'][1][0]<=walk<dead
        assert client['shots'][-2][0]<dead and stop-dead>=950
        assert stop<=up and fresh-up>=295 and fresh<=client['shots'][-1][0]<=lift
        assert not peer['motion']
        motion=[m[1:] for m in client['motion']]
        assert [a,0,-1] in motion and [c,0,0] in motion
        assert all(m in ([a,0,-1],[c,0,0]) for m in motion)
        assert min(client['frames'])>0
        frames+=sum(client['frames'])
        shots+=burst+4

        def attacker(n):
            return [b,n,12-n,24,100,50,'hit' if n else None]

        states=[[[a,0,12,24,100,50,None],attacker(0),0,0],
                [[a,0,12,24,100,0,None],attacker(1),0,0],
                [[a,0,12,24,50,0,None],attacker(2),0,0]]
        states.extend([[a,k,12-k,24,50,0,'miss'],attacker(2),0,0] for k in range(1,burst+1))
        states.extend([[c,burst+k,12-k,24,100,50,'miss'],attacker(3),0,1] for k in (0,1))
        cues=[[kind,other,19,k,b] for k in (1,2) for kind in ('pulse','long-hit')]
        cues.extend(['pulse',team,19,k,a] for k in range(1,burst+1))
        cues.extend([['pulse',other,19,3,b],['long-hit',other,19,3,b],['pulse',team,19,burst+1,c]])
        for log in (client,peer):
            assert log['edges']==states and log['cues']==cues
            assert log['wrong']==log['blur']==log['idleDrift']==0
            assert log['strafe']>=20 and log['drift']==175
        assert set(row['images'])=={f'{team}-{tag}.webp' for tag in ('before','after','fresh')}
        for name,expected in row['images'].items():
            image=folder/name
            assert image.read_bytes()[8:12]==b'WEBP' and digest(image)==expected
    return dict(rooms=2,respawns=2,shots=shots,staleShots=0,heldDriftMm=0,frames=frames,images=6)


def run(game,receipt,out):
    from playwright.sync_api import sync_playwright
    inventory=game/'SHA256SUMS'
    assert digest(inventory)==receipt['inventorySha256']
    assert digest(game/'PrismYard.Server.dll')==receipt['serverSha256']
    assert hashes(game)==dict({s[66:]:s[:64] for s in inventory.read_text('utf8').splitlines()},
                              SHA256SUMS=receipt['inventorySha256'])
    out.mkdir(exist_ok=False,parents=True)
    with TemporaryDirectory(prefix='arda-newlife-') as tmp,sync_playwright() as pw:
        work=Path(tmp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(
                channel='chrome',args=['--mute-audio','--disable-background-networking']) as browser:
            url=f'http://127.0.0.1:{server.port}'
            errors,rows=[],[]
            for side in range(2):
                tabs=setup(browser,url,errors)
                join(tabs,'casual','NF-'+token_hex(4).upper())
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
        sys.exit(f'Combat respawn failed ({type(error).__name__}) at {" > ".join(frames)}')
