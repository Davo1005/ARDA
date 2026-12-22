"""Track real two-player touch fire and equip on both sides of the connection."""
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
from roundtrip_series import TEAMS,digest
from verify_web_package import environment,hashes,local_game

SLOTS=(19,24,33,20)
SIZES=((568,320),(320,568))
THROTTLE=4

# qa.state receives each parsed wire snapshot before the game client sees it.
# Observe both sockets separately without delaying, changing or resending frames.
WATCH="""()=>{
  const q=window.swap={};
  let current=qa.state,begin,team,last=performance.now(),previous;
  const ms=()=>Math.round(performance.now()-begin);
  const sample=s=>{
    if(!team)return;
    const p=s.players.find(x=>x.team===team),a=p.longAmmo,u=p.lastLongUse;
    const row=[p.activeSlot,p.pulseSequence,a.loaded,a.reserve,p.weaponReady,p.feedback===0,
      u?.slot??null,u?.outcome??null];
    const sig=JSON.stringify(row);
    if(sig!==previous)q.edges.push([ms(),...row]);
    previous=sig;
  };
  Object.defineProperty(qa,'state',{get(){return current},set(s){
    current=s;
    last=performance.now();
    sample(s);
  }});
  q.start=t=>{
    team=t;begin=performance.now();previous=null;
    q.edges=[];q.cues=[];q.commands=[];q.gaps=[];q.cancel=0;
    sample(current);
  };
  addEventListener('prism:audio-cue',({detail:d})=>{
    if(team)q.cues.push([d.cue,current.players.find(p=>p.id===d.actorId)?.team,d.slot,d.pulseSequence]);
  });
  const send=WebSocket.prototype.send;
  WebSocket.prototype.send=function(raw){
    const c=JSON.parse(raw);
    if(team&&['pulse','equip','reload'].includes(c.type))
      q.commands.push([ms(),c.type,c.slot??null]);
    return send.apply(this,arguments);
  };
  addEventListener('pointerdown',e=>{
    if(team)q.gaps.push(Math.round(performance.now()-last));
  },true);
  addEventListener('pointercancel',()=>{if(team)q.cancel++},true);
  q.done=()=>{
    const {edges,cues,commands,gaps,cancel}=q;
    team=null;
    return {edges,cues,commands,gaps,cancel,held:qa.pressed.size,coarse:qa.touch,
      released:!document.getElementById('released').hidden,welcomes:qa.welcomes};
  };
}"""


def exercise(actor,peer,side,rows):
    from deckview_rotate import rotate
    from shoulder_room import focus,wait
    from eyepiece_rapid import OBSERVE
    focus(actor)
    rotate(actor,SIZES[side])
    actor.evaluate(OBSERVE)
    team=TEAMS[side]
    cdp=actor.context.new_cdp_session(actor)
    cdp.send('Emulation.setCPUThrottlingRate',{'rate':THROTTLE})
    try:
        for i,slot in enumerate(SLOTS):
            target=SLOTS[(i+1)%len(SLOTS)]
            wait(actor,f'qa.me.activeSlot==={slot}&&qa.me.weaponReady&&qa.me.feedback===0')
            wait(peer,f'qa.peer.activeSlot==={slot}&&qa.peer.weaponReady&&qa.peer.feedback===0')
            peer.evaluate('swap.start',team)
            actor.evaluate('swap.start',team)
            start=actor.evaluate('rapid.start()')
            seq=start['pulse']+1
            steps=['#use-device','#loadout-toggle',f'#loadout-options [data-slot="{target}"]']
            stage='fire'
            try:
                for stage,selector in zip(('fire','rack','tile'),steps):
                    actor.locator(selector).tap(timeout=2500)
                for page,who in ((actor,'me'),(peer,'peer')):
                    stage=who
                    obj='qa.'+who
                    wait(page,f'{obj}.pulseSequence>={seq}&&{obj}.feedback===0&&'
                              f'{obj}.activeSlot==={target}&&{obj}.weaponReady')
                stage='complete'
            finally:
                result=actor.evaluate('rapid.result()')
                for change in result['changes']:
                    for name in ('x','z','spawn'):
                        del change[name]
                row=dict(team=team,size=list(SIZES[side]),slot=slot,target=target,stage=stage,
                         taps=result,actor=actor.evaluate('swap.done()'),peer=peer.evaluate('swap.done()'))
                rows.append(row)
                if stage!='complete':
                    print(json.dumps(row),flush=True)
    finally:
        cdp.send('Emulation.setCPUThrottlingRate',{'rate':1})
        cdp.detach()


def verify(data,folder):
    """Replay the checks offline with the standard library."""
    if not __debug__:
        raise RuntimeError('Enable assertions')
    folder=Path(folder)
    assert not re.search(r'https?://|wss?://|@|returnProof|resumeProof|profileId|127[.]0[.]0[.]1|password|localhost|cookie|token|SW-[0-9a-f]{8}',json.dumps(data),re.I)
    assert re.fullmatch('[0-9a-f]{40}',data['commit'])
    assert re.fullmatch('[0-9a-f]{64}',data['archiveSha256'])
    assert re.fullmatch(r'\d+(?:\.\d+){3}',data['chrome']) and data['loopbackOnly']
    assert data['sound']==[65,False,False,False] and data['cpuThrottle']==THROTTLE
    assert len(data['rows'])==8
    caps={19:12,24:18,33:12,20:6}
    gaps=[]
    for n,row in enumerate(data['rows']):
        side,i=divmod(n,4)
        team=TEAMS[side]
        slot,target=SLOTS[i],SLOTS[(i+1)%4]
        assert row['team']==team and row['size']==list(SIZES[side])
        assert row['slot']==slot and row['target']==target and row['stage']=='complete'
        taps=row['taps']
        assert taps['touches']==[name for name,_ in taps['clicks']]==['use-device','loadout-toggle',f'tile-{target}']
        assert taps['commands']==['pulse',f'equip-{target}'] and not taps['moves']
        assert [c['open'] for c in taps['changes']]==[True,False]
        assert not taps['prematureFocus'] and taps['closed'] and taps['resumed']
        assert taps['pulseAfter']==i+1 and taps['selected']==target
        actor,peer=row['actor'],row['peer']
        assert len(actor['gaps'])==3 and not peer['gaps']
        gaps.extend(actor['gaps'])
        assert [c[1:] for c in actor['commands']]==[['pulse',None],['equip',target]]
        assert not peer['commands']
        assert [e[1:] for e in actor['edges']]==[e[1:] for e in peer['edges']]
        for client in [actor,peer]:
            assert client['coarse'] and client['welcomes']==1 and not client['held'] and not client['cancel']
            assert client['cues']==[['pulse',team,slot,i+1],['swap',team,target,i+1]]
            edges=client['edges']
            assert edges[0][1:7]==[slot,i,caps[slot],2*caps[slot],True,True]
            assert len(edges)>=3 and edges[-1][5:7]==[True,True]
            assert edges[1][1]==slot and edges[-1][1]==target
            switched=False
            for a,b in zip(edges,edges[1:]):
                ms,current,pulse,loaded,reserve,ready,quiet,source,outcome=b
                assert ms>=a[0] and pulse==i+1 and source==slot and outcome in ('hit','miss')
                assert current in (slot,target) and (not switched or current==target)
                switched=current==target
                assert reserve==2*caps[current]
                assert loaded==caps[current]-int(current in SLOTS[:i+1])
        assert not actor['released']
        fired,equipped=actor['commands']
        assert fired[0]<=actor['edges'][1][0]
        assert equipped[0]<=next(e[0] for e in actor['edges'] if e[1]==target)
    return dict(shots=8,equips=8,taps=24,cuesPerSeat=16,duplicates=0,maxStateAgeMs=max(gaps))


def run(game,receipt,out):
    from playwright.sync_api import sync_playwright
    inventory=game/'SHA256SUMS'
    assert digest(inventory)==receipt['inventorySha256']
    assert digest(game/'PrismYard.Server.dll')==receipt['serverSha256']
    assert hashes(game)==dict({s[66:]:s[:64] for s in inventory.read_text('utf8').splitlines()},
                              SHA256SUMS=receipt['inventorySha256'])
    out.mkdir(exist_ok=False,parents=True)
    with TemporaryDirectory(prefix='arda-exitclock-') as tmp,sync_playwright() as pw:
        work=Path(tmp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(
                channel='chrome',args=['--mute-audio','--disable-background-networking']) as browser:
            url=f'http://127.0.0.1:{server.port}'
            from deckview_rotate import join
            from turnback_room import PAIR,wait
            from lastseat_browser import DEFAULT,SETTINGS
            errors,rows=[],[]
            room='SW-'+token_hex(4)
            tabs=[join(browser,url,room,name,errors,(390,844)) for name in ('Cloud','Copper')]
            for p in tabs:
                wait(p,PAIR)
                p.evaluate(WATCH)
            for i in range(2):
                exercise(tabs[i],tabs[1-i],i,rows)
            assert not errors and all(p.evaluate(SETTINGS)==DEFAULT for p in tabs)
            return dict(commit=receipt['commit'],archiveSha256=receipt['sha256'],chrome=browser.version,
                        loopbackOnly=True,sound=DEFAULT,rows=rows,cpuThrottle=THROTTLE)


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
        (args.out/'summary.json').write_bytes((json.dumps(report,separators=(',',':'))+'\n').encode())
    except Exception as error:
        frames=[f'{Path(f.filename).name}:{f.lineno}' for f in traceback.extract_tb(error.__traceback__)
                if Path(f.filename).parent==QA]
        sys.exit(f'Touch swap failed ({type(error).__name__}) at {" > ".join(frames)}')
