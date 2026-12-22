"""Compare native and applied AWP snapshots and replay adjacent ticks through PlayerOutbox."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import runpy
import subprocess
from tempfile import TemporaryDirectory


PRIOR = '16d06c8c4d63620dbd191f007eea4e48d88cd9d4'
CANDIDATE = 'a84a0ad0c4851a9746dcb7ad4c092466a4b28d26'
RATES = (1, 2)
EVENTS = ['shot', 'start', 'knife', 'restore', 'restart', 'complete', 'fresh']

# Capture native events before the tab queue sees them. Log only the server
# clock and anonymous state tuple, never the packet, names or connection.
WATCH = """async()=>{
  const protocol=PROTOCOL;
  let q,id,base;
  const read=(packet,stamp)=>{
    const p=packet.players.find(v=>v.id===id),a=p.longAmmo;
    const state=[p.activeSlot,p.pulseSequence,a?.loaded??null,a?.reserve??null,
        !!a?.reloading,a?.reloadStartedSequence??0,a?.reloadCompletedSequence??0];
    return [packet.inputTimeMs,protocol.findIndex(r=>String(r)===String(state)),
      a?.reloadRemainingMs??0,stamp-base,document.hidden];
  };
  const now=()=>Math.round(performance.now()*1000);
  window.WebSocket=class extends WebSocket{
    constructor(...args){
      super(...args);
      this.addEventListener('message',e=>{
        if(!q||this!==ws||!e.isTrusted)return;
        const t=now(),s=JSON.parse(e.data);
        if(s.type==='state')q.wire.push(read(s,t));
      },true);
    }
  };
  await (PEER_AUDIT)();
  const {LongEmitterFeedback}=await import('/long-emitter-feedback.js');
  const proto=LongEmitterFeedback.prototype,update=proto.update;
  proto.update=function(packet,self,audio,t,skip){
    if(q)q.delivered.push([...read(packet,now()),!!skip]);
    return update.apply(this,arguments);
  };
  const begin=startPair,finish=endPair;
  window.startPair=watch=>{
    begin(watch);
    id=watch?rival.id:mine.id;
    base=now();
    q={wire:[],delivered:[]};
  };
  window.endPair=()=>{
    const report={...finish(),stream:q};
    q=null;
    return report;
  };
}"""


def observe(game, receipt, folder, rate):
    import lockstep_peer as peer
    from shiftfire_sound import run

    folder.mkdir()
    monitor = WATCH.replace('PROTOCOL', json.dumps(peer.STATES)).replace('PEER_AUDIT', peer.AUDIT)

    def exercise(tab, away, shooter):
        for client in (tab, shooter):
            client.send('Emulation.setCPUThrottlingRate', rate=rate)
        try:
            return peer.exercise(tab, away, shooter, folder)
        finally:
            for client in (tab, shooter):
                client.send('Emulation.setCPUThrottlingRate', rate=1)

    data = run(game, receipt, False, observe=monitor, exercise=exercise)
    data.update(world='yerevan', loopbackOnly=True, inventorySha256=receipt['inventorySha256'],
                serverSha256=receipt['serverSha256'], settings=[65, False, False, False], cpu=rate)
    data['rows'].sort(key=lambda r: r['team'] != 'cyan')
    # Preserve counters even when the original strict comparison fails.
    for row in data['rows']:
        row['eventDeltaMs'] = [b[0]-a[0] for a, b in zip(row['source']['states'], row['observer']['states'])]
        print(rate, row['team'], 'observer minus actor', row['eventDeltaMs'], flush=True)
    write(folder/'trace.json', data)
    return data


def write(path, data):
    path.write_bytes((json.dumps(data, separators=(',', ':'))+'\n').encode())


# Run the actual packaged queue separately from both browsers. Each token
# carries just a measured tick and its state index. Adjacent completion
# snapshots are periodic. The other six observations are ordered commands.
CS = """
using System.Reflection;
using System.Text.Json;
using System.Threading.Channels;

var asm = Assembly.LoadFrom(args[0]);
var type = asm.GetType("PrismYard.Server.PlayerOutbox", true)!;
var enqueue = type.GetMethod("Enqueue")!;
int[][] replay(int[][] tokens, bool immediate, bool ordered){
    var inbox = (ChannelReader<byte[]>)Activator.CreateInstance(type, new object[]{16})!;
    var seen = new List<int[]>();
    void drain(){
        while (inbox.TryRead(out var raw)) seen.Add(JsonSerializer.Deserialize<int[]>(raw)!);
    }
    foreach(var item in tokens){
        bool periodic = item[1] == 6 && !ordered;
        enqueue.Invoke(inbox, new object[]{JsonSerializer.SerializeToUtf8Bytes(item),periodic});
        if(immediate)drain();
    }
    drain();
    return seen.ToArray();
}
var samples = JsonSerializer.Deserialize<int[][][]>(Console.In.ReadToEnd())!;
Console.Write(JsonSerializer.Serialize(samples.Select(input => new {
    immediate = replay(input,true,false),
    paused = replay(input,false,false),
    orderedControl = replay(input,false,true)
})));
"""

PROJECT = """<Project Sdk="Microsoft.NET.Sdk">
<PropertyGroup>
  <OutputType>Exe</OutputType><TargetFramework>net10.0</TargetFramework>
  <ImplicitUsings>enable</ImplicitUsings><NuGetAudit>false</NuGetAudit>
</PropertyGroup>
<ItemGroup><FrameworkReference Include="Microsoft.AspNetCore.App" /></ItemGroup>
</Project>"""


def tokens(row):
    source = row['source']
    events = [[tick, i] for i, (tick, _, _) in enumerate(source['states'], 1)]
    second = next(t for t, i, *_ in source['stream']['wire'] if i == 6 and t > events[5][0])
    return events[:6] + [[second, 6]] + events[6:]


def outbox(game, result, folder):
    dll = game/'PrismYard.Server.dll'
    assert sha256(dll.read_bytes()).hexdigest() == result['serverSha256']
    inputs = [tokens(row) for run in result['runs'] for row in run['rows']]
    with TemporaryDirectory(dir=folder) as scratch:
        root = Path(scratch).resolve()
        (root/'Probe.csproj').write_text(PROJECT, 'utf8')
        (root/'Program.cs').write_text(CS, 'utf8')
        (root/'NuGet.Config').write_text('<configuration><packageSources><clear/></packageSources></configuration>', 'utf8')
        subprocess.run(['dotnet', 'build', 'Probe.csproj', '-c', 'Release', '--nologo', '-v:q',
                        '-p:UseSharedCompilation=false'], cwd=root, check=True, timeout=50)
        command = ['dotnet', str(root/'bin/Release/net10.0/Probe.dll'), str(dll.resolve())]
        reply = subprocess.run(command, cwd=root, check=True, input=json.dumps(inputs), text=True,
                               capture_output=True, timeout=20)
    return json.loads(reply.stdout)


def check_stream(actor, states, local):
    wire = actor['stream']['wire']
    delivered = actor['stream']['delivered']
    assert [v[:3] for v in wire] == [v[:3] for v in delivered]
    assert [v[0] for v in wire] == sorted(v[0] for v in wire)
    assert [v[3] for v in wire] == sorted(v[3] for v in wire)
    assert [v[3] for v in delivered] == sorted(v[3] for v in delivered)
    first = {}
    largest = 0
    for sent, received in zip(wire, delivered):
        tick, index, remaining, arrival, hidden = sent
        assert 0 <= index < len(states) and 0 <= remaining <= 1780
        assert states[index][4] or remaining == 0
        assert 0 <= arrival <= received[3] and tick > 0
        assert not received[4]
        largest = max(largest, received[3]-arrival)
        if index:
            first.setdefault(index, (sent, received))
    assert list(first) == list(range(1, 8))
    for i, (tick, values, skipped) in enumerate(actor['states'], 1):
        sent, received = first[i]
        assert tick == sent[0] and values == states[i] and skipped == received[5]
        assert sent[4] is (not local and i <= 3)
    if local:
        assert not any(v[4] for v in wire)
    else:
        assert sum(v[4] for v in wire) <= actor['batch'] < len(wire)
        assert first[1][1][3]-first[1][0][3] >= 1000000
    return len(wire), largest


def verify(data, folder):
    """Retain all original assertions. Queue replays stay separate from live gate results."""
    if not __debug__:
        raise RuntimeError('Enable assertions')
    gate = runpy.run_path(str(Path(__file__).with_name('lockstep_peer.py')))
    assert data['commit'] in (PRIOR, CANDIDATE) and data['world'] == 'yerevan'
    reports = data['runs']
    assert [r['cpu'] for r in reports] == list(RATES)
    assert len(data['outbox']) == 4
    packets = frames = images = 0
    shifts, held, delays = [], [], []
    for report in reports:
        path = Path(folder)/f"cpu-{report['cpu']}"
        assert report == json.loads((path/'trace.json').read_bytes())
        assert all(data[k] == v for k, v in report.items() if k not in ('cpu', 'rows'))
        counters = gate['verify'](report, path)
        frames += counters['frames']
        images += counters['images']
        delays.extend(counters['delayMs'])
        for row in report['rows']:
            assert row['eventDeltaMs'] == [0]*len(EVENTS)
            for role in ('source', 'observer'):
                n, lag = check_stream(row[role], gate['STATES'], role == 'source')
                packets += n
                if role == 'observer':
                    held.append(round(lag/1000, 1))
            inputs = tokens(row)
            replay = data['outbox'][len(shifts)]
            assert replay['immediate'] == replay['orderedControl'] == inputs
            assert replay['paused'] == inputs[:5] + inputs[6:]
            assert [v[1] for v in replay['paused']] == list(range(1, 8))
            first = [inputs[i] for i in (0, 1, 2, 3, 4, 5, 7)]
            delta = [b[0]-a[0] for a, b in zip(first, replay['paused'])]
            assert delta[:5] == [0]*5 and delta[5] > 0 and delta[6] == 0
            shifts.append(delta[5])
    return dict(teams=2, trials=4, shots=8, pairedEvents=28, wirePackets=packets,
                liveTickDifferences=0, frames=frames, images=images, delayedShotMs=delays,
                largestHoldMs=held, replayCompletionShiftMs=shifts, replayOrderedShifts=0)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    for field in ('game', 'receipt', 'out'):
        parser.add_argument(field, type=Path)
    args = parser.parse_args()
    if not __debug__ or args.out.exists() or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Use a new directory outside the game with assertions enabled.')
    receipt = json.loads(args.receipt.read_bytes())
    args.out.mkdir(parents=True)
    assert receipt['commit'] in (PRIOR, CANDIDATE)
    runs = [observe(args.game.resolve(), receipt, args.out/f'cpu-{rate}', rate) for rate in RATES]
    result = {**{k: v for k, v in runs[0].items() if k not in ('cpu', 'rows')}, 'runs': runs}
    result['outbox'] = outbox(args.game, result, args.out)
    write(args.out/'summary.json', result)
    print(verify(result, args.out))
