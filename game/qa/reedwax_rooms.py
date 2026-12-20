"""Replay Coalclay Gun Game under identical clocks on both server and content pairs."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import itertools
import json
from pathlib import Path
import subprocess

from threadwell_routes import build


QA = Path(__file__).resolve().parent
REGRESSION = QA.parent / 'verification/arda-worlds/reedwax/checks/regression.json'
ART = 'assets/worlds/gyumri/thread-sign.js'
PHASES = ('before', 'after')
# Test intervals just above the 35 ms delay requested by EncounterChecks,
# including staggered intervals and uneven sequences.
STEPS = [[n] for n in range(35, 56)] + [[n, n + 1] for n in range(35, 55)] + [
    [35, 44, 42, 37, 36, 43], [40, 39, 41, 46, 36, 37], [46, 47, 40, 43, 36],
    [35, 50, 37, 52], [43, 43, 42, 39, 46, 40],
]
NATIVE = r'''
using System.Diagnostics;
using System.Reflection;
using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

static string Sha(string file) => Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(file)));

var web = Path.Combine(args[0], "wwwroot");
var world = new WorldCatalog(web).Get("gyumri");
await BotNavigationMesh.Load(world);
var options = new JsonSerializerOptions(JsonSerializerDefaults.Web);
int[][] steps = JsonSerializer.Deserialize<int[][]>(File.ReadAllBytes(args[1]))!;
var tests = steps.Select(Play).ToArray();
var result = new {
    server = Sha(typeof(GameRoom).Assembly.Location), world.MapRevision,
    sign = Sha(Path.Combine(web, "assets/worlds/gyumri/thread-sign.js")),
    map = Sha(Path.Combine(web, "assets/maps/gyumri.json")),
    layout = Sha(Path.Combine(web, "assets/frontlines.json")),
    tests
};
File.WriteAllBytes(args[2], JsonSerializer.SerializeToUtf8Bytes(result, options));

object Play(int[] steps)
{
    const BindingFlags fields = BindingFlags.NonPublic | BindingFlags.Instance;
    var room = new GameRoom("coalclay-qa", world, 2, mode: "gun-game");
    var timer = (Stopwatch)typeof(GameRoom).GetField("clock", fields)!.GetValue(room)!;
    timer.Reset();
    var elapsed = typeof(Stopwatch).GetField("_elapsed", fields)!;
    var host = room.TryJoin("Stationary host") ?? throw new InvalidDataException("No host");
    room.Apply(host, new ClientCommand("console", null, null, null, Command:"bot add 3"));
    var players = ((List<Player>)typeof(GameRoom).GetField("players", fields)!.GetValue(room)!).ToArray();
    if (players.Length != 4 || host.Team != "cyan" || host.Slot != 0)
        throw new InvalidDataException("Unexpected seats");
    var ids = players.ToDictionary(p => p.Id);
    var impacts = new HashSet<string>();
    var used = new HashSet<Player>();
    var events = new List<object>();
    using var trace = new MemoryStream();
    using var writer = new BinaryWriter(trace);
    int ms = 0, ticks = 0, playing = 0, botHits = 0, hostHits = 0;
    int? firstImpact = null, finished = null;
    string? winner = null;
    string Seat(Player p) => $"{p.Team[0]}{p.Slot+1}";
    while (true)
    {
        elapsed.SetValue(timer, (long)Math.Round(ms * (double)Stopwatch.Frequency / 1000));
        if (Math.Abs(timer.Elapsed.TotalMilliseconds - ms) > .001)
            throw new InvalidDataException("Clock mismatch");
        room.Tick();
        writer.Write(ms);
        foreach (var p in players)
        {
            writer.Write(p.X); writer.Write(p.Y); writer.Write(p.Z); writer.Write(p.Yaw);
            writer.Write(p.Loadout.Hp); writer.Write(p.Loadout.Armor); writer.Write(p.Loadout.ActiveSlot);
            writer.Write(p.Loadout.PulseSequence); writer.Write(p.SpawnSequence);
        }
        // Match EncounterChecks. The winning shot can be in the final state only.
        while (host.Outbox.TryRead(out var raw))
        {
            using var parsed = JsonDocument.Parse(raw);
            var state = parsed.RootElement;
            if (state.GetProperty("type").GetString() != "state") continue;
            string? phase = state.GetProperty("phase").GetString();
            if (phase == "finished")
            {
                finished = ms;
                var id = state.GetProperty("gunGame").GetProperty("winnerId").GetString();
                winner = Seat(ids[id!]);
            }
            if (phase != "playing") continue;
            playing++;
            foreach (var p in state.GetProperty("players").EnumerateArray())
                if (p.GetProperty("isBot").GetBoolean() && p.GetProperty("pulseSequence").GetInt32() > 0)
                    used.Add(ids[p.GetProperty("id").GetString()!]);
            foreach (var hit in state.GetProperty("deviceImpacts").EnumerateArray())
            {
                if (!impacts.Add(hit.GetProperty("id").GetString()!)) continue;
                var from = ids[hit.GetProperty("sourceId").GetString()!];
                var target = ids[hit.GetProperty("targetId").GetString()!];
                if (from == host || from.Team == target.Team) continue;
                if (target == host) hostHits++;
                else { firstImpact ??= ms; botHits++; }
                events.Add(new {ms, from=Seat(from), target=Seat(target)});
            }
        }
        if (finished != null || ms >= 90000) break;
        ms = Math.Min(ms + steps[ticks++ % steps.Length], 90000);
    }
    return new {
        steps, ticks, playing, users = used.Count, botHits, hostHits, firstImpact,
        finished, winner, events,
        trajectory = Convert.ToHexStringLower(SHA256.HashData(trace.ToArray()))
    };
}
'''


def digest(obj):
    return sha256(json.dumps(obj, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def compare(publications, scratch, record):
    scratch.mkdir(parents=True, exist_ok=True)
    server = record['assemblies']
    revisions = dict(zip(PHASES, record['stations']['revisions']['gyumri'], strict=True))
    scripts = dict(zip(PHASES, record['client']['changed'][ART], strict=True))
    source = scratch / 'rooms.cs'
    source.write_text(NATIVE, encoding='utf8', newline='\n')
    intervals = scratch / 'steps.json'
    intervals.write_text(json.dumps(STEPS), encoding='utf8')

    def compile_server(key):
        pub = publications[key]
        assert sha256((pub / 'PrismYard.Server.dll').read_bytes()).hexdigest() == server[key]
        return build(scratch / key, pub, [source])

    def run(pair):
        binary, web = pair
        output = scratch / f'{binary}-{web}.json'
        subprocess.run(['dotnet', compiled[binary], publications[web], intervals, output], check=True)
        rows = json.loads(output.read_bytes())
        assert rows.pop('server') == server[binary]
        assert rows.pop('mapRevision') == revisions[web] and rows.pop('sign') == scripts[web]
        assert [r['steps'] for r in rows['tests']] == STEPS
        return rows

    with ThreadPoolExecutor(max_workers=4) as workers:
        compiled = dict(zip(PHASES, workers.map(compile_server, PHASES), strict=True))
        pairs = list(itertools.product(PHASES, repeat=2))
        datasets = list(workers.map(run, pairs))

    # Includes every end-of-tick tape, winner, hit time and shooter / target pair.
    source_rows = datasets[0]
    assert all(rows == source_rows for rows in datasets)
    live = {tag: [row for row in record['coalclay']['encounters'][tag] if row['mode'] == 'gun-game']
            for tag in PHASES}
    compact = []
    for test in source_rows['tests']:
        assert test['playing'] > 0 and test['ticks'] > 0 and test['users'] > 0
        assert len(test['events']) == test['botHits'] + test['hostHits']
        compact.append([test[k] for k in ('steps', 'playing', 'botHits', 'hostHits', 'users',
                                          'firstImpact', 'finished', 'winner')])
    return dict(
        reference=sha256(REGRESSION.read_bytes()).hexdigest(), server=server, sign=scripts,
        revisions=revisions, map=source_rows['map'], layout=source_rows['layout'],
        live=live, windows=len(datasets)*len(STEPS),
        crosses=[dict(server=binary, web=web, replaySha256=digest(data))
                 for (binary, web), data in zip(pairs, datasets, strict=True)],
        fields=['repeatingIntervalsMs', 'playingSnapshots', 'botHits', 'hostHits', 'deviceUsers',
                'firstBotImpactMs', 'finishMs', 'winningSeat'],
        schedules=compact,
        method=('The native Gun Game room had one stationary Cyan host and three bots. '
                'GameRoom.Tick ran at zero and at the listed intervals until victory or 90 seconds. '
                'The two published assemblies each ran in separate processes against each content tree. '
                'The hashes cover all four players at every tick including position, yaw, armour, HP, '
                'active slot, pulse count, spawn sequence and all observed impact times and seat pairs. '
                'Only unique opponent impacts in playing states count, matching EncounterChecks. '
                'The final state identifies the winner. A winning hit seen only there is excluded.'),
        limits=('The earlier live jobs did not record every timer interval. '
                'These repeatable schedules test sensitivity to timing. They cannot recover the exact live clocks.'))


def main():
    if not __debug__:
        raise RuntimeError('Use Python with assertions enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    for name in (*PHASES, 'scratch'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    root = args.scratch.resolve()
    publications = {tag: getattr(args, tag).resolve() for tag in PHASES}
    report = compare(publications, root, json.loads(REGRESSION.read_bytes()))
    (root / 'rooms.json').write_text(json.dumps(report, allow_nan=False, separators=(',', ':')) + '\n',
                                     encoding='utf8', newline='\n')
    print('Matched', report['windows'], 'rooms across four combinations')
    print('Impacts to bots and host by clock', [(r[0], r[2:4]) for r in report['schedules']])


if __name__ == '__main__':
    main()
