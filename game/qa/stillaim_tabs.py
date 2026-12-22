"""Hold crouch, forward, scope and fire across a real Chrome tab visibility change."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from math import hypot
from pathlib import Path
import re
from secrets import token_hex
from tempfile import TemporaryDirectory
from time import sleep
from urllib.request import urlopen

# Record game state received on the two independent sockets, and actual canvas
# scope paths. A hidden renderer can suspend animation, so don't sample its lens.
CHECK="""()=>{
  window.trialErrors=0;
  addEventListener('error',()=>trialErrors++);
  addEventListener('unhandledrejection',()=>trialErrors++);
  window.sample=p=>[p.activeSlot,p.pulseSequence,p.longAmmo?.loaded??null,p.longAmmo?.reserve??null,
                    p.sprinting,p.crouching,p.moveScale];
  window.position=p=>[Math.round(p.x*1000),Math.round(p.z*1000)];
  window.inspectTab=()=>{
    const el=id=>document.getElementById(id);
    const scoped=el('stage').hasAttribute('data-scoped');
    const active=el('released').hidden;
    const btn=el('reload-device'),m=mine.longAmmo;
    const selected=document.querySelector('#loadout-options [aria-pressed=true]');
    const hud=Number(selected?.dataset.slot)===mine.activeSlot&&
      (mine.activeSlot===35?btn.hidden&&el('use-device').textContent==='Strike':
       !btn.hidden&&btn.textContent.includes(m.loaded+'/5 +'+m.reserve)&&el('use-device').textContent==='Fire');
    let lens=null;
    if(!document.hidden){
      const {size:[w,h],focal,cross,draws,slot,sequence}=optic.last;
      const x=w/2,y=h/2,r=Math.min(w,h)*.47;
      const expected=scoped?[[x-r,y],[x+r,y],[x,y-r],[x,y+r]]:[];
      lens=[slot,sequence,draws,focal===Math.min(.77*w,1.25*h)*(scoped?3:1),
            JSON.stringify(cross)===JSON.stringify(expected)];
    }
    return {hud,lens,status:el('pulse-status').textContent,rivalShot:rival.pulseSequence,
            ui:[document.hidden,document.activeElement.id,active,scoped],
            audio:[Math.round(qaAudio.master.gain.value*100),qaAudio.environment.nodes.length],
            seat:sample(mine),pos:position(mine),tick:state.inputTimeMs};
  };
  window.resetChecks=()=>{
    edges.length=leaks.length=cues.length=visibility.length=0;
    window.actions=[];
    window.controls=[];
  };
  const send=WebSocket.prototype.send;
  WebSocket.prototype.send=function(raw){
    if(window.controls){
      const m=JSON.parse(raw);
      if(m.type==='input'){
        const row=[m.forward,m.strafe,!!m.sprint,!!m.crouch];
        if(String(controls.at(-1))!==String(row))controls.push(row);
      }else actions.push([m.type,m.slot??m.seenSlot]);
    }
    return send.call(this,raw);
  };
}"""


def connect(pw,address,url,room,i,errors,*,observe=None):
    from anchor_tabs import INPUT
    from carryover_scope import OBSERVE
    from frontline_load_check import register
    from lastseat_browser import WATCH,ACTIVATION,SETTINGS,DEFAULT
    from ratchet_audio import Remote
    from safestop_audio import skip

    # Disconnect Playwright before switching tabs. Its focus emulation can
    # report blur while still forcing document.hidden to stay false.
    browser=pw.chromium.connect_over_cdp(address)
    context=browser.contexts[0]
    p=context.pages[0]
    p.set_default_timeout(9000)
    p.on('pageerror',lambda _:errors.append('page'))
    register(p,url)
    p.add_init_script('('+WATCH+')()')
    p.goto(url+'/?world=yerevan',wait_until='domcontentloaded')
    skip(p)
    assert p.evaluate(SETTINGS)==DEFAULT
    p.evaluate(ACTIVATION)
    p.evaluate(OBSERVE)
    p.evaluate(INPUT)
    p.evaluate(CHECK)
    if observe:
        p.evaluate(observe)
    p.locator('#player-name').fill(('Copper','Willow')[i])
    p.locator('#team-size').select_option('1')
    p.locator('#room-code').fill(room)
    p.locator('#join').click()
    p.wait_for_function("window.mine&&qaAudio?.context?.state==='running'&&qaAudio.longEmitterCues")
    context.new_page()
    p.bring_to_front()
    with urlopen(address+'/json/list',timeout=4) as result:
        tabs=[t for t in json.load(result) if t['type']=='page']
    game,= [Remote(t['webSocketDebuggerUrl']) for t in tabs if t['url'].startswith(url+'/')]
    away,= [Remote(t['webSocketDebuggerUrl']) for t in tabs if t['url']=='about:blank']
    version=browser.version
    browser.close()
    return game,away,version


def exercise(game,away,peer,out):
    from anchor_tabs import key,mouse
    from changeover_tabs import picture
    from runningfire_pace import PHOTO
    from lastseat_browser import IDENTITY,SETTINGS,DEFAULT
    original=[p.read(IDENTITY) for p in (game,peer)]
    team=original[0][3]
    views,images={},{}
    print('Playing',team,flush=True)

    def resume(p):
        if p.read("!document.getElementById('released').hidden"):
            p.click('resume')
        p.read("document.getElementById('arena-view').focus()")
        p.wait("!document.hidden&&document.getElementById('released').hidden")

    def both(expr):
        game.wait(expr.replace('@','mine'))
        peer.wait(expr.replace('@','rival'))

    def save(tag,photo=False):
        view=game.read('inspectTab()')
        view['peer']=peer.read('sample(rival)')
        if tag in ('hidden','back','resumed','still','stopped'):
            view['remotePos']=peer.read('position(rival)')
        views[tag]=view
        if photo:
            name=f'{team}-{tag}.webp'
            images[name]=picture(out,name,game.read('('+PHOTO+')()'))

    def tap(code,name,vk):
        for kind in ('keyDown','keyUp'):
            game.send('Input.dispatchKeyEvent',type=kind,code=code,key=name,windowsVirtualKeyCode=vk)

    def scope():
        mouse(game,'#arena-view','right',True)
        game.wait('optic.last?.cross.length===4')

    def release():
        mouse(game,'#arena-view','right',False)
        game.wait('optic.last?.cross.length===0')

    for p in (game,peer):
        resume(p)
    game.click('loadout-toggle')
    for down in (True,False):
        mouse(game,'#loadout-options [data-slot="27"]','left',down)
    both('@.activeSlot===27&&@.weaponReady')
    game.wait("optic.last?.slot===27&&document.activeElement.id==='arena-view'")
    n=game.read('mine.pulseSequence')
    other=peer.read('mine.pulseSequence')
    for p in (game,peer):
        p.read('resetChecks()')
    scope()
    held=['KeyC','KeyW','Space']
    key(game,'KeyC')
    key(game,'KeyW')
    both("@.crouching&&@.longAmmo.accuracy==='moving'")
    key(game,'Space')
    both(f'@.pulseSequence==={n+1}')
    game.wait(f'optic.last.sequence==={n+1}')
    save('held',True)
    away.send('Page.bringToFront')
    game.wait("document.hidden&&!document.getElementById('released').hidden")
    peer.wait('!rival.crouching&&!rival.sprinting')
    # A real shot during the hidden interval must not be replayed on return.
    key(peer,'Space')
    key(peer,'Space',False)
    game.wait(f'rival.pulseSequence==={other+1}')
    sleep(.88)
    save('hidden')
    game.send('Page.bringToFront')
    game.wait("!document.hidden&&document.activeElement.id==='resume'&&optic.last.cross.length===0")
    for code in held:
        key(game,code,repeat=True)
    sleep(.16)
    save('back')
    key(game,'Enter')
    key(game,'Enter',False)
    game.wait("document.activeElement.id==='arena-view'")
    save('resumed',True)
    for code in held:
        key(game,code,repeat=True)
    sleep(.48)
    for code in reversed(held):
        key(game,code,False)
    release()
    sleep(.18)
    save('still')
    print(team,'visibility',game.read('visibility'),'paused',views['back']['ui'],
          'after repeats',views['still']['seat'],'leaks',game.read('leaks'),flush=True)
    scope()
    key(game,'Space')
    key(game,'Space',False)
    both(f'@.pulseSequence==={n+2}&&@.weaponReady')
    save('fresh')
    release()
    tap('KeyK','k',75)
    both('@.activeSlot===35')
    game.wait('optic.last.slot===35')
    origin=game.read('position(mine)')
    key(game,'ShiftLeft')
    key(game,'KeyW')
    both('@.sprinting')
    sleep(.35)
    save('knife',True)
    key(game,'KeyW',False)
    key(game,'ShiftLeft',False)
    both('!@.sprinting')
    sleep(.35)
    save('stopped')
    assert [p.read(IDENTITY) for p in (game,peer)]==original
    assert all(p.read('('+SETTINGS+')()')==DEFAULT for p in (game,peer))
    logs=[p.read('({visibility,edges,actions,controls,cues,leaks,errors:trialErrors})') for p in (game,peer)]
    tap('Digit1','1',49)
    both('@.activeSlot===19')
    return dict(team=team,sameSeats=True,origin=origin,views=views,actor=logs[0],peer=logs[1],images=images)


def verify(data,folder):
    """Verify trusted input, room state, actual drawn scope and image hashes offline."""
    if not __debug__:
        raise RuntimeError('Enable assertions')
    assert not re.search(r'https?://|wss?://|@|returnProof|profileId|127[.]0[.]0[.]1|password|cookie|SA-[0-9a-f]{8}',json.dumps(data),re.I)
    assert data['errors']==0 and data['world']=='yerevan' and data['sound']==[65,False,False,False]
    assert re.fullmatch('[0-9a-f]{40}',data['commit'])
    assert re.fullmatch(r'\d+(?:\.\d+){3}',data['chrome'])
    for key in ('serverSha256','archiveSha256','inventorySha256','revision'):
        assert re.fullmatch('[0-9a-f]{64}',data[key])
    assert [r['team'] for r in data['rows']]==['cyan','amber']

    def down(*codes,repeat=False):
        return [['keydown',code,repeat] for code in codes]

    def up(*codes):
        return [['keyup',code,False] for code in codes]

    held=['KeyC','KeyW','Space']
    repeat=down(*held,repeat=True)
    click=[['mousedown','right']]
    release=[['mouseup','right']]
    fire=down('Space')+up('Space')
    expected=click+down(*held)+repeat+down('Enter')+[['resume',0]]+up('Enter')
    expected+=repeat+up(*reversed(held))+release+click+fire+release
    expected+=down('KeyK')+up('KeyK')+down('ShiftLeft','KeyW')+up('KeyW','ShiftLeft')
    idle=[0,0,False,False]
    shift=[0,0,True,False]
    stages=['held','hidden','back','resumed','still','fresh','knife','stopped']
    dist=[]
    for i,row in enumerate(data['rows']):
        a,b=row['actor'],row['peer']
        assert row['sameSeats'] and a['visibility']==[True,False] and not b['visibility']
        assert not a['errors'] and not b['errors'] and a['leaks']==b['leaks']==[]
        assert a['edges']==expected and b['edges']==fire
        assert a['actions']==[['pulse',27],['pulse',27],['equip',35]] and b['actions']==[['pulse',19]]
        assert a['controls']==[[0,0,False,True],[1,0,False,True],idle,shift,[1,0,True,False],shift,idle]
        assert not b['controls']
        assert a['cues']==[['pulse',True,.65],['pulse',True,.65],['swap',True,.65]]
        assert b['cues']==[['pulse',False,.65],['pulse',True,.65],['pulse',False,.65],['swap',False,.65]]
        v=row['views']
        assert set(v)==set(stages)
        for tag in stages:
            snap=v[tag]
            aiming=tag in ('held','fresh')
            blade=tag in ('knife','stopped')
            active=tag not in ('hidden','back')
            hidden=tag=='hidden'
            fired=2 if blade or tag=='fresh' else 1
            slot=35 if blade else 27
            assert snap['hud'] and snap['ui']==[hidden,'arena-view' if active else 'resume',active,aiming]
            assert snap['audio']==[0 if hidden else 65,0]
            assert snap['rivalShot']==2*i+int(tag!='held')
            assert snap['seat']==snap['peer']==[slot,i+fired,None if blade else 5-fired,
                None if blade else 10,tag=='knife',tag=='held',1.18 if blade else 1]
            assert snap['lens']==(None if hidden else [slot,i+fired,int(not aiming),True,True])
            if not hidden:
                if tag=='held':
                    assert snap['status'] in ('Fired','Hit','AWP \u00b7 3\u00d7')
                else:
                    assert snap['status']==('Knife ready' if blade else 'AWP \u00b7 3\u00d7'
                                             if aiming else 'AWP \u00b7 Hold right mouse to scope')
        ticks=[v[tag]['tick'] for tag in stages]
        assert ticks==sorted(ticks)
        assert v['still']['tick']-v['hidden']['tick']>=600
        for tag in ('hidden','back','resumed','still'):
            assert v[tag]['pos']==v[tag]['remotePos']==v['hidden']['pos']
        assert v['stopped']['pos']==v['stopped']['remotePos']
        travelled=hypot(*(x-y for x,y in zip(v['knife']['pos'],row['origin'])))
        assert travelled>0
        dist.append(round(travelled))
        assert set(row['images'])=={row['team']+'-'+tag+'.webp' for tag in ('held','resumed','knife')}
        for name,digest in row['images'].items():
            raw=(Path(folder)/name).read_bytes()
            assert raw[:4]==b'RIFF' and raw[8:12]==b'WEBP' and sha256(raw).hexdigest()==digest
    return dict(switches=2,scopedShots=4,hiddenPeerShots=2,staleShots=0,knifeTravelMm=dist,images=6)


def run(game,receipt,out):
    from playwright.sync_api import sync_playwright,expect
    from verify_web_package import local_game,environment,hashes
    from lastseat_browser import DEFAULT
    from ratchet_audio import isolated

    inventory=game/'SHA256SUMS'
    stamp=sha256(inventory.read_bytes()).hexdigest()
    expected={s[66:]:s[:64] for s in inventory.read_text('utf8').splitlines()}
    assert stamp==receipt['inventorySha256'] and expected['PrismYard.Server.dll']==receipt['serverSha256']
    assert hashes(game)==dict(expected,SHA256SUMS=stamp)
    out.mkdir(parents=True)
    revision=receipt['worlds']['yerevan']
    errors=[]
    with TemporaryDirectory() as tmp,sync_playwright() as pw:
        expect.set_options(timeout=9000)
        work=Path(tmp)
        with local_game(work,game.resolve(),environment(work)) as host,isolated(work/'a') as a,isolated(work/'b') as b:
            url=f'http://127.0.0.1:{host.port}'
            room='SA-'+token_hex(4).upper()
            tabs=[connect(pw,address,url,room,i,errors) for i,address in enumerate((a,b))]
            try:
                for p,_,version in tabs:
                    p.wait("state.phase==='playing'&&state.activeCount===2&&mine&&rival&&!document.hidden")
                    p.wait("document.getElementById('round-start').hidden")
                    assert p.read('state.mapRevision')==revision
                rows=[exercise(p,away,tabs[1-i][0],out) for i,(p,away,_) in enumerate(tabs)]
            finally:
                for p,away,_ in tabs:
                    p.ws.close()
                    away.ws.close()
    return dict(chrome=version,inventorySha256=stamp,serverSha256=receipt['serverSha256'],
                commit=receipt['commit'],archiveSha256=receipt['sha256'],world='yerevan',
                revision=revision,errors=len(errors),sound=DEFAULT,rows=rows)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('game',type=Path)
    parser.add_argument('receipt',type=Path)
    parser.add_argument('out',type=Path)
    args=parser.parse_args()
    if not __debug__ or args.out.exists() or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and use an unused output directory outside the game.')
    data=run(args.game,json.loads(args.receipt.read_bytes()),args.out)
    (args.out/'summary.json').write_bytes((json.dumps(data,separators=(',',':'))+'\n').encode())
    print(verify(data,args.out))
