"""Check native touch releases across live weapon changes in two Harbor rooms."""
from argparse import ArgumentParser
from base64 import b64decode, b64encode
import json
from pathlib import Path
import re
from secrets import token_hex
from tempfile import TemporaryDirectory

from playwright.sync_api import expect, sync_playwright

from deckview_rotate import PAIR, SEAT, WORLD, digest, join, wait
from eyepiece_touch import PORTRAIT, LANDSCAPE
from lastseat_browser import DEFAULT, SETTINGS
from lockback_reload import STATUS, WATCH
from sidestep_motion import Fingers, neutral, point
from verify_web_package import environment, local_game, require

# Attach read-only instrumentation to native touches. Only retain the control,
# active slot, contact count and button state, never the room or account.
OBSERVE="""()=>{
  qa.controls=[];
  for(const type of ['pointerdown','pointerup','click'])addEventListener(type,e=>{
    const key=e.target.closest('#use-device,#reload-device,#touch-scope,#touch-crouch')?.id;
    if(!key)return;
    if(!e.isTrusted||e.pointerType!=='touch')throw Error('native touch required');
    qa.controls.push([type,key,qa.me.activeSlot,e.isPrimary,qa.pressed.size]);
  },true);
}"""
SCOPE="document.querySelector('#stage').hasAttribute('data-scoped')"


def exercise(browser,url,out,record,reference,side,size):
    errors=[]
    code='SB-'+token_hex(4)
    pages=[join(browser,url,code,alias,errors,size) for alias in ('Cloud','Copper')]
    actor,peer=pages[side],pages[1-side]
    actor.bring_to_front()
    for p in pages:
        wait(p,PAIR+'&&qa.me.weaponReady')
        assert p.evaluate('qa.first.revision')==record['worlds'][WORLD]
        p.evaluate(WATCH)
    seats=[p.evaluate(SEAT) for p in pages]
    label=seats[side][3]
    actor.evaluate(OBSERVE)
    hand=Fingers(actor)
    hand.tap('arena-view')
    states={}
    photos={}

    def sample(name,photo=True):
        s=actor.evaluate(STATUS)
        s['scope']=actor.evaluate(SCOPE)
        s['commands']=actor.evaluate('qa.actions.length')
        s['peerAmmo']=peer.evaluate('qa.ammo(qa.peer)')
        assert s['ammo']==s['peerAmmo']
        assert not s['outside'] and not s['blocked'],s
        states[name]=s
        print(label,name,s['slot'],s['ammo'],s['hint'],'scope',s['scope'],'touch',s['touch'],flush=True)
        if photo:
            f=out/(label+'-'+name+'.png')
            actor.screenshot(path=f,mask=[actor.locator('#room-display')],mask_color='#303e49')
            photos[f.name]=digest(f)
        return s

    def ready(slot):
        wait(actor,f'qa.me.activeSlot==={slot}&&qa.me.weaponReady')
        wait(peer,f'qa.peer.activeSlot==={slot}')

    def choose(slot):
        actor.keyboard.press(str(slot-17))
        ready(slot)

    def fire(sequence):
        hand.tap('use-device')
        wait(actor,f'qa.me.pulseSequence==={sequence}&&qa.me.weaponReady')
        wait(peer,f'qa.peer.pulseSequence==={sequence}')

    def start(key):
        x,y,_=point(actor,key)
        hand.event('Start',2,x,y)
        return lambda:hand.event('End',2,x,y)

    # Leave room in both magazines. A stale R on a full pistol would
    # produce no visible change even if the tap wrongly crossed the swap.
    choose(23)
    fire(1)
    choose(24)
    fire(2)
    release=start('reload-device')
    choose(23)
    release()
    actor.wait_for_timeout(175)
    primary=sample('primary',False)
    assert primary['ammo']==[7,16,2] and not primary['touch']
    assert primary['reloading']==reference and primary['started']==int(reference)
    assert peer.evaluate('qa.peer.longAmmo.reloading')==reference
    choose(24)
    hand.stick(.1)
    release=start('reload-device')
    choose(23)
    release()
    actor.wait_for_timeout(275)
    stale=sample('reload')
    assert stale['ammo']==[7,16,2] and stale['touch']==1
    assert stale['reloading']==reference and stale['started']==2*int(reference)
    assert peer.evaluate('qa.peer.longAmmo.reloading')==reference
    # Cancel the old build's unintended reload by holstering the pistol.
    choose(24)
    choose(23)
    assert actor.evaluate('qa.me.longAmmo.loaded===7')
    # Re-selecting the same pistol must leave a fresh tap intact.
    release=start('reload-device')
    choose(23)
    release()
    wait(actor,'qa.me.longAmmo.reloading')
    wait(peer,'qa.peer.longAmmo.reloading')
    actor.wait_for_timeout(380)
    assert sample('fresh-reload')['reloading']
    wait(actor,'qa.me.longAmmo.reloadCompletedSequence===1')
    wait(peer,'qa.peer.longAmmo.reloadCompletedSequence===1')
    wait(actor,"document.getElementById('pulse-status').textContent==='Ready'")
    assert sample('loaded',False)['ammo']==[8,15,2]

    # Touch Fire is active on press. Change weapons before release. The
    # automatic repeat must not fire the new pistol, even after cooldown.
    choose(24)
    up=start('use-device')
    choose(23)
    actor.wait_for_timeout(480)
    held=sample('fire',False)
    assert held['ammo']==[8,15,3] and held['touch']==2
    up()
    actor.wait_for_timeout(210)
    assert actor.evaluate('qa.ammo(qa.me)')==[8,15,3]
    fire(4)
    assert sample('fresh-fire',False)['ammo']==[7,15,4]
    hand.event('End')

    # A scope release becomes reachable again at the same screen location
    # if the player goes AWP -> UMP-45 -> AWP before lifting their finger.
    hand.tap('loadout-toggle')
    expect(actor.locator('#loadout-options')).to_be_visible()
    actor.locator('#loadout-options [data-slot="27"]').tap()
    ready(27)
    hand.stick(.1)
    release=start('touch-scope')
    choose(26)
    actor.mouse.move(*point(actor,'arena-view')[:2])
    actor.mouse.wheel(0,240)
    ready(27)
    assert not actor.evaluate(SCOPE)
    release()
    actor.wait_for_timeout(245)
    stale=sample('scope')
    assert stale['scope']==reference and stale['touch']==1
    if reference:
        hand.tap('touch-scope')
        wait(actor,'!'+SCOPE)
    hand.tap('touch-scope')
    wait(actor,SCOPE)
    actor.wait_for_timeout(200)
    fresh=sample('fresh-scope')
    assert fresh['scope'] and fresh['ammo']==[5,10,4]
    hand.tap('touch-scope')
    wait(actor,'!'+SCOPE)
    # A pending crouch and the original pad contact are independent of
    # the weapon. Verify their effects on both authoritative snapshots.
    release=start('touch-crouch')
    choose(24)
    release()
    wait(actor,'qa.me.crouching')
    wait(peer,'qa.peer.crouching')
    hand.tap('touch-crouch')
    wait(actor,'!qa.me.crouching')
    wait(peer,'!qa.peer.crouching')
    x,y,r=point(actor,'touch-stick')
    ox,oz=actor.evaluate('[qa.me.x,qa.me.z]')
    hand.event('Move',1,x,round(y-.54*r))
    for p,who in ((actor,'qa.me'),(peer,'qa.peer')):
        wait(p,f'Math.hypot({who}.x-({ox}),{who}.z-({oz}))>.05',2200)
    hand.event('End')
    stop=neutral(actor,peer)

    if not reference:
        # The new rack supports a secondary finger. Exercise the switch
        # entirely by touch, with the first finger still down on Reload.
        release=start('reload-device')
        hand.tap('loadout-toggle')
        expect(actor.locator('#loadout-options')).to_be_visible()
        x,y=actor.locator('#loadout-options [data-slot="23"]').evaluate("""e=>{
          const box=e.getBoundingClientRect();
          const x=Math.round(box.x+box.width/2),y=Math.round(box.y+box.height/2);
          if(!e.contains(document.elementFromPoint(x,y)))throw Error('pistol tile covered');
          return [x,y];
        }""")
        hand.event('Start',3,x,y)
        hand.event('End',3,x,y)
        ready(23)
        release()
        actor.wait_for_timeout(245)
        rack=sample('rack',False)
        assert not rack['reloading'] and not rack['touch'] and rack['ammo']==[7,15,4]
        assert rack['started']==rack['completed']==1

    controls=actor.evaluate('qa.controls')
    assert ['pointerdown','reload-device',24,True,1] in controls
    assert ['pointerup','reload-device',23,True,0] in controls
    assert ['pointerdown','reload-device',24,False,2] in controls
    assert ['pointerup','reload-device',23,False,1] in controls
    assert ['pointerdown','use-device',24,False,2] in controls
    assert ['pointerup','use-device',23,False,1] in controls
    assert ['pointerup','touch-scope',27,False,1] in controls
    assert ['pointerdown','touch-crouch',27,False,2] in controls
    assert ['pointerup','touch-crouch',24,False,1] in controls
    actions=actor.evaluate('qa.actions')
    assert actions==[['pulse',8,16,False,0],['pulse',18,36,False,1]]+[
        ['reload',7,16,False,2]]*(1+2*int(reference))+[['pulse',17,36,False,2],['pulse',8,15,False,3]]
    cues=actor.evaluate('qa.audio')
    assert cues==peer.evaluate('qa.audio')==['pulse','pulse','long-reload-complete','pulse','pulse']
    assert actor.evaluate(SETTINGS)==peer.evaluate(SETTINGS)==DEFAULT
    assert [p.evaluate(SEAT) for p in pages]==seats
    assert all(p.evaluate('qa.welcomes===1&&!qa.pressed.size') for p in pages) and not errors
    for p in pages:
        p.context.close()
    return dict(label=label,states=states,images=photos,controls=controls,actions=actions,
                cues=cues,samePeerCues=True,staleReload=states['reload']['started'],staleScope=states['scope']['scope'],
                retainedCrouch=True,retainedPad=True,stop=stop)


SHEET="""async ({old,current,images,leaks})=>{
  const c=document.createElement('canvas'),g=c.getContext('2d');
  c.width=1790;c.height=1146;
  g.fillStyle='#0c1820';g.fillRect(0,0,c.width,c.height);
  const label=(x,y,value,size,tint='#f5f5eb')=>{
    g.font='600 '+size+'px "Segoe UI",Arial,sans-serif';
    g.fillStyle=tint;g.fillText(value,x,y);
  };
  const cyan='#9fdde8',amber='#ffcb8f';
  label(24,33,'ARDA    /    HARBOR   1v1     •     '+old+'    →    '+current,18,cyan);
  label(24,79,'Lifting a finger after a weapon switch',38);
  for(const [i,heading] of ['Before    /    Stale release','After    /    Stale release','After    /    Fresh tap'].entries()){
    label(24+341*i,122,heading,20,cyan);
    label(24+587*i,751,heading,20,amber);
  }
  label(1085,187,'Unintended actions in two matches',27);
  label(1085,234,'Action',18,cyan);
  label(1330,234,'Before',18,cyan);label(1537,234,'After',18,cyan);
  for(const [i,name] of ['Reload','3× scope'].entries()){
    const y=278+i*44;
    label(1085,y,name,21);
    for(let j=0;j<2;j++)label(1330+207*j,y,leaks[j][i]+' of '+(i?2:4),21);
  }
  label(1085,401,'MP5-SD   →   Desert Eagle',25,cyan);
  label(1085,445,'A Reload press on the MP5-SD no longer carries over',20);
  label(1085,476,'to the pistol. Held Fire stops on the switch.',20);
  label(1085,553,'AWP   →   UMP-45   →   AWP',25,amber);
  label(1085,597,'Switching away and back cancels the pending scope tap.',20);
  label(1085,628,'A fresh tap opens the scope.',20);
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
    leaks=[[sum(r[key] for r in data['rows']) for key in ('staleReload','staleScope')]
           for data in (old,report)]
    for i,(name,action) in enumerate([('cyan','reload'),('amber','scope')]):
        before=next(r for r in old['rows'] if r['label']==name)
        after=next(r for r in report['rows'] if r['label']==name)
        assert before['cues']==after['cues']
        for j,mode in enumerate((action,action,'fresh-'+action)):
            src,row=(out,after) if j else (baseline,before)
            file=src/f'{name}-{mode}.png'
            assert digest(file)==row['images'][file.name]
            images.append(dict(image=b64encode(file.read_bytes()).decode(),
                               x=24+(587 if i else 341)*j,y=766 if i else 137))
    page=browser.new_page()
    body=page.evaluate(SHEET,dict(old=old['commit'][:12],current=report['commit'][:12],
                                  images=images,leaks=leaks))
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
            rows=[exercise(browser,f'http://127.0.0.1:{server.port}',out,record,args.reference,*case)
                  for case in [(0,PORTRAIT),(1,LANDSCAPE)]]
            assert len({row['label'] for row in rows})==2
            data=dict(commit=record['commit'],archiveSha256=record['sha256'],chrome=browser.version,
                      rows=rows,reference=args.reference,world=WORLD,sound=DEFAULT)
            if args.before:
                compare(browser,args.before.resolve(),out,data)
    for row in rows:
        assert all(digest(out/name)==stamp for name,stamp in row['images'].items())
    raw=json.dumps(data,indent=2)+'\n'
    assert not re.search(r'https?://|@|returnProof|resumeProof|profileId|127[.]0[.]0[.]1|password|localhost|SB-[0-9a-f]{8}',raw,re.I)
    (out/'summary.json').write_text(raw,encoding='utf8')
    print('Verified',len(rows),'two-player matches and',sum(len(row['images']) for row in rows),'masked frames')


if __name__=='__main__':
    main()
