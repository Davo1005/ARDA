"""Run straight from Amber spawn on Yerevan and record the live knife sprint corner."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import re
from secrets import token_hex
from tempfile import TemporaryDirectory

PHASES = ('spawn','approach','corner','brake','crouch')
OFFSETS = (0,17,34)

# Only observe. No forced tick, artificial input clock, teleport or socket delay.
# Copy a completed gameplay canvas once per stage. Encode it after the run so
# WebP compression cannot change the input timing at the corner.
WATCH = """async actor=>{
  const {ArenaView}=await import('/arena.js');
  const {MovementView,contactAt}=await import('/movement-view.js');
  const q=window.corner={trail:[],moves:[],keys:[],errors:0,frames:0,clips:0,views:{},age:0};
  const home=audit.other.team==='amber'?audit.other:audit.me;
  const pos=p=>[Math.round(p.x*1e4),Math.round(p.z*1e4)];
  let state=audit.state,first=null,last,press;
  const observe=s=>{
    const p=s.players.find(v=>v.team==='amber');
    if(s.phase!=='playing'||s.activeCount!==2||s.heldCount||s.players.some(v=>v.isBot)||
       p.id!==home.id||p.spawnSequence!==home.spawnSequence||p.y!==home.y||!p.grounded||
       p.activeSlot!==35||p.moveScale!==1.18||p.pulseSequence||Math.abs(p.yaw-home.yaw)>.0001)q.errors++;
    const now=s.inputTimeMs;
    if(p.sprinting&&first===null)first=now;
    q.age=first===null?0:now-first;
    last=[now,...pos(p),p.wallContactSequence,p.sprinting,p.crouching];
    q.seen=performance.now();
    if(first!==null){
      if(actor&&p.wallContactSequence&&q.firstWallMs===undefined)
        q.firstWallMs=Math.round(q.seen-press);
      q.trail.push(last);
    }
  };
  observe(state);
  q.origin=[...pos(home),Math.round(home.yaw*1e4),home.wallContactSequence];
  Object.defineProperty(audit,'state',{get:()=>state,set:s=>{state=s;observe(s)},configurable:true});
  const send=WebSocket.prototype.send;
  WebSocket.prototype.send=function(raw){
    const c=JSON.parse(raw);
    if(c.type==='input'){
      const v=[c.forward,c.strafe,!!c.sprint,!!c.crouch];
      if(String(v)!==String(q.moves.at(-1)))q.moves.push(v);
    }else if(['jump','pulse','reload','equip'].includes(c.type))q.errors++;
    return send.call(this,raw);
  };
  for(const kind of ['keydown','keyup'])addEventListener(kind,e=>{
    if(!e.isTrusted||e.repeat||e.target.id!=='arena-view')q.errors++;
    if(kind==='keydown'&&e.code==='KeyW')press=performance.now();
    q.keys.push((kind==='keydown'?'':'-')+e.code);
  },true);
  const images={};
  q.report=()=>{
    const {trail,moves,keys,errors,frames,clips,views,origin,firstWallMs}=q;
    return {trail,moves,keys,errors,frames,clips,views,origin,firstWallMs:firstWallMs??null};
  };
  q.photo=tag=>images[tag].toDataURL('image/webp',.85).split(',')[1];
  if(!actor)return;
  let cam;
  const sample=MovementView.prototype.sample;
  MovementView.prototype.sample=function(p,t,active,...args){
    const view=sample.call(this,p,t,active,...args);
    if(active&&p.id===home.id)cam=view;
    return view;
  };
  const draw=ArenaView.prototype.render;
  ArenaView.prototype.render=function(p,players,yaw,t,active,...args){
    const result=draw.call(this,p,players,yaw,t,active,...args);
    if(!active||p.id!==home.id||this.canvas.id!=='arena-view'||!cam)return result;
    q.frames++;
    const feet=this.layout.walkSurfaces?.length?p.y:-Infinity;
    const inside=v=>this.layout.blocks.some(b=>feet<b.h&&
      Math.abs(v.x-b.x)<b.w/2+.45-1e-8&&Math.abs(v.z-b.z)<b.d/2+.45-1e-8);
    if(inside(cam)||inside(p))q.clips++;
    let tag;
    if(first===null)tag='spawn';
    else if(p.sprinting){
      if(p.wallContactSequence||q.age>=420)tag='corner';
      else if(q.age>=120)tag='approach';
    }else if(!p.crouching)tag='brake';
    else if(cam.crouchFraction===1)tag='crouch';
    if(tag&&!images[tag]){
      const dst=images[tag]=document.createElement('canvas');
      dst.width=680;dst.height=Math.round(680*this.canvas.height/this.canvas.width);
      dst.getContext('2d').drawImage(this.canvas,0,0,dst.width,dst.height);
      q.views[tag]={state:last,camera:[...pos(cam),Math.round(cam.crouchFraction*1000)],
                    surface:contactAt(this.layout,p.x,p.z,feet),frame:q.frames};
    }
    return result;
  };
}"""


def exercise(browser,url,revision,out,i,errors):
    from changeover_tabs import picture
    from lastseat_browser import DEFAULT,SETTINGS
    from roundtrip_series import join,focus
    from safestop_browser import DRIVER,register
    tabs=[]
    for alias in ('Copper','Willow'):
        page=browser.new_page(viewport=dict(width=1180,height=740))
        page.set_default_timeout(9000)
        page.on('pageerror',lambda _:errors.append('page'))
        register(page,url)
        page.goto(url+'/?world=yerevan',wait_until='domcontentloaded')
        if page.locator('#arda-intro-skip').is_visible():
            page.locator('#arda-intro-skip').click()
        page.locator('#player-name').fill(alias)
        page.evaluate(DRIVER)
        tabs.append(page)
    join(tabs,'casual','CA-'+token_hex(4).upper())
    peer,actor=tabs
    focus(actor)
    keys=actor.keyboard
    keys.press('k')
    for page,role in [(peer,'other'),(actor,'me')]:
        page.wait_for_function(f'audit.{role}.activeSlot===35')
        assert page.evaluate(f'[audit.state.roomConfig.world,audit.state.mapRevision,audit.{role}.team]')==[
            'yerevan',revision,'amber']
        page.evaluate(WATCH,page==actor)
    actor.wait_for_function('corner.views.spawn&&performance.now()-corner.seen<15',polling=5)
    if OFFSETS[i]:
        actor.wait_for_timeout(OFFSETS[i])
    keys.down('Shift')
    keys.down('w')
    actor.wait_for_function('corner.age>=950',polling=8)
    keys.up('w')
    keys.up('Shift')
    actor.wait_for_function('corner.views.brake')
    actor.wait_for_timeout(370)
    keys.down('c')
    actor.wait_for_function('corner.views.crouch')
    peer.wait_for_function('audit.other.crouching')
    row=dict(offsetMs=OFFSETS[i],actor=actor.evaluate('corner.report()'),
             peer=peer.evaluate('corner.report()'),images={})
    keys.up('c')
    for tag in PHASES:
        name=f'run-{i+1}-{tag}.webp'
        row['images'][name]=picture(out,name,actor.evaluate('tag=>corner.photo(tag)',tag))
    for page in tabs:
        assert page.evaluate(SETTINGS)==DEFAULT
        page.context.close()
    a=row['actor']
    print(i+1,'wall ms',a['firstWallMs'],'clips',a['clips'],'corner',a['views']['corner'],flush=True)
    return row


def verify(data,folder):
    """Reconcile the live room samples and inspect the saved canvases without Chrome."""
    if not __debug__:
        raise RuntimeError('Enable assertions')
    assert data['world']=='yerevan' and data['team']=='amber' and data['errors']==0
    assert data['sound']==[65,False,False,False]
    assert re.fullmatch('[0-9a-f]{40}',data['commit'])
    for key in ('serverSha256','archiveSha256','inventorySha256','revision'):
        assert re.fullmatch('[0-9a-f]{64}',data[key])
    assert re.fullmatch(r'\d+(?:\.\d+){3}',data['chrome'])
    assert [r['offsetMs'] for r in data['rows']]==list(OFFSETS)
    server_ms,client_ms,contacts,ticks=[],[],[],[]
    frames=0
    for i,row in enumerate(data['rows'],1):
        a,b=row['actor'],row['peer']
        assert a['errors']==b['errors']==a['clips']==b['clips']==0
        assert a['origin']==b['origin']==[-40000,120000,27200,0]
        assert a['moves']==[[0,0,True,False],[1,0,True,False],[0,0,True,False],
                            [0,0,False,False],[0,0,False,True]]
        assert a['keys']==['ShiftLeft','KeyW','-KeyW','-ShiftLeft','KeyC']
        assert not any(b[k] for k in ('moves','keys','views','frames','firstWallMs'))
        # A final periodic standstill tick can arrive between the two reads.
        # Both streams must match through brake and crouch, including timestamps.
        first,second=a['trail'],b['trail']
        common=min(len(first),len(second))
        assert first[:common]==second[:common] and first[common-1][5]
        for stream in (first,second):
            assert stream[0][4:] == [True,False]
            assert all(x[0]<y[0] and x[3]<=y[3] for x,y in zip(stream,stream[1:]))
            assert all(x[1:]==first[-1][1:] for x in stream if x[5])
            assert stream[-1][4:]==[False,True]
        ticks.extend(y[0]-x[0] for x,y in zip(first,first[1:]))
        contact=next((v for v in first if v[3]),None)
        assert (a['firstWallMs'] is None)==(contact is None)
        server_ms.append(None if contact is None else contact[0]-first[0][0])
        client_ms.append(a['firstWallMs'])
        contacts.append(first[-1][3])
        views=a['views']
        assert set(views)==set(PHASES)
        indices=[views[tag]['frame'] for tag in PHASES]
        assert indices==sorted(set(indices)) and 0<indices[0]<indices[-1]<=a['frames']
        frames+=a['frames']
        spawn,approach,corner,brake,crouch=[views[tag]['state'] for tag in PHASES]
        assert spawn[1:]==[-40000,120000,0,False,False]
        assert all(v in first for v in (approach,corner,brake,crouch))
        assert approach[3:]==[0,True,False] and corner[4:]==[True,False]
        assert corner[3]>0 or corner[0]-first[0][0]>=420
        assert brake[4:]==[False,False] and crouch[4:]==[False,True]
        assert spawn[2]>approach[2]>corner[2]>brake[2]>=crouch[2]
        assert views['spawn']['camera']==spawn[1:3]+[0]
        assert views['crouch']['camera']==crouch[1:3]+[1000]
        assert all(views[t]['camera'][2]==0 for t in PHASES[:-1])
        assert set(row['images'])=={f'run-{i}-{tag}.webp' for tag in PHASES}
        for name,expected in row['images'].items():
            raw=(Path(folder)/name).read_bytes()
            assert raw[:4]==b'RIFF' and raw[8:12]==b'WEBP' and sha256(raw).hexdigest()==expected
    # Record the actual contact result even on an old package that misses it.
    # The input and room clocks have different starting points.
    return dict(contacts=contacts,missing=contacts.count(0),keyToReceiptMs=client_ms,
                firstSprintToWallMs=server_ms,tickRangeMs=[min(ticks),max(ticks)],
                frames=frames,images=len(data['rows'])*len(PHASES))


def run(game,receipt,out):
    from playwright.sync_api import sync_playwright,expect
    from verify_web_package import local_game,environment,hashes
    from lastseat_browser import DEFAULT

    inventory=game/'SHA256SUMS'
    stamp=sha256(inventory.read_bytes()).hexdigest()
    expected={s[66:]:s[:64] for s in inventory.read_text('utf8').splitlines()}
    assert stamp==receipt['inventorySha256'] and expected['PrismYard.Server.dll']==receipt['serverSha256']
    assert hashes(game)==dict(expected,SHA256SUMS=stamp)
    out.mkdir(parents=True)
    revision=receipt['worlds']['yerevan']
    errors=[]
    with TemporaryDirectory() as tmp,sync_playwright() as pw,pw.chromium.launch(
            channel='chrome',args=['--mute-audio','--disable-background-networking']) as browser:
        expect.set_options(timeout=9000)
        work=Path(tmp)
        with local_game(work,game.resolve(),environment(work)) as host:
            url=f'http://127.0.0.1:{host.port}'
            rows=[exercise(browser,url,revision,out,i,errors) for i in range(len(OFFSETS))]
            return dict(chrome=browser.version,inventorySha256=stamp,serverSha256=receipt['serverSha256'],
                        commit=receipt['commit'],archiveSha256=receipt['sha256'],world='yerevan',team='amber',
                        revision=revision,rows=rows,errors=len(errors),sound=DEFAULT)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('game',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--receipt',type=Path)
    args=parser.parse_args()
    if not __debug__ or args.out.exists() or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and use an unused output directory outside the game.')
    receipt=args.receipt or args.game.parent/'boxed/player/verification.json'
    data=run(args.game,json.loads(receipt.read_bytes()),args.out)
    (args.out/'summary.json').write_bytes((json.dumps(data,separators=(',',':'))+'\n').encode())
    print(verify(data,args.out))
