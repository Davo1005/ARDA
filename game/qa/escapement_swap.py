"""Measure first equipped hands after the real room loadout queue has drained."""
from argparse import ArgumentParser
from base64 import b64decode
import json
from pathlib import Path
import re
from secrets import token_hex
from tempfile import TemporaryDirectory

from lastseat_browser import DEFAULT, SETTINGS
from roundtrip_series import TEAMS, digest, focus, join, save, setup

GUNS={24:('mp5-sd',18),26:('ump-45',16),30:('galil-ar',16),25:('tec-9',15)}

REMAINING={20: ('r8-revolver', 6), 21: ('xm1014', 7), 22: ('aug', 14), 23: ('desert-eagle', 8), 28: ('mp7', 18), 29: ('famas', 15), 31: ('p250', 11), 32: ('p90', 22), 34: ('mac-10', 17)}

# Follow the actual transferred image into the 2D surface. A synchronous
# install counts only when made from inside the foreground frame call.
INIT="""()=>{
  const buffers=new WeakMap(),proto=CanvasRenderingContext2D.prototype,put=proto.putImageData;
  const q=window.swapTest={origins:new WeakMap(),ready:[],first:{},images:{},errors:0,cues:[]};
  window.Worker=class extends Worker {
    constructor(...args){
      super(...args);
      if(!new URL(args[0],location.href).pathname.endsWith('/equip-worker.js'))return;
      const send=this.postMessage.bind(this);
      let current;
      this.postMessage=(job,...rest)=>{
        current=[job.team,job.slot,job.scale];
        return send(job,...rest);
      };
      this.addEventListener('message',({data})=>{
        if(data?.image?.pixels)buffers.set(data.image.pixels.buffer,[...current,data.id]);
      });
    }
  };
  proto.putImageData=function(img,...args){
    const result=put.call(this,img,...args),job=buffers.get(img.data.buffer);
    if(job){
      q.origins.set(this.canvas,job);
      q.ready.push(job);
    }else if(q.busy)q.origins.set(this.canvas,'sync');
    return result;
  };
}"""

WATCH="""async slots=>{
  const q=swapTest,{HeldDeviceView}=await import('/loadout-view.js');
  const proto=HeldDeviceView.prototype,frame=proto.frame,draw=proto.draw;
  q.pose=p=>[p.activeSlot,p.pulseSequence,p.longAmmo?.loaded,p.longAmmo?.reserve,p.activeSkinId];
  addEventListener('prism:audio-cue',({detail:d})=>{
    const actor=audit.state?.players.find(p=>p.id===d.actorId);
    q.cues.push([d.cue,actor?.team,d.slot,d.pulseSequence]);
  });
  proto.frame=function(ctx,p,...args){
    const slot=p.activeSlot;
    if(!slots.includes(slot))return frame.call(this,ctx,p,...args);
    q.busy=true;
    const t=performance.now(),f=frame.call(this,ctx,p,...args);
    const prepareUs=Math.round(1000*(performance.now()-t));
    q.busy=false;
    if(!f?.sprite?.surface){q.errors++;return f}
    const {surface,scale}=f.sprite;
    if(!q.first[slot]){
      q.images[slot]=surface;
      q.first[slot]={team:p.team,slot,scale,skin:p.activeSkinId,origin:q.origins.get(surface),prepareUs};
    }
    if(q.images[slot]!==surface||JSON.stringify(q.pose(p))!==JSON.stringify(q.pose(audit.me)))q.errors++;
    return f;
  };
  proto.draw=function(ctx,p,...args){
    const slot=p.activeSlot;
    if(!slots.includes(slot))return draw.call(this,ctx,p,...args);
    const paints=[],paint=ctx.drawImage;
    ctx.drawImage=function(image,...a){paints.push(image);return paint.call(this,image,...a)};
    const start=performance.now();
    try{draw.call(this,ctx,p,...args)}finally{ctx.drawImage=paint}
    const drawUs=Math.round(1000*(performance.now()-start));
    if(paints[0]!==q.images[slot])q.errors++;
    q.first[slot].drawUs??=drawUs;
    q.last=q.pose(p);
  };
}"""

READ="""async slot=>{
  const q=swapTest,c=q.images[slot];
  const rgba=c.getContext('2d').getImageData(0,0,c.width,c.height).data;
  const hash=new Uint8Array(await crypto.subtle.digest('SHA-256',rgba));
  return {...q.first[slot],surfaceSha256:Array.from(hash,b=>b.toString(16).padStart(2,'0')).join('')};
}"""


def verify(data,root=None,guns=GUNS):
    if not __debug__:
        raise AssertionError('Enable assertions')
    assert data['loopbackOnly'] and data['world']=='depot' and data['sound']==DEFAULT
    assert type(data['reference']) is bool
    rows=data['rows']
    assert [(r['team'],r['slot']) for r in rows]==[(t,s) for t in TEAMS for s in guns]
    cues=[]
    for r in rows:
        team,slot=r['team'],r['slot']
        key,cap=guns[slot]
        n=list(guns).index(slot)
        assert r['scale'] in (512,720) and r['skin']==key+'-base'
        assert r['origin']==('sync' if data['reference'] else [team,slot,r['scale'],key]),r['origin']
        assert all(type(r[k]) is int and r[k]>=0 for k in ('prepareUs','drawUs'))
        assert r['actor']==r['observer']==[[slot,n+i,cap-i,2*cap,r['skin']] for i in (0,1)],r
        cues.extend([['swap',team,slot,n],['pulse',team,slot,n+1]])
        assert re.fullmatch('[0-9a-f]{64}',r['surfaceSha256'])
        assert r['image']==f'{team}-{key}.webp' and re.fullmatch('[0-9a-f]{64}',r['imageSha256'])
        if root:
            assert digest(Path(root)/r['image'])==r['imageSha256']
    assert len(set(r['surfaceSha256'] for r in rows))==len(rows)
    assert len(data['seats'])==2
    for seat in data['seats']:
        assert not seat['errors'] and seat['cues']==cues,seat
        assert seat['commands']==[c for s in guns for c in (['equip',s],['pulse',None])],seat
    return dict(swaps=len(rows),shots=len(rows),worker=0 if data['reference'] else len(rows),
                prepareUs=[r['prepareUs'] for r in rows])


def compare(before,after,guns=GUNS):
    old,new=verify(before,guns=guns),verify(after,guns=guns)
    assert before['reference'] and not after['reference']
    assert before['worldRevision']==after['worldRevision']
    for a,b in zip(before['rows'],after['rows']):
        assert a['surfaceSha256']==b['surfaceSha256'] and a['scale']==b['scale']
    return dict(before=old,after=new,identicalSurfaces=len(after['rows']))


def cycle(actor,peer,slot,out,guns=GUNS):
    team=actor.evaluate('audit.me.team')
    name=guns[slot][0]
    focus(actor)
    actor.locator('#loadout-toggle').click()
    actor.locator(f'#loadout-options [data-slot="{slot}"]').click()
    focus(actor)
    poses=[[],[]]
    for shot in (0,1):
        if shot:
            actor.keyboard.press('Space')
        for p,states in zip((actor,peer),poses):
            p.wait_for_function("""([team,s,n])=>audit.state.players.some(p=>
                p.team===team&&p.activeSlot===s&&p.weaponReady&&p.pulseSequence===n)""",
                arg=[team,slot,list(guns).index(slot)+shot])
            states.append(p.evaluate("t=>swapTest.pose(audit.state.players.find(p=>p.team===t))",team))
        actor.wait_for_function('v=>JSON.stringify(swapTest.last)===JSON.stringify(v)',arg=poses[0][-1])
        if not shot:
            actor.wait_for_timeout(215)
            # Arena pixels only, excluding account, room and lobby UI.
            image=out/f'{team}-{name}.webp'
            image.write_bytes(b64decode(actor.evaluate(
                "document.querySelector('#arena-view').toDataURL('image/webp',.98).split(',')[1]")))
    row=actor.evaluate(READ,slot)
    print(team,name,row.get('origin'),row['prepareUs'],poses[0],flush=True)
    return dict(**row,actor=poses[0],observer=poses[1],image=image.name,imageSha256=digest(image))


def run(game,out,receipt,reference,guns=GUNS):
    from frontline_load_check import register
    from playwright.sync_api import sync_playwright
    from verify_web_package import environment,local_game

    def prepare(p,url):
        p.add_init_script('('+INIT+')()')
        register(p,url)

    assert digest(game/'SHA256SUMS')==receipt['inventorySha256']
    assert digest(game/'PrismYard.Server.dll')==receipt['serverSha256']
    for line in (game/'SHA256SUMS').read_text('utf8').splitlines():
        stamp,name=line.split('  ',1)
        assert (game/name).resolve().is_relative_to(game) and digest(game/name)==stamp
    errors=[]
    with TemporaryDirectory(dir=out) as tmp,sync_playwright() as pw:
        work=Path(tmp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(
                channel='chrome',args=['--mute-audio','--disable-background-networking']) as browser:
            tabs=setup(browser,f'http://127.0.0.1:{server.port}',errors,prepare)
            for p in tabs:
                p.emulate_media(reduced_motion='no-preference')
                p.evaluate(WATCH,list(guns))
            join(tabs,'casual','ES-'+token_hex(4).upper())
            revision=receipt['worlds']['depot']
            for p in tabs:
                assert p.evaluate('audit.state.mapRevision')==revision
                p.wait_for_function("""slots=>slots.every(s=>swapTest.ready.some(([team,slot])=>
                    team===audit.me.team&&slot===s))""",arg=[35,18,33,27]+(list(GUNS) if guns is REMAINING else [])+([] if reference else list(guns)))
                p.evaluate('swapTest.cues=[]')
            rows=[cycle(tabs[i],tabs[1-i],slot,out,guns) for i in (0,1) for slot in guns]
            seats=[]
            for p in tabs:
                assert p.evaluate(SETTINGS)==DEFAULT
                assert p.evaluate("audit.state.activeCount===2&&!audit.state.players.some(p=>p.isBot)")
                seats.append(p.evaluate("""()=>({errors:swapTest.errors,cues:swapTest.cues,
                    commands:audit.sent.filter(c=>['pulse','equip','reload'].includes(c[1])).map(c=>c.slice(1,3))})"""))
            assert not errors
            return dict(commit=receipt['commit'],archiveSha256=receipt['sha256'],serverSha256=receipt['serverSha256'],
                        chrome=browser.version,world='depot',worldRevision=revision,loopbackOnly=True,
                        reference=reference,sound=DEFAULT,rows=rows,seats=seats)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('game',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--receipt',type=Path,required=True)
    parser.add_argument('--reference',action='store_true')
    parser.add_argument('--remaining',action='store_true',help='Compare the nine remaining firearm slots')
    args=parser.parse_args()
    guns=REMAINING if args.remaining else GUNS
    if not __debug__ or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and choose a separate output folder')
    args.out.mkdir(parents=True,exist_ok=True)
    report=run(args.game.resolve(),args.out.resolve(),json.loads(args.receipt.read_bytes()),args.reference,guns)
    print('Verified',verify(report,args.out,guns))
    save(args.out/'summary.json',report)
