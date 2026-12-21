"""Rotate, aim, fire and release real touch inputs in a two-seat Harbor match."""
from argparse import ArgumentParser
from base64 import b64decode, b64encode
import json
from pathlib import Path
import re
from secrets import token_hex
from tempfile import TemporaryDirectory
from playwright.sync_api import expect, sync_playwright

from carryover_scope import OBSERVE
from deckview_rotate import PAIR, SEAT, WORLD, digest, join, rotate, wait
from eyepiece_touch import PORTRAIT, LANDSCAPE, angular
from lastseat_browser import DEFAULT, SETTINGS
from verify_web_package import environment, local_game, require

# Only observe native input. Use the server snapshots and renderer already
# observed by the other live room checks to verify its effects.
INPUT="""()=>{
  qa.edges=[];
  for(const type of ['pointerdown','pointerup','pointercancel'])addEventListener(type,e=>{
    if(e.pointerType!=='touch')return;
    if(!e.isTrusted)throw Error('native touches required');
    const control=e.target.closest('#touch-stick,#touch-crouch,#touch-jump,#arena-view,#use-device,#touch-scope');
    if(control)qa.edges.push([type,control.id,e.isPrimary,qa.pressed.size]);
  },true);
}"""

STATUS="""()=>{
  const ids=['arena-view','touch-stick','touch-crouch','touch-jump','touch-scope','use-device',
             'reload-device','loadout-toggle','leave','team-beacon'];
  const boxes={},blocked=[],outside=[];
  for(const id of ids){
    const e=document.getElementById(id);
    if(!e?.checkVisibility())continue;
    const b=e.getBoundingClientRect();
    boxes[id]=[b.left,b.top,b.width,b.height].map(Math.round);
    if(b.top<-.5||b.left<-.5||b.right>innerWidth+.5||b.bottom>innerHeight+.5)outside.push(id);
    if(!e.contains(document.elementFromPoint(b.x+b.width/2,b.y+b.height/2)))blocked.push(id);
  }
  const scope=document.querySelector('#stage').hasAttribute('data-scoped');
  const arena=document.getElementById('arena-view').getBoundingClientRect();
  const [w,h]=optic.last.size;
  const x=arena.x+arena.width/2,y=arena.y+arena.height/2;
  const controls=['#touch-stick','#touch-crouch','#touch-jump'];
  const others=['.loadout-summary','.loadout-vitals','.player-tag','#pulse-status','.scoreboard'];
  const overlap=[],clearance={};
  for(const key of [...controls,...others]){
    const e=document.querySelector(key);
    if(!e?.checkVisibility())continue;
    const b=e.getBoundingClientRect();
    if(scope){
      const dx=Math.max(0,b.left-x,x-b.right)*w/arena.width;
      const dy=Math.max(0,b.top-y,y-b.bottom)*h/arena.height;
      clearance[key]=+(Math.hypot(dx,dy)-Math.min(w,h)*.47).toFixed(2);
    }
    if(!controls.includes(key))continue;
    for(const name of others){
      const target=document.querySelector(name);
      if(!target?.checkVisibility())continue;
      const t=target.getBoundingClientRect();
      const dx=Math.min(t.right,b.right)-Math.max(t.left,b.left);
      const dy=Math.min(t.bottom,b.bottom)-Math.max(t.top,b.top);
      if(dx>.5&&dy>.5)overlap.push([key,name,Math.round(dx),Math.round(dy)]);
    }
  }
  const p=qa.me;
  return {team:p.team,slot:p.activeSlot,viewport:[innerWidth,innerHeight],boxes,blocked,outside,
    x:p.x,y:p.y,z:p.z,yaw:p.yaw,grounded:p.grounded,landing:p.landingSequence,
    scope,overlap,clearance,
    sprint:p.sprinting,crouch:p.crouching,ammo:qa.ammo(p),scroll:scrollY,
    pressed:qa.pressed.size,released:!document.getElementById('released').hidden};
}"""


def point(page,key):
    result=page.evaluate("""id=>{
      const e=document.getElementById(id),b=e.getBoundingClientRect();
      const x=Math.round(b.left+b.width/2),y=Math.round(b.top+b.height/2);
      return e.contains(document.elementFromPoint(x,y))?[x,y,b.width/2]:null;
    }""",key)
    assert result,key+' tap obstructed'
    return result


class Fingers:
    """Chrome accepts an explicit changed touch for an individual finger up."""
    def __init__(self,page):
        self.page=page
        self.channel=page.context.new_cdp_session(page)

    def event(self,kind,finger=None,x=None,y=None):
        points=[] if finger is None else [dict(id=finger,x=x,y=y)]
        self.channel.send('Input.dispatchTouchEvent',dict(type='touch'+kind,touchPoints=points))

    def stick(self,extent):
        x,y,r=point(self.page,'touch-stick')
        self.event('Start',1,x,y)
        self.event('Move',1,x,round(y-r*extent))

    def tap(self,id):
        x,y,_=point(self.page,id)
        self.event('Start',3,x,y)
        self.event('End',3,x,y)

    def turn(self,peer,scoped,held):
        page=self.page
        x,y,_=point(page,'arena-view')
        start=page.evaluate('optic.last.yaw')
        scroll=page.evaluate('scrollY')
        for n in range(5):
            self.event('Start' if not n else 'Move',2,x-24+12*n,y)
        self.event('End',2,x+24,y)
        page.wait_for_function('old=>Math.abs(optic.last.yaw-old)>.01',arg=start,timeout=1800)
        page.wait_for_timeout(115)
        yaw=page.evaluate('optic.last.yaw')
        peer.wait_for_function("""angle=>{
          const d=qa.peer.yaw-angle;
          return Math.abs(Math.atan2(Math.sin(d),Math.cos(d)))<.002;
        }""",arg=yaw,timeout=1800)
        delta=angular(yaw-start)
        remote=angular(peer.evaluate('qa.peer.yaw')-yaw)
        assert page.evaluate('qa.pressed.size')==int(held)
        assert page.evaluate('scrollY')==scroll
        assert page.evaluate('!!document.querySelector("#stage[data-scoped]")')==scoped
        assert abs(delta-48/page.evaluate('optic.last.focal'))<.002
        return dict(dx=48,yaw=round(delta,6),peerError=round(abs(remote),6))


def neutral(actor,peer,held=False):
    wait(actor,'!qa.me.crouching&&!qa.me.sprinting')
    wait(peer,'!qa.peer.crouching&&!qa.peer.sprinting')
    # Recoil and deceleration can continue for several ticks. Require an
    # exact plateau and the same final server coordinates on both clients.
    where=actor.evaluate('[qa.me.x,qa.me.z]')
    for i in range(10):
        actor.wait_for_timeout(165)
        after=actor.evaluate('[qa.me.x,qa.me.z]')
        if after==where==peer.evaluate('[qa.peer.x,qa.peer.z]'):
            assert held or actor.evaluate('!qa.pressed.size')
            return dict(position=after,stableBySample=i+1)
        where=after
    raise AssertionError('Player did not stop on both clients')


def exercise(browser,url,out,record,reference,side,start):
    errors=[]
    code='SD-'+token_hex(4)
    pages=[join(browser,url,code,alias,errors,start) for alias in ('Cloud','Copper')]
    actor,peer=pages[side],pages[1-side]
    actor.bring_to_front()
    for p in pages:
        wait(p,PAIR+'&&qa.me.weaponReady')
        assert p.evaluate('qa.first.revision')==record['worlds'][WORLD]
    actor.evaluate(OBSERVE)
    actor.evaluate(INPUT)
    seat,opponent=actor.evaluate(SEAT),peer.evaluate(SEAT)
    label=seat[3]+'-'+str(start[0])
    hand=Fingers(actor)
    photos={}
    states={}
    stops={}
    turns={}

    def sample(name,photo=True):
        state=actor.evaluate(STATUS)
        states[name]=state
        if photo:
            image=out/(label+'-'+name+'.png')
            actor.screenshot(path=image,mask=[actor.locator('#room-display')],mask_color='#303e49')
            photos[image.name]=digest(image)
        print(label,name,'pressed',state['pressed'],'blocked',state['blocked'],
              'outside',state['outside'],'ammo',state['ammo'],flush=True)
        assert not state['outside'] and not state['blocked'] and not state['released']
        assert not state['overlap'],state['overlap']
        if not reference:
            assert all(x>=0 for x in state['clearance'].values()),state['clearance']
        for key in ('touch-stick','touch-crouch','touch-jump'):
            assert (key in state['boxes'])!=reference
        return state

    def advance(sprint):
        x,z=actor.evaluate('[qa.me.x,qa.me.z]')
        hand.stick(.98 if sprint else .5)
        running=str(sprint).lower()
        for p,target in [(actor,'qa.me'),(peer,'qa.peer')]:
            wait(p,f'{target}.sprinting==={running}&&Math.hypot({target}.x-({x}),{target}.z-({z}))>.05',2200)

    actor.wait_for_function('()=>!!optic.last')
    initial=sample('ready')
    assert initial['ammo']==[12,24,0]
    if not reference:
        hand.stick(.1)
        stops['deadZone']=neutral(actor,peer,True)
        assert stops['deadZone']['position']==[initial['x'],initial['z']]
        assert actor.evaluate('qa.pressed.size===1&&!document.querySelector("#touch-stick[data-moving]")')
        hand.event('End')
        hand.tap('touch-jump')
        wait(actor,'!qa.me.grounded')
        wait(peer,'!qa.peer.grounded')
        sample('jump',False)
        wait(actor,'qa.me.grounded')
        wait(peer,'qa.peer.grounded')
        hand.tap('touch-crouch')
        wait(actor,'qa.me.crouching')
        wait(peer,'qa.peer.crouching')
        sample('crouch')
        hand.tap('touch-crouch')
        wait(actor,'!qa.me.crouching')
        wait(peer,'!qa.peer.crouching')
        advance(False)
    turns['rifle']=hand.turn(peer,False,not reference)
    sample('walk')
    hand.tap('use-device')
    wait(actor,'qa.me.pulseSequence===1&&qa.me.longAmmo.loaded===11',2200)
    wait(peer,'qa.peer.pulseSequence===1&&qa.peer.longAmmo.loaded===11')
    if not reference:
        hand.event('End')
    stops['release']=neutral(actor,peer)
    assert actor.evaluate('qa.ammo(qa.me)')==peer.evaluate('qa.ammo(qa.peer)')==[11,24,1]
    sample('fired',False)
    if not reference:
        advance(True)
        sample('sprint')
        hand.event('Cancel')
        stops['cancel']=neutral(actor,peer)
    hand.tap('loadout-toggle')
    expect(actor.locator('#loadout-options')).to_be_visible()
    actor.locator('#loadout-options [data-slot="27"]').tap()
    wait(actor,'qa.me.activeSlot===27&&qa.me.weaponReady')
    wait(peer,'qa.peer.activeSlot===27')
    actor.wait_for_timeout(190)
    hand.tap('touch-scope')
    wait(actor,'optic.last.cross.length===4')
    if not reference:
        hand.stick(-.52)
    turns['scope']=hand.turn(peer,True,not reference)
    assert abs(turns['scope']['yaw']*3-turns['rifle']['yaw'])<.002
    sample('scope')
    if not reference:
        hand.tap('touch-crouch')
        wait(actor,'qa.me.crouching')
        wait(peer,'qa.peer.crouching')
        assert actor.evaluate('qa.pressed.size===1')
    rotate(actor,start[::-1])
    if not reference:
        stops['duringRotation']=neutral(actor,peer,True)
        hand.event('End')
    stops['rotate']=neutral(actor,peer)
    assert sample('rotated')['scope']
    assert actor.evaluate('qa.ammo(qa.me)')==peer.evaluate('qa.ammo(qa.peer)')==[5,10,1]
    assert peer.evaluate('qa.cues')==['pulse']
    assert actor.evaluate(SEAT)==seat and peer.evaluate(SEAT)==opponent
    assert actor.evaluate(SETTINGS)==peer.evaluate(SETTINGS)==DEFAULT
    assert actor.evaluate('qa.welcomes===1') and not errors
    edges=actor.evaluate('qa.edges')
    if not reference:
        assert edges.count(['pointerdown','arena-view',False,2])==2
        assert edges.count(['pointerup','arena-view',False,1])==2
        assert ['pointerdown','use-device',False,2] in edges
        assert ['pointerup','use-device',False,1] in edges
        assert ['pointerup','touch-crouch',False,1] in edges
        assert ['pointercancel','touch-stick',True,0] in edges
    for p in pages:
        p.context.close()
    return dict(label=label,states=states,stops=stops,turns=turns,edges=edges,
                images=photos,shot=1,peerCues=['pulse'],sameSeat=True,sameRound=True)


SHEET="""async ({old,current,images,angles})=>{
  const c=document.createElement('canvas'),g=c.getContext('2d');
  c.width=1790;c.height=1146;
  g.fillStyle='#0c1820';g.fillRect(0,0,c.width,c.height);
  const label=(x,y,value,size,tint='#f5f5eb')=>{
    g.font='600 '+size+'px "Segoe UI",Arial,sans-serif';
    g.fillStyle=tint;g.fillText(value,x,y);
  };
  const cyan='#9fdde8',amber='#ffcb8f';
  label(24,33,'ARDA    /    HARBOR   1v1     •     '+old+'    →    '+current,18,cyan);
  label(24,79,'Moving and aiming with two fingers',38);
  for(const [i,heading] of ['Before    /    Rifle','After    /    Walk and aim','After    /    Sprint'].entries())
    label(24+341*i,122,heading,20,cyan);
  for(const [i,heading] of ['Before    /    3× scope','After    /    Crouch','After    /    Move and aim at 3×'].entries())
    label(24+587*i,751,heading,20,amber);
  label(1085,192,'Turning with a 48 px swipe',29);
  label(1085,245,'View',18,cyan);
  label(1330,245,'1× yaw',18,cyan);label(1537,245,'3× yaw',18,cyan);
  for(const [i,name] of ['320 × 568','568 × 320'].entries()){
    const y=285+i*44;
    label(1085,y,name,21);
    label(1330,y,angles[i][0].toFixed(5)+' rad',21);
    label(1537,y,angles[i][1].toFixed(5)+' rad',21);
  }
  label(1085,409,'Four live matches, both teams',27);
  label(1085,455,'One finger controlled movement while the other aimed,',20);
  label(1085,487,'fired once and toggled crouch. Each opponent saw one shot.',20);
  label(1085,550,'Releasing or cancelling the drag stopped movement.',20);
  label(1085,582,'Rotating the screen cleared crouch and movement',20);
  label(1085,614,'while the 3× scope stayed open.',20);
  for(const {x,y,image} of images){
    const img=new Image();
    img.src='data:image/png;base64,'+image;await img.decode();
    g.drawImage(img,x,y);
  }
  label(24,1124,'Chrome touch emulation. Room codes are masked. The top row shows Cyan in portrait and the bottom row shows Amber in landscape.',18,'#becfd8');
  return c.toDataURL('image/webp',.95).split(',')[1];
}"""


def compare(browser,baseline,out,report):
    old=json.loads((baseline/'summary.json').read_bytes())
    assert old['reference'] and old['world']==report['world'] and not report['reference']
    images=[]
    angles=[]
    for i,(name,steps) in enumerate([('cyan-320',('ready','walk','sprint')),
                                     ('amber-568',('scope','crouch','scope'))]):
        before=next(r for r in old['rows'] if r['label']==name)
        after=next(r for r in report['rows'] if r['label']==name)
        angles.append([after['turns'][v]['yaw'] for v in ('rifle','scope')])
        for j,mode in enumerate(steps):
            src,row=(out,after) if j else (baseline,before)
            file=src/f'{name}-{mode}.png'
            assert digest(file)==row['images'][file.name]
            images.append(dict(image=b64encode(file.read_bytes()).decode(),
                               x=24+(587 if i else 341)*j,y=766 if i else 137))
    page=browser.new_page()
    body=page.evaluate(SHEET,dict(old=old['commit'][:12],current=report['commit'][:12],
                                  images=images,angles=angles))
    page.close()
    file=out/'comparison.webp'
    file.write_bytes(b64decode(body))
    report.update(beforeCommit=old['commit'],comparison=digest(file))


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('game',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--receipt',type=Path,required=True)
    parser.add_argument('--reference',action='store_true')
    parser.add_argument('--before',type=Path)
    args=parser.parse_args()
    game,out=args.game.resolve(),args.out.resolve()
    require(__debug__ and not out.is_relative_to(game),'Use assertions and a separate output folder')
    require(not args.before or (not args.reference and args.before.resolve()!=out),'Keep baseline separate')
    record=json.loads(args.receipt.read_bytes())
    assert digest(game/'SHA256SUMS')==record['inventorySha256']
    assert digest(game/'PrismYard.Server.dll')==record['serverSha256']
    for line in (game/'SHA256SUMS').read_text('utf8').splitlines():
        expected,name=line.split('  ',1)
        assert (game/name).resolve().is_relative_to(game) and digest(game/name)==expected
    out.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=out) as tmp,sync_playwright() as pw:
        work=Path(tmp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(
                channel='chrome',args=['--mute-audio','--disable-background-networking']) as browser:
            rows=[exercise(browser,f'http://127.0.0.1:{server.port}',out,record,args.reference,i,size)
                  for size in (PORTRAIT,LANDSCAPE) for i in (0,1)]
            assert len({row['label'] for row in rows})==4
            data=dict(commit=record['commit'],archiveSha256=record['sha256'],chrome=browser.version,
                      rows=rows,reference=args.reference,world=WORLD,sound=DEFAULT)
            if args.before:
                compare(browser,args.before.resolve(),out,data)
    for row in rows:
        assert all(digest(out/name)==stamp for name,stamp in row['images'].items())
    raw=json.dumps(data,indent=2)+'\n'
    assert not re.search(r'https?://|@|returnProof|resumeProof|profileId|127[.]0[.]0[.]1|password|localhost|SD-[0-9a-f]{8}',raw,re.I)
    (out/'summary.json').write_text(raw,encoding='utf8')
    print('Verified',len(rows),'two-player matches and',sum(len(row['images']) for row in rows),'masked frames')


if __name__=='__main__':
    main()
