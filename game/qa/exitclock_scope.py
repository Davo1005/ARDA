"""Time the first three scoped AWP touch shots and a reload, with one deliberately late poll."""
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
from remainder_scope import DEFAULT,WORLD,digest
from verify_web_package import environment,hashes,local_game

# Record native state changes and audio events independently. A shared
# relative Chrome time origin keeps client timings comparable without storing
# wall clock times, names, proofs, packet bodies or account/room identifiers.
TRACK="""([base,local])=>{
  const ms=()=>Math.round(performance.timeOrigin+performance.now()-base);
  const watch=local?qa.me:qa.peer;
  const q=window.probe={commands:[],edges:[],cues:[],states:[],wrong:0,maxGap:0};
  let last=ms(),prev;
  function state(p){
    const a=p.longAmmo,t=ms();
    q.maxGap=Math.max(q.maxGap,t-last);last=t;
    const counters=[p.pulseSequence,a.loaded,a.reserve,a.reloadStartedSequence,
      a.reloadCompletedSequence,a.reloading,p.weaponReady];
    if(prev!==JSON.stringify(counters)){
      q.states.push([t,...counters]);
      prev=JSON.stringify(counters);
    }
  }
  state(watch);
  qa.socket.addEventListener('message',e=>{
    const s=JSON.parse(e.data);
    if(s.type!=='state')return;
    const p=s.players.find(x=>x.id===watch.id);
    if(!e.isTrusted||s.activeCount!==2||s.heldCount||!p||p.activeSlot!==27||
       p.spawnSequence!==watch.spawnSequence||s.phase!=='playing'){q.wrong++;return}
    state(p);
  },true);
  for(const type of ['pointerdown','pointerup','pointercancel']){
    addEventListener(type,e=>{
      const id=e.target.closest('button')?.id;
      const action=id==='use-device'?'pulse':id==='reload-device'?'reload':'other';
      q.edges.push([ms(),type,action,e.isTrusted&&e.pointerType==='touch'&&e.isPrimary,
        qa.me.weaponReady,ms()-last,document.getElementById('stage').hasAttribute('data-scoped')]);
    },true);
  }
  const send=qa.socket.send;
  qa.socket.send=function(raw){
    const m=JSON.parse(raw);
    if(['pulse','reload','equip'].includes(m.type))
      q.commands.push([ms(),m.type,m.seenSlot,m.sequence,qa.me.pulseSequence,
        m.seenSpawn===watch.spawnSequence&&m.seenEquip===watch.equipSequence]);
    return send.call(this,raw);
  };
  addEventListener('prism:audio-cue',({detail:d})=>{
    if(['pulse','long-reload-complete','long-empty'].includes(d.cue))
      q.cues.push([ms(),d.cue,d.pulseSequence,d.slot,d.actorId===watch.id]);
  });
  q.poll=()=>{
    const a=(local?qa.me:qa.peer).longAmmo;
    return [ms(),a.reloading,a.reloadStartedSequence,a.reloadCompletedSequence];
  };
}"""


def trial(browser,url,receipt):
    from carryover_scope import OBSERVE
    from eyepiece_touch import READ
    from lastseat_browser import SETTINGS
    from sable_return import PAIR,join,wait
    from sidestep_motion import Fingers
    errors=[]
    room='EC-'+token_hex(4)
    pages=[join(browser,url,room,name,errors,(320,568)) for name in ('Cloud','Copper')]
    actor,peer=pages
    actor.bring_to_front()
    for p in pages:
        wait(p,PAIR+'&&qa.me.weaponReady&&qa.socket')
        assert p.evaluate('qa.first.revision')==receipt['worlds'][WORLD]
    assert actor.evaluate('qa.me.team')=='cyan'
    actor.evaluate(OBSERVE)
    finger=Fingers(actor)
    finger.tap('loadout-toggle')
    actor.locator('#loadout-options [data-slot="27"]').tap()
    wait(actor,'qa.me.activeSlot===27&&qa.me.weaponReady')
    wait(peer,'qa.peer.activeSlot===27&&qa.peer.weaponReady')
    finger.tap('touch-scope')
    wait(actor,'optic.last?.cross.length===4')

    def optic():
        r=actor.evaluate(READ)
        return [r[k] for k in ('slot','sequence','mag','stage','projection','reticle','draws')]

    before=optic()
    origin=actor.evaluate('performance.timeOrigin+performance.now()')
    for p in pages:
        p.evaluate(TRACK,[origin,p==actor])
    try:
        for n in (1,2,3):
            wait(actor,'qa.me.weaponReady&&!qa.me.longAmmo.reloading')
            finger.tap('use-device')
            wait(actor,f'qa.me.pulseSequence==={n}')
            wait(peer,f'qa.peer.pulseSequence==={n}')
        wait(actor,'qa.me.weaponReady')
        finger.tap('reload-device')
        # Keep a normal actor poll, but defer the observer poll until both
        # sockets have independently recorded a full reload and its cue.
        wait(actor,'qa.me.longAmmo.reloading||qa.me.longAmmo.reloadCompletedSequence===1')
        early=actor.evaluate('probe.poll()')
        for p in pages:
            wait(p,'probe.states.at(-1)[5]===1&&probe.cues.length>=4')
        actor.wait_for_timeout(120)
        late=peer.evaluate('probe.poll()')
        wait(actor,'optic.last?.sequence===3')
        for p in pages:
            assert p.evaluate(SETTINGS)==DEFAULT and p.evaluate('qa.pressed.size===0&&qa.welcomes===1')
        assert not errors
        return dict(actor=actor.evaluate('probe'),peer=peer.evaluate('probe'),
                    early=early,late=late,optics=[before,optic()])
    except Exception:
        for p in pages:
            if not p.is_closed():
                print('Actor' if p==actor else 'Observer',p.evaluate('probe'),flush=True)
        raise
    finally:
        for p in pages:
            p.context.close()


def verify(data,folder):
    """Replay both timed event streams without a game process or browser."""
    if not __debug__:
        raise RuntimeError('Enable assertions')
    assert not re.search(r'https?://|wss?://|@|returnProof|resumeProof|profileId|127[.]0[.]0[.]1|password|localhost|cookie|token|EC-[0-9a-f]{8}',json.dumps(data),re.I)
    assert re.fullmatch('[0-9a-f]{40}',data['commit'])
    assert re.fullmatch(r'\d+(?:\.\d+){3}',data['chrome'])
    for key in ('archiveSha256','serverSha256','revision'):
        assert re.fullmatch('[0-9a-f]{64}',data[key])
    assert data['world']==WORLD and data['sound']==DEFAULT
    assert data['optics']==[[27,n,3,True,True,True,0] for n in (0,3)]
    actor,peer=data['actor'],data['peer']
    assert peer['commands']==peer['edges']==[]
    cmds=actor['commands']
    assert [c[1] for c in cmds]==['pulse']*3+['reload']
    seq=0
    for i,c in enumerate(cmds):
        down,up=actor['edges'][2*i:2*i+2]
        assert down[1:5]==['pointerdown',c[1],True,True]
        assert up[1:4]==['pointerup',c[1],True]
        assert down[6] and up[6] and down[5]>=0 and up[5]>=0
        assert c[0]>=down[0] and c[2]==27 and c[3]>seq and c[4:]==[i,True]
        seq=c[3]
    assert len(actor['edges'])==8
    states=[[0,5,10,0,0,False,True]]
    for n in (1,2,3):
        states.extend([n,5-n,10,0,0,False,ready] for ready in (False,True))
    states.extend([[3,2,10,1,0,True,True],[3,5,7,1,1,False,True]])
    cues=[['pulse',n,27,True] for n in (1,2,3)]+[['long-reload-complete',3,27,True]]
    result={}
    for label,p in [('actor',actor),('peer',peer)]:
        assert p['wrong']==0 and p['maxGap']>0
        for key in ('commands','edges','states','cues'):
            times=[row[0] for row in p[key]]
            assert times==sorted(times) and all(type(t)==int and t>=0 for t in times)
        assert [r[1:] for r in p['states']]==states,label
        assert [r[1:] for r in p['cues']]==cues,label
        ack=[p['states'][i][0] for i in (1,3,5,7)]
        done=p['states'][-1][0]
        assert done>ack[3]
        assert all(c[0]<=a and c[0]<=cue[0] for c,a,cue in zip(cmds,ack,p['cues']))
        result[label]=dict(acceptedMs=[a-c[0] for c,a in zip(cmds,ack)],
                           cueMs=[e[0]-c[0] for c,e in zip(cmds,p['cues'])],
                           reloadMs=done-ack[3],maxGapMs=p['maxGap'])
    early,late=data['early'],data['late']
    assert early[1:]==[True,1,0] and actor['states'][-2][0]<=early[0]<=actor['states'][-1][0]
    assert late[1:]==[False,1,1] and late[0]>max(p['states'][-1][0] for p in (actor,peer))
    return dict(result,shots=3,lateByMs=late[0]-peer['states'][-1][0])


def run(game,receipt,out):
    from playwright.sync_api import sync_playwright
    inventory=game/'SHA256SUMS'
    assert digest(inventory)==receipt['inventorySha256']
    assert digest(game/'PrismYard.Server.dll')==receipt['serverSha256']
    assert hashes(game)==dict({s[66:]:s[:64] for s in inventory.read_text('utf8').splitlines()},
                              SHA256SUMS=receipt['inventorySha256'])
    out.mkdir(exist_ok=False,parents=True)
    with TemporaryDirectory(prefix='arda-scope-') as tmp,sync_playwright() as pw:
        work=Path(tmp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(
                channel='chrome',args=['--mute-audio','--disable-background-networking']) as browser:
            result=trial(browser,f'http://127.0.0.1:{server.port}',receipt)
            return dict(commit=receipt['commit'],archiveSha256=receipt['sha256'],chrome=browser.version,
                        serverSha256=receipt['serverSha256'],sound=DEFAULT,world=WORLD,
                        revision=receipt['worlds'][WORLD],**result)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for arg in ('game','receipt','out'):
        parser.add_argument(arg,type=Path)
    args=parser.parse_args()
    if not __debug__ or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and use an unused output directory.')
    try:
        report=run(args.game.resolve(),json.loads(args.receipt.read_bytes()),args.out.resolve())
        (args.out/'summary.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
        print(verify(report,args.out))
    except Exception as error:
        frames=[f'{Path(f.filename).name}:{f.lineno}' for f in traceback.extract_tb(error.__traceback__)
                if Path(f.filename).parent==QA]
        sys.exit(f'Scope check failed ({type(error).__name__}) at {" > ".join(frames)}')
