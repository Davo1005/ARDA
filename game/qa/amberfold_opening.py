"""Recheck Rosevault's occupied steps, signed tracks and physical cover using two publications."""
from argparse import ArgumentParser
from collections import Counter
import csv
import gzip
import importlib.util
import json
import math
from pathlib import Path
import subprocess

QA = Path(__file__).resolve().parent
REPO = QA.parents[1]
ARCHIVE = REPO / 'game/verification/arda-worlds'
RECEIPT = ARCHIVE / 'amberfold/opening/approaches.json'
STEP = QA / 'RosevaultStep'
DELIVERY = QA / 'RosevaultDelivery'
MAP = 'wwwroot/assets/maps/yerevan.json'
FRONT = 'wwwroot/assets/frontlines.json'
SPEC = importlib.util.spec_from_file_location('delivery', DELIVERY / 'run.py')
delivery = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(delivery)
read, check, digest = delivery.read, delivery.check, delivery.value_hash

# Rerun the actual grounded racer on both marks. Only the start points vary.
# The existing mesh is shared because neither the ground nor the cover changes.
TRIAL = r"""
internal static partial class OpeningRaces
{
    internal static async Task Scan(string web, WorldDefinition baseline, string output)
    {
        var bytes = File.ReadAllBytes(Path.Combine(web,"assets","maps","yerevan.json"));
        var map = JsonSerializer.Deserialize<SharedWorldMap>(bytes, new JsonSerializerOptions(JsonSerializerDefaults.Web))!;
        var mesh = await BotNavigationMesh.Load(baseline);
        var line = baseline.Frontline!;
        var deck = line.WalkSurfaces.Single(s => s.StartY > 0 && s.StartY == s.EndY);
        WorldDefinition Variant(WorldSpawn[] seats, FrontlineLayout shape) =>
            new(web,map.Key,map.Name,map.MapId,map.HalfSize,map.Blocks,map.Spawns.Cyan,seats,bytes,
                map.WalkSurfaces,map.Rooms,shape);
        using var outFile = File.CreateText(Path.Combine(output,"timing.csv"));
        foreach (int dx in Enumerable.Range(0,55))
        foreach (int dz in dx is 30 or 34 or 35 or 36 or 37 or 38 or 40
            ? Enumerable.Range(-29,59).Select(n => n*5) : new[]{0})
        {
            var seats = map.Spawns.Amber.ToArray();
            foreach (int i in new[]{2,6})
                seats[i] = seats[i] with {X = seats[i].X + dx/1000d, Z = seats[i].Z + dz/1000d};
            var world = Variant(seats,line);
            var ticks = new List<int>{dx,dz};
            foreach (int slot in new[]{2,6})
            foreach (bool a in new[]{true,false})
            {
                var racer = new Racer(world,deck,"amber",slot,a);
                for (int t=1; t<2400 && !racer.Entered.HasValue; t++) racer.Move(world,mesh,deck,t);
                ticks.Add(racer.Entered ?? throw new InvalidDataException("Missing entry."));
            }
            outFile.WriteLine(string.Join(',',ticks));
        }
        var shields = new List<object>();
        foreach (int mm in new[]{0,2,24,25,30,31})
        {
            var cover = line.Cover.ToArray();
            var i = Array.FindIndex(cover, b => b.X == .601 && b.Z == 10.2);
            var panel = cover[i];
            cover[i] = panel with {X = panel.X - mm/2000d, W = panel.W + mm/1000d};
            var world = Variant(map.Spawns.Amber,new FrontlineLayout(cover,line.WalkSurfaces));
            int[] hits = new int[2];
            foreach (var j in new[]{0,1})
            foreach (var sc in new[]{false,true})
            foreach (var tc in new[]{false,true})
            {
                var room = new GameRoom("screen",world,8);
                for(int n=0; n<16; n++)
                    room.TryJoin((n%2 == 0 ? "c" : "a")+(n/2+1), "wayfinder");
                var players = Access.Players(room);
                var from = players.Single(p => p.Name == (j==0 ? "c1" : "c5"));
                var to = players.Single(p => p.Name == "a7");
                var yaw = Math.Atan2(to.X-from.X,to.Z-from.Z);
                from.SetMovementInput(0,0,yaw,sc,false);
                to.SetMovementInput(0,0,to.Yaw,tc,false);
                var hp = players.ToDictionary(p => p,p => p.Loadout.Hp + p.Loadout.Armor);
                var sequence = from.Loadout.PulseSequence;
                room.Apply(from,new ClientCommand("pulse",null,null,null));
                if(from.Loadout.PulseSequence != sequence+1) throw new InvalidDataException("Pulse rejected.");
                var hit = players.SingleOrDefault(p => p.Loadout.Hp+p.Loadout.Armor != hp[p]);
                if(hit != null && hit.Name != "a3") throw new InvalidDataException("Transferred pulse.");
                if(hit != null) hits[j]++;
            }
            shields.Add(new{mm,c1=hits[0],c5=hits[1],walk=world.CanOccupy(-2,10.2)});
        }
        File.WriteAllText(Path.Combine(output,"shields.json"), JsonSerializer.Serialize(shields));
    }
}
"""


def run(*args):
    subprocess.run(args, cwd=REPO, check=True)


def capture(pub, folder, phase):
    folder.mkdir(exist_ok=True, parents=True)
    # The old fixture correctly requires damage in the signed baseline. In the
    # candidate the same accepted pulses must leave every room member intact.
    source = (STEP / 'Step.cs').read_text(encoding='utf8')
    source = source.replace('main.Shot.Recipient != "a3" || main.Shot.Damage != 50',
                            'main.Shot.Recipient != expected || main.Shot.Damage != (expected == null ? 0 : 50)')
    source = source.replace('or "duel" ? null : "a3"', 'or "duel" ? null : expected')
    source = source.replace('var frames =', 'string? expected = args[2]=="before" ? "a3" : null;\nvar frames =')
    check(source.count('expected') == 4, 'RosevaultStep fixture changed')
    source = source.replace('static string Posture(', '''
var output = Path.GetDirectoryName(args[1])!;
await OpeningRaces.WriteStepTracks(world,Path.Combine(output,"tracks.json"));
if (args[2]=="before") await OpeningRaces.Scan(Path.Combine(pub,"wwwroot"),world,output);
if (args[2]=="after") {
    var prior = Path.Combine(output,"..","before","tracks.json");
    var recorded = JsonSerializer.Deserialize<Dictionary<string,double[][]>>(File.ReadAllText(prior))!;
    foreach (var p in recorded.Values.SelectMany(t=>t))
        if (!world.CanOccupy(p[0],p[2])) throw new InvalidDataException("Original track obstructed.");
}
await RosevaultReturn.Write(pub,Path.Combine(output,"routes.json"));
static string Posture(''')
    (folder / 'Probe.cs').write_text(source + '\n' + TRIAL, encoding='utf8')
    project = folder / 'StationRoutes.csproj'
    project.write_bytes((DELIVERY / project.name).read_bytes())
    binary = folder / 'bin'
    run('dotnet', 'build', project, '-c', 'Release', '--artifacts-path', folder / 'obj', '-o', binary,
        f'-p:GameDir={pub}', f'-p:QaDir={QA / "BotNavigationChecks"}', '-v:q')
    run('dotnet', binary / 'BotNavigationChecks.dll', pub, folder / 'raw.json', phase)
    run('node', STEP / 'frame-clock.mjs', pub, folder / 'raw.json', folder / 'clock.json')
    run('node', DELIVERY / 'c1-delivery.mjs', pub, folder / 'clock.json', folder / 'frames.json')


def navigation(before, after):
    r, s = [read(d / 'routes.json') for d in (before, after)]
    old, new = [read(d / 'tracks.json') for d in (before, after)]
    historic = read(ARCHIVE / 'bobbin/rosevault-return.json')
    fields = [k for k in delivery.ROUTE_FIELDS if historic[k] == r[k]]
    check(set(fields) == set(delivery.ROUTE_FIELDS) - {'bots'}, 'Bobbin route differences changed')
    tracks = {k.split('-')[0] + ('-True' if k.endswith('-A') else '-False'): [[x,z] for x,y,z in points]
              for k, points in old.items()}
    prior = read(ARCHIVE / 'bobbin/after-grounded-shielding.json')['measurements']
    check(len(old) == 32 and digest(tracks) == prior['trackHash'], 'Bobbin approaches changed')
    reference = dict(positionSamples=sum(map(len,old.values())), allXYZSha256=digest(old), bobbinXZSha256=digest(tracks),
                     matchesBobbin=fields, patrolTurns={r['team']: len(r['turns']) for r in r['bots']},
                     patrolSha256=digest(r['bots']), routeFieldsSha256=digest({k:r[k] for k in delivery.ROUTE_FIELDS}),
                     signedStationWalks=sum(d['name']=='Signed Station walk' for t in r['trips'] for d in t['routes']))
    common = [field for field in delivery.ROUTE_FIELDS if r[field] == s[field]]
    check(set(common) == set(delivery.ROUTE_FIELDS) - {'doorReturns'}, 'Signed circuit or patrol changed')
    check(old.keys() == new.keys(), 'Approaches changed')
    changes = {}
    for key, trace in old.items():
        trial = new[key]
        if trace == trial:
            continue
        def distance(points):
            return sum(math.dist(a, b) for a, b in zip(points, points[1:]))
        gap = len(trial) - len(trace)
        endpoint = math.dist(trace[-1], trial[-1])
        check(gap == {'a3': 2, 'a7': 3}[key[:2]] and endpoint < 1e-11, 'Unexpected deck arrival')
        changes[key] = dict(startX=[trace[0][0], trial[0][0]], entryTick=[len(trace)-1, len(trial)-1],
                            pathMetres=[round(distance(t), 6) for t in (trace, trial)],
                            maxSameTickDeltaM=round(max(map(math.dist, trace, trial)), 6),
                            maxDistanceToOtherTrackSampleM=round(max(
                                min(math.dist(a, b) for b in target)
                                for source, target in ((trace, trial), (trial, trace)) for a in source), 6),
                            finalDeltaM=endpoint)
    check(set(changes) == {'a3-A', 'a3-B', 'a7-A', 'a7-B'}, 'Unexpected deck track changes')
    changed_doors = {}
    for a, b in zip(r['doorReturns'], s['doorReturns'], strict=True):
        if a == b:
            continue
        check(a['team'] == b['team'] == 'amber' and a['slot'] == b['slot'] in (3,7), 'Unexpected door origin')
        check(a['replans'] == b['replans'] == [], 'Door route replanned')
        for d, e in zip(a['doors'], b['doors'], strict=True):
            check(all(d[k] == e[k] for k in ('id','entry','opposite')), 'Door crossing changed')
        for d, e in zip(a['shelterReturns'], b['shelterReturns'], strict=True):
            check(d['observation']['stop'] == e['observation']['stop'], 'Shelter target changed')
        changed_doors['a%d-%s' % (a['slot'], 'crouched' if a['crouch'] else 'standing')] = [a['ticks'], b['ticks']]
    check(len(changed_doors) == 4, 'Seat/stance coverage changed')
    def stats(k):
        rows = [d for origin in s['doorReturns'] for d in origin[k]]
        return dict(total=len(rows), maxRecordedReturnErrorM=max(d['returnError'] for d in rows))
    return dict(baseline=reference, allPreviousXZStillOccupiable=reference['positionSamples'],
                candidateSamples=sum(map(len, new.values())), candidateXYZSha256=digest(new),
                identicalTracks=32-len(changes), changedTracks=changes, identicalRouteFields=common,
                doors=stats('doors'), shelters=stats('shelterReturns'), changedReturnCircuitTicks=changed_doors)


def motion(before, after):
    phases = []
    schedules = []
    for root in (before, after):
        data = read(root / 'frames.json')
        routes = read(root / 'routes.json')
        check(all(data[k] == routes[k] for k in ('revision', 'serverSha256')), 'Mixed builds')
        frames = data['frames']
        if root == before:
            archived = json.loads(gzip.decompress((ARCHIVE / 'lastpost/after-c1-delivery-frames.json.gz').read_bytes()))
            check(frames == archived['frames'] and data['staticControls'] == archived['staticControls'],
                  'Lastpost baseline changed')
        scenarios = [delivery.scenario(frames, side, posture) for side in ('left','right')
                     for posture in ('SS','SC','CS','CC')]
        schedules.append(digest([scenarios, [[actor for k in ('actors', *delivery.CLOCK_KEYS.values())
                                             for actor in f[k] if actor['id']=='c1'] for f in frames]]))
        def counts(shots):
            check(all(s['accepted'] and s['sequenceAfter']==s['sequenceBefore']+1 for s in shots), 'Rejected shot')
            return dict(Counter((s['recipient'] or 'miss')+'/'+str(s['damage']) for s in shots))
        occupied = counts([f['shot'] for f in frames])
        variants = {k:counts([f['controls'][k] for f in frames]) for k in frames[0]['controls']}
        controls = counts([f['shot'] for f in data['staticControls']])
        check(occupied == ({'a3/50':248} if root == before else {'miss/0':248}), 'Occupied step changed')
        check(controls == ({'a3/50':8, 'c1/50':12, 'miss/0':140} if root == before else {'miss/0':160}),
              'Static controls changed')
        check(all(v == (occupied if k in ('held-c1','omit-c1') else {'miss/0':248})
                  for k,v in variants.items()), 'Movement transfer')
        phases.append(dict(revision=data['revision'], serverSha256=data['serverSha256'], mapSha256=routes['mapSha256'],
                           occupied=occupied, movementControls=variants, staticControls=controls))
    check(schedules[0] == schedules[1], 'C1 motion or delivery changed')
    return dict(before=phases[0], after=phases[1], identicalC1PoseAndScheduleSha256=schedules[0])


def trial(before):
    shields = read(before / 'shields.json')
    with (before / 'timing.csv').open() as source:
        records = [list(map(int,row)) for row in csv.reader(source)]
    check(len(records) == 461 and all(a==b and c==d for _,_,a,b,c,d in records), 'Incomplete scan')
    flat = {x:(a,c) for x,z,a,b,c,d in records if z==0}
    east = {}
    for key, ticks in flat.items():
        diff = ticks[0]-409
        check(diff == ticks[1]-428, 'Different team mark offsets')
        east.setdefault(str(diff),[key,key])[1] = key
    limits = {}
    for dx in (30,34,35,36,37,38,40):
        scores = [(z,(a,c)) for x,z,a,b,c,d in records if x==dx]
        check(len(scores)==59 and all(a>=flat[dx][0] and b>=flat[dx][1] for _,(a,b) in scores),
              'A faster start needs review')
        best = [z for z, pair in scores if pair==flat[dx]]
        limits[str(dx)] = [min(best),max(best)]
    pairs = {f'{a}/{b}':[flat[a][0],flat[b][1]] for a,b in ((0,0),(30,36),(36,36),(36,38),(40,40))}
    return dict(groundedScreenTrials=shields, independentSeatOffsetCases=len(records),
                groundedSeatMarkRuns=4*len(records), timingSha256=digest(records), eastMmRangeByAddedTicks=east,
                observedBestZBoundsMmByEastMm=limits, entryTicksA3A7ByEastMm=pairs)


def compare(before, after, baseline, candidate):
    old, new = read(baseline / MAP), read(candidate / MAP)
    check(read(baseline / FRONT)['yerevan'] == read(candidate / FRONT)['yerevan'], 'Live cover changed')
    for i, dx in ((2,.036),(6,.038)):
        check(old['spawns']['amber'][i]['x']==-1.5, 'Wrong start')
        old['spawns']['amber'][i]['x'] += dx
    check(old == new, 'Unexpected map edits')
    return dict(world='Rosevault', movement=motion(before,after), routes=navigation(before,after), trials=trial(before))


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('baseline', type=Path)
    parser.add_argument('candidate', type=Path)
    parser.add_argument('scratch', type=Path, help='New disposable folder outside either publication')
    args = parser.parse_args()
    workspace = args.scratch.resolve()
    baseline, candidate = args.baseline.resolve(), args.candidate.resolve()
    check(not any(workspace.is_relative_to(pub) for pub in (baseline,candidate)), 'Choose separate scratch')
    workspace.mkdir(parents=True, exist_ok=False)
    before, after = workspace / 'before', workspace / 'after'
    capture(baseline,before,'before')
    capture(candidate,after,'after')
    report = compare(before, after, baseline, candidate)
    (workspace / 'approaches.json').write_text(json.dumps(report,indent=2)+'\n', encoding='utf8')
    check(read(RECEIPT)==report, 'Native evidence changed. Inspect the measured report.')
    print('Rosevault opening, return, movement and shield checks reproduced.')


if __name__ == '__main__':
    main()
