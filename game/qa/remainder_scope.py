"""Exercise the last partial AWP reload, an interrupted seat and the empty magazine in Chrome."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import re
from secrets import token_hex
from tempfile import TemporaryDirectory


WORLD='depot'
DEFAULT=[65,False,False,False]


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


# Capture game-level counters and trusted touch edges only. The live socket
# and return proof stay inside the disposable session.
AUDIT="""()=>{
  const q=qa;
  q.log={edges:[],commands:[],sounds:[]};
  q.mag=p=>{
    const a=p.longAmmo;
    return {slot:p.activeSlot,ammo:[a.loaded,a.reserve],pulse:p.pulseSequence,
      capacity:a.capacity,reloading:a.reloading,starts:a.reloadStartedSequence,
      completed:a.reloadCompletedSequence,empty:a.emptySequence};
  };
  for(const type of ['pointerdown','pointerup','pointercancel']){
    addEventListener(type,e=>{
      const id=e.target.closest('button')?.id;
      if(e.pointerType!=='touch'||!['use-device','reload-device','touch-scope'].includes(id))return;
      if(!e.isTrusted)throw Error('Require native controls');
      q.log.edges.push([type,id,e.isPrimary,q.welcomes]);
    },true);
  }
  addEventListener('prism:audio-cue',({detail:d})=>{
    if(d.slot===27&&['pulse','long-reload-complete','long-empty'].includes(d.cue))
      q.log.sounds.push([d.cue,d.pulseSequence]);
  });
  const send=WebSocket.prototype.send;
  WebSocket.prototype.send=function(raw){
    const cmd=JSON.parse(raw);
    if(cmd.type==='pulse'||cmd.type==='reload')q.log.commands.push([cmd.type,q.welcomes]);
    return send.call(this,raw);
  };
}"""


def trial(browser,url,out,record,side):
    from carryover_scope import OBSERVE
    from eyepiece_touch import READ
    from lastseat_browser import SETTINGS
    from sable_return import PAIR, SEAT, join, wait
    from sidestep_motion import Fingers, point
    size=((320,568),(568,320))[side]
    room='RS-'+token_hex(4)
    errors=[]
    pages=[join(browser,url,room,name,errors,size) for name in ('Cloud','Copper')]
    actor,peer=pages[side],pages[1-side]
    actor.bring_to_front()
    for p in pages:
        wait(p,PAIR+'&&qa.me.weaponReady')
        assert p.evaluate('qa.first.revision')==record['worlds'][WORLD]
        p.evaluate(AUDIT)
    seat=actor.evaluate(SEAT)
    observer=peer.evaluate(SEAT)
    team=seat[3]
    actor.evaluate(OBSERVE)
    touch=Fingers(actor)
    stages={}
    photos={}
    shots=[]

    def states():
        own=actor.evaluate('qa.mag(qa.me)')
        other=peer.evaluate('qa.mag(qa.peer)')
        assert own==other,(team,own,other)
        return own

    def snap(label):
        file=out/f'{team}-{label}.png'
        actor.screenshot(path=file,mask=[actor.locator('#room-display')],mask_color='#303e49')
        photos[file.name]=digest(file)

    def save(label,photo=False):
        wait(actor,'optic.last?.slot===27&&optic.last.sequence===qa.me.pulseSequence')
        actor.evaluate('()=>new Promise(ok=>requestAnimationFrame(()=>requestAnimationFrame(()=>ok())))')
        magazine=states()
        view=actor.evaluate(READ)
        control=actor.evaluate("""()=>{
          const b=document.getElementById('reload-device');
          return {label:b.textContent,disabled:b.getAttribute('aria-disabled')==='true',
                  held:qa.pressed.size,emptyFlag:b.hasAttribute('data-empty')};
        }""")
        keys=['slot','stage','enabled','pressed','tag','mag','draws','projection','reticle',
              'blocked','outside','cover','overlap','sequence']
        row=dict(magazine=magazine,view={k:view[k] for k in keys},control=control,peerMatched=True)
        stages[label]=row
        print(team,label,magazine['ammo'],magazine['pulse'],magazine['starts'],magazine['completed'],
              view['tag'],view['mag'],control['held'],flush=True)
        if photo:snap(label)
        return row

    def tap(key):
        touch.tap(key)

    def scope():
        tap('touch-scope')
        wait(actor,'optic.last?.cross.length===4')

    def fire(n):
        for _ in range(n):
            wait(actor,'qa.me.weaponReady&&!qa.me.longAmmo.reloading')
            seq=actor.evaluate('qa.me.pulseSequence')+1
            tap('use-device')
            wait(actor,f'qa.me.pulseSequence==={seq}')
            wait(peer,f'qa.peer.pulseSequence==={seq}')
            shots.append(states())
        wait(actor,'qa.me.weaponReady')

    def begin():
        tap('reload-device')
        wait(actor,'qa.me.longAmmo.reloading')
        wait(peer,'qa.peer.longAmmo.reloading')

    def finish():
        wait(actor,'!qa.me.longAmmo.reloading')
        wait(peer,'!qa.peer.longAmmo.reloading')
        actor.wait_for_timeout(160)

    tap('loadout-toggle')
    actor.locator('#loadout-options [data-slot="27"]').tap()
    wait(actor,'qa.me.activeSlot===27&&qa.me.weaponReady')
    wait(peer,'qa.peer.activeSlot===27')
    scope()
    save('loaded')
    for n in (3,4):
        fire(n)
        begin()
        finish()
        save('topup-'+str(n))
    fire(5)
    save('reserve',True)

    # Disconnect during a real reload while Fire is still physically down.
    # Close the browser transport only. The game decides which seat to hold.
    begin()
    fx,fy,_=point(actor,'use-device')
    touch.event('Start',1,fx,fy)
    actor.wait_for_timeout(400)
    save('interrupt',True)
    wait(actor,'qa.me.longAmmo.reloading&&qa.me.longAmmo.reloadRemainingMs<=900')
    remaining=actor.evaluate("""()=>{
      const n=qa.me.longAmmo.reloadRemainingMs;
      if(n>0)qa.socket.close(1000);
      return n;
    }""")
    assert 0<remaining<=900
    wait(peer,'qa.state.heldCount===1&&qa.state.activeCount===1')
    actor.locator('#reconnect-game').wait_for(state='visible')
    actor.locator('#reconnect-game').press('Enter')
    try:
        wait(actor,PAIR+'&&qa.welcomes===2&&qa.welcome.returned',12000)
    except Exception:
        print('Return state',actor.evaluate("""[qa.welcomes,qa.welcome?.returned,qa.state.phase,qa.pressed.size,
            document.activeElement.id,document.getElementById('reconnect-game').hidden]"""),errors,flush=True)
        raise
    wait(peer,PAIR)
    returned=actor.evaluate(SEAT)
    assert seat[:-1]==returned[:-1] and seat[-1]!=returned[-1]
    assert peer.evaluate(SEAT)==observer
    actor.wait_for_timeout(250)
    save('returned',True)
    # Let the canceled reload deadline expire before issuing the replacement.
    actor.wait_for_timeout(remaining+100)
    save('settled')
    scope()
    save('reaimed',True)
    begin()
    save('reloading',True)
    finish()
    actor.wait_for_timeout(950)
    save('partial',True)
    touch.event('End',1,fx,fy)
    wait(actor,'!qa.pressed.size')
    actor.wait_for_timeout(250)
    save('released')
    fire(3)
    save('empty',True)
    tap('reload-device')
    actor.wait_for_timeout(260)
    save('no-reserve')
    tap('use-device')
    wait(actor,'qa.me.longAmmo.emptySequence===1')
    wait(peer,'qa.peer.longAmmo.emptySequence===1')
    actor.wait_for_timeout(980)
    save('dry',True)
    assert actor.evaluate(SEAT)==returned and peer.evaluate(SEAT)==observer
    assert actor.evaluate(SETTINGS)==peer.evaluate(SETTINGS)==DEFAULT and not errors
    controls=actor.evaluate('qa.log')
    remote=peer.evaluate('qa.log.sounds')
    print(team,'cues',len(controls['sounds']),len(remote),flush=True)
    for p in pages:p.context.close()
    return dict(team=team,viewport=size,stages=stages,images=photos,shots=shots,
                remainingMs=remaining,sameSeats=True,rotated=True,heldSeat=True,
                controls=controls,peerSounds=remote)


def verify(report):
    """Check the transfer ledger and real camera readings without Chrome."""
    assert report['world']==WORLD and report['sound']==DEFAULT
    assert sorted(r['team'] for r in report['rows'])==['amber','cyan']
    photos=['reserve','interrupt','returned','reaimed','reloading','partial','empty','dry']
    stages=['loaded','topup-3','topup-4','reserve','interrupt','returned','settled',
            'reaimed','reloading','partial','released','empty','no-reserve','dry']

    def expected(pulse,starts,done,reloading=False,dry=False):
        # The two top-ups consume 3 then 4. The last transfer can only
        # consume 3 even though all five slots are free.
        moved=[0,3,7,10][done]
        return dict(slot=27,ammo=[5+moved-pulse,10-moved],pulse=pulse,
                    capacity=5,reloading=reloading,starts=starts,completed=done,empty=int(dry))

    ledger={'loaded':expected(0,0,0),'topup-3':expected(3,1,1),'topup-4':expected(7,2,2),
            'reserve':expected(12,2,2),'interrupt':expected(12,3,2,True),
            'reloading':expected(12,4,2,True),'dry':expected(15,4,3,dry=True)}
    for k in ('returned','settled','reaimed'):ledger[k]=expected(12,3,2)
    for k in ('partial','released'):ledger[k]=expected(12,4,3)
    for k in ('empty','no-reserve'):ledger[k]=expected(15,4,3)
    pulses=[]
    sounds=[]
    commands=[]
    for n in range(1,16):
        fills=int(n>3)+int(n>7)+int(n>12)
        pulses.append(expected(n,fills+int(n>12),fills))
        sounds.append(['pulse',n])
        commands.append(['pulse',1 if n<=12 else 2])
        if n in (3,7,12):
            sounds.append(['long-reload-complete',n])
            commands.append(['reload',1])
            if n==12:commands.append(['reload',2])
    sounds.append(['long-empty',15])
    commands.append(['pulse',2])

    for row in report['rows']:
        team=row['team']
        assert list(row['viewport'])==([320,568] if team=='cyan' else [568,320])
        assert row['sameSeats'] and row['rotated'] and row['heldSeat']
        assert 0<row['remainingMs']<=900
        assert set(row['images'])=={team+'-'+key+'.png' for key in photos}
        assert all(re.fullmatch('[0-9a-f]{64}',sha) for sha in row['images'].values())
        assert row['shots']==pulses
        assert set(row['stages'])==set(stages)
        for key,stage in row['stages'].items():
            magazine=ledger[key]
            assert stage['peerMatched'] and stage['magazine']==magazine,(team,key)
            view=stage['view']
            scoped=key not in ('returned','settled')
            assert view['slot']==27 and view['sequence']==magazine['pulse']
            assert view['projection'] and view['reticle'] and view['enabled']
            assert view['stage']==scoped and view['mag']==(3 if scoped else 1)
            assert view['pressed']==str(scoped).lower() and view['draws']==int(not scoped)
            assert not any(view[k] for k in ('cover','overlap','outside','blocked'))
            control=stage['control']
            loaded,reserve=magazine['ammo']
            reloading=magazine['reloading']
            assert control['disabled']==(reloading or loaded==5 or reserve==0)
            assert control['emptyFlag']==(loaded==0 and not reloading)
            assert f'{loaded}/5 +{reserve}' in control['label']
            assert control['held']==int(key in ('interrupt','returned','settled','reaimed','reloading','partial'))
            expected_tag='Reloading' if reloading else '3× · Drag' if loaded else 'Tap reload' if reserve else 'Empty'
            assert view['tag']==expected_tag
        audit=row['controls']
        assert audit['commands']==commands
        assert audit['sounds']==row['peerSounds']==sounds
        held=audit['edges']
        # The long Fire press begins on the original connection, remains
        # across a scope and reload action and ends on the returned seat.
        down=['pointerdown','use-device',True,1]
        up=['pointerup','use-device',True,2]
        assert held.count(down)==13 and held.count(up)==5
        assert not any(e[0]=='pointercancel' for e in held)
        first=len(held)-1-held[::-1].index(down)
        assert held[first:held.index(up)+1]==[down,
            ['pointerdown','touch-scope',False,2],['pointerup','touch-scope',False,2],
            ['pointerdown','reload-device',False,2],['pointerup','reload-device',False,2],up]


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('game',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--receipt',required=True,type=Path)
    parser.add_argument('--offline',action='store_true')
    args=parser.parse_args()
    game,out=args.game.resolve(),args.out.resolve()
    assert __debug__ and not out.is_relative_to(game)
    record=json.loads(args.receipt.read_bytes())
    if args.offline:
        doc=json.loads((out/'summary.json').read_bytes())
        assert doc['commit']==record['commit'] and doc['archiveSha256']==record['sha256']
        verify(doc)
        for row in doc['rows']:
            for name,stamp in row['images'].items():assert digest(out/name)==stamp
        return
    from playwright.sync_api import expect,sync_playwright
    from verify_web_package import environment,local_game
    expect.set_options(timeout=18000)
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
            url=f'http://127.0.0.1:{server.port}'
            rows=[trial(browser,url,out,record,side) for side in (0,1)]
            report=dict(commit=record['commit'],archiveSha256=record['sha256'],
                        chrome=browser.version,world=WORLD,rows=rows,sound=DEFAULT)
    verify(report)
    raw=json.dumps(report,indent=2)+'\n'
    assert not re.search(r'https?://|@|returnProof|profileId|127[.]0[.]0[.]1|password|localhost|RS-[0-9a-f]{8}',raw,re.I)
    (out/'summary.json').write_text(raw,encoding='utf8')


if __name__=='__main__':
    main()
