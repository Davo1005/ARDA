"""Queue one old and one recent opponent shot in the same delayed burst."""
from argparse import ArgumentParser
import json
from pathlib import Path
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory
from time import sleep

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lastseat_browser import DEFAULT, SETTINGS, digest
from stillaim_tabs import connect
from verify_web_package import environment, hashes, local_game

QUEUE="""()=>{
  let active=false;
  window.WebSocket=class extends WebSocket{
    constructor(...args){
      super(...args);
      this.addEventListener('message',e=>{if(active)active(e)},true);
    }
  };
  window.beginBurst=()=>{
  const sequences=[];
  addEventListener('prism:audio-cue',({detail:d})=>{
    if(d.actorId===rival.id&&d.cue==='pulse')sequences.push(d.pulseSequence);
  });
  const start=performance.now(),last=state.inputTimeMs,old=rival.pulseSequence;
  const backlog=[],events=[];
  const capture=e=>{
    const s=JSON.parse(e.data);
    if(!e.isTrusted||s.type!=='state')return;
    backlog.push(e.data);
    const p=s.players.find(x=>x.id===rival.id);
    if(p.pulseSequence>old+events.length)
      events.push([p.pulseSequence,s.inputTimeMs-last,document.hidden]);
    e.stopImmediatePropagation();
  };
  active=capture;
  window.received=events;
  window.deliver=()=>{
    active=false;
    const before=cues.length;
    for(const data of backlog)ws.dispatchEvent(new MessageEvent('message',{data}));
    return {sequences,frames:backlog.length,events,heard:cues.slice(before),duration:Math.round(performance.now()-start)};
  };
  window.gapStart=start;
  };
}"""


def trial(game, away, peer):
    from anchor_tabs import key

    def fire():
        key(peer,'Space')
        key(peer,'Space',False)

    for p in (game,peer):
        if p.read("!document.getElementById('released').hidden"):
            p.click('resume')
        p.read("document.getElementById('arena-view').focus()")
        p.wait("document.activeElement.id==='arena-view'&&mine.weaponReady")
        p.read('resetChecks()')
    n=peer.read('mine.pulseSequence')
    game.read('beginBurst()')
    away.send('Page.bringToFront')
    game.wait('document.hidden')
    fire()
    game.wait('received.length===1')
    sleep(.87)
    game.send('Page.bringToFront')
    game.wait("!document.hidden&&document.getElementById('control-hint').textContent.includes('Connection delayed')")
    back=game.read('Math.round(performance.now()-gapStart)')
    fire()
    game.wait('received.length===2')
    report=game.read('deliver()')
    game.wait(f'rival.pulseSequence==={n+2}')
    # The observer can receive shot two before the shooter's own page.
    # Only use a ready flag from the acknowledged second shot.
    peer.wait(f'mine.pulseSequence==={n+2}&&mine.weaponReady')
    fire()
    game.wait(f'rival.pulseSequence==={n+3}')
    sleep(.15)
    assert all(p.read('('+SETTINGS+')()')==DEFAULT for p in (game,peer))
    report.update(back=back,team=game.read('mine.team'),visibility=game.read('visibility'),
                  total=game.read('cues'),source=peer.read('cues'),shots=peer.read('actions'),
                  received=game.read('[rival.pulseSequence,rival.longAmmo.loaded]'))
    print(report,flush=True)
    return report


def run(game, receipt, reference, *, observe=QUEUE, exercise=trial):
    from playwright.sync_api import sync_playwright
    from ratchet_audio import isolated
    inventory=game/'SHA256SUMS'
    stamp=digest(inventory)
    expected={s[66:]:s[:64] for s in inventory.read_text('utf8').splitlines()}
    assert stamp==receipt['inventorySha256'] and expected['PrismYard.Server.dll']==receipt['serverSha256']
    assert hashes(game)==dict(expected,SHA256SUMS=stamp)
    errors=[]
    with TemporaryDirectory() as tmp,sync_playwright() as pw:
        work=Path(tmp)
        with local_game(work,game,environment(work)) as host,isolated(work/'a') as a,isolated(work/'b') as b:
            url=f'http://127.0.0.1:{host.port}'
            room='SA-'+token_hex(4).upper()
            tabs=[connect(pw,address,url,room,i,errors,observe=observe) for i,address in enumerate((a,b))]
            try:
                for p,_,version in tabs:
                    p.wait("state.phase==='playing'&&state.activeCount===2&&mine&&rival&&!document.hidden")
                    p.wait("document.getElementById('round-start').hidden")
                    assert p.read('state.mapRevision')==receipt['worlds']['yerevan']
                rows=[exercise(p,away,tabs[1-i][0]) for i,(p,away,_) in enumerate(tabs)]
            finally:
                for p,away,_ in tabs:
                    p.ws.close()
                    away.ws.close()
    assert not errors and hashes(game)==dict(expected,SHA256SUMS=stamp)
    return dict(commit=receipt['commit'],archiveSha256=receipt['sha256'],revision=receipt['worlds']['yerevan'],
                chrome=version,reference=reference,rows=rows)


def verify(data, receipt, reference):
    assert data['commit']==receipt['commit'] and data['archiveSha256']==receipt['sha256']
    assert data['revision']==receipt['worlds']['yerevan'] and data['reference'] is reference
    assert [r['team'] for r in data['rows']]==['cyan','amber']
    sequences=[1,2] if reference else [2]
    for row in data['rows']:
        assert row['frames']>=2 and row['visibility']==[True,False]
        first,second=row['events']
        assert first[0]==1 and first[2] and second[0]==2 and not second[2]
        assert 0<=first[1]<row['back']-500<second[1] and row['duration']>=row['back']
        assert row['sequences']==sequences
        assert row['heard']==[['pulse',False,.65]]*len(sequences)
        assert row['total']==row['heard']+[['pulse',False,.65]]
        assert row['source']==[['pulse',True,.65]]*3 and row['shots']==[['pulse',19]]*3
        assert row['received']==[3,9]
    return dict(teams=2,heardAtFlush=sequences,liveShots=2)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for field in ('game','receipt','out'):
        parser.add_argument(field,type=Path)
    parser.add_argument('--reference',action='store_true')
    args=parser.parse_args()
    if not __debug__ or args.out.exists() or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Use a new file outside the game with assertions enabled.')
    receipt=json.loads(args.receipt.read_bytes())
    data=run(args.game.resolve(),receipt,args.reference)
    print(verify(data,receipt,args.reference))
    args.out.write_bytes((json.dumps(data,separators=(',',':'))+'\n').encode())
