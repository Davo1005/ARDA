"""Pause live movement snapshots, with and without frame callbacks, on both human teams."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
import json
import math
from pathlib import Path
from secrets import token_hex
from tempfile import TemporaryDirectory

from lastseat_browser import DEFAULT, SETTINGS
from verify_web_package import environment, hashes, local_game

# Queue unchanged WebSocket payloads for the actor. The other client, room
# scheduler and server clock continue normally throughout the gap.
TRACK="""()=>{
 const raf=window.requestAnimationFrame.bind(window),frames=[],inbox=[];
 let active=false,hold=false,freeze=false,team,socket,last=0,origin=0;
 const log={commands:[],events:[],wire:[],cues:[],frames:0};
 const pictures={};
 const t=()=>Math.round(performance.now()-origin);
 const q=window.drive={log};
 window.requestAnimationFrame=cb=>raf(stamp=>{
   if(freeze)frames.push(cb);
   else {if(hold)log.frames++;cb(stamp)}
 });
 q.end=()=>{active=false};
 q.arm=who=>{team=who;active=true;origin=performance.now()};
 q.pause=stopFrames=>{
   hold=true;freeze=stopFrames;
   log.begin=t();log.lastMs=last;
 };
 q.resume=()=>{
   log.end=t();log.framesHeld=frames.length;log.buffered=inbox.length;
   log.hint=document.getElementById('control-hint').textContent.startsWith('Connection delayed');
   hold=false;
   while(inbox.length)socket.dispatchEvent(new MessageEvent('message',{data:inbox.shift()}));
   freeze=false;
   while(frames.length)raf(frames.shift());
 };
 q.capture=key=>{
   const c=document.getElementById('arena-view'),snap=document.createElement('canvas');
   snap.width=c.width;snap.height=c.height;
   snap.getContext('2d').drawImage(c,0,0);
   pictures[key]=snap;
 };
 q.picture=key=>pictures[key].toDataURL('image/webp',.87).split(',')[1];
 addEventListener('prism:audio-cue',({detail:d})=>{
   if(active&&['pulse','long-reload-complete'].includes(d.cue))log.cues.push(d.cue);
 });
 for(const kind of ['keydown','keyup','pointerdown','pointermove','pointerup','pointercancel']){
   addEventListener(kind,e=>{
     if(!active||!e.isTrusted)return;
     if(e.code)log.events.push([t(),kind,e.code,e.repeat]);
     else if(e.pointerType==='touch')log.events.push([t(),kind,e.target.closest('button,#touch-stick')?.id||'none']);
   },true);
 }
 window.WebSocket=class extends WebSocket{
   constructor(...a){
     super(...a);socket=this;
     this.addEventListener('message',e=>{
       if(!e.isTrusted)return;
       const s=JSON.parse(e.data);
       if(s.type!=='state')return;
       last=s.inputTimeMs;
       if(!active)return;
       const p=s.players.find(x=>x.team===team);
       if(!p||s.phase!=='playing'||s.activeCount!==2||s.heldCount||p.isBot)throw Error('round changed');
       const pose=[p.sprinting,p.crouching,p.activeSlot,p.pulseSequence,p.spawnSequence];
       if(String(log.wire.at(-1)?.slice(2))!==String(pose))
         log.wire.push([t(),s.inputTimeMs,...pose]);
       if(hold){inbox.push(e.data);e.stopImmediatePropagation()}
     },true);
   }
   send(raw){
     const c=JSON.parse(raw);
     if(active&&c.type==='input'){
       log.commands.push([t(),c.seenTimeMs,c.forward,c.strafe,c.crouch,c.sprint,hold]);
     }
     if(active&&['pulse','jump','equip','reload'].includes(c.type))throw Error('unexpected input');
     return super.send(raw);
   }
 };
}"""


class ObservedBrowser:
    def __init__(self,browser):
        self.browser=browser

    def new_page(self,**options):
        p=self.browser.new_page(**options)
        p.add_init_script(f'({TRACK})()')
        return p


def position(p,who):
    return p.evaluate('who=>[qa[who].x,qa[who].z]',who)


def trial(browser,url,side,mode,out):
    from deckview_rotate import PAIR, join, wait
    from quickdraw_rejoin import SEAT
    from shoulder_room import focus
    from sidestep_motion import Fingers,neutral,point
    errors=[]
    room='GR-'+token_hex(4)
    tabs=[join(ObservedBrowser(browser),url,room,name,errors,(568,320)) for name in ('Cloud','Copper')]
    actor,peer=tabs[side],tabs[1-side]
    for p in tabs:
        wait(p,PAIR)
        assert p.evaluate(SETTINGS)==DEFAULT
    focus(actor)
    actor.locator('#round-start').wait_for(state='hidden')
    team=actor.evaluate('qa.me.team')
    knife=mode=='knife'
    crouch=mode=='crouch'
    touch=mode in ('stick','crouch')
    slot=35 if knife else 19
    if knife:
        actor.keyboard.press('k')
    for p,name in [(actor,'me'),(peer,'peer')]:
        p.wait_for_function('''([who,slot])=>qa[who].activeSlot===slot&&qa[who].weaponReady''',
                            arg=[name,slot])
    seats=[p.evaluate(SEAT) for p in tabs]
    for p in tabs:
        p.evaluate('drive.arm',team)
    finger=Fingers(actor) if touch else None

    # Travel across the open spawn lane. Continue in the same direction after
    # recovery so a collision cannot masquerade as the movement timeout.
    def press():
        if touch:
            if crouch:
                finger.tap('touch-crouch')
            x,y,r=point(actor,'touch-stick')
            finger.event('Start',1,x,y)
            finger.event('Move',1,round(x+r*(.53 if crouch else .98)),y)
        else:
            actor.keyboard.down('Shift')
            actor.keyboard.down('d')

    def moving(start):
        for p,who in [(actor,'me'),(peer,'peer')]:
            p.wait_for_function("""([who,[x,z],low])=>{
              const player=qa[who];
              return player.crouching===low&&player.sprinting===!low&&
                     Math.hypot(player.x-x,player.z-z)>.10;
            }""",arg=[who,start,crouch],polling=10,timeout=3500)

    def release():
        if touch:
            finger.event('Cancel')
            if actor.locator('#touch-crouch').get_attribute('aria-pressed')=='true':
                finger.tap('touch-crouch')
        else:
            actor.keyboard.up('d')
            actor.keyboard.up('Shift')

    origin=position(actor,'me')
    press()
    moving(origin)
    actor.evaluate("drive.capture('moving')")
    actor.evaluate('drive.pause',knife)
    actor.wait_for_timeout(1050)
    assert peer.evaluate('!qa.peer.sprinting&&!qa.peer.crouching')
    actor.evaluate('drive.resume()')
    stop=neutral(actor,peer,held=True)['position']
    actor.evaluate("drive.capture('stopped')")
    assert actor.locator('#touch-crouch').get_attribute('aria-pressed')=='false'
    assert not actor.locator('#control-hint').inner_text().startswith('Connection delayed')
    # A key repeat or the same finger crossing the pad must not re-arm motion.
    if touch:
        x,y,r=point(actor,'touch-stick')
        finger.event('Move',1,round(x-r*.90),y)
    else:
        actor.keyboard.down('d')
    # Chrome can queue a pointermove until the next frame. Count the hold
    # from delivery of the trusted event, as the offline verifier does.
    actor.wait_for_function("""touch=>drive.log.events.some(([at,kind,key,repeat])=>
        at>drive.log.end && (touch ? kind==='pointermove' && key==='touch-stick'
                                  : kind==='keydown' && key==='KeyD' && repeat))""",
        arg=touch,polling=10,timeout=3500)
    actor.wait_for_timeout(350)
    assert stop==position(actor,'me')==position(peer,'peer')
    release()
    actor.wait_for_timeout(180)
    assert stop==position(actor,'me')==position(peer,'peer')
    again=actor.evaluate('drive.log.commands.length')
    press()
    moving(stop)
    actor.evaluate("drive.capture('fresh')")
    release()
    final=neutral(actor,peer)['position']
    if finger:
        finger.channel.detach()
    assert (stop[0]-origin[0])*(final[0]-stop[0])>0
    assert seats==[p.evaluate(SEAT) for p in tabs]
    assert actor.evaluate("document.activeElement.id==='arena-view'")
    logs=[p.evaluate('drive.log') for p in (actor,peer)]
    images={}
    for tag in ('moving','stopped','fresh'):
        path=out/f'{team}-{mode}-{tag}.webp'
        data=b64decode(actor.evaluate('drive.picture',tag))
        path.write_bytes(data)
        images[path.name]=sha256(data).hexdigest()
    for p in tabs:
        assert p.evaluate(SETTINGS)==DEFAULT
        p.evaluate('drive.end()')
    assert not errors
    print(team,mode,'moving',origin,'stop',stop,'fresh',final,'held',logs[0]['framesHeld'],flush=True)
    for p in tabs:
        p.context.close()
    return dict(team=team,mode=mode,slot=slot,origin=origin,stop=stop,final=final,
                again=again,actor=logs[0],peer=logs[1],images=images,sameSeatRound=True)


def verify(data,folder):
    if not __debug__:
        raise RuntimeError('Enable assertions')
    assert data['sound']==DEFAULT==[65,False,False,False] and data['world']=='harbor'
    rows=data['rows']
    assert [(r['mode'],r['team']) for r in rows]==[
        (mode,team) for mode in ('sprint','knife','stick','crouch') for team in ('cyan','amber')]
    times=[]
    for r in rows:
        mode,team,slot=r['mode'],r['team'],r['slot']
        a,p=r['actor'],r['peer']
        frozen=mode=='knife'
        low=mode=='crouch'
        assert slot==(35 if frozen else 19) and r['sameSeatRound']
        assert not a['cues'] and not p['cues'] and not p['commands']
        assert a['end']-a['begin']>=1000 and a['buffered']>=12
        assert a['hint'] is (not frozen)
        if frozen:
            assert a['frames']==0 and a['framesHeld']>0
        else:
            assert a['frames']>0 and a['framesHeld']==0
        # Initial neutral state can arrive before arming the second tab.
        def transitions(log):
            states=log['wire']
            if states[0][2:4]==[False,False]:
                states=states[1:]
            assert [s[2:4] for s in states]==[[not low,low],[False,False]]*2
            assert all(s[4:]==[slot,0,states[0][6]] for s in states)
            assert all(x[1]<y[1] for x,y in zip(states,states[1:]))
            return states
        motion=transitions(a)
        remote=transitions(p)
        assert all(s[2:]==t[2:] and abs(s[1]-t[1])<=100 for s,t in zip(motion,remote))
        assert motion[0][0]<=a['begin']<motion[1][0]<a['end']<motion[2][0]
        # The first zero input must persist through release, including a key
        # repeat or a new move from the finger that started the first run.
        prev=a['commands'][:r['again']]
        fresh=a['commands'][r['again']:]
        def quiet(c):
            return c[2:6]==[0,0,False,False]
        reset=next((i for i,c in enumerate(prev) if quiet(c)),None)
        assert reset is not None and reset>0
        assert all(quiet(c) for c in prev[reset:]) and quiet(fresh[-1])
        for batch in (prev[:reset],fresh):
            assert any(c[3]>0 and c[4:6]==[low,not low] for c in batch)
            assert all(abs(c[2])<=.03 and c[3]>=0 for c in batch)
        assert prev[reset][1]==a['lastMs']<fresh[0][1]
        assert fresh[0][0]>a['end']+500 and not any(c[6] for c in fresh)
        if frozen:
            assert not any(c[6] for c in prev)
            assert motion[1][0]<a['end']<=prev[reset][0]
            assert 650<=motion[1][1]-prev[reset-1][1]<=800
        else:
            assert prev[reset][6] and a['begin']<prev[reset][0]<a['end']
            assert 400<=prev[reset][0]-a['begin']<=650
        events=a['events']
        touch=mode in ('stick','crouch')
        if touch:
            events=[e for e in events if e[2]=='touch-stick']
            assert [e[1] for e in events]==['pointerdown','pointermove','pointermove','pointercancel',
                                             'pointerdown','pointermove','pointercancel']
        else:
            events=[e for e in events if e[2]=='KeyD']
            assert [(e[1],e[3]) for e in events]==[('keydown',False),('keydown',True),('keyup',False),
                                                    ('keydown',False),('keyup',False)]
        stale=2 if touch else 1
        assert a['end']<events[stale][0]<events[stale+1][0]<fresh[0][0]
        held_ms=events[stale+1][0]-events[stale][0]
        assert held_ms>=340, (team,mode,'stale input held for',held_ms,'ms')
        x,y,z=(r[k] for k in ('origin','stop','final'))
        assert math.dist(x,y)>.1 and math.dist(y,z)>.1 and (y[0]-x[0])*(z[0]-y[0])>0
        assert set(r['images'])=={f'{team}-{mode}-{key}.webp' for key in ('moving','stopped','fresh')}
        for name,digest in r['images'].items():
            image=(folder/name).read_bytes()
            assert image[8:12]==b'WEBP' and sha256(image).hexdigest()==digest
        times.append(a['end']-a['begin'])
    return times


def run(game,receipt,out):
    from playwright.sync_api import sync_playwright
    manifest=game/'SHA256SUMS'
    assert sha256((game/'PrismYard.Server.dll').read_bytes()).hexdigest()==receipt['serverSha256']
    assert hashes(game)==dict({s[66:]:s[:64] for s in manifest.read_text('utf8').splitlines()},
                              SHA256SUMS=receipt['inventorySha256'])
    out.mkdir(parents=True,exist_ok=False)
    with TemporaryDirectory() as tmp,sync_playwright() as pw:
        work=Path(tmp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(
                channel='chrome',args=['--mute-audio']) as browser:
            url=f'http://127.0.0.1:{server.port}'
            rows=[trial(browser,url,i,mode,out) for mode in ('sprint','knife','stick','crouch') for i in (0,1)]
            return dict(commit=receipt['commit'],archiveSha256=receipt['sha256'],
                        serverSha256=receipt['serverSha256'],chrome=browser.version,sound=DEFAULT,
                        world='harbor',revision=receipt['worlds']['harbor'],rows=rows)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for name in ('game','receipt','out'):
        parser.add_argument(name,type=Path)
    args=parser.parse_args()
    if not __debug__ or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Use an unused directory outside the game with assertions enabled.')
    result=run(args.game.resolve(),json.loads(args.receipt.read_bytes()),args.out.resolve())
    print(verify(result,args.out))
    (args.out/'summary.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
