"""Reload a verified player's tab with the first map still pending, then reclaim the held seat."""
from argparse import ArgumentParser
import json
from pathlib import Path
import re
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory
from time import monotonic
import traceback

QA=Path(__file__).resolve().parent
sys.path.insert(0,str(QA))
from carryover_progress import account_id,register
from changeover_tabs import EQUIP,FINISH,STARTER,STATE,WATCH,picture
from changeover_retry import PROOF
from lastseat_browser import DEFAULT,SETTINGS
from roundtrip_series import TEAMS,digest,focus,setup
from verify_web_package import environment,hashes,local_game

# Hold delivery of the first real map response until its own request signal
# aborts. The old document records only flags and counters on native pagehide.
DELAY="""()=>{
  const key='qa.turnstile';
  const get=window.fetch;
  let q;
  window.fetch=async function(input,opts){
    const url=new URL(input.url??input,location.href);
    if(!changed.welcomes||q||url.pathname!=='/api/arena')return get.apply(this,arguments);
    const response=await get.apply(this,arguments);
    const data=await response.clone().json();
    const signal=opts.signal;
    q=window.delayed={status:response.status,revision:data.mapRevision,aborted:signal.aborted};
    return new Promise((_,reject)=>signal.addEventListener('abort',()=>{
      q.aborted=true;
      reject(signal.reason);
    },{once:true}));
  };
  addEventListener('pagehide',e=>{
    const {frames,welcomes,cues,returned}=changed;
    sessionStorage.setItem(key,JSON.stringify({...q,frames,welcomes,cues,returned,
      native:e.isTrusted,persisted:e.persisted,sent:audit.sent.length}));
  },{once:true});
}"""
READ="""()=>({
    focus:document.activeElement.id,loading:!document.getElementById('leave-loading').hidden,
    match:!document.getElementById('match').hidden,
    retry:document.getElementById('reconnect-game').checkVisibility()&&
          !document.getElementById('reconnect-game').disabled,
    clear:document.getElementById('join-error').hidden
})"""
SEAT="""()=>[audit.state.roundId,audit.state.matchId,audit.id,audit.me.team,
    audit.state.players.find(p=>p.id!==audit.id).id]"""
PAIR="""audit.state?.phase==='playing'&&audit.state.activeCount===2&&audit.state.heldCount===0&&
    audit.state.players.length===2&&audit.state.players.every(p=>!p.isBot&&p.weaponReady)"""
ACTS="audit.sent.map(a=>a[1])"


def trial(browser,url,out,side):
    def create(p,origin):
        register(p,origin)
        p.evaluate(EQUIP,[[19,STARTER]])

    errors=[]
    tabs=setup(browser,url,errors,create)
    actor,peer=tabs[side],tabs[1-side]
    team,other=TEAMS[side],TEAMS[1-side]
    room='TH-'+token_hex(4).upper()
    owner=account_id(actor,url)
    images={}
    def snap(p,tag):
        view=p.evaluate('changed.inspect()')
        name=f'{team}-{tag}.webp'
        images[name]=picture(out,name,view.pop('image'))
        return view

    def occupancy():
        r=peer.request.get(url+'/api/rooms/'+room+'/access').json()
        return [r['activeCount'],r['heldCount']]

    def agree():
        state=actor.evaluate(STATE)
        assert state==peer.evaluate(STATE)
        return state

    def fire(p,who):
        p.keyboard.press('Space')
        for t in tabs:
            t.wait_for_function("team=>audit.state.players.some(p=>p.team===team&&p.pulseSequence===1&&p.weaponReady)",
                                arg=who)
        return agree()

    for i,p in enumerate(tabs):
        assert p.evaluate(SETTINGS)==DEFAULT and p.evaluate(FINISH,STARTER)
        p.evaluate(WATCH,STARTER)
        if p==actor:
            p.evaluate(DELAY)
        if i==0:
            mode=p.locator('[name="gameMode"][value="casual"]')
            if not mode.is_visible():
                p.locator('#panorama-mode-menu summary').click()
            mode.check()
            p.locator('#team-size').select_option('1')
        p.locator('#room-code').fill(room)
        p.locator('#join').click()
        p.wait_for_function('changed.welcomes===1')
    for p in tabs:
        p.wait_for_function(PAIR)
    actor.wait_for_function("window.delayed&&!delayed.aborted")
    peer.wait_for_function("changed.frames>=2")
    focus(peer)
    old,other_seat=(p.evaluate(SEAT) for p in (actor,peer))
    proof=actor.evaluate(PROOF)
    assert proof and actor.evaluate('!changed.returned')
    window=actor.evaluate("JSON.parse(sessionStorage.getItem('prism-yard.room-return.v1')).returnWindowSeconds")
    first=fire(peer,other)
    witness=snap(peer,'pending')
    actor.bring_to_front()
    loading=actor.evaluate(READ)
    assert actor.evaluate("changed.frames===0&&!delayed.aborted")
    print(team,loading,first,flush=True)
    start=monotonic()
    actor.reload(wait_until='domcontentloaded')
    if actor.locator('#arda-intro-skip').is_visible():
        actor.locator('#arda-intro-skip').click()
    actor.locator('#reconnect-game').wait_for(state='visible')
    peer.wait_for_function('audit.state.activeCount===1&&audit.state.heldCount===1')
    held=occupancy()
    assert actor.evaluate(PROOF)==proof and account_id(actor,url)==owner
    hidden=actor.evaluate("JSON.parse(sessionStorage.getItem('qa.turnstile'))")
    assert actor.evaluate("!window.changed&&performance.getEntriesByType('navigation')[0].type==='reload'")
    offered=actor.evaluate(READ)
    print(team,hidden,held,offered,flush=True)
    actor.evaluate(WATCH,STARTER)
    actor.locator('#reconnect-game').click()
    actor.wait_for_function('changed.returned&&changed.frames>=4')
    elapsed=round((monotonic()-start)*1000)
    for p,s in ((actor,old),(peer,other_seat)):
        p.wait_for_function(PAIR)
        assert p.evaluate(SEAT)==s
        assert p.evaluate(SETTINGS)==DEFAULT and p.evaluate(FINISH,STARTER)
    fresh=actor.evaluate(PROOF)
    assert fresh and fresh!=proof and actor.evaluate(ACTS)==[]
    pair=occupancy()
    restored=agree()
    before=snap(actor,'restored')
    ready=actor.evaluate(READ)
    print(team,'back',ready,before['cues'],pair,restored,flush=True)
    # No forced focus on the returning tab. This key must reach the new game.
    shot=fire(actor,team)
    client=snap(actor,'fired')
    observer=peer.evaluate('changed.inspect()')
    observer.pop('image')
    actions=[p.evaluate(ACTS) for p in (actor,peer)]
    actor.locator('#leave').click()
    peer.wait_for_function('audit.state.activeCount===1&&audit.state.heldCount===0')
    free=occupancy()
    assert peer.evaluate('audit.state.players.length===1&&audit.me.id===audit.id')
    peer.locator('#leave').click()
    for p in tabs:
        assert p.evaluate(PROOF) is None and p.evaluate(SETTINGS)==DEFAULT
        p.context.close()
    assert not errors
    return dict(team=team,loading=loading,hidden=hidden,offered=offered,ready=ready,
                window=window,returnMs=elapsed,counts=[held,pair,free],sameSeatsRound=True,
                authenticated=True,retained=True,rotated=True,cleared=True,actions=actions,
                states=[first,restored,shot],witness=witness,before=before,client=client,
                observer=observer,images=images)


def verify(data,folder):
    """Check only saved, anonymized counters, digests and gameplay canvases."""
    if not __debug__:
        raise RuntimeError('Enable assertions')
    folder=Path(folder)
    assert not re.search(r'https?://|wss?://|@|returnProof|resumeProof|profileId|127[.]0[.]0[.]1|password|localhost|cookie|token|TH-[0-9a-f]{8}',json.dumps(data),re.I)
    assert re.fullmatch('[0-9a-f]{40}',data['commit'])
    assert re.fullmatch(r'\d+(?:\.\d+){3}',data['chrome'])
    for key in ('archiveSha256','serverSha256','revision'):
        assert re.fullmatch('[0-9a-f]{64}',data[key])
    assert data['world']=='depot' and data['sound']==DEFAULT==[65,False,False,False]
    assert data['finish']==STARTER=='m4a4-cable-crossing'
    assert [r['team'] for r in data['rows']]==list(TEAMS)
    loading=dict(focus='join',loading=True,match=False,retry=False,clear=True)
    hands={}
    frames=0
    elapsed=[]
    for i,row in enumerate(data['rows']):
        team,other=TEAMS[i],TEAMS[1-i]
        assert row['loading']==loading
        assert row['hidden']==dict(status=200,revision=data['revision'],aborted=True,
                                   frames=0,welcomes=1,cues=[],returned=False,native=True,
                                   persisted=False,sent=0)
        assert row['offered']==dict(loading,focus='player-name',loading=False,retry=True)
        assert row['ready']==dict(loading,focus='arena-view',loading=False,match=True)
        assert row['window']==30 and 0<row['returnMs']<row['window']*1000
        elapsed.append(row['returnMs'])
        assert row['counts']==[[1,1],[2,0],[1,0]]
        assert row['sameSeatsRound'] and row['authenticated'] and row['retained']
        assert row['rotated'] and row['cleared'] and row['actions']==[['pulse'],['pulse']]
        first=[[t,19,STARTER,12-int(t==other),24,int(t==other),True] for t in TEAMS]
        shot=[[t,19,STARTER,11,24,1,True] for t in TEAMS]
        assert row['states']==[first,first,shot]
        old,new=[other,19,1],[team,19,1]
        for key,returned,cues in [('witness',False,[old]),('before',True,[]),
                                  ('client',True,[new]),('observer',False,[old,new])]:
            view=row[key]
            assert view['welcomes']==1 and view['returned']==returned and view['cues']==cues
            assert view['frames']>=2 and view['wrong']==0
            assert view['map']==view['layout']==data['revision']
            assert view['actual']==view['expected']!=view['base']
            assert all(re.fullmatch('[0-9a-f]{64}',view[k]) for k in ('actual','base'))
            owner=team if returned else other
            assert hands.setdefault(owner,view['actual'])==view['actual']
        for start,end in [('witness','observer'),('before','client')]:
            assert row[end]['frames']>row[start]['frames']
            frames+=row[end]['frames']
        assert set(row['images'])=={f'{team}-{tag}.webp' for tag in ('pending','restored','fired')}
        for name,expected in row['images'].items():
            image=folder/name
            assert digest(image)==expected and image.read_bytes()[8:12]==b'WEBP'
    assert len(set(hands.values()))==2
    return dict(reloads=2,returnMs=elapsed,frames=frames,wrong=0,staleCues=0,heldAfterExit=0,images=6)


def run(game,receipt,out):
    from playwright.sync_api import sync_playwright
    inventory=game/'SHA256SUMS'
    assert digest(inventory)==receipt['inventorySha256']
    assert digest(game/'PrismYard.Server.dll')==receipt['serverSha256']
    assert hashes(game)==dict({s[66:]:s[:64] for s in inventory.read_text('utf8').splitlines()},
                              SHA256SUMS=receipt['inventorySha256'])
    out.mkdir(exist_ok=False,parents=True)
    with TemporaryDirectory(prefix='arda-reload-') as tmp,sync_playwright() as pw:
        work=Path(tmp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(
                channel='chrome',args=['--mute-audio','--disable-background-networking']) as browser:
            url=f'http://127.0.0.1:{server.port}'
            rows=[trial(browser,url,out,i) for i in range(2)]
            return dict(commit=receipt['commit'],archiveSha256=receipt['sha256'],chrome=browser.version,
                        serverSha256=receipt['serverSha256'],sound=DEFAULT,finish=STARTER,rows=rows,
                        world='depot',revision=receipt['worlds']['depot'])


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
