"""First post-equip input while strafing in a real two-seat Chrome room."""
from argparse import ArgumentParser
from base64 import b64decode
import json
from pathlib import Path
import re
from secrets import token_hex
from tempfile import TemporaryDirectory

from lastseat_browser import DEFAULT, SETTINGS
from roundtrip_series import TEAMS, digest, focus, join, save, setup

# key (or one positive wheel detent), weapon, capacity, cadence, hold, carry R8 cooldown
CASES={
    24:('7','mp5-sd',18,165,True,True),
    25:('8','tec-9',15,260,False,True),
    26:('9','ump-45',16,195,True,False),
    19:('1','m4a4',12,220,False,False),
    30:(None,'galil-ar',16,225,True,False),
    33:(None,'ak-47',12,250,False,False),
}
FIELDS=['serverMs','ready','pulse','loaded','accuracy','xMilli','zMilli']
COMMAND=['afterEquipUs','seenTimeMs','seenSlot','seenEquip','seenSpawn','pulse','ready']

# Read accepted state at the socket and follow the first actual held-weapon
# render. No modified packets, simulated receipts or programmatic shots.
WATCH="""async ()=>{
  const {HeldDeviceView}=await import('/loadout-view.js');
  const {LongEmitterFeedback}=await import('/long-emitter-feedback.js');
  let q;
  window.arm=([team,slot])=>{
    const p=audit.state.players.find(p=>p.team===team);
    q=window.trial={team,slot,prior:p.pulseSequence,spawn:p.spawnSequence,equip:p.equipSequence+1,
      wire:[],shots:[],cues:[],commands:[],presses:[],launches:[],errors:0,received:0};
  };
  const now=()=>Math.round(performance.now()*1000);
  const watch=()=>{
    if(!q)return;
    const state=audit.state,p=state.players.find(p=>p.team===q.team),m=p?.longAmmo;
    if(!p||state.phase!=='playing'||state.activeCount!==2||state.heldCount||
       state.players.some(p=>p.isBot||p.hp!==100||p.armor!==50)||p.spawnSequence!==q.spawn){
      q.errors++;return;
    }
    const ts=state.inputTimeMs,n=p.pulseSequence;
    if(p.activeSlot!==q.slot){
      if(p.activeSlot===20&&n>q.prior)q.primer??=ts;
      if(q.equipped)q.errors++;
      return;
    }
    q.equipped??=now();
    q.received++;
    if(p.equipSequence!==q.equip||!m||m.reloading||m.reloadStartedSequence||m.emptySequence){
      q.errors++;return;
    }
    q.profile??=[p.deviceKey,p.activeSkinId,m.capacity,m.reserve,m.cadenceMs,m.automatic];
    const last=q.wire.at(-1);
    if(!last||last[1]!==p.weaponReady||last[2]!==n){
      q.wire.push([ts,p.weaponReady,n,m.loaded,m.accuracy,Math.round(1000*p.x),Math.round(1000*p.z)]);
      if(last&&last[2]!==n){
        const use=p.lastLongUse;
        if(use?.sourceId!==p.id||use.pulseSequence!==n||use.slot!==p.activeSlot||
           use.skinId!==p.activeSkinId||use.weaponId!==p.deviceKey)q.errors++;
        q.shots.push([n,ts,use?.outcome,...[use?.x,use?.y,use?.z].map(x=>Math.round(x*1000))]);
      }
    }
  };
  window.WebSocket=class extends WebSocket{
    constructor(...args){
      super(...args);
      this.addEventListener('message',e=>{if(e.isTrusted)watch()});
    }
    send(raw){
      if(q&&audit.me?.activeSlot===q.slot&&audit.me.team===q.team){
        const c=JSON.parse(raw);
        if(c.type==='pulse')q.commands.push([now()-q.equipped,c.seenTimeMs,c.seenSlot,
                  c.seenEquip,c.seenSpawn,audit.me.pulseSequence,audit.me.weaponReady]);
      }
      return super.send(raw);
    }
  };
  addEventListener('keydown',e=>{
    if(q&&audit.me?.activeSlot===q.slot&&e.code==='Space'&&e.isTrusted&&!e.repeat)
      q.presses.push([now()-q.equipped,audit.me.weaponReady]);
  },true);
  addEventListener('prism:audio-cue',({detail:d})=>{
    if(!q)return;
    const actor=audit.state.players.find(p=>p.id===d.actorId);
    q.cues.push([d.cue,actor?.team,d.slot,d.pulseSequence]);
  });
  const feedback=LongEmitterFeedback.prototype,faces=feedback.faces;
  feedback.faces=function(t,origin,...args){
    const result=faces.call(this,t,origin,...args);
    if(q&&origin&&audit.me?.team===q.team&&audit.me.activeSlot===q.slot){
      const shot=this.shots.find(s=>s.sourceId===origin.sourceId&&s.pulseSequence===origin.pulseSequence);
      if(!shot?.carrierAnchored||shot.slot!==q.slot||origin.sourceId!==audit.id||
         !origin.from.every(Number.isFinite)||!result.length)q.errors++;
      q.launches.push(origin.pulseSequence);
      q.started??=t;
    }
    return result;
  };
  const proto=HeldDeviceView.prototype,draw=proto.draw;
  proto.draw=function(ctx,p,t,...args){
    const result=draw.call(this,ctx,p,t,...args);
    if(q&&p.team===q.team&&p.activeSlot===q.slot&&q.launches.length===1&&!q.image&&t-q.started>=39){
      const c=q.image=document.createElement('canvas');
      c.width=ctx.canvas.width;c.height=ctx.canvas.height;
      c.getContext('2d').drawImage(ctx.canvas,0,0);
      q.capture=[p.pulseSequence,p.longAmmo.loaded,Math.round(t-q.started)];
    }
    return result;
  };
}"""
READ="""()=>{const {image,equipped,started,...data}=trial;return data}"""


def check_row(row):
    team,slot=row['team'],row['slot']
    _,key,cap,cadence,hold,cooling=CASES[slot]
    actor,peer=row['actor'],row['observer']
    n=actor['prior']+int(cooling)
    shots=2 if hold else 1
    numbers=list(range(n+1,n+shots+1))
    cues=[['pulse',team,20,n]] if cooling else []
    cues.append(['swap',team,slot,n])
    cues.extend(['pulse',team,slot,k] for k in numbers)
    states=[[False,n,cap]] if cooling else []
    states.append([True,n,cap])
    for k in numbers:
        states.extend([[ready,k,cap-(k-n)] for ready in (False,True)])
    for q in (actor,peer):
        assert not q['errors'] and q['team']==team and q['slot']==slot
        assert q['prior']==actor['prior'] and q['equip']==actor['equip'] and q['spawn']==actor['spawn']
        assert q['profile']==[key,key+'-base',cap,cap*2,cadence,slot!=25]
        assert q['cues']==cues,q['cues']
        wire=q['wire']
        assert q['received']>=len(states) and [s[1:4] for s in wire]==states,wire
        assert all(a[0]<=b[0] for a,b in zip(wire,wire[1:]))
        assert all(s[4]=='moving' for s in wire[:-1]),wire
        assert all(a[5]>=b[5] for a,b in zip(wire,wire[1:])) and wire[0][5]>wire[-1][5],wire
        assert [s[0] for s in q['shots']]==numbers
        assert all(s[2]=='miss' and len(s)==6 and all(type(v) is int for v in s[3:]) for s in q['shots'])
        assert [s[1] for s in q['shots']]==[s[0] for s in wire if not s[1] and s[2]>n]
        if cooling:
            assert q['primer']<wire[0][0] and wire[1][0]>wire[0][0]
    assert actor['shots']==peer['shots'] and actor['launches']==numbers
    assert actor['capture'][:2]==[n+1,cap-1] and actor['capture'][2]>=39
    assert [p[1] for p in actor['presses']]==([False,True] if cooling and not hold else [not cooling])
    assert not peer['presses'] and not peer['commands'] and not peer['launches']
    expected=[(n,False)] if cooling else []
    expected.extend((k-1,True) for k in numbers)
    assert [tuple(c[-2:]) for c in actor['commands']]==expected,actor['commands']
    for (press,_),command in zip(actor['presses'],actor['commands']):
        assert 0<=press<=command[0]
    for us,t,seen,equip,spawn,previous,ready in actor['commands']:
        assert us>=0 and [seen,equip,spawn]==[slot,actor['equip'],actor['spawn']]
        # A ready state can repeat for several snapshots. The outgoing
        # command must cite one from this interval, before its receipt.
        wire=actor['wire']
        index=next(i for i,s in enumerate(wire) if s[1]==ready and s[2]==previous)
        assert wire[index][0]<=t<=wire[index+1][0]
    assert row['image']==f'{team}-{key}.webp' and re.fullmatch('[a-f0-9]{64}',row['imageSha256'])
    return shots


def verify(report,folder=None):
    if not __debug__:
        raise AssertionError('Enable assertions')
    assert report['fields']==FIELDS and report['commandFields']==COMMAND
    assert report['world']=='depot' and report['loopbackOnly'] and report['sound']==DEFAULT
    assert type(report['reference']) is bool
    rows=report['rows']
    assert [(r['team'],r['slot']) for r in rows]==[(t,s) for t in TEAMS for s in CASES]
    totals=dict.fromkeys(TEAMS,0)
    holds=blocked=primers=0
    for row in rows:
        team,slot=row['team'],row['slot']
        assert row['actor']['prior']==totals[team]
        assert row['actor']['equip']==2*(list(CASES).index(slot)+1)
        holds+=int(CASES[slot][-2])
        primers+=int(CASES[slot][-1])
        blocked+=sum(not c[-1] for c in row['actor']['commands'])
        totals[team]+=check_row(row)+int(CASES[slot][-1])
        if folder is not None:
            assert digest(Path(folder)/row['image'])==row['imageSha256']
    assert not re.search(r'https?://|wss?://|@|returnProof|profileId|127[.]0[.]0[.]1|password|localhost|cookie|token',
                         json.dumps(report),re.I)
    return dict(swaps=len(rows),holds=holds,taps=len(rows)-holds,blocked=blocked,
                shots=sum(totals.values()),primers=primers,images=len(rows))


def exercise(actor,peer,slot,out):
    hotkey,name,cap,cadence,hold,cooling=CASES[slot]
    team=actor.evaluate('audit.me.team')
    print(team,name,flush=True)
    keys=actor.keyboard
    focus(actor)
    prior=20 if hotkey else slot-1
    if hotkey:
        keys.press('3')
    else:
        actor.locator('#loadout-toggle').click()
        actor.locator(f'#loadout-options [data-slot="{prior}"]').click()
        focus(actor)
        actor.locator('#arena-view').hover()
    for p in (actor,peer):
        p.wait_for_function("""([team,slot])=>audit.state.players.some(p=>p.team===team&&
            p.activeSlot===slot&&p.weaponReady)""",arg=[team,prior])
    inward,outward=('a','d') if team=='cyan' else ('d','a')
    keys.down('c')
    keys.down(inward)
    actor.wait_for_function("audit.me.x<.9&&audit.me.longAmmo.accuracy==='moving'",polling=8)
    for p in (actor,peer):
        p.evaluate('arm',[team,slot])
    if cooling:
        keys.press('Space')
        actor.wait_for_function('trial.primer',polling=5)
    if hotkey:
        keys.press(hotkey)
    else:
        actor.mouse.wheel(0,125)
    # The first real state authorizes the new slot, not necessarily another
    # shot. No extra animation delay or readiness wait before pressing.
    actor.wait_for_function('trial.equipped',polling=5)
    if hold:
        keys.down('Space')
    else:
        keys.press('Space')
        if cooling:
            actor.wait_for_function('audit.me.weaponReady')
            actor.wait_for_timeout(100)
            assert actor.evaluate('trial.shots.length')==0
            keys.press('Space')
    actor.wait_for_function('n=>trial.shots.length===n',arg=2 if hold else 1,polling=5)
    if hold:
        keys.up('Space')
    actor.wait_for_function("trial.image&&audit.me.weaponReady")
    keys.up(inward)
    actor.wait_for_timeout(100)
    left,right=[p.evaluate(READ) for p in (actor,peer)]
    image=out/f'{team}-{name}.webp'
    image.write_bytes(b64decode(actor.evaluate("trial.image.toDataURL('image/webp',.98).split(',')[1]")))
    row=dict(team=team,slot=slot,actor=left,observer=right,image=image.name,imageSha256=digest(image))
    print('Commands',left['commands'],'launches',left['launches'],flush=True)
    check_row(row)
    # Restore lateral separation from the observer before the next trial.
    keys.down(outward)
    actor.wait_for_function('audit.me.x>1.97',polling=8)
    keys.up(outward)
    keys.up('c')
    actor.wait_for_function("audit.me.longAmmo.accuracy==='steady'")
    return row


def run(game,out,receipt,reference):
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
            tabs=setup(browser,f'http://127.0.0.1:{server.port}',errors)
            for p in tabs:
                p.emulate_media(reduced_motion='no-preference')
                p.evaluate(WATCH)
            join(tabs,'casual','FT-'+token_hex(4).upper())
            revision=receipt['worlds']['depot']
            for p in tabs:
                assert p.evaluate('audit.state.mapRevision')==revision
            rows=[exercise(tabs[i],tabs[1-i],slot,out) for i in (0,1) for slot in CASES]
            assert all(p.evaluate(SETTINGS)==DEFAULT for p in tabs) and not errors
            return dict(commit=receipt['commit'],archiveSha256=receipt['sha256'],serverSha256=receipt['serverSha256'],
                        chrome=browser.version,world='depot',worldRevision=revision,loopbackOnly=True,
                        reference=reference,sound=DEFAULT,rows=rows,fields=FIELDS,commandFields=COMMAND)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('game',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--receipt',type=Path,required=True)
    parser.add_argument('--reference',action='store_true')
    args=parser.parse_args()
    if not __debug__ or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and choose a separate output folder')
    args.out.mkdir(parents=True,exist_ok=True)
    report=run(args.game.resolve(),args.out.resolve(),json.loads(args.receipt.read_bytes()),args.reference)
    print('Verified',verify(report,args.out))
    save(args.out/'summary.json',report)
