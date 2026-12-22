"""Restart a live round during reload, then cross the abandoned deadline and reload again."""
from argparse import ArgumentParser
import json
from pathlib import Path
import re
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory
import traceback

QA=Path(__file__).resolve().parent
sys.path.insert(0,str(QA))
from changeover_tabs import picture
from remainder_scope import DEFAULT,WORLD,digest
from verify_web_package import environment,hashes,local_game

# The tracked player is local on one page and remote on the other. Timing
# comes from the room's state clock, including across the round boundary.
WATCH="""local=>{
  let old,seq;
  qa.begin=()=>{
    old=qa.state.roundId;
    seq=(local?qa.me:qa.peer).pulseSequence+1;
    qa.cut={commands:[],touches:[],cues:[],first:null,last:null,states:0,wrong:0};
  };
  const send=WebSocket.prototype.send;
  WebSocket.prototype.send=function(raw){
    const m=JSON.parse(raw);
    if(qa.cut&&['pulse','reload'].includes(m.type))
      qa.cut.commands.push([m.type,m.seenSlot,qa.state.roundId!==old]);
    return send.call(this,raw);
  };
  addEventListener('pointerdown',e=>{
    const id=e.target.closest('button')?.id;
    if(qa.cut&&['reload-device','use-device'].includes(id))
      qa.cut.touches.push([id,e.isTrusted&&e.pointerType==='touch',qa.state.roundId!==old]);
  },true);
  addEventListener('prism:audio-cue',({detail:d})=>{
    if(qa.cut&&['pulse','long-empty','long-reload-complete'].includes(d.cue))
      qa.cut.cues.push([d.cue,d.slot,d.pulseSequence,d.actorId===(local?qa.me:qa.peer).id,
                        qa.state.roundId!==old]);
  });
  qa.socket.addEventListener('message',e=>{
    const q=qa.cut,s=JSON.parse(e.data);
    if(!q||q.fresh||s.type!=='state'||s.roundId===old)return;
    const p=s.players.find(x=>x.id===(local?qa.me:qa.peer).id),a=p?.longAmmo;
    q.first??=s.inputTimeMs;
    q.last=s.inputTimeMs;
    q.states++;
    if(!a||s.activeCount!==2||s.heldCount||p.pulseSequence!==seq||a.reloading||
       a.reloadRemainingMs||a.reloadStartedSequence||a.reloadCompletedSequence||
       a.loaded!==a.capacity||a.reserve!==a.capacity*2)q.wrong++;
  });
  qa.read=()=>{
    const p=local?qa.me:qa.peer,a=p.longAmmo,own=qa.me.longAmmo;
    const b=document.getElementById('reload-device');
    const status=document.getElementById('pulse-status').textContent;
    const meter=b.style.getPropertyValue('--reload-progress');
    const label=b.textContent;
    return {ms:qa.state.inputTimeMs,left:a.reloadRemainingMs,duration:a.reloadDurationMs,
      mag:[p.activeSlot,p.pulseSequence,a.loaded,a.reserve,a.reloadStartedSequence,
           a.reloadCompletedSequence,a.reloading],
      hud:[label.startsWith('Reloading'),status==='Reloading',b.getAttribute('aria-disabled')==='true',
           label.includes(own.loaded+'/'+own.capacity+' +'+own.reserve),b.hasAttribute('data-empty')],
      progress:meter?Math.round(parseFloat(meter)*10):null};
  };
}"""


def exercise(browser,url,out,receipt,team):
    from carryover_scope import OBSERVE
    from gapreset_scope import PHOTO
    from lastseat_browser import SETTINGS
    from sable_return import PAIR,SEAT,join,wait
    from sidestep_motion import Fingers
    errors=[]
    size=(568,320) if team=='amber' else (320,568)
    room='RC-'+token_hex(4)
    def enter(name):
        return join(browser,url,room,name,errors,size)

    host,actor=enter('Cloud'),enter('Copper')
    for p in (host,actor):
        wait(p,PAIR)
    if team=='cyan':
        # Transfer the host role using Leave, then take the open Cyan seat.
        host.locator('#leave').tap()
        host.locator('#match').wait_for(state='hidden')
        host.context.close()
        host=actor
        wait(host,'qa.state.phase==="waiting"&&qa.state.hostId===qa.me.id')
        actor=enter('Brook')
    for p in (host,actor):
        wait(p,PAIR+'&&qa.me.weaponReady')
        assert p.evaluate('qa.first.revision')==receipt['worlds'][WORLD]
        assert p.evaluate(SETTINGS)==DEFAULT
        p.evaluate(WATCH,p==actor)
    assert actor.evaluate('qa.me.team')==team and host.evaluate('qa.state.hostId===qa.me.id')
    host.locator('#match-help').tap()
    command=host.locator('#room-command')
    command.wait_for(state='visible')
    actor.bring_to_front()
    actor.evaluate(OBSERVE)
    hand=Fingers(actor)
    images={}
    def case(slot):
        command.fill('new round')
        actor.bring_to_front()
        if actor.locator('#resume').is_visible():
            actor.locator('#resume').tap()
        pair=(actor,host)
        seats=[p.evaluate(SEAT) for p in pair]
        for p in pair:
            p.evaluate('qa.begin()')
        seq=actor.evaluate('qa.me.pulseSequence')
        stages={}

        def both(test):
            wait(actor,test.replace('@','qa.me'))
            wait(host,test.replace('@','qa.peer'))

        def select():
            if actor.evaluate('qa.me.activeSlot')!=slot:
                hand.tap('loadout-toggle')
                actor.locator(f'#loadout-options [data-slot="{slot}"]').tap()
            both(f'@.activeSlot==={slot}&&@.weaponReady')
            wait(actor,f'optic.last?.slot==={slot}')

        def snap(tag,photo=False):
            views=[p.evaluate('qa.read()') for p in pair]
            assert views[0]['mag']==views[1]['mag']
            stages[tag]=dict(actor=views[0],observer=views[1],
                             scoped=actor.evaluate('optic.last.cross.length===4'))
            if photo:
                name=f'{team}-{slot}-{tag}.webp'
                images[name]=picture(out,name,actor.evaluate(PHOTO))
            return views[0]

        def reload(n):
            hand.tap('use-device')
            both(f'@.pulseSequence==={n}&&@.weaponReady')
            hand.tap('reload-device')
            both('@.longAmmo.reloading&&@.longAmmo.reloadRemainingMs<@.longAmmo.reloadDurationMs-130')
            wait(actor,"document.getElementById('pulse-status').textContent==='Reloading'")

        select()
        if slot==27:
            hand.tap('touch-scope')
            wait(actor,'optic.last?.cross.length===4')
        snap('initial')
        reload(seq+1)
        during=snap('during',True)
        due=during['ms']+during['left']
        command.press('Enter')
        for p,seat in zip(pair,seats):
            p.wait_for_function('r=>qa.state.roundId!==r&&qa.state.phase==="playing"',arg=seat[0])
            assert p.evaluate(SEAT)[1:]==seat[1:]
        assert actor.evaluate(SEAT)[0]==host.evaluate(SEAT)[0]
        wait(actor,"optic.last.slot===19&&document.getElementById('pulse-status').textContent==='Ready'")
        snap('reset',True)
        # Return to the exact same slot before its old deadline. Watch every
        # state on both seats until past that deadline, without an input.
        select()
        armed=snap('reselected')
        assert armed['ms']<due
        both(f'qa.state.inputTimeMs>={due+240}')
        snap('expired')
        for p in pair:
            assert p.evaluate("qa.cut.cues.length===1&&qa.cut.cues[0][0]==='pulse'")
            p.evaluate('qa.cut.fresh=true')
        reload(seq+2)
        snap('reloading')
        both('@.longAmmo.reloadCompletedSequence===1&&!@.longAmmo.reloading')
        actor.wait_for_timeout(290)
        fresh=snap('fresh',True)
        client,observer=[p.evaluate('qa.cut') for p in pair]
        print(team,slot,during['mag'],armed['mag'],fresh['mag'],client,observer,flush=True)
        for p in pair:
            assert p.evaluate('qa.pressed.size===0')
            p.evaluate('qa.cut=null')
        return dict(slot=slot,deadline=due,stages=stages,actor=client,observer=observer,
                    sameSeats=True,roundChanged=True)

    cases=[case(slot) for slot in (27,19)]
    for p in (host,actor):
        assert p.evaluate(SETTINGS)==DEFAULT
        p.context.close()
    assert not errors
    return dict(team=team,viewport=list(size),cases=cases,images=images)


def verify(data,folder):
    """Replay the two independent game-state streams and saved canvases offline."""
    if not __debug__:
        raise RuntimeError('Enable assertions')
    folder=Path(folder)
    assert not re.search(r'https?://|wss?://|@|returnProof|resumeProof|profileId|127[.]0[.]0[.]1|password|localhost|cookie|token|RC-[0-9a-f]{8}',json.dumps(data),re.I)
    assert re.fullmatch('[0-9a-f]{40}',data['commit']) and re.fullmatch(r'\d+(?:\.\d+){3}',data['chrome'])
    for k in ('archiveSha256','serverSha256','inventorySha256','revision'):
        assert re.fullmatch('[0-9a-f]{64}',data[k])
    assert data['sound']==DEFAULT and data['world']==WORLD=='depot'
    assert [(t['team'],t['viewport']) for t in data['rows']]==[('amber',[568,320]),('cyan',[320,568])]
    observed=0
    for row in data['rows']:
        names=set()
        assert [c['slot'] for c in row['cases']]==[27,19]
        for c in row['cases']:
            slot=c['slot']
            n,seq=(5,1) if slot==27 else (12,3)
            due=c['deadline']
            assert c['sameSeats'] and c['roundChanged']
            mags=dict(initial=[slot,seq-1,n,2*n,0,0,False],
                      during=[slot,seq,n-1,2*n,1,0,True],
                      reset=[19,seq,12,24,0,0,False],
                      reselected=[slot,seq,n,2*n,0,0,False],
                      expired=[slot,seq,n,2*n,0,0,False],
                      reloading=[slot,seq+1,n-1,2*n,1,0,True],
                      fresh=[slot,seq+1,n,2*n-1,1,1,False])
            stages=c['stages']
            assert set(stages)==set(mags)
            for role in ('actor','observer'):
                p=c[role]
                local=role=='actor'
                assert p['commands']==([[cmd,slot,r] for r in (False,True) for cmd in ('pulse','reload')] if local else [])
                assert p['touches']==([[key,True,r] for r in (False,True) for key in ('use-device','reload-device')] if local else [])
                assert p['cues']==[['pulse',slot,seq,True,False],['pulse',slot,seq+1,True,True],
                                   ['long-reload-complete',slot,seq+1,True,True]]
                assert p['states']>=3 and p['wrong']==0 and p['fresh']
                observed+=p['states']
                times={}
                for tag,mag in mags.items():
                    v=stages[tag][role]
                    times[tag]=v['ms']
                    active=local and mag[-1]
                    assert v['mag']==mag and v['duration']==(1780 if mag[0]==27 else 1200)
                    assert stages[tag]['scoped']==(slot==27 and tag in ('initial','during'))
                    assert v['hud']==[active,active,True,True,False],(slot,tag,role,v['hud'])
                    assert (0<v['left']<v['duration']) if mag[-1] else v['left']==0
                    if active:
                        assert abs(v['progress']-1000*(1-v['left']/v['duration']))<=1
                    else:
                        assert v['progress'] is None
                assert list(times.values())==sorted(times.values())
                assert abs(times['during']+stages['during'][role]['left']-due)<=1
                assert times['during']<p['first']<=times['reset']<=times['reselected']<due
                assert due+240<=times['expired']<=p['last']<times['reloading']
                assert times['fresh']>=times['reloading']+stages['reloading'][role]['left']
            names.update(f"{row['team']}-{slot}-{tag}.webp" for tag in ('during','reset','fresh'))
        assert set(row['images'])==names
        for name,stamp in row['images'].items():
            file=folder/name
            assert digest(file)==stamp and file.read_bytes()[8:12]==b'WEBP'
    return dict(interrupted=4,states=observed,staleCues=0,freshReloads=4,freshReloadCues=8,images=12)


def run(game,receipt,out):
    from playwright.sync_api import sync_playwright
    inventory=game/'SHA256SUMS'
    assert digest(inventory)==receipt['inventorySha256']
    assert digest(game/'PrismYard.Server.dll')==receipt['serverSha256']
    assert hashes(game)==dict({s[66:]:s[:64] for s in inventory.read_text('utf8').splitlines()},
                              SHA256SUMS=receipt['inventorySha256'])
    out.mkdir(exist_ok=False,parents=True)
    with TemporaryDirectory(prefix='arda-reloadcut-') as tmp,sync_playwright() as pw:
        work=Path(tmp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(
                channel='chrome',args=['--mute-audio','--disable-background-networking']) as browser:
            url=f'http://127.0.0.1:{server.port}'
            rows=[exercise(browser,url,out,receipt,team) for team in ('amber','cyan')]
            return dict(commit=receipt['commit'],archiveSha256=receipt['sha256'],chrome=browser.version,
                        serverSha256=receipt['serverSha256'],inventorySha256=receipt['inventorySha256'],
                        sound=DEFAULT,world=WORLD,revision=receipt['worlds'][WORLD],rows=rows)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for arg in ('game','receipt','out'):
        parser.add_argument(arg,type=Path)
    args=parser.parse_args()
    if not __debug__ or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and use an unused output directory.')
    try:
        report=run(args.game.resolve(),json.loads(args.receipt.read_bytes()),args.out.resolve())
        print(verify(report,args.out))
        (args.out/'summary.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
    except Exception as error:
        frames=[f'{Path(f.filename).name}:{f.lineno}' for f in traceback.extract_tb(error.__traceback__)
                if Path(f.filename).parent==QA]
        sys.exit(f'Reload check failed ({type(error).__name__}) at {" > ".join(frames)}')
