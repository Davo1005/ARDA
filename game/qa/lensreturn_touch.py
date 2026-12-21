"""Touch drag, scoped AWP reload cancellation and first fire in two-seat Chrome rooms."""
from argparse import ArgumentParser
import json
from pathlib import Path
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0,str(Path(__file__).resolve().parent))
from lastseat_browser import DEFAULT,SETTINGS
from roundtrip_series import TEAMS,digest,save

FIELDS=['slot','equip','pulse','loaded','reserve','starts','complete','reloading','ready','crouch']
WATCH="""lag=>{
  const log=qa.test={commands:[],scope:[],native:0,delayed:0,history:[]};
  qa.observe=p=>{
    const a=p.longAmmo;
    return [p.activeSlot,p.equipSequence,p.pulseSequence,a.loaded,a.reserve,
            a.reloadStartedSequence,a.reloadCompletedSequence,a.reloading,p.weaponReady,p.crouching];
  };
  qa.socket.addEventListener('message',e=>{
    if(e.isTrusted)log.native++;
    else log.delayed++;
    const r=qa.observe(qa.me);
    if(!log.history.length||r.some((v,i)=>v!==log.history.at(-1)[i]))log.history.push(r);
  });
  for(const type of ['pointerdown','pointerup','pointercancel']){
    addEventListener(type,e=>{
      if(e.target.closest('#touch-scope')){
        if(!e.isTrusted||e.pointerType!=='touch')throw Error('touch required');
        log.scope.push([type,qa.me.equipSequence,e.isPrimary]);
      }
    },true);
  }
  const send=WebSocket.prototype.send;
  WebSocket.prototype.send=function(raw){
    const c=JSON.parse(raw);
    if(['equip','pulse','reload'].includes(c.type))
      log.commands.push([c.type,c.slot??c.seenSlot,qa.me.equipSequence]);
    return send.call(this,raw);
  };
  window.qaLag=lag;
}"""


def trial(browser,url,out,receipt,side,lag):
    from carryover_scope import OBSERVE
    from eyepiece_touch import READ
    from sable_return import PAIR,join,wait
    from sidestep_motion import Fingers,neutral,point
    size=(320,568) if side==0 else (568,320)
    errors=[]
    code='LT-'+token_hex(4)
    pages=[join(browser,url,code,name,errors,size) for name in ('Cloud','Copper')]
    actor,peer=pages[side],pages[1-side]
    actor.bring_to_front()
    team=TEAMS[side]
    for page in pages:
        wait(page,PAIR+'&&qa.me.weaponReady&&qa.socket')
        assert page.evaluate('qa.first.revision')==receipt['worlds']['depot']
        page.evaluate(WATCH,lag if page==actor else 0)
    assert actor.evaluate('qa.me.team')==team
    actor.evaluate(OBSERVE)
    actor.locator('#round-start').wait_for(state='hidden')
    hand=Fingers(actor)
    photos={}
    records={}

    def both(condition):
        for page,which in ((actor,'qa.me'),(peer,'qa.peer')):
            wait(page,'('+condition.replace('@',which)+')')

    def sample(stage,photo=False):
        wait(actor,'optic.last?.slot===qa.me.activeSlot&&optic.last.sequence===qa.me.pulseSequence')
        actor.evaluate('()=>new Promise(ok=>requestAnimationFrame(()=>requestAnimationFrame(()=>ok())))')
        state=actor.evaluate('qa.observe(qa.me)')
        other=peer.evaluate('qa.observe(qa.peer)')
        view=actor.evaluate(READ)
        keys=['slot','sequence','draws','stage','pressed','enabled','projection','reticle',
              'focal','overlap','mag','outside','cover','blocked','tag']
        records[stage]=dict(actor=state,observer=other,view={k:view[k] for k in keys},
                            contacts=actor.evaluate('qa.pressed.size'))
        print(team,lag,stage,state,view['tag'],view['mag'],flush=True)
        if photo:
            f=out/f'{team}-{lag}-{stage}.png'
            actor.screenshot(path=f,mask=[actor.locator('#room-display')],mask_color='#303e49')
            photos[f.name]=digest(f)

    def drag(key,scoped):
        turns[key]=hand.turn(peer,scoped,True)
        print(team,lag,key,turns[key],flush=True)

    turns={}
    hand.tap('loadout-toggle')
    actor.locator('#loadout-options [data-slot="27"]').tap()
    both('@.activeSlot===27&&@.weaponReady')
    hand.stick(.08)
    hand.tap('touch-crouch')
    both('@.crouching')
    hand.tap('touch-scope')
    wait(actor,'optic.last?.cross.length===4')
    drag('initial',True)
    hand.tap('use-device')
    both('@.pulseSequence===1&&@.weaponReady')
    hand.tap('reload-device')
    both('@.longAmmo.reloading')
    sample('reloading',True)
    # Keep two native contacts down across both switches. The number key
    # and wheel allow changing slots without opening a focus-stealing menu.
    x,y,_=point(actor,'touch-scope')
    hand.event('Start',2,x,y)
    actor.keyboard.press('9')
    both('@.activeSlot===26')
    sample('away')
    actor.mouse.move(*point(actor,'arena-view')[:2])
    actor.mouse.wheel(0,120)
    both('@.activeSlot===27&&@.weaponReady')
    sample('returned')
    hand.event('End',2,x,y)
    actor.wait_for_timeout(180)
    sample('released',True)
    drag('ordinary',False)
    hand.tap('touch-scope')
    wait(actor,'optic.last.cross.length===4')
    drag('fresh',True)
    sample('fresh',True)
    hand.tap('use-device')
    both('@.pulseSequence===2&&@.weaponReady')
    # Wait past the original reload deadline, independent of the shot's cooldown.
    duration=actor.evaluate('qa.me.longAmmo.reloadDurationMs')
    assert duration>0
    actor.wait_for_timeout(duration+100)
    sample('fired')
    hand.tap('touch-crouch')
    both('!@.crouching')
    sx,sy,r=point(actor,'touch-stick')
    pos=actor.evaluate('[qa.me.x,qa.me.z]')
    hand.event('Move',1,sx,round(sy-r*.5))
    both(f'Math.hypot(@.x-({pos[0]}),@.z-({pos[1]}))>.05')
    hand.event('End')
    stop=neutral(actor,peer)
    log=actor.evaluate('qa.test')
    cues=actor.evaluate('qa.cues')
    remote=peer.evaluate('qa.cues')
    assert all(page.evaluate(SETTINGS)==DEFAULT for page in pages) and not errors,errors
    for page in pages:
        page.context.close()
    return dict(team=team,delay=lag,viewport=list(size),turns=turns,log=log,stages=records,
                cues=cues,peerCues=remote,images=photos,stop=stop)


def verify(data,folder):
    if not __debug__:
        raise AssertionError('Enable assertions to check the touch evidence')
    assert data['world']=='depot' and data['loopbackOnly'] and data['sound']==DEFAULT
    assert data['fields']==FIELDS
    rows=data['rows']
    assert [(row['team'],row['delay']) for row in rows]==[(t,d) for d in (0,160) for t in TEAMS]
    # Each step is a server-visible change. Include both cooldown edges and
    # the first shot before accepting the fresh action after the swap.
    expected=[
        [19,0,0,12,24,0,0,False,True,False],
        [27,1,0,5,10,0,0,False,True,False],
        [27,1,0,5,10,0,0,False,True,True],
        [27,1,1,4,10,0,0,False,False,True],
        [27,1,1,4,10,0,0,False,True,True],
        [27,1,1,4,10,1,0,True,True,True],
        [26,2,1,16,32,0,0,False,True,True],
        [27,3,1,4,10,1,0,False,True,True],
        [27,3,2,3,10,1,0,False,False,True],
        [27,3,2,3,10,1,0,False,True,True],
        [27,3,2,3,10,1,0,False,True,False],
    ]
    phases={'reloading':5,'away':6,'returned':7,'released':7,'fresh':7,'fired':9}
    for row in rows:
        team=row['team']
        assert row['viewport']==([320,568] if team=='cyan' else [568,320])
        assert row['cues']==row['peerCues']==['pulse','pulse']
        log=row['log']
        assert log['history']==expected,log['history']
        assert log['commands']==[['equip',27,0],['pulse',27,1],['reload',27,1],
                                 ['equip',26,1],['equip',27,2],['pulse',27,3]]
        assert log['scope']==[['pointer'+edge,n,False] for edge,n in
                              zip(['down','up']*3,[1,1,1,3,3,3],strict=True)]
        assert log['native']+log['delayed']>10
        assert log['native' if row['delay'] else 'delayed']==0
        assert 1<=row['stop']['stableBySample']<=10
        assert set(row['stages'])==set(phases)
        for name,index in phases.items():
            stage=row['stages'][name]
            assert stage['actor']==stage['observer']==expected[index]
            assert stage['contacts']==(2 if name in ('away','returned') else 1)
            scoped=name in ('reloading','fresh','fired')
            view=stage['view']
            assert view['slot']==expected[index][0] and view['sequence']==expected[index][2]
            assert view['stage'] is scoped and view['enabled']==(name!='away')
            assert view['tag']==('Reloading' if name=='reloading' else 'Ready' if name=='away'
                                 else '3× · Drag' if scoped else 'Tap 3×')
            assert view['pressed']==str(scoped).lower() and view['draws']==int(not scoped)
            assert view['projection'] and view['reticle'] and view['mag']==(3 if scoped else 1)
            assert not any(view[k] for k in ('cover','overlap','outside','blocked'))
        turns=row['turns']
        for name,stage in [('initial','reloading'),('ordinary','released'),('fresh','fresh')]:
            move=turns[name]
            focal=row['stages'][stage]['view']['focal']
            assert move['dx']==48 and 0<=move['peerError']<.002
            assert abs(move['yaw']-48/focal)<.002
            if name!='ordinary':
                assert abs(move['yaw']*3-turns['ordinary']['yaw'])<.002
        names={f"{team}-{row['delay']}-{k}.png" for k in ('reloading','released','fresh')}
        assert set(row['images'])==names
        for name,stamp in row['images'].items():
            assert digest(folder/name)==stamp
    return dict(rooms=4,shots=8,cancellations=4,drags=12,images=12)


def run(game,receipt,out):
    from playwright.sync_api import sync_playwright
    from verify_web_package import environment,local_game,hashes
    inventory=game/'SHA256SUMS'
    assert digest(inventory)==receipt['inventorySha256']
    assert hashes(game)==dict({s[66:]:s[:64] for s in inventory.read_text('utf8').splitlines()},
                              SHA256SUMS=receipt['inventorySha256'])
    out.mkdir(exist_ok=False,parents=True)
    rows=[]
    with TemporaryDirectory() as tmp,sync_playwright() as pw:
        work=Path(tmp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(channel='chrome') as browser:
            for delay in (0,160):
                for side in (0,1):
                    rows.append(trial(browser,f'http://127.0.0.1:{server.port}',out,receipt,side,delay))
            return dict(commit=receipt['commit'],archiveSha256=receipt['sha256'],serverSha256=receipt['serverSha256'],
                        chrome=browser.version,world='depot',worldRevision=receipt['worlds']['depot'],
                        loopbackOnly=True,sound=DEFAULT,fields=FIELDS,rows=rows)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for name in ('game','receipt','out'):
        parser.add_argument(name,type=Path)
    args=parser.parse_args()
    if not __debug__ or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Use assertions and an unused output folder outside the package')
    report=run(args.game.resolve(),json.loads(args.receipt.read_bytes()),args.out.resolve())
    print(verify(report,args.out))
    save(args.out/'summary.json',report)
