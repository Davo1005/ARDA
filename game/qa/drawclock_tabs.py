"""Measure the real refresh timestamp against receipt and draw on a returned tab."""
from argparse import ArgumentParser
from copy import deepcopy
from math import floor
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mixedfire_tabs as mixed

PRIOR = 'ea4a13c7266b9e54e49469f329186aecb48e0800'

# Register before Join starts the client's frame loop. Let Chrome provide the
# timestamp and the game choose its render clock. Never rewrite either one.
WATCH = """async()=>{
  await (""" + mixed.WATCH + """)();
  const {LongEmitterFeedback}=await import('/long-emitter-feedback.js');
  const {ArenaView}=await import('/arena.js');
  const proto=LongEmitterFeedback.prototype;
  const render=ArenaView.prototype.render;
  const faces=proto.faces,present=proto.presentPeers,update=proto.update;
  const begin=beginMixed,flush=flushMixed,finish=finishMixed;
  let log,observer,raf,source,requested,latest=0,previous=0;
  const live=[];
  window.beginMixed=watch=>{
    begin(watch);
    observer=watch;
    source=watch?rival.id:mine.id;
    log=mix.clock={gates:[],peer:[],trace:[]};
  };
  window.finishMixed=()=>{log=null;return finish()};
  window.flushMixed=()=>new Promise(resolve=>{requested=resolve});
  // The mixed observer already records every trusted arrival in socket
  // order. Hold pulse three for one refresh after that arrival, before
  // the application sees it. Do not stop the other browser.
  window.WebSocket=class extends WebSocket{
    constructor(...args){
      super(...args);
      this.addEventListener('message',e=>{
        if(!log||!observer||!e.isTrusted||log.gates.length!==1)return;
        const s=JSON.parse(e.data);
        if(s.type!=='state'||s.players.find(p=>p.id===source).pulseSequence<3)return;
        e.stopImmediatePropagation();
        live.push(e.data);
      },true);
    }
  };
  function ahead(t){
    raf=t;
    requestAnimationFrame(ahead);
    if(!log||document.hidden||(!requested&&!live.length)||performance.now()<=t)return;
    const start=performance.now(),n=requested?2:3,count=live.length;
    if(requested){flush();requested();requested=null}
    else for(const data of live.splice(0))ws.dispatchEvent(new MessageEvent('message',{data}));
    log.gates.push([n,t,start,performance.now(),count||mix.batch]);
  }
  requestAnimationFrame(ahead);
  proto.update=function(state,self,audio,now){
    latest=now;
    return update.apply(this,arguments);
  };
  ArenaView.prototype.render=function(p,peers,yaw,t,active){
    const result=render.apply(this,arguments);
    if(active&&this.canvas.id==='arena-view')previous=t;
    return result;
  };
  const sample=(shot,now)=>[shot.pulseSequence,raf,shot.born,latest,previous,now,
    Math.floor(raf-shot.born),Math.floor(now-shot.born),Math.floor(Math.max(0,now-shot.born))];
  proto.presentPeers=function(peers,now){
    if(log)for(const shot of this.shots)
      if(shot.pendingPeer&&shot.sourceId===source)log.peer.push(sample(shot,now));
    return present.apply(this,arguments);
  };
  proto.faces=function(now){
    const result=faces.apply(this,arguments);
    if(log&&result.length)for(const shot of this.shots)
      if(shot.sourceId===source)log.trace.push(sample(shot,now));
    return result;
  };
}"""

COLUMNS = ['pulse', 'rafMs', 'bornMs', 'lastStateMs', 'previousFrameMs', 'renderMs',
           'rafAgeFloorMs', 'renderAgeFloorMs', 'traceAgeFloorMs']
GATE = ['pulse', 'rafMs', 'startMs', 'endMs', 'packets']


def check_clocks(report, prior, local):
    clock = report['clock']
    traces = report['traces']
    assert len(clock['trace']) == len(traces)
    assert len(clock['peer']) == len(report['muzzles'])
    assert [g[0] for g in clock['gates']] == ([] if local else [2, 3])
    previous = 0
    births = {}
    for sample, trace in zip(clock['trace'], traces):
        n, raf, born, latest, last, now, raw, shown, clamped = sample
        assert 0 < born <= latest and previous <= last <= now
        assert now == (raf if prior else max(raf, latest, last))
        assert raw == floor(raf-born) and shown == floor(now-born)
        assert clamped == floor(max(0,now-born))
        assert trace[:2] == [n, shown] and births.setdefault(n,born) == born
        if not prior:
            assert now >= born and shown == clamped
        previous = now
    for gate, peer, muzzle in zip(clock['gates'],clock['peer'],report['muzzles']):
        n, timestamp, start, end, packets = gate
        assert packets >= 1 and (n == 3 or packets == report['batch'])
        # The old frame clock must actually precede both accepted receipts.
        # The visible muzzle and the first generated faces share one draw.
        first = next(s for s in clock['trace'] if s[0] == n)
        assert peer == first
        _, raf, born, latest, _, now, raw, shown, clamped = first
        assert timestamp == raf < start <= born <= latest <= end
        assert raw < 0 and muzzle == [n, n, 19, True, False, shown]
        if prior:
            assert shown == raw < 0 and clamped == 0
        else:
            assert 0 <= clamped == shown < 85 and now >= latest
    return ([p[-3] for p in clock['peer']], [p[-2] for p in clock['peer']],
            [p[-1] for p in clock['peer']])


def verify(data, folder):
    if not __debug__:
        raise RuntimeError('Enable assertions')
    assert data['clockColumns'] == COLUMNS and data['gateColumns'] == GATE
    prior = data['commit'] == PRIOR
    raw, presented, effective = [], [], []
    for row in data['rows']:
        check_clocks(row['source'], prior, True)
        a,b,c = check_clocks(row['observer'], prior, False)
        raw.extend(a)
        presented.extend(b)
        effective.extend(c)

    # Earlier builds passed the negative time into presentPeers/faces, but
    # appendTrace used max(0, now-born). Verify that visual timeline only
    # after proving the exact negative inputs above. Preserve all raw evidence.
    visual = deepcopy(data) if prior else data
    if prior:
        for row in visual['rows']:
            for role in ('observer', 'source'):
                report = row[role]
                for trace, sample in zip(report['traces'], report['clock']['trace']):
                    trace[1] = sample[-1]
                for muzzle, sample in zip(report['muzzles'], report['clock']['peer']):
                    muzzle[-1] = sample[-1]
    result = mixed.verify(visual, folder)
    return dict(result, rawAgesMs=raw, presentationAgesMs=presented, traceAgesMs=effective)


if __name__ == '__main__':
    from shiftfire_sound import run
    parser = ArgumentParser(description=__doc__)
    for arg in ('game','receipt','out'):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    if not __debug__ or args.out.exists() or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Use a new directory outside the game with assertions enabled.')
    receipt = json.loads(args.receipt.read_bytes())
    args.out.mkdir(parents=True)
    data = run(args.game.resolve(), receipt, False, observe=WATCH, exercise=lambda *p: mixed.exercise(*p, args.out))
    data.update(clockColumns=COLUMNS, gateColumns=GATE, world='yerevan', loopbackOnly=True, inventorySha256=receipt['inventorySha256'],
                serverSha256=receipt['serverSha256'], settings=[65,False,False,False])
    for row in data['rows']:
        print(row['team'],row['observer']['clock']['gates'],row['observer']['clock']['peer'])
    (args.out/'summary.json').write_bytes((json.dumps(data,separators=(',',':'))+'\n').encode())
    print(verify(data, args.out))
