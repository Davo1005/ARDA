"""Watch delivered two-player state and WebGL joint draws in a real loopback match."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
import json
from pathlib import Path
from secrets import token_hex
from statistics import median
from tempfile import TemporaryDirectory

from playwright.sync_api import expect, sync_playwright

from frontline_load_check import register
from verify_web_package import environment, local_game

WORLD = 'harbor'

# Delay input to the observer's game client, never input to the server. Store
# only game fields, no account identifiers or socket handshake material.
WATCH = """delay=>{
  window.qa={configured:delay,lag:[],mismatch:[],frames:0,received:0,shots:[],photos:{},samples:{},waiting:{}};
  qa.signature=p=>JSON.stringify([p.team,p.activeSlot,p.deviceKey,p.spawnSequence,p.pulseSequence,
      p.crouching,p.sprinting,p.grounded,p.longAmmo,p.lastLongUse]);
  window.WebSocket=class extends WebSocket {
    constructor(...args){
      super(...args);
      let seat,serial=0;
      const queued=new WeakMap();
      this.addEventListener('message',event=>{
        const now=performance.now();
        if(event.isTrusted&&delay){
          event.stopImmediatePropagation();
          const copy=new MessageEvent('message',{data:event.data,origin:event.origin});
          queued.set(copy,{at:now,serial:++serial,data:event.data});
          setTimeout(()=>this.dispatchEvent(copy),delay+(qa.extraDelay?.(event.data)??0));
          return;
        }
        const packet=queued.get(event);
        if(!event.isTrusted&&!packet)return;
        if(packet&&packet.data!==event.data)throw Error('wire payload changed');
        const state=JSON.parse(event.data);
        if(state.type==='welcome')seat=state.id;
        if(state.type!=='state'||state.phase!=='playing'||state.players.length!==2)return;
        const me=state.players.find(p=>p.id===seat),other=state.players.find(p=>p.id!==seat);
        if(!me||!other||me.isBot||other.isBot||me.team===other.team)throw Error('two occupied seats');
        qa.me=me;qa.peer=other;qa.source=qa.signature(other);qa.received++;
        qa.revision=state.mapRevision;
        qa.delay=Math.round(now-(packet?.at??now));
        qa.lag.push(qa.delay);
        if(packet&&packet.serial<=qa.serial)throw Error('delivery order');
        qa.serial=packet?.serial;
        qa.receipts??=[];
        if(qa.receipts.at(-1)?.[0]!==other.pulseSequence)
          qa.receipts.push([other.pulseSequence,other.lastLongUse?.outcome??null,other.longAmmo?.loaded,me.hp,me.armor]);
      });
    }
  };
}"""

# Observe the existing renderer's actual matrix uploads and draw calls. All
# wrappers forward exactly the supplied arguments. No pose or timing is supplied.
WATCH_DRAW = """async ()=>{
  const {ArenaView}=await import('/arena.js');
  const {MechanicRenderer}=await import('/world-renderer.js');
  const arena=ArenaView.prototype.render, render=MechanicRenderer.prototype.draw;
  const rnd=v=>Math.round(1000*v)/1000;
  let seen=null;
  MechanicRenderer.prototype.draw=function(me,players,...args){
    const peer=players.find(p=>p.id===qa.peer?.id);
    if(!peer||me.id!==qa.me?.id)return render.call(this,me,players,...args);
    const gl=this.gl, matrices=[], draws=[];
    const upload=gl.uniformMatrix4fv, draw=gl.drawArrays;
    const pointer=this.transform;
    gl.uniformMatrix4fv=function(loc,flip,data,...extra){
      if(loc===pointer)matrices.push([...data]);
      return upload.call(this,loc,flip,data,...extra);
    };
    let buffer;
    gl.drawArrays=function(mode,first,count){
      buffer??=gl.getParameter(gl.ARRAY_BUFFER_BINDING);
      draws.push([first,count]);return draw.call(this,mode,first,count);
    };
    try{
      const result=render.call(this,me,players,...args);
      const rig=[...this.buffers].find(([r,b])=>b===buffer)?.[0];
      if(!rig||gl.getError()||matrices.length!==draws.length||!matrices.flat().every(Number.isFinite))
        throw Error('invalid rig draw');
      const joints={};
      for(const [i,[first,count]] of draws.entries()){
        const joint=rig.joints.find(j=>j.first===first&&j.count===count);
        if(!joint)throw Error('unknown joint');
        joints[joint.id]=matrices[i];
      }
      const torso=joints.torso, hand=joints.handR;
      const dot=torso[4]*hand[4]+torso[5]*hand[5]+torso[6]*hand[6];
      const angle=x=>rnd(Math.acos(Math.min(1,Math.max(-1,x))));
      const tip=rig.weaponTip?.map((_,i)=>hand[12+i]+rig.weaponTip.reduce(
        (total,x,axis)=>total+x*hand[4*axis+i],0));
      seen={peer,tip,pose:{handAngle:angle(dot),lean:angle(torso[5]),height:rnd(torso[13]),
         stride:rnd(peer.walkAmount),vertices:draws.reduce((n,d)=>n+d[1],0),joints:draws.length}};
      return result;
    }finally{gl.uniformMatrix4fv=upload;gl.drawArrays=draw}
  };
  ArenaView.prototype.render=function(me,players,yaw,now,active,...args){
    seen=null;
    const result=arena.call(this,me,players,yaw,now,active,...args);
    if(!active||!seen)return result;
    const {peer:p,pose}=seen;
    if(qa.signature(p)!==qa.source)qa.mismatch.push([qa.frames,qa.received,p.activeSlot,qa.peer.activeSlot]);
    qa.frames++;
    const shot=this.longEmitterFeedback.shots.find(x=>x.sourceId===p.id);
    if(shot&&!qa.shots.includes(shot.pulseSequence)){
      qa.shots.push(shot.pulseSequence);
      qa.launch={ageMs:rnd(now-shot.born),gapM:Math.hypot(...seen.tip.map((v,i)=>v-shot.from[i])),
        liveBinding:typeof this.movement.onPeers==='function'};
    }
    const mag=p.longAmmo;
    const state={slot:p.activeSlot,pulse:p.pulseSequence,sprint:p.sprinting,crouch:p.crouching,
      loaded:mag?.loaded??null,reload:!!mag?.reloading,remaining:mag?.reloadRemainingMs??0,
      outcome:p.lastLongUse?.outcome??null,shot:shot?.pulseSequence??null,
      completed:mag?.reloadCompletedSequence??0,reserve:mag?.reserve??null,
      distance:rnd(Math.hypot(me.x-p.x,me.z-p.z)),x:rnd(p.x),z:rnd(p.z),yaw:rnd(p.yaw),
      delta:rnd(Math.hypot(qa.peer.x-p.x,qa.peer.z-p.z)),stamp:qa.received,lag:qa.delay,...pose};
    qa.last=state;
    for(const [name,predicate] of Object.entries(qa.waiting)){
      if(!predicate(state))continue;
      delete qa.waiting[name];
      qa.samples[name]=state;
      if(qa.capture){
        const c=document.createElement('canvas');
        c.width=this.canvas.width;c.height=this.canvas.height;
        c.getContext('2d').drawImage(this.canvas,0,0);
        qa.photos[name]=c;
      }
    }
    return result;
  };
}"""


def wait(p, expr, timeout=7000):
    p.wait_for_function('()=>qa.me&&qa.peer&&('+expr+')', polling=15, timeout=timeout)


def focus(p):
    p.bring_to_front()
    if p.locator('#resume').is_visible():
        p.locator('#resume').click()
    p.locator('#arena-view').focus()


def move(p, key, expr):
    p.keyboard.down(key)
    try:
        wait(p,expr,3000)
    finally:
        p.keyboard.up(key)
    p.wait_for_timeout(250)


def exercise(browser,url,delay,capture):
    tabs=[]
    room='SHOULDER-'+token_hex(5)
    errors=[]
    try:
        for alias in ('Cloud','Copper'):
            p=browser.new_page(viewport={'width':1310,'height':846})
            tabs.append(p)
            p.on('pageerror',lambda e:errors.append(str(e)))
            p.add_init_script('('+WATCH+')('+str(delay if len(tabs)==1 else 0)+')')
            register(p,url)
            p.goto(url+'/?world='+WORLD, wait_until='domcontentloaded')
            if p.locator('#arda-intro-skip').is_visible():
                p.locator('#arda-intro-skip').click()
            expect(p.locator('#world')).to_have_value(WORLD)
            p.locator('#player-name').fill(alias)
            p.locator('#room-code').fill(room)
            p.locator('#team-size').select_option('1')
            if len(tabs)==1:
                p.evaluate(WATCH_DRAW)
                p.evaluate('value=>{qa.capture=value}',capture)
            p.locator('#join').click()
            if len(tabs)==1:
                expect(p.locator('#inspect-waiting')).to_be_visible()
        observer,actor=tabs
        wait(actor,"qa.me.team==='amber'&&qa.me.activeSlot===19&&qa.me.weaponReady")
        wait(observer,"qa.me.team==='cyan'&&qa.me.activeSlot===19")
        print('Two Chrome client seats, configured delay',delay,flush=True)
        # Sidestep the two harbor crates, then use the open quay between them.
        focus(observer)
        observer.keyboard.down('d')
        wait(actor,'qa.peer.x>=-1.52',3000)
        observer.keyboard.up('d')
        observer.wait_for_timeout(420)
        wait(observer,'qa.me.x > -1.94')
        focus(actor)
        move(actor,'a','qa.me.x>=qa.peer.x-.5')
        keys=actor.keyboard
        def arm(name, expr):
            observer.evaluate('()=>{qa.waiting.'+name+'=s=>('+expr+')}')
        def take(name):
            wait(observer, 'qa.samples.'+name, 3700)
            print(name, end=' ', flush=True)
        keys.down('Shift')
        arm('sprint','s.sprint&&s.stride>.35&&s.distance<6.4')
        move(actor,'w','qa.me.z< -2.05')
        keys.up('Shift')
        take('sprint')
        arm('stand','!s.sprint&&!s.crouch&&s.stride<.05&&s.distance<7')
        take('stand')
        arm('low','s.crouch&&!s.sprint')
        keys.down('Control')
        take('low')
        keys.up('Control')
        wait(actor,'!qa.me.crouching&&qa.me.weaponReady')
        arm('shot','s.pulse===1&&s.shot===1')
        start=actor.evaluate('qa.me.z')
        keys.down('w')
        try:
            wait(actor,'qa.me.z<'+str(start-.26))
            keys.press('Space')
            wait(actor,'qa.me.pulseSequence===1')
        finally:
            keys.up('w')
        take('shot')
        move(actor,'ArrowRight','qa.me.yaw<0&&qa.me.yaw>-1.78')
        arm('profile','!s.shot&&s.yaw<0&&s.yaw>-1.9&&!s.reload')
        take('profile')
        arm('reload','s.reload&&s.remaining<700&&s.remaining>380')
        keys.press('r')
        take('reload')
        arm('knife','s.slot===35')
        keys.press('k')
        take('knife')
        arm('cancel','s.slot===19&&!s.reload')
        keys.press('1')
        take('cancel')
        wait(actor,'qa.me.weaponReady&&qa.me.activeSlot===19')
        keys.press('r')
        wait(observer,'qa.last.reload')
        arm('done','!s.reload&&s.loaded===12&&s.slot===19')
        take('done')
        row=observer.evaluate("""()=>({samples:qa.samples,frames:qa.frames,received:qa.received,
                lag:qa.lag,mismatch:qa.mismatch,shots:qa.shots,launch:qa.launch,revision:qa.revision,receipts:qa.receipts})""")
        row['actor']=actor.evaluate("""()=>({revision:qa.revision,step:qa.me.pulseSequence,
            slot:qa.me.activeSlot,outcome:qa.me.lastLongUse?.outcome,
            loaded:qa.me.longAmmo.loaded,completed:qa.me.longAmmo.reloadCompletedSequence})""")
        if capture:
            row['photos']=observer.evaluate(PHOTOS)
        assert not errors, errors
        return row
    finally:
        if errors:print('page errors',errors[:2])

        for tab in tabs:
            tab.context.close()


PHOTOS = """()=>{
  const raw={}, stages=[['sprint','Sprint'],['low','Crouch'],['profile','Rifle at rest'],
    ['reload','Reload in progress'],['knife','Knife interrupts reload'],['cancel','Rifle returns']];
  const w=648,h=312,gap=16,pad=25;
  const out=document.createElement('canvas'),g=out.getContext('2d');
  const W=out.width=w*2+gap+2*pad,H=out.height=100+3*(h+55)+45;
  const label=(s,x,y,n,weight=500,color='#f4f6f8')=>{
    g.fillStyle=color;g.font=weight+' '+n+'px "Segoe UI", Arial, sans-serif';g.fillText(s,x,y);
  };
  g.fillStyle='#101923';g.fillRect(0,0,W,H);
  label('ARDA    /    HARBOR     +     TWO BROWSER CLIENTS',pad,31,16,700,'#65d6e8');
  label('The Amber player from the Cyan viewpoint',pad,75,31,700);
  label('Incoming delay    /    '+qa.configured+' ms', W-257,73,18,600,'#c4d3df');
  for(const [i,[key,title]] of stages.entries()){
    const x=pad+(i%2)*(w+gap), y=100+Math.floor(i/2)*(h+55);
    const src=qa.photos[key],s=qa.samples[key];
    const scale=Math.min(w/src.width,h/src.height),dw=src.width*scale,dh=src.height*scale;
    label(title,x,y+25,20,700,'#ffbd73');
    label(s.distance.toFixed(2)+' m',x+w-70,y+25,17,600,'#cad6df');
    g.drawImage(src,x+(w-dw)/2,y+36+(h-dh)/2,dw,dh);
  }
  label('Full observer frames   ·   Live 1v1 room   ·   The rifle keeps 11 rounds after cancellation and returns to 12 after a full reload.',
         pad,H-20,17,500,'#c4d3df');
  for(const [name,c] of Object.entries({...qa.photos,comparison:out})){
    raw[name]=c.toDataURL('image/jpeg',.94).split(',')[1];
  }
  return raw;
}"""


def verify(row, delay):
    samples=row['samples']
    sprint,stand,low,shot,profile,reload,knife,cancel,done=[samples[k] for k in (
        'sprint','stand','low','shot','profile','reload','knife','cancel','done')]
    assert row['frames']>10 and row['received']>10 and not row['mismatch']
    assert median(row['lag'])>=delay-1 and min(row['lag'])>=delay-3
    assert all(s['joints']>=10 and s['distance']<7 and s['vertices']>0 for s in samples.values())
    assert sprint['sprint'] and sprint['stride']>.35 and sprint['lean']>stand['lean']+.015
    assert low['crouch'] and not low['sprint'] and low['height']<stand['height']-.28
    assert row['shots']==[1] and shot['shot']==shot['pulse']==1
    assert row['launch']['ageMs']<85
    if row['launch']['liveBinding']:
        assert row['launch']['gapM']<1e-5, row['launch']
    assert shot['loaded']==11 and shot['outcome'] in ('hit','miss')
    before,after=row['receipts']
    assert after[:3]==[1,shot['outcome'],11] and before[:3]==[0,None,12]
    assert before[3]==after[3]==100 and (before[4]-after[4])==(50 if shot['outcome']=='hit' else 0)
    assert reload['reload'] and reload['handAngle']>profile['handAngle']+.20
    assert knife['slot']==35 and knife['vertices']!=profile['vertices'] and not knife['reload']
    assert cancel['slot']==19 and not cancel['reload'] and cancel['completed']==0
    assert cancel['loaded']==11 and cancel['reserve']==shot['reserve']
    assert done['completed']==1 and done['loaded']==12 and done['reserve']==cancel['reserve']-1
    for restored in (cancel,done):
        assert not restored['shot'] and restored['vertices']==profile['vertices']
        assert abs(restored['handAngle']-profile['handAngle'])<.02
    assert row['actor']==dict(revision=row['revision'],step=1,slot=19,outcome=shot['outcome'],loaded=12,completed=1)


def digest(file):
    return sha256(file.read_bytes()).hexdigest()


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('package',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--delays',type=int,nargs='+',default=[0,150])
    parser.add_argument('--receipt',type=Path,help='Optional matching player or internal server verification JSON')
    opts=parser.parse_args()
    if not __debug__ or not opts.delays:
        parser.error('Enable assertions and supply at least one delay.')
    package=opts.package.resolve()
    out=opts.out.resolve()
    assert not out.is_relative_to(package) and all(0<=n<=240 for n in opts.delays)
    out.mkdir(parents=True,exist_ok=True)
    report=dict(world=WORLD,serverSha256=digest(package/'PrismYard.Server.dll'),
                inventorySha256=digest(package/'SHA256SUMS'),rooms={},images={},
                method='Two Chrome clients in a private 1v1. Cyan observes Amber. Delay applies only to '
                       'incoming observer WebSocket messages. Each visible peer draw is checked against '
                       'the latest delivered server stance, weapon, ammunition and shot fields. '
                       'Interpolated position is reported separately as delta in metres. '
                       'Angles in radians are from WebGL joint matrices. Images use the highest delay.')
    if opts.receipt:
        receipt=json.loads(opts.receipt.read_bytes())
        assert all(receipt[k]==report[k] for k in ('inventorySha256','serverSha256'))
        report.update(commit=receipt['commit'],archive=receipt['archive'])
    for line in (package/'SHA256SUMS').read_text('utf-8').splitlines():
        h,name=line.split('  ',1)
        assert (package/name).resolve().is_relative_to(package) and digest(package/name)==h
    with TemporaryDirectory() as tmp, sync_playwright() as pw:
        root=Path(tmp)
        with local_game(root,package,environment(root)) as connection, pw.chromium.launch(
                channel='chrome',args=['--mute-audio','--disable-background-networking']) as browser:
            report['chrome']=browser.version
            url=f'http://127.0.0.1:{connection.port}'
            for delay in opts.delays:
                row=exercise(browser,url,delay,delay==max(opts.delays))
                for name,picture in row.pop('photos',{}).items():
                    dest=out/(name+'.jpg')
                    dest.write_bytes(b64decode(picture))
                    report['images'][dest.name]=digest(dest)
                if opts.receipt:
                    assert row['revision']==receipt['worlds'][WORLD]
                verify(row,delay)
                lag=row.pop('lag')
                row.update(medianDelayMs=median(lag),minDelayMs=min(lag),maxDelayMs=max(lag))
                report['rooms'][str(delay)]=row
                print('PASS',row['launch'],row['frames'],row['received'],row['medianDelayMs'],row['receipts'],flush=True)
    (out/'summary.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())


if __name__=='__main__':
    main()
