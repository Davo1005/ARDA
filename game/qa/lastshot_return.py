"""Drop the last Gun Game state, reclaim a seat and deliver the old socket after replay."""
from argparse import ArgumentParser
from base64 import b64decode
import json
from pathlib import Path
import re
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
from roundtrip_series import TEAMS, center, digest, focus, join, setup
from verify_web_package import environment, hashes, local_game

# The recorder sees the real terminal packet. Hold it only for the game's
# listener. Later invoke the original listener on that same, now closed socket.
GATE = """async()=>{
  const {GameAudio}=await import('/game-audio.js');
  const original=GameAudio.prototype.update;
  const q=window.track=window.last={welcomes:[],applied:0,cues:[],queued:0,late:0,repeats:0};
  GameAudio.prototype.update=function(){
    q.applied++;
    return original.apply(this,arguments);
  };
  addEventListener('prism:audio-cue',({detail:d})=>{
    if(d.cue==='pulse')q.cues.push([d.slot,d.pulseSequence]);
  });
  addEventListener('keydown',e=>{if(e.isTrusted&&e.repeat&&e.code==='Space')q.repeats++},true);
  let old,held=[],first,late,now;
  window.WebSocket=class extends WebSocket{
    constructor(...args){
      super(...args);
      now=this;
      const add=this.addEventListener.bind(this);
      add('message',e=>{
        if(e!==late?.event)return;
        e.stopImmediatePropagation();
        if(e.currentTarget!==old||old===now||old.readyState!==3)throw Error('wrong socket');
        q.late++;
        late.listener.call(old,e);
      },true);
      this.addEventListener=(type,fn,...opts)=>{
        if(type!=='message')return add(type,fn,...opts);
        return add(type,e=>{
          const s=JSON.parse(e.data);
          if(s.type==='welcome')q.welcomes.push(!!s.returned);
          if(q.hold&&s.type==='state'&&s.phase==='finished'&&this===old){
            if(!e.isTrusted)throw Error('expected a real finish');
            first??=performance.now();
            held.push({event:e,listener:fn});
            q.queued++;
          }else fn.call(this,e);
        },...opts);
      };
    }
  };
  window.blockFinish=()=>{q.hold=true;old=now};
  window.dropFinish=()=>{q.ms=Math.floor(performance.now()-first);old.close(1000)};
  window.drainFinish=()=>{
    const start=q.applied;
    for(late of held.splice(0))old.dispatchEvent(late.event);
    late=null;
    q.staleApplied=q.applied-start;
  };
}"""

VIEW = """team=>{
  const s=audit.state,p=s.players.find(p=>p.team===team),m=p.longAmmo;
  const el=id=>document.getElementById(id);
  return {phase:s.phase,winner:s.winner,done:s.matchCompleted,score:[s.scores[team],s.scores[team==='cyan'?'amber':'cyan']],
          roster:[s.activeCount,s.heldCount],gun:[p.activeSlot,m.loaded,m.reserve,p.pulseSequence,m.reloading],
          hud:[el('gun-stage').textContent,document.querySelector('.loadout-current span').textContent],
          replay:!el('restart').hidden,focus:document.activeElement.id,commands:audit.sent.map(x=>x[1]).filter(x=>x!=='input')};
}"""


def trial(browser,url,receipt,side,early,winner_lost,out):
    from coldframe_ladder import WATCH
    from changeover_retry import PROOF
    from lastseat_browser import DEFAULT, SETTINGS

    errors=[]
    pages=setup(browser,url,errors)
    for page in pages:
        page.evaluate(GATE)
        page.evaluate(WATCH)
    join(pages,'gun-game','LF-'+token_hex(4))
    shooter,other=pages[side],pages[1-side]
    # Cover both roles on each side of the replay boundary.
    missing,peer=(shooter,other) if winner_lost else (other,shooter)
    team=TEAMS[side]
    for page in pages:
        assert page.evaluate('audit.state.mapRevision')==receipt['worlds']['depot']
        assert page.evaluate('audit.state.gunGame.slots')==[19,18,33]
    before=missing.evaluate(PROOF)
    identity='[audit.id,audit.me.team,audit.state.roundId,audit.state.matchId]'
    seats=[p.evaluate(identity) for p in pages]
    stages={}

    def sample(name):
        stages[name]=[p.evaluate(VIEW,team) for p in (shooter,other)]
        print(team,early,winner_lost,name,stages[name][0]['gun'],flush=True)

    center(shooter)
    for n in range(1,10):
        if n in (1,4,8):
            center(other)
            focus(shooter)
            shooter.keyboard.down('c')
        shooter.wait_for_function('audit.me.crouching&&audit.me.weaponReady')
        shooter.keyboard.press('Space')
        shooter.wait_for_function(f'audit.me.pulseSequence==={n}&&audit.me.weaponReady')
    other.wait_for_function('audit.state.players.some(p=>p.pulseSequence===9)')
    sample('before')
    missing.evaluate('blockFinish()')
    shooter.keyboard.down('Space')
    missing.wait_for_function('last.queued>0')
    peer.locator('#restart').wait_for(state='visible')
    missing.wait_for_timeout(600)
    sample('held')
    missing.evaluate('dropFinish()')
    missing.locator('#reconnect-game').wait_for(state='visible')
    peer.wait_for_function('audit.state.activeCount===1&&audit.state.heldCount===1')
    assert missing.evaluate(PROOF)==before and before
    if early:
        peer.locator('#restart').click()
        peer.wait_for_function("audit.state.phase==='waiting'&&audit.state.heldCount===1")
    missing.wait_for_timeout(530)
    missing.locator('#reconnect-game').click()
    for p in pages:
        p.wait_for_function('audit.state.activeCount===2&&audit.state.heldCount===0')
    missing.wait_for_function("last.welcomes.length===2&&['restart','arena-view'].includes(document.activeElement.id)")
    after=missing.evaluate(PROOF)
    assert after and after!=before
    shooter.keyboard.down('Space')
    shooter.keyboard.up('Space')
    shooter.keyboard.up('c')
    missing.wait_for_timeout(360)
    sample('returned')
    if not early:
        assert seats==[p.evaluate(identity) for p in pages]
        missing.locator('#restart').click()
    for page in pages:
        page.wait_for_function("audit.state.phase==='playing'&&audit.me.weaponReady")
    missing.wait_for_timeout(350)
    sample('new')
    missing.evaluate('drainFinish()')
    missing.wait_for_timeout(340)
    sample('late')
    for p,old in zip(pages,seats,strict=True):
        current=p.evaluate(identity)
        assert current[:2]==old[:2] and current[2]!=old[2] and current[3]!=old[3]
    focus(shooter)
    shooter.keyboard.press('Space')
    for page in pages:
        page.wait_for_function('audit.state.players.some(p=>p.pulseSequence===11)')
    missing.wait_for_timeout(250)
    sample('fresh')
    assert all(p.evaluate(SETTINGS)==DEFAULT for p in pages) and not errors
    log,live=[p.evaluate('last') for p in (missing,peer)]
    role='winner' if winner_lost else 'loser'
    order='early' if early else 'late'
    art=[]
    for i,page in enumerate((shooter,other)):
        drawn=page.evaluate('cold.read()')
        steps=drawn['steps']
        # Keep the first frame of the replay alongside the independent render hashes.
        raw=page.evaluate('cold.images.at(-1)')
        image=out/f'{team}-{role}-{order}-{i}.webp'
        image.write_bytes(b64decode(raw))
        art.append(dict(frames=drawn['frames'],wrong=drawn['wrong'],steps=steps,
                        image=image.name,sha256=digest(image)))
        page.context.close()
    return dict(team=team,early=early,missing=role,rotated=True,art=art,
                sameSeats=True,newMatch=True,views=stages,returning=log,connected=live)


def run(game, receipt, out):
    from playwright.sync_api import sync_playwright
    manifest=game/'SHA256SUMS'
    assert digest(manifest)==receipt['inventorySha256']
    files={s[66:]:s[:64] for s in manifest.read_text('utf8').splitlines()}
    files['SHA256SUMS']=digest(manifest)
    assert hashes(game)==files and digest(game/'PrismYard.Server.dll')==receipt['serverSha256']
    out.mkdir(parents=True,exist_ok=False)
    with TemporaryDirectory() as tmp, sync_playwright() as pw:
        work=Path(tmp)
        with local_game(work,game,environment(work)) as server, pw.chromium.launch(
                channel='chrome',args=['--mute-audio','--disable-background-networking']) as browser:
            rows=[trial(browser,f'http://127.0.0.1:{server.port}',receipt,i,early,winner_lost,out)
                  for early in (False,True) for winner_lost in (True,False) for i in range(2)]
            version=browser.version
    assert hashes(game)==files
    return dict(commit=receipt['commit'],archiveSha256=receipt['sha256'],serverSha256=receipt['serverSha256'],
                inventorySha256=receipt['inventorySha256'],world='depot',revision=receipt['worlds']['depot'],
                chrome=version,rows=rows)


def verify(data,folder):
    if not __debug__:
        raise RuntimeError('Enable assertions')
    assert data['world']=='depot' and re.fullmatch(r'\d+(?:\.\d+){3}',data['chrome'])
    assert not re.search(r'@|https?://|wss?://|cookie|profileId|password|token|resumeProof|LF-[0-9a-f]{8}',
                         json.dumps(data),re.I)
    combos=[(early,role,team) for early in (False,True) for role in ('winner','loser') for team in TEAMS]
    events=[[s,n] for n,s in enumerate([19]*3+[18]*4+[33]*3+[19],1)]
    frames=ignored=0
    hands={}
    for log,(early,role,team) in zip(data['rows'],combos,strict=True):
        assert (log['early'],log['missing'],log['team'])==(early,role,team)
        assert log['sameSeats'] and log['rotated'] and log['newMatch']
        missing=int(role=='loser')
        a,b=log['returning'],log['connected']
        assert a['welcomes']==[False,True] and b['welcomes']==[False]
        assert a['queued']==a['late']>0 and a['ms']>=600 and a['staleApplied']==0
        assert not b['late'] and not b['queued']
        assert [a['repeats'],b['repeats']]==[1-missing,missing]
        assert a['cues']==events[:9]+events[-1:] and b['cues']==events
        ignored+=a['late']
        views=log['views']
        assert views['late']==views['new']
        if early:
            assert views['returned']==views['new']
        restart_by=1-missing if early else missing
        for name in ('before','held','returned','new','late','fresh'):
            active=name in ('new','late','fresh') or (name=='returned' and early)
            done=not active and name!='before'
            assert len(views[name])==2
            for i,p in enumerate(views[name]):
                assert p['phase']==('finished' if done else 'playing') and p['done']==done
                assert p['winner']==(team if done else None) and p['roster']==[2,0]
                assert p['score']==[0 if active else 3 if done else 2,0]
                shots=9 if name=='before' else 10
                expected=['pulse']*shots if not i else []
                if active and i==restart_by:
                    expected.append('restart')
                if name=='fresh' and not i:
                    expected.append('pulse')
                assert p['commands']==expected
                visible=done and (name!='held' or i!=missing)
                assert p['focus']==('restart' if visible else 'arena-view') and p['replay']==visible
                assert p['hud']==(['1/3','M4A4'] if i or active else ['3/3','AK-47'])
                fresh=int(name=='fresh')
                assert p['gun']==([19,12-fresh,24,10+fresh,False] if active else [33,19-shots,24,shots,False])
        assert len(log['art'])==2
        for i,art in enumerate(log['art']):
            assert not art['wrong'] and art['frames']>=4
            frames+=art['frames']
            order='early' if early else 'late'
            assert art['image']==f'{team}-{role}-{order}-{i}.webp'
            path=folder/art['image']
            assert digest(path)==art['sha256'] and path.read_bytes()[8:12]==b'WEBP'
            hand=team if not i else TEAMS[1-TEAMS.index(team)]
            starter=(19,'1/3','M4A4',[12,24,0])
            replay=(19,'1/3','M4A4',[12,24,10])
            expect=[starter]*4 if i else [starter,(18,'2/3','Five-SeveN',[10,20,3]),
                                          (33,'3/3','AK-47',[12,24,7]),replay]
            for step,values in zip(art['steps'],expect,strict=True):
                assert (step['slot'],step['stage'],step['name'],step['ammo'])==values
                actual=step['actual']
                assert step['finish'] is None and actual==step['expected'] and re.fullmatch('[0-9a-f]{64}',actual)
                assert hands.setdefault((hand,step['slot']),actual)==actual
            assert art['steps'][-1]['spawn']>art['steps'][-2]['spawn']
    assert len(set(hands.values()))==6
    return dict(rooms=len(combos),replays=8,returns=8,shots=88,ignored=ignored,frames=frames,images=16)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for arg in ('game','receipt','out'):
        parser.add_argument(arg,type=Path)
    args=parser.parse_args()
    if not __debug__ or args.out.exists() or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and use an unused directory outside the game.')
    data=run(args.game.resolve(),json.loads(args.receipt.read_bytes()),args.out.resolve())
    print(verify(data,args.out))
    (args.out/'summary.json').write_bytes((json.dumps(data,separators=(',',':'))+'\n').encode())
