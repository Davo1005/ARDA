"""Two authenticated Chrome protocol clients consuming delayed room snapshots on loopback."""
from argparse import ArgumentParser
import json
from pathlib import Path
import re
from statistics import median
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
from remainder_rooms import PROFILES
import verify_web_package as package

DELAY = 160
WORLD = 'depot'
AUTOMATIC = {19,22,24,26,28,29,30,32,33,34}
FIELDS = ['ms','slot','equip','pulse','loaded','reserve','started','completed','reloading','ready','sprint']
ROUTE = """async ()=>{
  const {HeldTrigger}=await import('/held-trigger.js');
  const {LongEmitterFeedback}=await import('/long-emitter-feedback.js');
  const {GameAudio}=await import('/game-audio.js');
  window.play=({slot,key,cap,duration,cadence,automatic,actor,room,world,revision,delay})=>{
    const socket=new WebSocket('ws://'+location.host+'/ws/'+room+'?size=1&gameMode=casual&world='+world+
      '&name='+(actor?'Willow':'Copper'));
    const feedback=new LongEmitterFeedback(p=>[p.x,p.y+1,p.z]),audio=new GameAudio(),trigger=new HeldTrigger();
    const data={states:[],cues:[],traces:[],commands:[],lag:[],team:null};
    const q=window.probe={data,done:false,welcome:false,error:null,stage:'join',socket};
    let id,round,serial=0,delivered=0,sequence=0,heading,step=0,canceledAt,visit,lastMove=-Infinity;
    const fail=code=>{if(!q.error)q.error=code};
    const check=(test,code)=>{if(!test)throw Error(code)};
    audio.play=(name,source,listener)=>{
      check(listener.id===id&&source.team===data.team,'cue-source');
      data.cues.push([name,source.activeSlot,source.pulseSequence]);
    };
    const last=2+Number(automatic);
    function update(s,now){
      if(s.type==='welcome'){
        check(!q.welcome&&s.room===room&&s.mapRevision===revision,'welcome');
        id=s.id;q.welcome=true;return;
      }
      check(s.type==='state'&&s.mapRevision===revision,'state');
      if(!round&&s.phase==='waiting')return;
      round??=s.roundId;
      check(round&&s.roundId===round&&s.phase==='playing'&&s.activeCount===2&&s.heldCount===0&&
        s.players.length===2&&s.roomConfig.world===world&&s.roomConfig.mode==='casual','room');
      const p=s.players.find(v=>(v.id===id)===actor),other=s.players.find(v=>v!==p);
      check(s.players.every(v=>!v.isBot&&v.hp===100&&v.armor===50)&&other.pulseSequence===0,'damage');
      data.team??=p.team;
      check(p.team===data.team&&other.team!==p.team,'roster');
      const ms=s.inputTimeMs,m=p.longAmmo,n=p.pulseSequence;
      if(p.activeSlot===slot)check(m.capacity===cap&&m.reloadDurationMs===duration&&m.cadenceMs===cadence&&
        m.automatic===automatic&&!m.emptySequence&&p.deviceKey===key,'profile');
      if(n){
        const use=p.lastLongUse;
        check(use?.slot===slot&&use.weaponId===key&&use.outcome==='miss'&&use.sourceId===p.id&&
          use.pulseSequence===n,'receipt');
      }
      audio.update(s,id);
      feedback.update(s,id,audio,now);
      while(data.traces.length<feedback.shots.length){
        const t=feedback.shots[data.traces.length];
        check(t.slot===slot&&t.sourceId===p.id&&!t.hit,'trace');
        data.traces.push(t.pulseSequence);
      }
      const state=[ms,p.activeSlot,p.equipSequence,n,m?.loaded??null,m?.reserve??null,m?.reloadStartedSequence??null,
        m?.reloadCompletedSequence??null,m?.reloading??false,p.weaponReady,p.sprinting];
      const prior=data.states.at(-1);
      if(!prior||state.some((v,i)=>i>0&&prior[i]!==v))data.states.push(state);
      data.end=ms;
      if(!actor)return;
      function send(type,label,extra={}){
        const cmd={type,sequence:++sequence,seenSpawn:p.spawnSequence};
        if(type==='input'||type==='pulse')cmd.seenTimeMs=ms;
        if(type==='pulse'||type==='reload')Object.assign(cmd,{seenSlot:p.activeSlot,seenEquip:p.equipSequence});
        Object.assign(cmd,extra);
        if(label)data.commands.push([label,ms,n,cmd.seenEquip??null]);
        socket.send(JSON.stringify(cmd));
      }
      function move(sprint,label){
        lastMove=ms;
        send('input',label,{sprint,forward:sprint ? .5 : 0,strafe:0,yaw:heading});
      }
      function press(held,label){
        check(!m.reloading&&trigger.press('space',p,now),'press');
        send('pulse',label);
        if(!held)trigger.release('space');
      }
      if(m?.reloading||!m?.loaded)trigger.release();
      switch(q.stage){
        case 'join':
          heading=Math.atan2(p.z-other.z,other.x-p.x);
          move(false,'aim');send('equip','arm',{slot});q.stage='arm';break;
        case 'arm':
          if(p.activeSlot!==slot||!p.weaponReady||Math.cos(p.yaw-heading)<.99999)break;
          press(false,'tap');q.stage='tap';break;
        case 'tap':
          if(n!==1||!p.weaponReady)break;
          move(true,'sprint');send('reload','load');
          // The normal client suppresses this press. Deliberately send it on the
          // wire to prove the server blocks a ready firearm during the transfer.
          send('pulse','blocked');q.stage='loading';break;
        case 'loading':
          check(n===1,'pulse-during-transfer');
          if(!m.reloadCompletedSequence){
            if(ms-lastMove>=105)move(true);
            break;
          }
          check(p.sprinting&&p.weaponReady&&!m.reloading,'missed-window');
          move(false,'stop');press(true,'held');q.stage='held';break;
        case 'held':
          if(n===last&&p.weaponReady){
            check(!p.sprinting,'stuck-sprint');
            if(!automatic)check(!trigger.repeat(p,now,true),'semi-repeat');
            trigger.release();send('reload','interrupt');q.stage='interrupt';break;
          }
          if(trigger.repeat(p,now,true)){
            check(automatic&&n===2&&step++===0,'extra-repeat');
            send('pulse','repeat');
          }
          break;
        case 'interrupt':
          if(!m.reloading)break;
          check(n===last&&m.reloadStartedSequence===2,'interrupt-start');
          visit=p.equipSequence;canceledAt=ms;
          send('equip','away',{slot:35});q.stage='away';break;
        case 'away':
          if(p.activeSlot!==35)break;
          send('equip','back',{slot});
          // Same slot, old visit. This command must not consume ammunition.
          send('pulse','stale',{seenSlot:slot,seenEquip:visit});q.stage='back';break;
        case 'back':
          if(p.activeSlot!==slot)break;
          check(p.equipSequence===visit+2&&p.weaponReady&&!m.reloading&&n===last,'rejoin');
          press(false,'tapAfterCancel');q.stage='final';break;
        case 'final':
          check(n<=last+1&&m.reloadCompletedSequence===1,'phantom');
          if(n===last+1&&p.weaponReady&&ms>=canceledAt+duration+100)q.done=true;
      }
    }
    socket.addEventListener('message',e=>{
      const arrival=performance.now(),order=++serial;
      setTimeout(()=>{
        if(q.error||q.done)return;
        const now=performance.now();
        data.lag.push(Math.round(now-arrival));
        try{
          check(e.isTrusted&&order===++delivered,'order');
          update(JSON.parse(e.data),now);
        }catch(err){fail(/^[a-z-]+$/.test(err.message)?err.message:'client')}
      },delay);
    });
    socket.onerror=()=>fail('socket');
    socket.onclose=()=>{if(!q.done)fail('closed')};
  };
}"""


def capture(game, receipt, slots=tuple(PROFILES), lanes=3):
    from playwright.sync_api import sync_playwright
    from frontline_load_check import register

    inventory = {line[66:]:line[:64] for line in (game/'SHA256SUMS').read_text('utf8').splitlines()}
    inventory['SHA256SUMS'] = receipt['inventorySha256']
    assert package.hashes(game) == inventory and inventory[package.DLL] == receipt['serverSha256']
    report = {k:receipt[k] for k in ('commit','sha256','inventorySha256','serverSha256')}
    report.update(world=WORLD, worldRevision=receipt['worlds'][WORLD], delayMs=DELAY, loopbackOnly=True,
                  fields=FIELDS, rows=[])
    with TemporaryDirectory() as tmp, sync_playwright() as pw:
        root = Path(tmp)
        with package.local_game(root, game, package.environment(root)) as server, pw.chromium.launch(
                channel='chrome', args=['--mute-audio','--disable-background-networking',
                    '--disable-background-timer-throttling','--disable-renderer-backgrounding']) as browser:
            url = 'http://127.0.0.1:'+str(server.port)
            report['chrome'] = browser.version
            pairs = []
            for _ in range(min(lanes,len(slots))):
                pair = [browser.new_page() for _ in range(2)]
                for page in pair:
                    register(page,url)
                    page.goto(url+'/health')
                    page.evaluate(ROUTE)
                pairs.append(pair)
            for start in range(0,len(slots),lanes):
                jobs = []
                for slot, pair in zip(slots[start:start+lanes],pairs):
                    key,cap,duration,cadence = PROFILES[slot]
                    actor,observer = pair if slot%2 else pair[::-1]
                    for page in pair:
                        page.evaluate('o=>play(o)',dict(slot=slot,key=key,cap=cap,duration=duration,cadence=cadence,
                            automatic=slot in AUTOMATIC,actor=page==actor,room='WINDOW-'+str(slot),world=WORLD,
                            revision=report['worldRevision'],delay=DELAY))
                        page.wait_for_function('probe.welcome||probe.error',timeout=5000)
                    jobs.append((slot,actor,observer))
                for slot,actor,observer in jobs:
                    try:
                        actor.wait_for_function('probe.done||probe.error',timeout=14000)
                        observer.wait_for_function('ms=>probe.error||probe.data.end>=ms',
                            arg=actor.evaluate('probe.data.end'), timeout=3000)
                    except Exception:
                        for page in (actor,observer):
                            print(slot,page.evaluate('()=>[probe.stage,probe.error,probe.data.states.slice(-3)]'),flush=True)
                        raise
                    row = dict(slot=slot)
                    for name,page in [('actor',actor),('observer',observer)]:
                        result = page.evaluate('()=>{probe.done=true;return [probe.error,probe.stage,probe.data]}')
                        error,stage,row[name] = result
                        assert not error,(slot,name,error,stage,row[name]['states'][-3:])
                    for page in (actor,observer):
                        page.evaluate("()=>probe.socket.close(1000,'Leave')")
                    report['rows'].append(row)
                    print(slot,'complete',row['actor']['team'],flush=True)
    assert package.hashes(game) == inventory
    return report


def expected_states(slot):
    """Expected state changes, independent of the packaged client and server."""
    _,cap,_,_ = PROFILES[slot]
    equip = int(slot != 19)
    shots = 2 + int(slot in AUTOMATIC)
    yield 'join', [19,0,0,12,24,0,0,False,True,False]
    if equip:
        yield 'armed', [slot,equip,0,cap,2*cap,0,0,False,True,False]
    for ready in (False,True):
        yield 'seedReady' if ready else 'seed', [slot,equip,1,cap-1,2*cap,0,0,False,ready,False]
    yield 'begin', [slot,equip,1,cap-1,2*cap,1,0,True,True,True]
    reserve = 2*cap-1
    yield 'filled', [slot,equip,1,cap,reserve,1,1,False,True,True]
    for n in range(2,shots+1):
        for ready in (False,True):
            yield ('ready' if ready else 'fired')+str(n), [slot,equip,n,cap+1-n,reserve,1,1,False,ready,False]
    held = cap+1-shots
    yield 'second', [slot,equip,shots,held,reserve,2,1,True,True,False]
    yield 'away', [35,equip+1,shots,None,None,None,None,False,True,False]
    yield 'back', [slot,equip+2,shots,held,reserve,2,1,False,True,False]
    for ready in (False,True):
        yield 'ready' if ready else 'tap', [slot,equip+2,shots+1,held-1,reserve,2,1,False,ready,False]


def verify_row(row):
    slot = row['slot']
    _,cap,duration,cadence = PROFILES[slot]
    actor, observer = row['actor'],row['observer']
    automatic = slot in AUTOMATIC
    shots = 2+int(automatic)
    equip = int(slot!=19)
    assert actor['team'] == observer['team'] == ('cyan' if slot%2 else 'amber')
    assert actor['states'] == observer['states'] and not observer['commands']
    cues = [['swap',slot,0]] if equip else []
    cues += [['pulse',slot,1],['long-reload-complete',slot,1],['pulse',slot,2]]
    if automatic:
        cues.append(['pulse',slot,3])
    cues += [['swap',35,shots],['swap',slot,shots],['pulse',slot,shots+1]]
    for client in (actor,observer):
        assert client['cues'] == cues and client['traces'] == list(range(1,shots+2))
        assert len(client['lag']) >= len(client['states'])+1
        assert all(type(lag) is int and DELAY-2 <= lag < 650 for lag in client['lag'])
    stamps = {}
    states = iter(actor['states'])
    prior = None
    for tag,expected in expected_states(slot):
        record = next(states,None)
        assert record is not None,(slot,tag)
        # Periodic movement can be broadcast between the two consecutive
        # input and action messages. Only sprint may change in that frame.
        if tag in ('begin','fired2') and record[1:] == [*prior[1:-1],not prior[-1]]:
            assert record[0] >= prior[0]
            prior,record = record,next(states,None)
            assert record is not None,(slot,tag)
        stamp = record[0]
        assert type(stamp) is int and stamp >= (prior[0] if prior else 0)
        assert record[1:] == expected,(slot,tag)
        if record[1] == slot:
            assert sum(record[3:6]) == 3*cap
        stamps[tag] = stamp
        prior = record
    assert next(states,None) is None
    t = stamps
    assert t['filled']-t['begin'] >= duration-2
    assert t['back']-t['second'] < duration
    assert observer['end'] >= actor['end'] >= max(t['ready'], t['second']+duration+100)
    assert t['seedReady']-t['seed'] >= cadence-2
    for n in range(2,shots+1):
        assert t['ready'+str(n)]-t['fired'+str(n)] >= cadence-2
    assert t['ready']-t['tap'] >= cadence-2

    # The first accepted press uses the *first* delayed receipt for the
    # new magazine. The stale pulse is sent on the old equip sequence.
    start = t['join']
    tap = actor['commands'][2][1]
    assert t.get('armed',start) <= tap < t['seed']
    commands = [['aim',start,0,None],['arm',start,0,None],['tap',tap,0,equip],
                ['sprint',t['seedReady'],1,None],['load',t['seedReady'],1,equip],
                ['blocked',t['seedReady'],1,equip],['stop',t['filled'],1,None],
                ['held',t['filled'],1,equip]]
    if automatic:
        commands.append(['repeat',t['ready2'],2,equip])
    commands += [['interrupt',t['ready'+str(shots)],shots,equip],['away',t['second'],shots,None],
                 ['back',t['away'],shots,None],['stale',t['away'],shots,equip],
                 ['tapAfterCancel',t['back'],shots,equip+2]]
    assert actor['commands'] == commands
    after_fill, after_cancel = t['fired2']-t['filled'],t['tap']-t['back']
    for elapsed in (t['seed']-tap, t['begin']-t['seedReady'], after_fill,
                    t['away']-t['second'], t['back']-t['away'], after_cancel):
        assert DELAY-3 <= elapsed <= 650,(slot,elapsed)
    if automatic:
        assert DELAY-3 <= t['fired3']-t['ready2'] <= 650
    return after_fill, after_cancel


def verify(report, folder=None):
    """Offline evidence check. All observations are inline; there are no media dependencies."""
    if not __debug__:
        raise AssertionError('Enable assertions')
    assert re.fullmatch('[0-9a-f]{40}',report['commit']) and report['chrome']
    for key in ('sha256','serverSha256','inventorySha256','worldRevision'):
        assert re.fullmatch('[0-9a-f]{64}',report[key])
    assert report['world'] == WORLD and report['loopbackOnly'] is True
    assert report['delayMs'] == DELAY and report['fields'] == FIELDS
    rows = report['rows']
    assert [row['slot'] for row in rows] == list(PROFILES)
    assert not re.search(r'https?://|wss?://|@|returnProof|profileId|127[.]0[.]0[.]1|password|localhost|cookie|token',
                         json.dumps(report), re.I)
    filled,canceled = zip(*(verify_row(row) for row in rows))
    clients = [r[role] for r in rows for role in ('actor','observer')]
    delays = [lag for client in clients for lag in client['lag']]
    assert median(delays) <= DELAY+50
    def stats(values):
        return [min(values),median(values),max(values)]
    return dict(rooms=len(rows),clients=len(clients),frames=len(delays),
                shots=sum(len(row['actor']['traces']) for row in rows),
                cueRequests=sum(len(client['cues']) for client in clients),
                heldRepeats=len(AUTOMATIC),blockedOnReload=len(rows),staleEquip=len(rows),
                delayMs=stats(delays),afterFillMs=stats(filled),afterCancelMs=stats(canceled))


def compare(before, after):
    """Check both timing runs independently, then compare the actions and cue requests."""
    a,b = verify(before),verify(after)
    assert before['worldRevision'] == after['worldRevision']
    for old,new in zip(before['rows'],after['rows'],strict=True):
        for peer in ('actor','observer'):
            for field in ('team','cues','traces'):
                assert old[peer][field] == new[peer][field]
            def actions(row):
                return [(name,n,equip) for name,_,n,equip in row[peer]['commands']]
            assert actions(old) == actions(new)
    return dict(before=a, after=b)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('game', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('--receipt', type=Path, required=True)
    parser.add_argument('--offline', action='store_true')
    args = parser.parse_args()
    if not __debug__ or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Use assertions and a separate output directory.')
    receipt = json.loads(args.receipt.read_bytes())
    summary = args.out/'summary.json'
    if args.offline:
        data = json.loads(summary.read_bytes())
    else:
        args.out.mkdir(parents=True, exist_ok=False)
        try:
            data = capture(args.game.resolve(), receipt)
        except Exception as exc:
            # Avoid printing any browser history, registration data or session handles.
            import traceback
            lines = [f.lineno for f in traceback.extract_tb(exc.__traceback__) if f.filename == __file__]
            raise RuntimeError(f'Local protocol test failed at {lines} ({type(exc).__name__})') from None
    for field in ('commit','sha256','inventorySha256','serverSha256'):
        assert receipt[field] == data[field]
    assert receipt['worlds'][WORLD] == data['worldRevision']
    totals = verify(data,args.out)
    if not args.offline:
        summary.write_bytes((json.dumps(data,separators=(',',':'))+'\n').encode())
    print('Delayed room checks passed',totals)
