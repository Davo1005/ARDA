"""Observe a hidden and a fresh opponent shot in one batch, then a third live shot."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from time import sleep

sys.path.insert(0, str(Path(__file__).resolve().parent))

# Hold only genuine incoming state messages on the observer. Scripted delivery
# uses the originals in order, in one task, with no draw between packets.
WATCH = """async()=>{
  const {LongEmitterFeedback}=await import('/long-emitter-feedback.js');
  const {ArenaView}=await import('/arena.js');
  const {HeldDeviceView}=await import('/loadout-view.js');
  const proto=LongEmitterFeedback.prototype;
  const faces=proto.faces,present=proto.presentPeers,update=proto.update;
  const render=ArenaView.prototype.render;
  const hand=HeldDeviceView.prototype.draw;
  let q,source,hold,start,base,pending,photos,drawn;
  const ms=()=>Math.round(performance.now()-start);
  window.beginMixed=watch=>{
    start=performance.now();
    base=state.inputTimeMs;
    source=watch?rival.id:mine.id;
    hold=watch;
    pending=[];
    photos=window.photos={};
    q=window.mix={frames:0,received:[],applied:[],changes:[],cues:[],traces:[],muzzles:[],kick:[],at:{}};
  };
  document.addEventListener('visibilitychange',e=>{
    if(q&&e.isTrusted)q.changes.push([document.hidden,ms(),Math.round(100*qaAudio.master.gain.value),
                                      qaAudio.voices.size,qaAudio.environment.nodes.length]);
  });
  addEventListener('prism:audio-cue',({detail:d})=>{
    if(q)q.cues.push([d.cue,d.pulseSequence,d.slot,d.actorId===source,d.listenerId===mine.id,
                       document.hidden,Math.round(100*qaAudio.master.gain.value),ms()]);
  });
  window.WebSocket=class extends WebSocket{
    constructor(...args){
      super(...args);
      this.addEventListener('message',e=>{
        if(!q||!e.isTrusted)return;
        const packet=JSON.parse(e.data);
        if(packet.type!=='state')return;
        const p=packet.players.find(p=>p.id===source);
        if(p.pulseSequence>q.received.length)
          q.received.push([p.pulseSequence,packet.inputTimeMs-base,ms(),document.hidden,hold]);
        if(!hold)return;
        e.stopImmediatePropagation();
        pending.push(e.data);
      },true);
    }
  };
  // Read applied pulses from the real presentation layer. The socket tap
  // also sees the queued packets before the game receives them.
  proto.update=function(packet,self,audio,now,skip){
    const result=update.apply(this,arguments);
    if(q){
      const n=this.players.get(source)?.pulse;
      if(n>q.applied.length)q.applied.push([n,packet.inputTimeMs-base,ms(),!!skip,
                                           this.shots.some(s=>s.sourceId===source&&s.pulseSequence===n)]);
    }
    return result;
  };
  window.flushMixed=()=>{
    hold=false;
    q.batch=pending.length;
    q.flush=ms();
    q.prior=[q.applied.length,q.cues.length,q.traces.length,q.frames];
    for(const data of pending.splice(0))ws.dispatchEvent(new MessageEvent('message',{data}));
    q.after=[q.applied.length,q.cues.length,q.traces.length,q.frames];
    q.done=ms();
  };
  proto.presentPeers=function(peers,now){
    if(q)for(const shot of this.shots){
      if(!shot.pendingPeer||shot.sourceId!==source)continue;
      const peer=peers.find(p=>p.id===source);
      q.muzzles.push([shot.pulseSequence,peer?.pulseSequence,peer?.activeSlot,
        peer?.spawnSequence===shot.spawn,!!peer?.radioInHand,Math.floor(now-shot.born)]);
    }
    return present.apply(this,arguments);
  };
  proto.faces=function(now){
    const result=faces.apply(this,arguments);
    if(drawn&&result.length)for(const s of this.shots){
      if(s.sourceId===source)drawn.push([s.pulseSequence,Math.floor(now-s.born),result.length,
                                         s.slot,s.carrierAnchored]);
    }
    return result;
  };
  HeldDeviceView.prototype.draw=function(ctx,p,t,light,recoil,frame){
    const result=hand.apply(this,arguments);
    if(drawn&&recoil>0&&frame?.sprite?.gun&&ctx.canvas.id==='arena-view')
      q.kick.push([p.pulseSequence,p.activeSlot,Math.ceil(recoil*1000)]);
    return result;
  };
  ArenaView.prototype.render=function(p,others,yaw,t,active){
    if(!q||!active||this.canvas.id!=='arena-view'||document.hidden)
      return render.apply(this,arguments);
    drawn=[];
    const result=render.apply(this,arguments);
    q.frames++;
    for(const trace of drawn){
      q.traces.push([...trace,q.frames,ms()]);
      const n=trace[0];
      if(!photos[n]&&trace[1]>=45){
        q.at[n]=q.frames;
        photos[n]=this.canvas.toDataURL('image/webp',.89).split(',')[1];
      }
    }
    drawn=null;
    return result;
  };
  window.finishMixed=()=>{
    const p=state.players.find(p=>p.id===source);
    const row={...q,visibility,leaks,actions,errors:trialErrors,
      final:[p.pulseSequence,p.activeSlot,p.longAmmo.loaded,p.longAmmo.reserve],
      roster:[state.activeCount,state.heldCount],sound:cues};
    q=null;
    return row;
  };
}"""


def exercise(game, away, peer, out):
    from anchor_tabs import key
    from lastseat_browser import DEFAULT, IDENTITY, SETTINGS

    def fire():
        key(peer, 'Space')
        key(peer, 'Space', False)

    seats = [p.read(IDENTITY) for p in (game, peer)]
    team = game.read('mine.team')
    for p in (game, peer):
        if p.read("!document.getElementById('released').hidden"):
            p.click('resume')
        p.read("document.getElementById('arena-view').focus()")
        p.wait("!document.hidden&&document.activeElement.id==='arena-view'&&mine.weaponReady")
        p.read('resetChecks()')
    assert peer.read('mine.pulseSequence') == game.read('rival.pulseSequence') == 0
    peer.read('beginMixed(false)')
    game.read('beginMixed(true)')
    away.send('Page.bringToFront')
    game.wait('document.hidden')
    fire()
    game.wait('mix.received.length===1')
    sleep(1.08)
    game.send('Page.bringToFront')
    game.wait("!document.hidden&&document.getElementById('control-hint').textContent.includes('Connection delayed')")
    peer.wait('mine.weaponReady')
    fire()
    game.wait('mix.received.length===2')
    game.read('flushMixed()')
    game.wait('rival.pulseSequence===2')
    print(team, 'batch', game.read('[mix.received,mix.flush,mix.cues,mix.applied]'), flush=True)
    sleep(.42)
    peer.wait('mine.weaponReady')
    fire()
    game.wait('rival.pulseSequence===3')
    sleep(.46)
    assert [p.read(IDENTITY) for p in (game, peer)] == seats
    result = dict(team=team, sameSeats=True, images={})
    for p, role in ((game, 'observer'), (peer, 'source')):
        assert p.read('(' + SETTINGS + ')()') == DEFAULT
        report = result[role] = p.read('finishMixed()')
        print(team, role, 'traces', list(dict.fromkeys(t[0] for t in report['traces'])),
              'frames', report['frames'], 'muzzles', report['muzzles'], 'kick', report['kick'][:4],
              'sound', report['sound'], flush=True)
        for n, raw in p.read('photos').items():
            file = out / f'{team}-{role}-{n}.webp'
            file.write_bytes(b64decode(raw, validate=True))
            result['images'][file.name] = sha256(file.read_bytes()).hexdigest()
    return result


def verify_batch(view):
    hidden, back = view['changes']
    assert hidden == [True, hidden[1], 0, 0, 0] and back == [False, back[1], 65, 0, 0]
    first, second, live = view['received']
    assert first[3:] == [True, True] and second[3:] == [False, True] and live[3:] == [False, False]
    flush, done = view['flush'], view['done']
    assert 0 <= hidden[1] <= first[2] < back[1] <= second[2] <= flush <= done < live[2]
    assert back[1] - first[2] >= 1000 and flush - second[2] < 500
    assert 0 <= first[1] < back[1] - 500 < second[1] < live[1]
    assert view['batch'] >= 2
    before = view['prior'][3]
    assert view['prior'] == [0, 0, 0, before]
    assert view['after'] == [2, 1, 0, before]
    applied = view['applied']
    assert flush <= applied[0][2] <= applied[1][2] <= done
    assert flush <= view['cues'][0][-1] <= done
    assert view['traces'][0][5] > before and view['traces'][0][6] >= done
    return flush - first[2], flush - second[2]


def verify_render(report, local):
    seq = [1, 2, 3] if local else [2, 3]
    assert not report['errors'] and not report['leaks']
    assert report['final'] == [3, 19, 9, 24] and report['roster'] == [2, 0]
    assert report['visibility'] == ([] if local else [True, False])
    assert report['actions'] == ([['pulse', 19]] * 3 if local else [])
    assert [c[:-1] for c in report['cues']] == [['pulse', n, 19, True, True, False, 65] for n in seq]
    assert report['sound'] == [['pulse', local, .65] for n in seq]
    assert [s[0] for s in report['received']] == [1, 2, 3]
    assert len(report['applied']) == 3
    for packet, applied in zip(report['received'], report['applied']):
        n, tick, received, hidden, held = packet
        if local:
            assert not hidden and not held
        assert applied[:2] == [n, tick] and applied[2] >= received
        assert applied[3:] == [n not in seq, n in seq]

    traces = report['traces']
    assert list(dict.fromkeys(row[0] for row in traces)) == seq
    indices = [row[5] for row in traces]
    assert indices == sorted(set(indices)) and 0 < indices[0] <= indices[-1] <= report['frames']
    assert set(report['at']) == set(map(str, seq))
    for cue, n in zip(report['cues'], seq):
        samples = [r for r in traces if r[0] == n]
        ages = [r[1] for r in samples]
        assert ages == sorted(ages) and 0 <= ages[0] <= ages[-1] < 230
        assert report['received'][n-1][2] <= cue[-1] <= report['applied'][n-1][2] <= samples[0][6]
        assert [r[5] for r in samples if r[1] >= 45][0] == report['at'][str(n)]
        for _, _, count, slot, anchored, _, _ in samples:
            assert count > 0 and slot == 19 and anchored is local
    if local:
        assert report['changes'] == report['muzzles'] == []
        assert list(dict.fromkeys(k[0] for k in report['kick'])) == seq
        assert all(slot == 19 and amount > 0 for _, slot, amount in report['kick'])
    else:
        assert not report['kick']
        assert len(report['muzzles']) == len(seq)
        for n, muzzle in zip(seq, report['muzzles']):
            first = next(t for t in traces if t[0] == n)
            assert muzzle == [n, n, 19, True, False, first[1]]
            assert muzzle[-1] < 85


def verify(data, folder):
    """Validate paired Web Audio and render evidence offline, with the standard library."""
    if not __debug__:
        raise RuntimeError('Enable assertions')
    private = (r'https?://|wss?://|@|returnProof|resumeProof|profileId|127[.]0[.]0[.]1|'
               r'password|localhost|cookie|token|Copper|Willow|SA-[0-9a-f]{8}')
    assert not re.search(private, json.dumps(data), re.I)
    assert data['world'] == 'yerevan' and data['loopbackOnly'] and not data['reference']
    assert data['settings'] == [65, False, False, False]
    assert re.fullmatch('[a-f0-9]{40}', data['commit']) and re.fullmatch(r'\d+(?:\.\d+){3}', data['chrome'])
    for key in ('archiveSha256', 'serverSha256', 'inventorySha256', 'revision'):
        assert re.fullmatch('[a-f0-9]{64}', data[key])
    assert [r['team'] for r in data['rows']] == ['cyan', 'amber']
    aged, recent = [], []
    frames = images = 0
    for row in data['rows']:
        assert row['sameSeats']
        old, fresh = verify_batch(row['observer'])
        aged.append(old)
        recent.append(fresh)
        names = set()
        for role in ('observer', 'source'):
            report = row[role]
            verify_render(report, role == 'source')
            frames += report['frames']
            names.update(f"{row['team']}-{role}-{n}.webp" for n in report['at'])
        assert set(row['images']) == names
        for name, stamp in row['images'].items():
            raw = (Path(folder)/name).read_bytes()
            assert sha256(raw).hexdigest() == stamp and raw[:4] == b'RIFF' and raw[8:12] == b'WEBP'
            images += 1
    return dict(teams=2, shots=6, oldMs=aged, recentMs=recent, frames=frames, lateCues=0,
                oldTraces=0, peerTraces=4, freshCues=4, sourceRecoil=6, images=images)


if __name__ == '__main__':
    from shiftfire_sound import run
    parser = ArgumentParser(description=__doc__)
    for field in ('game', 'receipt', 'out'):
        parser.add_argument(field, type=Path)
    args = parser.parse_args()
    if not __debug__ or args.out.exists() or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Use a new directory outside the game with assertions enabled.')
    receipt = json.loads(args.receipt.read_bytes())
    args.out.mkdir(parents=True)
    data = run(args.game.resolve(), receipt, False, observe=WATCH, exercise=lambda *p: exercise(*p, args.out))
    data.update(world='yerevan', loopbackOnly=True, inventorySha256=receipt['inventorySha256'],
                serverSha256=receipt['serverSha256'], settings=[65, False, False, False])
    print(verify(data, args.out))
    (args.out/'summary.json').write_bytes((json.dumps(data, separators=(',', ':'))+'\n').encode())
