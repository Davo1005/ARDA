"""Replay a native gun shot, turn and knife swap with separate and coalesced delivery."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
import json
from math import atan2, dist
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright

from roundtrip_effects import SETUP
import verify_web_package as package
import wickflash_edges as w


def snapshots(game, folder):
    """Same occupied room as Wickflash. Seat a third player along the lane."""
    qa = Path(__file__).resolve().parent
    trials = {}
    for name, row in w.queries().items():
        if not name.startswith(('north-walk-open-', 'north-walk-miss-')):
            continue
        seats = row['seats']
        source = seats[0]
        camera = dict(source, id='c4', x=source['x']-4, z=source['z']+.22, yaw=atan2(4,-.83))
        trials[name] = dict(row, seats=[*seats, camera])
    assert len(trials) == 4
    for slot in (19, 18):
        trials[f'gun-game-{slot}'] = dict(trials['north-walk-open-1x'], slot=slot)
    src = (qa/'wickflash_edges.cs').read_text().replace('    var prior=Public();',
        '''    if(progression) fixture["c1"].Loadout.AbsorbPulse(149);
    else fixture["c4"].Loadout.Equip(35);
    var fireYaw=actor.Yaw;
    if(progression) actor.SetInput(0,0,fireYaw+1.03);
    var prior=Public();
    if(progression) actor.SetInput(0,0,fireYaw);''')
    src = src.replace('var fixture=new StationaryDamageRoom(world,_=>q["model"]!.ToString());',
        '''var progression=key.StartsWith("gun-game-");
    var fixture=new StationaryDamageRoom(world,_=>q["model"]!.ToString(),
        progression ? "gun-game" : "classic");''')
    anchor = 'output[key]=new {world.MapRevision,prior,now,path};'
    assert src.count(anchor) == 1
    src = src.replace(anchor, '''if (!progression) actor.SetInput(0,0,actor.Yaw+1.12);
    if (!progression) room.Apply(actor,new ClientCommand("equip",null,null,null,35));
    var knife=Public();
    if (!progression) room.Apply(actor,new ClientCommand("equip",null,null,null,slot));
    var back=Public();
    var impacts=JsonSerializer.SerializeToNode(Recent(room))!.AsArray();
    foreach(var item in impacts) {
        var hit=item!;
        hit["sourceId"]=aliases[hit["sourceId"]!.ToString()];
        hit["targetId"]=aliases[hit["targetId"]!.ToString()];
        hit["id"]="round:"+hit["sequence"]!.ToString();
    }
    output[key]=new {world.MapRevision,prior,now,knife,back,impacts};''')+'''
[UnsafeAccessor(UnsafeAccessorKind.Method,Name="RecentDeviceImpacts")]
static extern object[] Recent(GameRoom room);
'''
    room = (qa/'BotNavigationChecks/RoomDamageReplay.cs').read_text().replace(
        'Func<string,string> modelForSeat)', 'Func<string,string> modelForSeat, string mode)').replace(
        'new GameRoom("opening-sample", world, 8)', 'new GameRoom("opening-sample", world, 8, mode:mode)')
    (folder/'RoomDamageReplay.cs').write_text(room)
    project = (qa/'wickflash_edges.csproj').read_text().replace('BotNavigationChecks/RoomDamageReplay.cs','RoomDamageReplay.cs')
    (folder/'wickflash_edges.cs').write_text(src)
    (folder/'room.csproj').write_text(project)
    (folder/'trials.json').write_text(json.dumps(trials))
    app = folder/'app'
    subprocess.run(['dotnet','build',str(folder/'room.csproj'),'-c','Release',
        '-p:Publication='+str(game),'--artifacts-path',str(folder/'obj'),'-o',str(app),'-v:q'],check=True)
    subprocess.run(['dotnet',str(app/'BotNavigationChecks.dll'),str(game),
        str(folder/'trials.json'),str(folder/'room.json')],check=True)
    data = json.loads((folder/'room.json').read_bytes())
    assert data['server'] == sha256((game/package.DLL).read_bytes()).hexdigest()
    for name, row in data['output'].items():
        def player(key, seat='a1'):
            return next(p for p in row[key] if p['id']==seat)
        use = player('now')['lastLongUse']
        assert use['slot']==player('prior')['activeSlot'] and use['sourceId']=='a1'
        assert (abs(player('prior')['yaw']-player('now')['yaw'])>1)==name.startswith('gun-game-')
        assert use['pulseSequence']==1 and use['outcome'] in ('hit','miss')
        assert use == player('knife')['lastLongUse'] == player('back')['lastLongUse']
        assert len(row['impacts']) == int(use['outcome']=='hit')
        assert player('prior')['pulseSequence']==0 and player('knife')['pulseSequence']==1
        if name.startswith('gun-game-'):
            assert player('now')['activeSlot'] == {19:18,18:33}[use['slot']]
            assert player('now','c1')['spawnSequence'] == player('prior','c1')['spawnSequence']+1
            continue
        def remaining(stage):
            target = player(stage,'c1')
            return target['hp']+target['armor']
        assert (remaining('prior')>remaining('knife')) == (use['outcome']=='hit')
        assert remaining('now')==remaining('knife')==remaining('back')
        assert player('knife')['activeSlot'] == 35 and player('back')['activeSlot'] == use['slot']
        assert abs(player('knife')['yaw']-player('now')['yaw'])>1
        assert player('back')['longAmmo']['loaded']==player('prior')['longAmmo']['loaded']-1
    return data['output']


# Keep native positions, aiming, held slots, health and impact records intact.
# The coalesced path omits only the intermediate gun packet. Both paths draw
# the same prior and knife frames with the same camera and presentation clock.
REPLAY = """async ([row,mode,listener,save])=>{
  const {RemotePlayers}=await import('/rival-motion.js');
  const {longEmitterTip}=await import('/world-renderer.js');
  const {DeviceImpacts}=await import('/device-impacts.js');
  const {canvas,movement,longEmitterFeedback:feed}=view;
  const peers=new RemotePlayers(),impacts=new DeviceImpacts(),events=[],frames={},pictures={};
  const witness=listener==='c4',promotion=mode==='promotion';
  const source=row.now.find(p=>p.id==='a1'),use=source.lastLongUse;
  const tick=5100;
  if(!(await window.started)||audio.environment.bed||audio.environment.steps)throw Error('audio activation');
  const record=({detail:d})=>{
    if(d.listenerId!==listener)throw Error('listener');
    events.push([d.cue,d.slot,d.deviceKey,d.skinId,d.pulseSequence]);
  };
  addEventListener('prism:audio-cue',record);
  audio.reset(); movement.reset(); feed.reset();
  view.heldDevice.observe(null,tick-250);
  canvas.style.cssText='width:1120px;height:630px;display:block';
  movement.onPeers=(actors,now)=>feed.presentPeers(actors,now);
  let players,me,accepted=0;
  const receive=(name,offset)=>{
    players=row[name];
    me=players.find(p=>p.id===listener);
    const state={roundId:'round',phase:'playing',players,roomConfig:{mode:promotion?'gun-game':'classic'},
      scores:{cyan:0,amber:promotion&&name!=='prior'?1:0},
      deviceImpacts:name==='prior'?[]:row.impacts};
    const hits=impacts.update(state,listener);
    accepted+=hits.length;
    peers.observe(players,listener,tick+offset,hits,state.roundId);
    audio.update(state,listener,hits);
    feed.update(state,listener,audio,tick+offset);
  };
  const draw=(name,offset)=>{
    const t=tick+offset,group=peers.sample(players,t);
    if(witness){
      view.render(me,group,me.yaw,t,true,[],[],[],null);
      if(view.depot?.gl.getError()||canvas.width!==1120||canvas.height!==630)throw Error('render');
      if(save&&['prior','first','settled'].includes(name))
        pictures[name]=canvas.toDataURL('image/webp',.97).split(',')[1];
    }else feed.faces(t);
    const tracer=feed.shots[0];
    if(feed.shots.length>1)throw Error('duplicate tracer');
    if(tracer&&(tracer.slot!==use.slot||tracer.sourceId!=='a1'||tracer.hit!==(use.outcome==='hit')||
        tracer.pulseSequence!==1||JSON.stringify(tracer.to)!==JSON.stringify([use.x,use.y,use.z])||
        !tracer.from.every(Number.isFinite)))throw Error('misattributed tracer');
    frames[name]=tracer?{from:[...tracer.from],born:tracer.born-tick}:null;
  };
  try {
    receive('prior',-100);
    draw('prior',-90);
    if(mode==='separate'){
      receive('now',-8);
      draw('shot',-4);
    }
    const active=promotion?'now':'knife';
    receive(active,0);
    draw('first',12);
    const firstCues=events.length;
    receive(active,52); // Replay a repeated receipt.
    draw('settled',72);
    if(events.length!==firstCues)throw Error('duplicate on repeated receipt');
    receive('back',100);
    draw('return',112);
    receive('back',270);
    draw('expired',285);
    if(frames.prior||frames.expired)throw Error('old trace');
    if(!['settled','return'].every(k=>JSON.stringify(frames[k])===JSON.stringify(frames.first)))
      throw Error('moving tracer');
    if (promotion) {
      // Compare with the fired gun at the same instant, independent of the auto-equipped slot.
      const tip=longEmitterTip({...row.prior.find(p=>p.id==='a1'),yaw:source.yaw},tick,view.floorAt.heightAt);
      if(!frames.first||Math.hypot(...tip.map((v,i)=>v-frames.first.from[i]))>.001)
        throw Error('automatic progression changed firing direction');
    }
    return {fired:use.slot,equipped:row[active].find(p=>p.id==='a1').activeSlot,
      outcome:use.outcome,identity:[use.slot,use.weaponId,use.skinId,use.pulseSequence],
      endpoint:[use.x,use.y,use.z],trace:frames.first,accepted,events,pictures,
      engine:witness?(view.software?'canvas':'webgl'):'audio'};
  }finally{removeEventListener('prism:audio-cue',record)}
}"""


SHEET = """async ([photos,baseline])=>{
  const canvas=document.createElement('canvas');
  const w=696,h=392,margin=28,gap=20;
  const W=canvas.width=2*w+2*margin+gap,H=canvas.height=1114;
  const g=canvas.getContext('2d');
  const text=(s,x,y,n,weight,ink='#f0f5f9')=>{
    g.font=weight+' '+n+'px Segoe UI, sans-serif';g.fillStyle=ink;g.fillText(s,x,y);
  };
  g.fillStyle='#111c28';g.fillRect(0,0,W,H);
  text('ARDA   /   YEREVAN    •    8v8 ROOM REPLAY',margin,37,17,700,'#90e1ed');
  text('One M4A4 shot, two ways to receive it',margin,83,34,700);
  text(baseline?'BEFORE':'AFTER',W-129,78,22,700,'#ffd796');
  const panels=[
    ['separate-prior','Before the shot','Rifle held at −90 ms'],
    ['separate-first','Separate packets','Shot received 8 ms before the switch'],
    ['combined-first','Shot arrives with the knife',baseline?'Missing trace. Generic contact cue.':'One trace, one pulse, one firearm hit cue.'],
    ['promotion-first','Gun Game advances to slot 18',baseline?'Shot and hit attributed to the new pistol.':'Shot and hit attributed to the M4A4.']
  ];
  for(const [index,[key,title,detail]] of panels.entries()){
    const image=new Image();image.src='data:image/webp;base64,'+photos[key];await image.decode();
    const x=margin+(index%2)*(w+gap),y=115+Math.floor(index/2)*477;
    text(title,x,y+18,22,650,'#ffcf88');
    text(detail,x,y+45,18,500,'#d3dfe9');
    g.drawImage(image,x,y+59,w,h);
  }
  text('The three post-switch views show the same witness camera 12 ms after equipping. The Gun Game example uses a separate scoring shot.',
        margin,H-25,18,500,'#c6d7e9');
  return canvas.toDataURL('image/webp',.95).split(',')[1];
}"""


def replay(browser, url, rows, out, before):
    page = browser.new_page(viewport=dict(width=1120,height=630))
    errors = []
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(url+'/health')
    page.evaluate(SETUP)
    page.locator('button').click()
    assert page.evaluate('window.started')
    page.evaluate(w.b.OPEN)
    revision = page.evaluate(w.LOAD,'yerevan')
    results, pictures, originals = {}, {}, {}
    for engine in ('webgl','canvas'):
        if engine=='canvas':
            page.evaluate('window.oldDepot=view.depot;view.depot=null')
        for name, row in rows.items():
            assert revision == row['mapRevision']
            modes = ('promotion',) if name.startswith('gun-game-') else ('separate','combined')
            for mode in modes:
                for listener in (('c4','a1','c1') if engine=='webgl' else ('c4',)):
                    save = listener=='c4' and engine=='webgl' and name in ('north-walk-open-1x','gun-game-19')
                    r = page.evaluate(REPLAY,[row,mode,listener,save])
                    assert r['engine']==(engine if listener=='c4' else 'audio')
                    key = '/'.join([name,mode,listener,r['engine']])
                    for stage, data in r.pop('pictures').items():
                        originals[f'{mode}-{stage}'] = data
                        path = out/f'{mode}-{stage}.webp'
                        path.write_bytes(b64decode(data))
                        pictures[path.name] = sha256(path.read_bytes()).hexdigest()
                    results[key] = r
    sheet = out/'comparison.webp'
    sheet.write_bytes(b64decode(page.evaluate(SHEET,[originals,before])))
    pictures[sheet.name] = sha256(sheet.read_bytes()).hexdigest()
    page.close()
    assert not errors, errors
    assert pictures['separate-prior.webp']==pictures['combined-prior.webp']
    return results, pictures


def cases(results, before):
    """Reduce repeated roles only after matching all cues and both renderers."""
    assert len(results)==40
    summary = {}
    for key, r in results.items():
        if not key.endswith('/c4/webgl'):
            continue
        name, mode, *_ = key.split('/')
        paired = mode=='combined'
        promotion = mode=='promotion'
        for role in ('a1/audio','c1/audio','c4/canvas'):
            other = results[f'{name}/{mode}/{role}']
            assert other['events']==r['events'] and bool(other['trace'])==bool(r['trace']), key
            if role=='c4/canvas':
                assert other['trace']==r['trace'], key
        hit = r['outcome']=='hit'
        events = r['events']
        assert [e[1] for e in events if e[0]=='swap']==([r['equipped']] if promotion else [35,r['fired']])
        cues = [e for e in events if e[0]!='swap']
        expected = ['pulse','long-hit'] if hit else ['pulse']
        if before and paired:
            expected = ['pulse','contact'] if hit else ['gleam-knife']
        assert [e[0] for e in cues]==expected, (key,events)
        assert bool(r['trace'])==(not (before and paired)), key
        for event in cues:
            if before and (promotion or paired and not hit):
                assert event[1]==r['equipped'] and event[2:4]!=r['identity'][1:3]
            else:
                assert event[1:]==r['identity'], (key,event,r['identity'])
        if r['trace']:
            assert r['trace']['born']==(-8 if mode=='separate' else 0)
        case = {k:v for k,v in r.items() if k not in ('engine','accepted')}
        if paired:
            separate = results[f'{name}/separate/c4/webgl']
            assert separate['endpoint']==r['endpoint']
            if r['trace']:
                case['originGapM'] = dist(separate['trace']['from'],r['trace']['from'])
                assert case['originGapM'] < .001, (key, case['originGapM'])
        summary[name+'/'+mode] = case
    assert len(summary)==10
    return summary


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('game',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--receipt',type=Path,help='Optional matching player or internal server receipt')
    parser.add_argument('--before',action='store_true',help='Check Shoulder baseline defects')
    args = parser.parse_args()
    package.require(__debug__,'Enable assertions')
    game = args.game.resolve()
    out = args.out.resolve()
    assert not out.is_relative_to(game)
    out.mkdir(parents=True,exist_ok=True)
    manifest = game/'SHA256SUMS'
    for line in manifest.read_text('utf8').splitlines():
        digest, path = line.split('  ',1)
        assert (game/path).resolve().is_relative_to(game) and sha256((game/path).read_bytes()).hexdigest()==digest
    report = dict(serverSha256=sha256((game/package.DLL).read_bytes()).hexdigest(),
                  inventorySha256=sha256(manifest.read_bytes()).hexdigest())
    if args.receipt:
        receipt = json.loads(args.receipt.read_bytes())
        assert all(receipt[k]==report[k] for k in ('serverSha256','inventorySha256'))
        report.update(commit=receipt['commit'],archive=receipt['archive'])
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        rows = snapshots(game,root)
        report['mapRevision'] = rows['north-walk-open-1x']['mapRevision']
        with package.local_game(root,game,package.environment(root)) as server:
            url = f'http://127.0.0.1:{server.port}'
            with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
                report['chrome'] = browser.version
                results, pictures = replay(browser,url,rows,out,args.before)
    summary = cases(results, args.before)
    report.update(method='Native Yerevan 8v8 snapshots and timed browser replay. For classic mode the '
        'shooter turns 1.12 radians to the knife. Separate delivery includes the shot 8 ms earlier. '
        'Combined delivery first exposes it on the knife. Gun Game starts with 1 HP on the target '
        'and turns 1.03 radians before firing the scoring shot. '
        'Browser cues from shooter, target and witness match. WebGL and Canvas witness traces match. '
        'Events list cue, slot, device, skin and pulse number. Frames are at -90, +12 and +72 ms.',
        observations=len(results),cases=summary,images=pictures)
    (out/'summary.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
    print('PASS',len(results),'observations,',len(pictures),'images,',
          'known Shoulder defects reproduced' if args.before else 'paired gun cues and traces verified')
    for key, case in summary.items():
        if 'originGapM' in case:
            print(key,'origin displacement in metres',round(case['originGapM'],5))


if __name__=='__main__':
    main()
