"""Measure the first weapon in a real Chrome room with a live opponent and no packet delays."""
from argparse import ArgumentParser
from base64 import b64decode, b64encode
import json
from pathlib import Path
from secrets import token_hex
from statistics import median
from tempfile import TemporaryDirectory

from playwright.sync_api import expect, sync_playwright

from frontline_load_check import register
from lastseat_browser import CUSTOM, DEFAULT, SETTINGS
from quickdraw_rejoin import PAIR, SEAT, skip
from safestop_audio import settings
from shoulder_room import WORLD, digest, focus, wait
from verify_web_package import environment, local_game, require

SLOTS = {19:'M4A4',33:'AK-47',30:'Galil AR',20:'R8 Revolver'}
AMMO = {19:[12,24,0],33:[12,24,0],30:[16,32,0],20:[6,12,0]}

WATCH = """blocked=>{
  const q=window.qa={workers:[],cues:[],t:{},frames:0,blocked:0};
  const tick=q.tick=k=>q.t[k]??=performance.now();
  q.ammo=p=>[p.longAmmo?.loaded,p.longAmmo?.reserve,p.pulseSequence];
  addEventListener('click',e=>{
    if(e.target.closest('#join,#reconnect-game'))tick('click');
  },true);
  addEventListener('prism:audio-cue',({detail:d})=>{
    if(['pulse','long-reload-complete'].includes(d.cue))q.cues.push(d.cue);
  });
  window.Worker=class extends Worker{
    constructor(url,...rest){
      const file=new URL(url,location.href).pathname.split('/').at(-1);
      const tracked=['equip-worker.js','reload-worker.js'].includes(file);
      if(blocked && tracked){
        q.blocked++;
        throw new DOMException('Worker disabled by test','SecurityError');
      }
      super(url,...rest);
      if(!tracked)return;
      const post=this.postMessage.bind(this),pending=[];
      this.postMessage=(data,...args)=>{
        const task={file,slot:data.slot,team:data.team,scale:data.scale,sent:performance.now()};
        pending.push(task);
        q.workers.push(task);
        return post(data,...args);
      };
      this.addEventListener('message',e=>{
        const task=pending.shift();
        if(task){
          task.reply=performance.now();
          task.image=!!e.data?.image;
        }
      });
    }
  };
  window.WebSocket=class extends WebSocket{
    constructor(...args){
      super(...args);
      tick('connect');
      this.addEventListener('open',()=>tick('open'));
      this.addEventListener('message',e=>{
        const now=performance.now(),s=JSON.parse(e.data);
        if(s.type==='welcome'){q.t.welcome=now;q.welcome=s}
        if(s.type!=='state'||!q.welcome)return;
        q.state=s;
        const p=s.players.find(a=>a.id===q.welcome.id);
        if(!p||s.phase!=='playing'||s.activeCount!==2||s.players.length!==2)return;
        if(s.players.some(a=>a.isBot)||p.team!==q.welcome.team)throw Error('seat mismatch');
        q.t.state??=now;
        q.me=p;
        q.peer=s.players.find(a=>a.id!==p.id);
        q.first??={team:p.team,slot:p.activeSlot,ammo:q.ammo(p),revision:s.mapRevision};
      });
    }
  };
}"""

TRACK = """async()=>{
  const {ArenaView}=await import('/arena.js');
  const {HeldDeviceView}=await import('/loadout-view.js');
  const q=qa,proto=HeldDeviceView.prototype;
  const render=ArenaView.prototype.render,frame=proto.frame,draw=proto.draw;
  const setArena=ArenaView.prototype.setArena;
  ArenaView.prototype.setArena=function(...args){
    q.tick('layout');
    const ready=setArena.apply(this,args);
    ready.then(()=>q.tick('layoutReady'),()=>{});
    return ready;
  };
  let measuring=false;
  proto.frame=function(ctx,p,...args){
    if(!measuring)return frame.call(this,ctx,p,...args);
    q.tick('frame');
    const v=frame.call(this,ctx,p,...args);
    q.tick('prepared');
    q.surface=v?.sprite?.surface;
    q.scale=v?.sprite?.scale;
    q.slot=p.activeSlot;
    return v;
  };
  proto.draw=function(ctx,p,...args){
    if(!measuring)return draw.call(this,ctx,p,...args);
    const image=ctx.drawImage;
    ctx.drawImage=function(surface,...rest){
      if(surface===q.surface)q.submitted=true;
      return image.call(this,surface,...rest);
    };
    q.tick('draw');
    try{return draw.call(this,ctx,p,...args)}
    finally{q.tick('drew');ctx.drawImage=image}
  };
  ArenaView.prototype.render=function(me,players,yaw,now,active,...args){
    if(!active||!q.me||this.canvas.id!=='arena-view'||++q.frames>1)
      return render.call(this,me,players,yaw,now,active,...args);
    measuring=true;
    q.tick('render');
    const value=render.call(this,me,players,yaw,now,active,...args);
    q.tick('rendered');
    measuring=false;
    // The first render can be synchronous. Sample its canvas before the
    // game's next render, then allow a paint opportunity between callbacks.
    requestAnimationFrame(()=>{
      q.tick('nextFrame');
      const box=this.canvas.getBoundingClientRect();
      q.visible=!document.hidden&&this.canvas.checkVisibility()&&
        box.width>0&&box.height>0&&box.bottom>0&&box.top<innerHeight;
      q.photo=document.createElement('canvas');
      q.photo.width=this.canvas.width;q.photo.height=this.canvas.height;
      q.photo.getContext('2d').drawImage(this.canvas,0,0);
      q.tick('copied');
      requestAnimationFrame(()=>q.tick('paintOpportunity'));
    });
    return value;
  };
}"""

REPORT = """async()=>{
  const {t,workers,frames,slot,scale,submitted,cues,first,surface,photo,visible}=qa;
  const round=v=>+v.toFixed(2),rel=v=>round(v-t.click);
  const times=Object.fromEntries(Object.entries(t).map(([k,v])=>[k,rel(v)]));
  const work=workers.map(({file,slot,team,scale,sent,reply,image})=>({file,slot,team,scale,image,
    sent:rel(sent),reply:reply==null?null:rel(reply)}));
  const earlyReply=workers.some(w=>w.file==='equip-worker.js'&&w.slot===slot&&
    w.scale===scale&&w.team===first.team&&w.image&&w.reply<=t.frame);
  const c=document.createElement('canvas'),g=c.getContext('2d');
  c.width=surface.width;c.height=surface.height;
  g.drawImage(surface,0,0);
  const digest=await crypto.subtle.digest('SHA-256',g.getImageData(0,0,c.width,c.height).data);
  const hash=Array.from(new Uint8Array(digest),x=>x.toString(16).padStart(2,'0')).join('');
  return {times,work,frames,slot,scale,earlyReply,submitted,cues,first,hash,visible,
    frameMs:round(t.prepared-t.frame),drawMs:round(t.drew-t.draw),
    renderMs:round(t.rendered-t.render),stateToRenderMs:round(t.rendered-t.state),
    stateToPaintMs:round(t.paintOpportunity-t.state),welcomeToPaintMs:round(t.paintOpportunity-t.welcome),
    photo:photo.toDataURL('image/webp',.94).split(',')[1]};
}"""


def join(browser,url,room,alias,errors,blocked):
    page=browser.new_page(viewport={'width':1360,'height':850})
    page.set_default_timeout(10000)
    page.on('pageerror',lambda _:errors.append('page'))
    page.on('response',lambda r:errors.append('server') if r.status>=500 else None)
    register(page,url)
    page.add_init_script(f'({WATCH})({json.dumps(blocked)})')
    page.goto(url+'/?world='+WORLD,wait_until='domcontentloaded')
    skip(page)
    assert page.evaluate(SETTINGS)==DEFAULT
    if alias=='Cloud':
        settings(page,True,True)
        page.locator('[data-pane="play"]').click()
        assert page.evaluate(SETTINGS)==CUSTOM
    expect(page.locator('#world')).to_have_value(WORLD)
    page.locator('#player-name').fill(alias)
    page.locator('#room-code').fill(room)
    page.locator('#team-size').select_option('1')
    page.evaluate(TRACK)
    page.locator('#join').click()
    if alias=='Cloud':
        expect(page.locator('#inspect-waiting')).to_be_visible()
    return page


def sample(actor,peer,slot,out,revision,sound):
    if slot is not None:
        focus(actor)
        if actor.evaluate('qa.me.activeSlot')!=slot:
            actor.locator('#loadout-toggle').click()
            actor.locator(f'#loadout-options [data-slot="{slot}"]').click()
        wait(actor,f'qa.me.activeSlot==={slot}&&qa.me.weaponReady')
        wait(peer,f'qa.peer.activeSlot==={slot}')
        before=actor.evaluate(SEAT)
        other=peer.evaluate(SEAT)
        ammo=actor.evaluate('qa.ammo(qa.me)')
        actor.reload(wait_until='domcontentloaded')
        skip(actor)
        wait(peer,'qa.state.heldCount===1&&qa.state.activeCount===1')
        actor.evaluate(TRACK)
        actor.locator('#reconnect-game').click()
    wait(actor,PAIR+'&&qa.t.paintOpportunity&&qa.frames>=5')
    wait(peer,PAIR)
    # Allow later worker replies to be observed only after the timed path.
    actor.wait_for_timeout(270)
    data=actor.evaluate(REPORT)
    side=data['first']['team']
    label=f"{side}-{data['slot']}-"+('return' if slot is not None else 'join')
    print(label,'worker',data['earlyReply'],'frame',data['frameMs'],
          'state to render',data['stateToRenderMs'],'ms',flush=True)
    assert data['first']['revision']==revision
    assert data['first']['slot']==data['slot'] and data['submitted'] and data['visible']
    assert not data['cues'] and actor.evaluate(SETTINGS)==sound
    assert data['first']['ammo']==AMMO[data['slot']]
    order=['click','connect','open','welcome','state','render','frame','prepared','draw',
           'drew','rendered','nextFrame','copied','paintOpportunity']
    ticks=[data['times'][k] for k in order]
    assert ticks==sorted(ticks)
    assert actor.evaluate('qa.welcome.returned')==(slot is not None)
    if slot is not None:
        after=actor.evaluate(SEAT)
        assert after[:-1]==before[:-1] and after[-1]!=before[-1] and other==peer.evaluate(SEAT)
        assert slot==data['slot'] and data['first']['ammo']==ammo
    assert data['first']['ammo']==peer.evaluate('qa.ammo(qa.peer)')
    assert actor.evaluate('qa.me.activeSlot')==data['slot']==peer.evaluate('qa.peer.activeSlot')
    assert actor.evaluate('qa.me.team')==side==peer.evaluate('qa.peer.team')
    file=out/(label+'.webp')
    file.write_bytes(b64decode(data.pop('photo')))
    return dict(label=label,team=side,returned=slot is not None,sound=sound,image=digest(file),**data)


def exercise(browser,url,out,receipt,blocked):
    errors=[]
    room='FY-'+token_hex(4)
    a,b=[join(browser,url,room,alias,errors,blocked) for alias in ('Cloud','Copper')]
    revision=receipt['worlds'][WORLD]
    rows=[sample(b,a,None,out,revision,DEFAULT)]
    assert rows[0]['slot']==19
    for slot in SLOTS:
        for actor,peer in [(a,b),(b,a)]:
            rows.append(sample(actor,peer,slot,out,revision,CUSTOM if actor==a else DEFAULT))
            assert not errors
    assert {r['team'] for r in rows}=={'cyan','amber'}
    assert len({r['hash'] for r in rows})==8
    assert rows[0]['hash']==rows[2]['hash']
    if blocked:
        assert all(not row['work'] and not row['earlyReply'] for row in rows)
        assert all(p.evaluate('qa.blocked')>0 for p in (a,b))
    for p in (a,b):
        p.close()
    medians={field:round(median(row[field] for row in rows[1:]),2) for field in (
        'frameMs','renderMs','stateToRenderMs','stateToPaintMs','welcomeToPaintMs')}
    return dict(rows=rows,returns=8,sameSeatRoundAndMatch=True,rotatedProofs=True,
        earlyReplies=sum(r['earlyReply'] for r in rows),
        returnMedians=medians,paintMetric='Second animation callback after render, includes canvas copy')


# Use the captured game canvases for comparison. Only the submitted, uncompressed
# weapon surfaces can match byte-for-byte because the arena and weather animate.
SHEET = """async ({before,after,captures,from,to})=>{
  const c=document.createElement('canvas'),g=c.getContext('2d');
  c.width=1500;c.height=1280;
  g.fillStyle='#0b1921';g.fillRect(0,0,c.width,c.height);
  const text=(x,y,msg,size=18,color='#f6f3e7',weight=600)=>{
    g.fillStyle=color;g.font=weight+' '+size+'px "Segoe UI",Arial,sans-serif';g.fillText(msg,x,y);
  };
  const ms=n=>n<.1?'<0.1 ms':n.toFixed(n<1?2:1)+' ms';
  text(26,35,'ARDA    /    HARBOR    /    CHROME   1v1         '+from+'   →   '+to,17,'#91ced4');
  text(26,81,'First weapon draw on joining a live match',36);
  text(26,111,'Times show weapon preparation and the total from the first playing state to the end of rendering.',18,'#b5c8cf',400);
  for(let i=0;i<captures.length;i++){
    const {image,title,frame,total,cyan}=captures[i];
    const x=26+(i<2?i:(i-2)%4)*366;
    const y=152+(i<2?0:1+Math.floor((i-2)/4))*224;
    const img=new Image();
    img.src='data:image/webp;base64,'+image;
    await img.decode();
    text(x,y,title,18,cyan?'#91d6ef':'#f3c186');
    g.drawImage(img,.32*img.width,.32*img.height,.68*img.width,.68*img.height,x,y+10,350,159);
    text(x,y+193,ms(frame)+' weapon    /    '+ms(total)+' total',16,'#d1dee1',500);
  }
  text(796,195,'Median across eight seat returns',24);
  text(796,236,'Weapon preparation     '+ms(before.frameMs)+'   →   '+ms(after.frameMs),21,'#a7d8dc');
  text(796,274,'State to end of render     '+ms(before.stateToRenderMs)+'   →   '+ms(after.stateToRenderMs),21,'#a7d8dc');
  text(796,316,'All nine submitted weapon images matched pixel for pixel.',18,'#c1cdd2',400);
  return c.toDataURL('image/webp',.95).split(',')[1];
}"""


def compare(browser,baseline,out,report):
    baseline=baseline.resolve()
    assert baseline!=out
    old=json.loads((baseline/'summary.json').read_bytes())
    assert old['world']==report['world'] and len(old['rows'])==len(report['rows'])==9
    captures=[]
    changes=[]
    for before,after in zip(old['rows'],report['rows']):
        for field in ('team','slot','label','hash','sound','returned','scale'):
            assert before[field]==after[field],(after['label'],field)
        assert before['first']['ammo']==after['first']['ammo']
        changes.append(dict(label=after['label'],beforeMs=before['frameMs'],afterMs=after['frameMs'],
                            beforeTotalMs=before['stateToRenderMs'],afterTotalMs=after['stateToRenderMs']))
        for row,folder,step in [(before,baseline,'Before'),(after,out,'After')]:
            file=folder/(row['label']+'.webp')
            assert digest(file)==row['image']
            team=row['team'].capitalize()
            action=team if row['returned'] else team+' join'
            captures.append(dict(image=b64encode(file.read_bytes()).decode(),cyan=team=='Cyan',
                title=f"{step}    /    {SLOTS[row['slot']]}    /    {action}",
                frame=row['frameMs'],total=row['stateToRenderMs']))
    page=browser.new_page()
    data=page.evaluate(SHEET,{'from':old['commit'][:12],'to':report['commit'][:12],
        'before':old['returnMedians'],'after':report['returnMedians'],'captures':captures})
    page.close()
    sheet=out/'comparison.webp'
    sheet.write_bytes(b64decode(data))
    report.update(beforeCommit=old['commit'],pixelMatches=len(changes),comparison=digest(sheet),
                  beforeMedians=old['returnMedians'],timings=changes)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('game',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--receipt',type=Path,required=True)
    parser.add_argument('--before',type=Path,help='Earlier capture folder for pixel comparison')
    parser.add_argument('--blocked',action='store_true',help='Reject both foreground workers before room entry')
    args = parser.parse_args()
    game = args.game.resolve()
    out = args.out.resolve()
    require(__debug__ and not out.is_relative_to(game),'Use assertions and a separate output directory')
    require(not args.before or args.before.resolve()!=out,'Keep the earlier captures separate')
    receipt = json.loads(args.receipt.read_bytes())
    assert digest(game/'SHA256SUMS')==receipt['inventorySha256']
    assert digest(game/'PrismYard.Server.dll')==receipt['serverSha256']
    for line in (game/'SHA256SUMS').read_text('utf8').splitlines():
        h,name = line.split('  ',1)
        assert (game/name).resolve().is_relative_to(game) and digest(game/name)==h
    out.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory() as tmp, sync_playwright() as pw:
        work = Path(tmp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(
                channel='chrome',args=['--mute-audio','--disable-background-networking']) as browser:
            report = exercise(browser,f'http://127.0.0.1:{server.port}',out,receipt,args.blocked)
            if args.blocked:
                report['blocked']=True
            report.update(world=WORLD,chrome=browser.version,commit=receipt['commit'],archiveSha256=receipt['sha256'])
            if args.before:
                compare(browser,args.before,out,report)
            print('Return medians (ms)',report['returnMedians'],flush=True)
    (out/'summary.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')


if __name__=='__main__':
    main()
