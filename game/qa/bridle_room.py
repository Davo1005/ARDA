"""Live Chrome checks for compact reload layers, interruption and return to fire."""
from argparse import ArgumentParser
from base64 import b64decode
import json
from pathlib import Path
import re
from secrets import token_hex
from tempfile import TemporaryDirectory

from lastseat_browser import DEFAULT, SETTINGS
from roundtrip_series import digest, focus, join, setup

GUNS={24:('mp5-sd',18,1100),26:('ump-45',16,1160)}
FIELDS=['elapsedMs','serverPercent','layers','magazineX','magazineY','frameUs','drawUs']

# Track the original incoming state on each client. The captured canvas contains
# only the arena, never the room header, lobby, account controls or share code.
WATCH="""async travel=>{
  const {HeldDeviceView}=await import('/loadout-view.js');
  const proto=HeldDeviceView.prototype, frame=proto.frame, draw=proto.draw;
  const owners=new WeakMap();
  const pose=p=>{
    const m=p.longAmmo;
    return [p.activeSlot,p.pulseSequence,m?.loaded??null,m?.reserve??null,
            !!m?.reloading,m?.reloadStartedSequence??0,m?.reloadCompletedSequence??0];
  };
  const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const record=(list,item)=>{if(!same(list.at(-1),item))list.push(item)};
  let q,composed;
  const observe=()=>{
    const state=audit.state,p=state.players.find(p=>p.team===q.team);
    if(!p||state.activeCount!==2||state.heldCount||state.players.some(p=>p.isBot)||state.phase!=='playing'){
      q.errors++;return;
    }
    q.received++;
    record(q.wire,pose(p));
  };
  window.arm=([team,slot])=>{
    q=window.bridle={team,slot,received:0,wire:[],draws:[],cues:[],errors:0,frames:0,
      samples:[[],[]],best:Infinity,early:Infinity,start:performance.now()};
    observe();
  };
  window.WebSocket=class extends WebSocket{
    constructor(...args){
      super(...args);
      this.addEventListener('message',e=>{if(q&&e.isTrusted)observe()});
    }
  };
  addEventListener('prism:audio-cue',({detail:d})=>{
    if(!q)return;
    const source=audit.state.players.find(p=>p.id===d.actorId);
    q.cues.push([d.cue,source?.team,d.slot,d.pulseSequence]);
  });
  proto.frame=function(...args){
    const begin=performance.now(),f=frame.apply(this,args);
    composed={f,us:Math.round(1000*(performance.now()-begin))};
    return f;
  };
  proto.draw=function(...args){
    const [ctx,p]=args;
    if(!q||q.team!==p.team)return draw.apply(this,args);
    const paints=[],original=ctx.drawImage;
    ctx.drawImage=function(...a){paints.push(a);return original.apply(this,a)};
    const start=performance.now();
    try{draw.apply(this,args)}finally{ctx.drawImage=original}
    const drawUs=Math.round(1000*(performance.now()-start)),f=composed?.f;
    const m=p.longAmmo,n=paints.length;
    q.frames++;
    record(q.draws,pose(p));
    if(!f||!f.motion||document.hidden||!same(pose(p),pose(audit.me)))q.errors++;
    if(!f)return;
    if(n===1){
      if(paints[0][0]!==f.sprite.surface)q.errors++;
    }else if(n===3&&m?.reloading&&f.sprite.reloadLayers){
      // Read the already painted cached images. Calling earlier would prepare
      // layers before the original draw and distort the measured timing.
      const {magazine,receiver,support}=f.sprite.reloadLayers();
      if(![magazine,receiver,support].every((img,i)=>paints[i][0]===img))q.errors++;
    }else q.errors++;
    for(const [i,[surface]] of paints.entries()){
      const key=[p.team,p.activeSlot,p.activeSkinId,n,i].join('/');
      if(owners.has(surface)&&owners.get(surface)!==key)q.errors++;
      owners.set(surface,key);
    }
    if(!m?.reloading)return;
    const pct=Math.round(100*(1-m.reloadRemainingMs/m.reloadDurationMs));
    const offset=k=>n===3?Math.round(1000*(paints[0][k]-paints[1][k])/f.unit):null;
    const sample=[Math.round(start-q.start),pct,n,offset(1),offset(2),composed.us,drawUs];
    q.samples[m.reloadStartedSequence-1].push(sample);
    if(travel&&m.reloadStartedSequence===2&&pct>=21&&pct<=36){
      // The long gun's projected offset is not a valid target for a cropped pistol layer.
      const distance=n===3&&!f.sprite.reloadLayout?.top?Math.abs(sample[4]-460):Math.abs(pct-28);
      if(distance<q.early){
        const c=q.travelImage??=document.createElement('canvas');
        c.width=ctx.canvas.width;c.height=ctx.canvas.height;
        c.getContext('2d').drawImage(ctx.canvas,0,0);
        q.early=distance;
        q.travel=sample;
      }
    }
    if(m.reloadStartedSequence===2&&Math.abs(pct-44)<q.best&&pct>=34&&pct<=54){
      const c=q.image??=document.createElement('canvas');
      c.width=ctx.canvas.width;c.height=ctx.canvas.height;
      c.getContext('2d').drawImage(ctx.canvas,0,0);
      q.best=Math.abs(pct-44);
      q.mid=sample;
    }
  };
}"""

REPORT="""()=>{const {received,wire,draws,cues,errors,frames,samples,mid,travel}=bridle;
  return {received,wire,draws,cues,errors,frames,samples,mid,travel}}"""


def expected(slot,*,guns=GUNS):
    _,cap,_=guns[slot]
    pulse=1+2*list(guns).index(slot)
    return [[slot,pulse-1,cap,2*cap,False,0,0],
            [slot,pulse,cap-1,2*cap,False,0,0],
            [slot,pulse,cap-1,2*cap,True,1,0],
            [35,pulse,None,None,False,0,0],
            [slot,pulse,cap-1,2*cap,False,1,0],
            [slot,pulse,cap-1,2*cap,True,2,0],
            [slot,pulse,cap,2*cap-1,False,2,1],
            [slot,pulse+1,cap-1,2*cap-1,False,2,1]]


def verify(data,root=None,*,guns=GUNS):
    """Check the report offline. Pass its directory to verify the masked images too."""
    if not __debug__:
        raise AssertionError('Enable assertions')
    assert data['loopbackOnly'] and data['world']=='depot' and data['sound']==DEFAULT
    assert data['fields']==FIELDS and data['motion']=='no-preference'
    assert type(data['reference']) is bool
    layers=1 if data['reference'] else 3
    assert [(r['team'],r['slot']) for r in data['rows']]==[(t,s) for t in ('cyan','amber') for s in guns]
    for row in data['rows']:
        team,slot=row['team'],row['slot']
        key,capacity,duration=guns[slot]
        assert row['weapon']==key and row['capacity']==capacity and row['reloadMs']==duration
        actor,peer=row['actor'],row['observer']
        assert not actor['errors'] and not peer['errors']
        states=expected(slot,guns=guns)
        assert actor['draws']==actor['wire']==peer['wire']==states
        n=states[1][1]
        cues=[['pulse',team,slot,n],['swap',team,35,n],['swap',team,slot,n],
              ['long-reload-complete',team,slot,n],['pulse',team,slot,n+1]]
        assert actor['cues']==peer['cues']==cues,(actor['cues'],peer['cues'])
        assert min(actor['received'],peer['received'])>=8 and actor['frames']>=8
        assert row['waitedMs']>=duration+80
        aborted,full=actor['samples']
        assert aborted and full and max(s[1] for s in aborted)>=30
        assert max(s[1] for s in full)>=75 and min(s[1] for s in full)<=25
        assert actor['mid'] in full and 34<=actor['mid'][1]<=54 and actor['mid'][2]==layers
        for stream in (aborted,full):
            assert [s[0] for s in stream]==sorted(s[0] for s in stream)
            assert [s[1] for s in stream]==sorted(s[1] for s in stream)
            assert any(25<=s[1]<=55 for s in stream)
            for elapsed,pct,count,x,y,frame_us,draw_us in stream:
                assert min(elapsed,pct,frame_us,draw_us)>=0 and pct<=100
                assert count in (1,layers)
                if 12<=pct<=76:
                    assert count==layers
                if count==1:
                    assert x is None and y is None
                else:
                    assert type(x)==type(y)==int
        if layers==3:
            path=[s[4] for s in full if s[2]==3]
            assert max(path)-min(path)>100 and actor['mid'][4]>min(path)+80
        assert row['image']==f'{team}-{key}.webp' and re.fullmatch('[a-f0-9]{64}',row['imageSha256'])
        if root is not None:
            assert digest(Path(root)/row['image'])==row['imageSha256']
        if data.get('travel'):
            early=actor['travel']
            assert early in full and 21<=early[1]<=36 and early[2]==layers and early[0]<actor['mid'][0]
            if layers==3:
                assert early[4]<actor['mid'][4]-80
            assert row['earlyImage']==f'{team}-{key}-travel.webp'
            assert re.fullmatch('[a-f0-9]{64}',row['earlySha256'])
            if root is not None:
                assert digest(Path(root)/row['earlyImage'])==row['earlySha256']
    assert not re.search(r'https?://|wss?://|@|returnProof|profileId|127[.]0[.]0[.]1|password|localhost|cookie|token',
                         json.dumps(data),re.I)
    count=len(data['rows'])
    return dict(teams=2,weapons=len(guns),shots=2*count,canceled=count,recovered=count,
                images=2*count if data.get('travel') else count,layers=layers)


def cycle(actor,peer,slot,out,travel,*,guns=GUNS):
    from playwright.sync_api import expect
    team=actor.evaluate('audit.me.team')
    name,capacity,duration=guns[slot]
    states=expected(slot,guns=guns)
    print('Exercising',team,name,flush=True)

    def select():
        actor.locator('#loadout-toggle').click()
        actor.locator(f'#loadout-options [data-slot="{slot}"]').click()
        focus(actor)
        for p in (actor,peer):
            p.wait_for_function("([team,slot])=>audit.state.players.some(p=>p.team===team&&p.activeSlot===slot&&p.weaponReady)",
                                arg=[team,slot],timeout=4000)
        actor.wait_for_timeout(215)

    def check(index):
        value=states[index]
        actor.wait_for_function("s=>JSON.stringify(bridle.draws.at(-1))===JSON.stringify(s)",arg=value)
        peer.wait_for_function("s=>JSON.stringify(bridle.wire.at(-1))===JSON.stringify(s)",arg=value)
        if value[2] is not None and not value[4]:
            expect(actor.locator('#reload-device')).to_contain_text(f'{value[2]}/{capacity} +{value[3]}')

    focus(actor)
    select()
    assert actor.evaluate('audit.me.longAmmo.reloadDurationMs')==duration
    for p in (actor,peer):
        p.evaluate('arm', [team,slot])
    check(0)
    keys=actor.keyboard
    keys.press('Space')
    check(1)
    actor.wait_for_function('audit.me.weaponReady')
    keys.press('r')
    check(2)
    actor.wait_for_function('bridle.samples[0].at(-1)?.[1]>=32',polling=8)
    keys.press('k')
    check(3)
    select()
    check(4)
    began=actor.evaluate('audit.state.inputTimeMs')
    actor.wait_for_function('t=>audit.state.inputTimeMs>=t',arg=began+duration+80)
    waited=actor.evaluate('audit.state.inputTimeMs')-began
    check(4)
    for p in (actor,peer):
        cues=p.evaluate('bridle.cues')
        assert [c[0] for c in cues]==['pulse','swap','swap'],cues
    keys.press('r')
    check(5)
    check(6)
    actor.wait_for_timeout(200)
    keys.press('Space')
    check(7)
    actor.wait_for_function('audit.me.weaponReady')
    actor.wait_for_timeout(160)
    left,right=[p.evaluate(REPORT) for p in (actor,peer)]
    assert actor.evaluate(SETTINGS)==peer.evaluate(SETTINGS)==DEFAULT
    for k in ('draws','frames','samples'):
        del right[k]
    image=out/f'{team}-{name}.webp'
    image.write_bytes(b64decode(actor.evaluate("bridle.image.toDataURL('image/webp',.98).split(',')[1]")))
    row=dict(team=team,slot=slot,weapon=name,capacity=capacity,reloadMs=duration,
             waitedMs=waited,actor=left,observer=right,image=image.name,imageSha256=digest(image))
    if travel:
        early=out/f'{team}-{name}-travel.webp'
        early.write_bytes(b64decode(actor.evaluate("bridle.travelImage.toDataURL('image/webp',.98).split(',')[1]")))
        row.update(earlyImage=early.name,earlySha256=digest(early))
    return row


def run(game,out,receipt,reference,travel=False,*,probe=None,guns=GUNS):
    from playwright.sync_api import sync_playwright
    from verify_web_package import environment,local_game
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
            url=f'http://127.0.0.1:{server.port}'
            tabs=setup(browser,url,errors)
            for p in tabs:
                p.emulate_media(reduced_motion='no-preference')
                p.evaluate(WATCH,travel)
                if probe:
                    p.evaluate(probe[0])
            join(tabs,'casual','BR-'+token_hex(4).upper())
            revision=receipt['worlds']['depot']
            for p in tabs:
                assert p.evaluate("audit.state.mapRevision")==revision
                assert not p.evaluate("matchMedia('(prefers-reduced-motion:reduce)').matches")
            rows=[]
            for i in (0,1):
                for slot in guns:
                    row=cycle(tabs[i],tabs[1-i],slot,out,travel,guns=guns)
                    if probe:
                        row['trace']=probe[1](tabs[i])
                    rows.append(row)
            assert not errors
            return dict(commit=receipt['commit'],archiveSha256=receipt['sha256'],serverSha256=receipt['serverSha256'],
                        chrome=browser.version,world='depot',worldRevision=revision,loopbackOnly=True,reference=reference,
                        motion='no-preference',sound=DEFAULT,fields=FIELDS,rows=rows,travel=travel)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('game',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--receipt',type=Path,required=True)
    parser.add_argument('--reference',action='store_true')
    parser.add_argument('--travel',action='store_true',help='Also capture the magazine leaving the well')
    args=parser.parse_args()
    if not __debug__ or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and choose a separate output folder')
    args.out.mkdir(parents=True,exist_ok=True)
    report=run(args.game.resolve(),args.out.resolve(),json.loads(args.receipt.read_bytes()),args.reference,args.travel)
    print('Verified',verify(report,args.out))
    (args.out/'summary.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
