"""Lose the socket before seeing a Gun Game promotion and return with Fire still held."""
from argparse import ArgumentParser
from base64 import b64decode
import json
from pathlib import Path
import re
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
from coldframe_ladder import WATCH, WORKERS
from returnrace_camera import EARLY
from roundtrip_series import TEAMS, center, digest, focus, join, setup
from verify_web_package import environment, hashes, local_game

# The earlier passive observers see the wire. Intercept only the client listener.
# Preserve the old socket as currentTarget when delivering those events later.
HOLD = """async()=>{
  const {GameAudio}=await import('/game-audio.js');
  const original=GameAudio.prototype.update;
  const q=window.loss={welcomes:[],applied:0,late:0,blocked:0,counts:[],actions:[],actual:[],repeats:0};
  let source,callback,stamp,slot,queue=[];
  GameAudio.prototype.update=function(s){
    q.applied++;
    const p=s.players.find(p=>p.id===audit.id);
    const edge=[p.activeSlot,p.pulseSequence,p.longAmmo?.loaded];
    if(s.phase==='playing'&&String(edge)!==String(q.actual.at(-1)))q.actual.push(edge);
    return original.apply(this,arguments);
  };
  addEventListener('keydown',e=>{if(e.isTrusted&&e.repeat&&e.code==='Space')q.repeats++},true);
  window.WebSocket=class extends WebSocket{
    constructor(...args){
      super(...args);
      q.ws=this;
      const add=this.addEventListener.bind(this);
      this.addEventListener=(type,fn,...opts)=>{
        if(type!=='message')return add(type,fn,...opts);
        return add(type,e=>{
          const s=JSON.parse(e.data);
          if(s.type==='welcome')q.welcomes.push(!!s.returned);
          if(s.type==='state'&&s.phase==='playing'){
            const count=[s.activeCount,s.heldCount];
            if(String(count)!==String(q.counts.at(-1)))q.counts.push(count);
            const p=s.players.find(p=>p.id===audit.id);
            if(this===source&&p.activeSlot===slot){
              if(!e.isTrusted)throw Error('expected real state');
              if(!queue.length)stamp=performance.now();
              queue.push(e);
              q.blocked++;
              callback=fn;
              return;
            }
          }
          fn.call(this,e);
        },...opts);
      };
    }
    send(raw){
      const cmd=JSON.parse(raw);
      if(['pulse','reload','equip'].includes(cmd.type))q.actions.push([cmd.type,cmd.seenSlot??cmd.slot,q.welcomes.length]);
      super.send(raw);
    }
  };
  q.start=s=>{slot=s;source=q.ws;stamp=0};
  q.drop=()=>{
    const ms=Math.floor(performance.now()-stamp),first=queue[0];
    if(!first||q.ws!==source||first.currentTarget)throw Error('no promotion');
    source.close(1000);
    return [queue.length,ms];
  };
  q.drain=()=>{
    const start=q.applied,n=q.late;
    window.returnApply=(socket,event)=>{
      if(socket!==source||socket===q.ws||socket.readyState!==3||event.currentTarget!==source)
        throw Error('socket mismatch');
      q.late++;
      callback.call(socket,event);
    };
    for(const event of queue.splice(0)){
      window.returnLate=event;
      source.dispatchEvent(event);
      window.returnLate=null;
    }
    return [q.late-n,q.applied-start];
  };
  q.end=()=>JSON.parse(JSON.stringify({...q,ws:undefined,cues:track.cues}));
}"""

VIEW = """team=>{
  const s=audit.state,p=s.players.find(x=>x.team===team),m=p.longAmmo;
  return [p.activeSlot,m.loaded,m.reserve,p.pulseSequence,m.reloading,p.crouching,s.scores[team]];
}"""


def trial(browser, url, out, receipt, side):
    from changeover_retry import PROOF
    from hinge_ladder import prepare
    from lastseat_browser import DEFAULT, SETTINGS

    errors=[]
    def observe(p, address):
        p.add_init_script('('+EARLY+')()')
        p.add_init_script('('+WORKERS+')()')
        prepare(p, address)

    pages=setup(browser, url, errors, observe)
    for p in pages:
        p.evaluate(HOLD)
        p.evaluate(WATCH)
    join(pages, 'gun-game', 'SF-'+token_hex(4))
    a,b=pages[side],pages[1-side]
    team=TEAMS[side]
    for p in pages:
        assert p.evaluate('audit.state.mapRevision')==receipt['worlds']['depot']
        assert p.evaluate('audit.state.gunGame.slots')==[19,18,33]
    identity='[audit.id,audit.state.roundId,audit.state.matchId,audit.me.team,audit.me.spawnSequence]'
    original=a.evaluate(identity)
    other=b.evaluate(identity)
    assert original[3]==team and other[3]!=team
    before=a.evaluate(PROOF)
    assert before
    center(a)
    rows=[]
    for n,slot in enumerate((18,33)):
        center(b)
        focus(a)
        a.keyboard.down('c')
        a.wait_for_function('audit.me.crouching&&audit.me.weaponReady')
        a.evaluate('slot=>loss.start(slot)',slot)
        if n:
            # The semi-automatic pistol needs a new press for each of its four hits.
            for count in (4,5,6):
                a.keyboard.press('Space')
                a.wait_for_function(f'audit.me.pulseSequence==={count}&&audit.me.weaponReady')
        a.keyboard.down('Space')
        a.wait_for_function("loss.blocked>=2&&document.getElementById('control-hint').textContent.includes('Connection delayed')")
        b.wait_for_function("([team,slot])=>audit.state.players.some(p=>p.team===team&&p.activeSlot===slot)",arg=[team,slot])
        a.wait_for_timeout(160)
        visible=a.evaluate("[document.getElementById('gun-stage').textContent,document.querySelector('.loadout-current span').textContent]")
        wire=b.evaluate(VIEW,team)
        blocked=a.evaluate('loss.drop()')
        a.locator('#reconnect-game').wait_for(state='visible')
        b.wait_for_function('audit.state.activeCount===1&&audit.state.heldCount===1')
        assert a.evaluate(PROOF)==before
        a.wait_for_timeout(600)
        a.locator('#reconnect-game').click()
        a.wait_for_function(f'loss.welcomes.length==={n+2}&&cold.steps.length==={n+2}')
        for p in pages:
            p.wait_for_function("audit.state.activeCount===2&&!audit.state.heldCount")
        after=a.evaluate(PROOF)
        assert after and after!=before and a.evaluate(identity)==original and b.evaluate(identity)[:4]==other[:4]
        before=after
        a.wait_for_function("document.activeElement.id==='arena-view'&&audit.me.weaponReady")
        a.keyboard.down('Space')
        a.keyboard.down('c')
        a.wait_for_timeout(390)
        a.keyboard.up('Space')
        a.keyboard.up('c')
        views=[p.evaluate(VIEW,team) for p in (a,b)]
        stale=a.evaluate('loss.drain()')
        a.wait_for_timeout(180)
        hud=a.evaluate("[document.getElementById('gun-stage').textContent,document.querySelector('.loadout-current span').textContent]")
        print(team,slot,'dropped',blocked,visible,wire,'after',hud,views,'late',stale,flush=True)
        rows.append(dict(visible=visible,wire=wire,blocked=blocked,hud=hud,views=views,stale=stale))
    a.keyboard.press('Space')
    a.wait_for_function('audit.me.pulseSequence===8&&audit.me.weaponReady')
    a.keyboard.press('r')
    a.wait_for_function('audit.me.longAmmo.reloadCompletedSequence===1')
    a.wait_for_timeout(240)
    final=[p.evaluate(VIEW,team) for p in (a,b)]
    local,peer=[p.evaluate('loss.end()') for p in (a,b)]
    report=a.evaluate('cold.read()')
    for step,encoded in zip(report['steps'],a.evaluate('cold.images'),strict=True):
        name=f"{team}-{step['slot']}.webp"
        path=out/name
        path.write_bytes(b64decode(encoded))
        step.update(image=name,sha256=digest(path))
    assert all(p.evaluate(SETTINGS)==DEFAULT for p in pages) and not errors
    for p in pages:
        p.context.close()
    return dict(team=team,rows=rows,actor=local,peer=peer,rotated=True,sameSeat=True,
                final=final,steps=report['steps'],frames=report['frames'],wrong=report['wrong'])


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
            rows=[trial(browser,f'http://127.0.0.1:{server.port}',out,receipt,i) for i in range(2)]
            version=browser.version
    assert hashes(game)==files
    return dict(commit=receipt['commit'],archiveSha256=receipt['sha256'],serverSha256=receipt['serverSha256'],
                inventorySha256=receipt['inventorySha256'],world='depot',revision=receipt['worlds']['depot'],
                chrome=version,rows=rows)


def verify(data, folder):
    if not __debug__:
        raise RuntimeError('Enable assertions')
    assert data['world']=='depot' and [x['team'] for x in data['rows']]==list(TEAMS)
    assert not re.search(r'@|https?://|wss?://|cookie|profileId|password|token|resumeProof|SF-[0-9a-f]{8}',
                         json.dumps(data),re.I)
    weapons=[(19,'M4A4',[12,24,0]),(18,'Five-SeveN',[10,20,3]),(33,'AK-47',[12,24,7])]
    events=[['pulse',s,n] for n,s in enumerate([19]*3+[18]*4+[33],1)]
    events.append(['long-reload-complete',33,8])
    discarded=changes=0
    for log in data['rows']:
        a,b=log['actor'],log['peer']
        assert log['rotated'] and log['sameSeat']
        assert a['welcomes']==[False,True,True] and b['welcomes']==[False]
        assert a['counts']==[[2,0]] and b['counts']==[[2,0],[1,1],[2,0],[1,1],[2,0]]
        assert a['repeats']==2 and not b['repeats'] and not b['actions']
        assert a['actions']==[['pulse',19,1]]*3+[['pulse',18,2]]*4+[['pulse',33,3],['reload',33,3]]
        assert a['actual']==[[19,0,12],[19,1,11],[19,2,10],[18,3,10],[18,4,9],
                            [18,5,8],[18,6,7],[33,7,12],[33,8,11],[33,8,12]]
        assert b['actual']==[[19,0,12]]
        assert b['cues']==events and a['cues']==[e for e in events if e[2] not in (3,7)]
        assert len(log['steps'])==3 and len(log['rows'])==2
        for i,(slot,name,ammo) in enumerate(weapons):
            step=log['steps'][i]
            assert step['slot']==slot and step['name']==name and step['ammo']==ammo
            assert step['spawn']==log['steps'][0]['spawn'] and step['stage']==f'{i+1}/3'
            assert step['expected']==step['actual'] and re.fullmatch('[0-9a-f]{64}',step['actual'])
            assert step['image']==f"{log['team']}-{slot}.webp"
            image=folder/step['image']
            assert image.read_bytes()[8:12]==b'WEBP' and digest(image)==step['sha256']
            if not i:
                continue
            attempt=log['rows'][i-1]
            assert attempt['visible']==[f'{i}/3',weapons[i-1][1]]
            assert attempt['hud']==[f'{i+1}/3',name]
            assert attempt['wire']==[slot,*ammo,False,False,i]
            assert attempt['views']==[attempt['wire']]*2
            blocked,elapsed=attempt['blocked']
            assert blocked>=2 and elapsed>=500 and attempt['stale'][0]>=blocked and attempt['stale'][1]==0
        assert a['late']==a['blocked']==sum(r['stale'][0] for r in log['rows'])
        assert not b['late'] and not b['blocked']
        assert log['final']==[[33,12,23,8,False,False,2]]*2
        assert 0<=log['wrong']<log['frames']
        changes+=log['wrong']
        discarded+=a['late']
    return dict(rooms=2,promotions=4,returns=4,lateEventsIgnored=discarded,shots=16,
                reloads=2,images=6,framesWithChangedSurface=changes)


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
