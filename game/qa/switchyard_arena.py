"""Leave during a real arena fetch, then settle the old response inside a new match."""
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
from verify_web_package import environment,hashes,local_game

OLD='depot'
NEXT=('yerevan','cape-town')

# Consume the genuine body with the genuine signal. Only delay delivery of
# the parsed map. A completion already waiting in JS can outlive abort().
WATCH="""async ([hold,finish])=>{
  const {ArenaView}=await import('/arena.js');
  const {HeldDeviceView}=await import('/loadout-view.js');
  const {selectedProp,skinForPlayerDevice}=await import('/loadout-model.js');
  const {heldFirearm}=await import('/assets/arda/devices/held-firearm.js');
  const target=document.getElementById('arena-view');
  const q=window.yard={welcome:[],installs:[],frames:[0,0],wrong:0,cues:[],exits:[],leaves:0};
  const fetchOriginal=window.fetch;
  let armed=hold,painted,sprite,room;
  q.current=()=>{
    const saved=JSON.parse(sessionStorage.getItem('prism-yard.room-return.v1'));
    return !!saved&&saved.room===room&&saved.world===q.welcome.at(-1)[0]&&saved.team===q.welcome.at(-1)[2];
  };
  window.fetch=async function(input,options){
    const url=new URL(input.url??input,location.href);
    if(!armed||q.welcome.length!==1||url.pathname!=='/api/arena'||url.searchParams.get('world')!=='depot')
      return fetchOriginal.apply(this,arguments);
    armed=false;
    const response=await fetchOriginal.apply(this,arguments);
    const json=response.json.bind(response);
    response.json=async()=>{
      const data=await json();
      q.pending={status:response.status,map:data.mapRevision,aborted:options.signal.aborted};
      options.signal.addEventListener('abort',()=>q.pending.aborted=true,{once:true});
      await new Promise(resolve=>q.release=resolve);
      q.pending.deliveredAfterAbort=options.signal.aborted;
      q.pending.deliveredAt=q.frames[1];
      return data;
    };
    return response;
  };
  window.WebSocket=class extends WebSocket{
    constructor(...args){
      super(...args);
      this.addEventListener('message',e=>{
        const msg=JSON.parse(e.data);
        if(msg.type==='welcome'){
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
    if(e.target.closest('#leave-loading')&&e.isTrusted)q.leaves++;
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
    q.frames[q.welcome.length-1]++;
    if(!painted||this.scoped||p.activeSlot!==19||skinForPlayerDevice(p)!==finish||
       team!==p.team||world!==this.world||this.layout.mapRevision!==rev||audit.state.mapRevision!==rev)
      q.wrong++;
    if(q.welcome.length===2){
      if(!sprite)sprite=painted;
      if(painted?.surface!==sprite?.surface)q.wrong++;
    }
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
    const {welcome,installs,frames,wrong,cues,exits,leaves,pending,layout}=q;
    const sent=audit.sent.filter(([,type])=>type==='pulse').length;
    return {actual,reference,base,sent,welcome,installs,frames,wrong,cues,exits,leaves,pending,layout};
  };
}"""

UI="""()=>{
  const el=id=>document.getElementById(id);
  return {focus:document.activeElement.id,lobby:!el('lobby').hidden,match:!el('match').hidden,
          loading:!el('leave-loading').hidden,returning:!el('reconnect-game').hidden,
          cancel:!el('cancel-return').hidden,clear:el('join-error').hidden,
          joinReady:!el('room-code').readOnly&&el('join').getAttribute('aria-disabled')==='false',
          current:yard.current(),saved:!!sessionStorage.getItem('prism-yard.room-return.v1')};
}"""


def enter(tabs,world,room,number):
    for i,p in enumerate(tabs):
        p.locator('#room-code').fill('')
        if not i:
            mode=p.locator('[name="gameMode"][value="casual"]')
            if not mode.is_visible():
                p.locator('#panorama-mode-menu summary').click()
            mode.check()
            p.locator('#world').select_option(world)
            p.locator('#team-size').select_option('1')
        p.locator('#room-code').fill(room)
        p.locator('#join').click()
        p.wait_for_function('n=>yard.welcome.length===n',arg=number)
    for p in tabs:
        p.wait_for_function("""w=>audit.state?.roomConfig?.world===w&&audit.state.phase==='playing'&&
            audit.state.activeCount===2&&!audit.state.heldCount&&audit.state.players.every(p=>!p.isBot)""",arg=world)


def trial(browser,url,out,side):
    def create(p,origin):
        register(p,origin)
        p.evaluate(EQUIP,[[19,STARTER]])
    errors=[]
    tabs=setup(browser,url,errors,create)
    actor,peer=tabs[side],tabs[1-side]
    team=TEAMS[side]
    old,new=['SY-'+token_hex(4).upper() for _ in range(2)]
    assert old!=new
    for p in tabs:
        assert p.evaluate(SETTINGS)==DEFAULT
        assert p.evaluate(FINISH,STARTER)
        p.evaluate(WATCH,[p==actor,STARTER])
    images={}
    def snap(p,tag):
        name=f'{team}-{tag}.webp'
        images[name]=picture(out,name,p.evaluate('yard.picture()'))

    enter(tabs,OLD,old,1)
    actor.wait_for_function("yard.pending&&!yard.pending.aborted&&yard.release!==undefined")
    actor.locator('#leave-loading').wait_for(state='visible')
    peer.bring_to_front()
    peer.wait_for_function('yard.frames[0]>0&&audit.me.weaponReady')
    if peer.locator('#resume').is_visible():
        peer.locator('#resume').click()
    peer.locator('#arena-view').focus()
    # A real old-room pulse is present in the pending snapshot. It must
    # never surface on the delayed seat after the switch.
    peer.keyboard.press('Space')
    for p in tabs:
        p.wait_for_function("t=>audit.state.players.some(x=>x.team===t&&x.pulseSequence===1&&x.weaponReady)",
                            arg=TEAMS[1-side])
    snap(peer,'old')
    actor.bring_to_front()
    pending=actor.evaluate(UI)
    old_id=actor.evaluate('audit.id')
    actor.locator('#leave-loading').click()
    actor.wait_for_function('yard.pending.aborted')
    left=actor.evaluate(UI)
    peer.wait_for_function("""id=>audit.state.activeCount===1&&!audit.state.heldCount&&
        !audit.state.players.some(p=>p.id===id)""",arg=old_id)
    access=peer.request.get(url+'/api/rooms/'+old+'/access').json()
    occupancy=[access['activeCount'],access['heldCount']]
    peer.locator('#leave').click()
    peer.locator('#join').wait_for(state='visible')
    enter(tabs,NEXT[side],new,2)
    assert actor.evaluate('audit.id')!=old_id
    for p in tabs:
        p.wait_for_function('yard.frames[1]>=2&&audit.me.weaponReady')
    actor.bring_to_front()
    if actor.locator('#resume').is_visible():
        actor.locator('#resume').click()
    before=actor.evaluate(UI)
    snap(actor,'before')
    start=actor.evaluate(STATE)
    assert start==peer.evaluate(STATE)
    actor.evaluate('yard.release()')
    actor.wait_for_function('yard.pending.deliveredAfterAbort&&yard.frames[1]>=yard.pending.deliveredAt+5')
    settled=actor.evaluate(UI)
    assert start==actor.evaluate(STATE)==peer.evaluate(STATE)
    assert actor.evaluate('yard.cues.length===0')
    actor.keyboard.press('Space')
    for p in tabs:
        p.wait_for_function("t=>audit.state.players.some(x=>x.team===t&&x.pulseSequence===1&&x.weaponReady)",arg=team)
    shot=actor.evaluate(STATE)
    assert shot==peer.evaluate(STATE)
    snap(actor,'after')
    after=actor.evaluate(UI)
    for p in tabs:
        assert p.evaluate(SETTINGS)==DEFAULT
        assert p.evaluate(FINISH,STARTER)
    client,observer=(p.evaluate('yard.inspect()') for p in (actor,peer))
    for p in tabs:
        p.context.close()
    assert not errors
    return dict(team=team,world=NEXT[side],loading=pending,left=left,occupancy=occupancy,
                before=before,settled=settled,after=after,start=start,shot=shot,client=client,
                observer=observer,images=images,distinctRooms=True,newSeat=True,agreed=True)


def verify(data,folder):
    """Replay the checks offline with the standard library and the saved game canvases."""
    if not __debug__:
        raise RuntimeError('Enable assertions')
    folder=Path(folder)
    assert not re.search(r'https?://|wss?://|@|returnProof|resumeProof|profileId|127[.]0[.]0[.]1|password|localhost|cookie|token|SY-[0-9a-f]{8}',json.dumps(data),re.I)
    assert re.fullmatch('[0-9a-f]{40}',data['commit'])
    assert re.fullmatch('[0-9a-f]{64}',data['archiveSha256'])
    assert re.fullmatch(r'\d+(?:\.\d+){3}',data['chrome']) and data['loopbackOnly']
    assert data['finish']==STARTER=='m4a4-cable-crossing'
    assert data['sound']==DEFAULT==[65,False,False,False]
    rev=data['revisions']
    assert set(rev)=={OLD,*NEXT} and len(set(rev.values()))==3
    assert all(re.fullmatch('[0-9a-f]{64}',v) for v in rev.values())
    assert len(data['rows'])==2
    active=dict(focus='arena-view',lobby=False,match=True,loading=False,returning=False,
                cancel=False,clear=True,joinReady=True,current=True,saved=True)
    waiting=dict(active,focus='join',lobby=True,match=False,loading=True,joinReady=False)
    frames=0
    hands={}
    for i,row in enumerate(data['rows']):
        team,other=TEAMS[i],TEAMS[1-i]
        world=NEXT[i]
        assert (row['team'],row['world'])==(team,world)
        assert row['distinctRooms'] and row['newSeat'] and row['agreed']
        assert row['loading']==waiting and row['occupancy']==[1,0]
        assert row['left']==dict(waiting,loading=False,joinReady=True,current=False,saved=False)
        assert row['before']==row['settled']==row['after']==active
        assert row['start']==[[t,19,STARTER,12,24,0,True] for t in TEAMS]
        assert row['shot']==[[t,19,STARTER,12-int(t==team),24,int(t==team),True] for t in TEAMS]
        new=[2,'pulse',team,19,1]
        for role,owner in [('client',team),('observer',other)]:
            c=row[role]
            delayed=role=='client'
            assert c['welcome']==[[OLD,rev[OLD],owner,False],[world,rev[world],owner,False]]
            assert c['installs']==([rev[world]] if delayed else [rev[OLD],rev[world]])
            assert c['layout']==[world,rev[world]] and c['wrong']==0
            assert c['exits']==[[1000,True]] and c['leaves']==int(delayed)
            assert c['actual']==c['reference']!=c['base']
            for name in ('actual','base'):
                assert re.fullmatch('[0-9a-f]{64}',c[name])
            assert hands.setdefault(owner,c['actual'])==c['actual']
            assert c['sent']==1 and c['cues']==([new] if delayed else [[1,'pulse',other,19,1],new])
            old_count,count=c['frames']
            assert count>=2
            frames+=count+old_count
            if delayed:
                at=c['pending']['deliveredAt']
                assert old_count==0 and 2<=at<=count-5
                assert c['pending']==dict(status=200,map=rev[OLD],aborted=True,
                                          deliveredAfterAbort=True,deliveredAt=at)
            else:
                assert old_count>0 and c['pending'] is None
        assert set(row['images'])=={f'{team}-{tag}.webp' for tag in ('old','before','after')}
        for name,expected in row['images'].items():
            image=folder/name
            assert digest(image)==expected and image.read_bytes()[8:12]==b'WEBP'
    assert len(set(hands.values()))==2
    return dict(switches=2,frames=frames,wrong=0,staleCues=0,heldAfterExit=0,images=6)


def run(game,receipt,out):
    from playwright.sync_api import sync_playwright
    inventory=game/'SHA256SUMS'
    assert digest(inventory)==receipt['inventorySha256']
    assert digest(game/'PrismYard.Server.dll')==receipt['serverSha256']
    assert hashes(game)==dict({s[66:]:s[:64] for s in inventory.read_text('utf8').splitlines()},
                              SHA256SUMS=receipt['inventorySha256'])
    out.mkdir(exist_ok=False,parents=True)
    with TemporaryDirectory(prefix='arda-switchyard-') as tmp,sync_playwright() as pw:
        work=Path(tmp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(
                channel='chrome',args=['--mute-audio','--disable-background-networking']) as browser:
            url=f'http://127.0.0.1:{server.port}'
            rows=[trial(browser,url,out,i) for i in range(2)]
            return dict(commit=receipt['commit'],archiveSha256=receipt['sha256'],chrome=browser.version,
                        loopbackOnly=True,sound=DEFAULT,finish=STARTER,rows=rows,
                        revisions={w:receipt['worlds'][w] for w in (OLD,*NEXT)})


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
