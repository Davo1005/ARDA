"""Resume the same seat after a failed arena response during the initial handshake."""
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
from carryover_progress import register
from changeover_tabs import EQUIP,FINISH,STARTER,STATE,picture
from lastseat_browser import DEFAULT,SETTINGS
from roundtrip_series import TEAMS,digest,setup
from switchyard_arena import UI,enter
from verify_web_package import environment,hashes,local_game

WORLD='yerevan'
BASELINE='728fa6ade1466f3ce489aefe028107776e3a9daa'

WATCH="""async finish=>{
  const {ArenaView}=await import('/arena.js');
  const {HeldDeviceView}=await import('/loadout-view.js');
  const {selectedProp,skinForPlayerDevice}=await import('/loadout-model.js');
  const {heldFirearm}=await import('/assets/arda/devices/held-firearm.js');
  const target=document.getElementById('arena-view');
  const q=window.yard={welcome:[],installs:[],frames:0,wrong:0,cues:[],exits:[],clicks:0};
  let painted,sprite,room;
  q.current=()=>{
    const saved=JSON.parse(sessionStorage.getItem('prism-yard.room-return.v1'));
    return !!saved&&saved.room===room&&saved.world===q.welcome.at(-1)[0]&&saved.team===q.welcome.at(-1)[2];
  };
  window.WebSocket=class extends WebSocket{
    constructor(...args){
      super(...args);
      this.addEventListener('message',e=>{
        const msg=JSON.parse(e.data);
        if(msg.type==='welcome'){
          if(room)q.sameRoom=room===msg.room;
          room=msg.room;
          q.welcome.push([msg.roomConfig.world,msg.mapRevision,msg.team,!!msg.returned]);
        }
      });
    }
    close(code,reason){
      q.exits.push([code,reason==='Left room.']);
      return super.close(...arguments);
    }
  };
  addEventListener('click',e=>{
    if(e.target.closest('#reconnect-game')&&e.isTrusted)q.clicks++;
  },true);
  addEventListener('prism:audio-cue',({detail:d})=>{
    const team=audit.state.players.find(p=>p.id===d.actorId)?.team;
    q.cues.push([q.welcome.length,d.cue,team,d.slot,d.pulseSequence]);
  });
  const view=ArenaView.prototype,install=view.setArena,render=view.render;
  const draw=HeldDeviceView.prototype.draw;
  view.setArena=function(layout){
    if(this.canvas===target)q.installs.push(layout.mapRevision);
    return install.apply(this,arguments);
  };
  HeldDeviceView.prototype.draw=function(ctx,p,t,light,motion,f){
    if(ctx.canvas===target&&f?.sprite?.gun)painted=f.sprite;
    return draw.apply(this,arguments);
  };
  view.render=function(p,others,yaw,t,active){
    if(!active||this.canvas!==target||audit.state?.phase!=='playing')return render.apply(this,arguments);
    painted=null;
    const result=render.apply(this,arguments);
    const [world,rev,team]=q.welcome.at(-1);
    q.frames++;
    if(!painted||this.scoped||p.activeSlot!==19||skinForPlayerDevice(p)!==finish||
       team!==p.team||world!==this.world||this.layout.mapRevision!==rev||audit.state.mapRevision!==rev)
      q.wrong++;
    if(!sprite)sprite=painted;
    if(painted?.surface!==sprite?.surface)q.wrong++;
    q.layout=[this.world,this.layout.mapRevision];
    return result;
  };
  q.picture=()=>{
    const snap=document.createElement('canvas');
    snap.width=740;snap.height=Math.round(target.height*snap.width/target.width);
    snap.getContext('2d').drawImage(target,0,0,snap.width,snap.height);
    return snap.toDataURL('image/webp',.87).split(',')[1];
  };
  q.inspect=async()=>{
    async function hash(canvas){
      const bytes=canvas.getContext('2d').getImageData(0,0,canvas.width,canvas.height).data;
      const hash=await crypto.subtle.digest('SHA-256',bytes);
      return [...new Uint8Array(hash)].map(n=>n.toString(16).padStart(2,'0')).join('');
    }
    const fresh=skin=>heldFirearm(selectedProp(19,skin),19,audit.me.team,sprite.scale).surface;
    const actual=await hash(sprite.surface),reference=await hash(fresh(finish)),base=await hash(fresh(null));
    const {welcome,installs,frames,wrong,cues,exits,clicks,sameRoom,layout}=q;
    const sent=audit.sent.filter(([,type])=>type==='pulse').length;
    return {actual,reference,base,sent,welcome,installs,frames,wrong,cues,exits,clicks,sameRoom,layout};
  };
}"""

def trial(browser,url,out,side):
    def create(p,origin):
        register(p,origin)
        p.evaluate(EQUIP,[[19,STARTER]])
    errors=[]
    tabs=setup(browser,url,errors,create)
    actor,peer=tabs[side],tabs[1-side]
    team=TEAMS[side]
    room='TS-'+token_hex(4).upper()
    for p in tabs:
        assert p.evaluate(SETTINGS)==DEFAULT
        assert p.evaluate(FINISH,STARTER)
        p.evaluate(WATCH,STARTER)
    images={}
    def snap(tag):
        name=f'{team}-{tag}.webp'
        images[name]=picture(out,name,actor.evaluate('yard.picture()'))

    # Gate exactly the first real arena response until both seats are playing.
    # Allow the second attempt to use the untouched server and real socket.
    held=[]
    statuses=[]
    endpoint=url+'/api/arena?world='+WORLD
    actor.on('response',lambda r:statuses.append(r.status) if r.url==endpoint else None)
    actor.route(endpoint,held.append,times=1)
    enter(tabs,WORLD,room,1)
    actor.bring_to_front()
    actor.locator('#leave-loading').wait_for(state='visible')
    peer.wait_for_function('yard.frames>0&&audit.me.weaponReady')
    loading=actor.evaluate(UI)
    seat='[audit.id,audit.state.roundId,audit.state.matchId]'
    initial=actor.evaluate(seat)
    assert all(initial)
    assert peer.evaluate(seat)[1:]==initial[1:]
    assert len(held)==1
    route=held[0]
    response=route.fetch()
    assert response.status==200
    layout=response.json()
    assert layout['mapRevision']==actor.evaluate('yard.welcome[0][1]')
    if side:
        layout['mapRevision']='0'*64
        route.fulfill(status=200,json=layout)
    else:
        route.fulfill(status=503,json={'error':'Temporarily unavailable'})
    actor.locator('#reconnect-game').wait_for(state='visible')
    peer.wait_for_function("audit.state.activeCount===1&&audit.state.heldCount===1")
    failed=actor.evaluate(UI)
    assert actor.evaluate("!yard.frames&&!yard.cues.length&&!yard.installs.length")
    access=peer.request.get(url+'/api/rooms/'+room+'/access').json()
    occupancy=[access['activeCount'],access['heldCount']]
    assert actor.locator('#reconnect-game').is_enabled()
    keyboard=failed['focus']=='reconnect-game'
    if keyboard:
        actor.keyboard.press('Enter')
    else:
        actor.locator('#reconnect-game').click()
    actor.wait_for_function('yard.welcome.length===2&&yard.frames>2')
    for p in tabs:
        p.wait_for_function("""audit.state.phase==='playing'&&audit.state.activeCount===2&&
            !audit.state.heldCount&&audit.state.players.every(x=>!x.isBot&&x.weaponReady)""")
    same=actor.evaluate(seat)==initial and peer.evaluate(seat)[1:]==initial[1:]
    recovered=actor.evaluate(UI)
    start=actor.evaluate(STATE)
    assert start==peer.evaluate(STATE)
    snap('before')
    origin=actor.evaluate('[audit.me.x,audit.me.z]')
    actor.keyboard.down('d')
    try:
        for p in tabs:
            p.wait_for_function("""([team,x,z])=>{
                const player=audit.state.players.find(p=>p.team===team);
                return Math.hypot(player.x-x,player.z-z)>.2;
            }""",arg=[team,*origin],timeout=3500)
    finally:
        actor.keyboard.up('d')
    distance=[p.evaluate('''([t,x,z])=>{
        const a=audit.state.players.find(p=>p.team===t);
        return Math.round(Math.hypot(a.x-x,a.z-z)*1000);
    }''',[team,*origin]) for p in tabs]
    actor.keyboard.press('Space')
    for p in tabs:
        p.wait_for_function("t=>audit.state.players.some(x=>x.team===t&&x.pulseSequence===1&&x.weaponReady)",arg=team)
    shot=actor.evaluate(STATE)
    assert shot==peer.evaluate(STATE)
    snap('after')
    after=actor.evaluate(UI)
    for p in tabs:
        assert p.evaluate(SETTINGS)==DEFAULT
        assert p.evaluate(FINISH,STARTER)
    client,observer=(p.evaluate('yard.inspect()') for p in (actor,peer))
    for p in tabs:
        p.context.close()
    assert not errors
    return dict(team=team,fault='revision' if side else '503',loading=loading,failed=failed,
                occupancy=occupancy,recovered=recovered,after=after,start=start,shot=shot,
                client=client,observer=observer,images=images,sameSeatRound=same,agreed=True,
                distanceMilli=distance,keyboard=keyboard,statuses=statuses)


def verify(data,folder):
    """Replay the checks offline with the standard library and the saved game canvases."""
    if not __debug__:
        raise RuntimeError('Enable assertions')
    folder=Path(folder)
    assert not re.search(r'https?://|wss?://|@|returnProof|resumeProof|profileId|127[.]0[.]0[.]1|password|localhost|cookie|token|TS-[0-9a-f]{8}',json.dumps(data),re.I)
    assert re.fullmatch('[0-9a-f]{40}',data['commit'])
    assert re.fullmatch('[0-9a-f]{64}',data['archiveSha256'])
    assert re.fullmatch(r'\d+(?:\.\d+){3}',data['chrome']) and data['loopbackOnly']
    assert data['finish']==STARTER=='m4a4-cable-crossing'
    assert data['sound']==DEFAULT==[65,False,False,False]
    assert data['world']==WORLD and re.fullmatch('[0-9a-f]{64}',data['revision'])
    rev=data['revision']
    assert rev!='0'*64 and len(data['rows'])==2
    # Only the archived Switchyard build reproduces the Join focus defect.
    # All candidates must instead accept one Enter press on Return to game.
    baseline=data['commit']==BASELINE
    active=dict(focus='arena-view',lobby=False,match=True,loading=False,returning=False,
                cancel=False,clear=True,joinReady=True,current=True,saved=True)
    waiting=dict(active,focus='join',lobby=True,match=False,loading=True,joinReady=False)
    failed=dict(waiting,focus='join' if baseline else 'reconnect-game',loading=False,
                returning=True,clear=False,joinReady=True)
    frames=0
    hands={}
    for i,row in enumerate(data['rows']):
        team,other=TEAMS[i],TEAMS[1-i]
        assert row['team']==team and row['fault']==('revision' if i else '503')
        assert row['statuses']==[200 if i else 503,200]
        assert row['sameSeatRound'] and row['agreed']
        assert row['loading']==waiting and row['occupancy']==[1,1]
        assert row['failed']==failed and row['keyboard'] is not baseline
        assert row['recovered']==row['after']==active
        assert len(row['distanceMilli'])==2 and min(row['distanceMilli'])>=200
        assert row['start']==[[t,19,STARTER,12,24,0,True] for t in TEAMS]
        assert row['shot']==[[t,19,STARTER,12-int(t==team),24,int(t==team),True] for t in TEAMS]
        for role,owner in [('client',team),('observer',other)]:
            c=row[role]
            actor=role=='client'
            expected=[[WORLD,rev,owner,False]]
            if actor:
                expected.append([WORLD,rev,owner,True])
            assert c['welcome']==expected and c['sameRoom']==(True if actor else None)
            assert c['installs']==[rev]
            assert c['layout']==[WORLD,rev]
            assert c['wrong']==0
            assert c['exits']==([[None,False]] if actor else []) and c['clicks']==int(actor)
            assert c['actual']==c['reference']!=c['base']
            for name in ('actual','base'):
                assert re.fullmatch('[0-9a-f]{64}',c[name])
            assert hands.setdefault(owner,c['actual'])==c['actual']
            assert c['sent']==int(actor) and c['cues']==[[len(expected),'pulse',team,19,1]]
            assert c['frames']>=3
            frames+=c['frames']
        assert set(row['images'])=={f'{team}-{tag}.webp' for tag in ('before','after')}
        assert len(set(row['images'].values()))==2
        for name,expected in row['images'].items():
            image=folder/name
            assert digest(image)==expected and image.read_bytes()[8:12]==b'WEBP'
    assert len(set(hands.values()))==2
    return dict(returns=2,frames=frames,wrong=0,duplicateCues=0,images=4,focusMisses=2 if baseline else 0)


def run(game,receipt,out):
    from playwright.sync_api import sync_playwright
    inventory=game/'SHA256SUMS'
    assert digest(inventory)==receipt['inventorySha256']
    assert digest(game/'PrismYard.Server.dll')==receipt['serverSha256']
    assert hashes(game)==dict({s[66:]:s[:64] for s in inventory.read_text('utf8').splitlines()},
                              SHA256SUMS=receipt['inventorySha256'])
    out.mkdir(exist_ok=False,parents=True)
    with TemporaryDirectory(prefix='arda-turnstile-') as tmp,sync_playwright() as pw:
        work=Path(tmp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(
                channel='chrome',args=['--mute-audio','--disable-background-networking']) as browser:
            url=f'http://127.0.0.1:{server.port}'
            rows=[trial(browser,url,out,i) for i in range(2)]
            return dict(commit=receipt['commit'],archiveSha256=receipt['sha256'],chrome=browser.version,
                        loopbackOnly=True,sound=DEFAULT,finish=STARTER,rows=rows,
                        world=WORLD,revision=receipt['worlds'][WORLD])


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
        sys.exit(f'Arena check failed ({type(error).__name__}) at {" > ".join(frames)}')
