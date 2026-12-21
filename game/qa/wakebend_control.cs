using System.Runtime.CompilerServices;
using System.Text.Json;
using PrismYard.Server;

if (args.Length is not (2 or 3)) throw new ArgumentException("Expected publication, output and optional track.");
var pub = Path.GetFullPath(args[0]);
var hash = RoomDamageReplay.ServerHash(pub);
var dock = new WorldCatalog(Path.Combine(pub, "wwwroot")).Get("harbor");
if (args.Length == 2)
    await OpeningRaces.Record(dock, hash, args[1]);
else
    OpeningRaces.Replay(dock, hash, args[2], args[1]);

internal static partial class OpeningRaces
{
    private const int Last = 780;
    private static readonly double[] Aim = [0, -.054, .054, -.44999, .44999];
    private static readonly JsonSerializerOptions Json = new(JsonSerializerDefaults.Web);

    private readonly record struct Spot(double X, double Y, double Z)
    {
        public Spot(Player actor) : this(actor.X, actor.Y, actor.Z) { }
    }
    private sealed record Tape(string Hash, string Revision, Dictionary<string, Spot[]> Tracks,
                               Dictionary<string, Spot> Starts, Dictionary<string, int> Entry);

    internal static async Task Record(WorldDefinition world, string hash, string output)
    {
        var mesh = await BotNavigationMesh.Load(world);
        var deck = world.Frontline!.WalkSurfaces.Single(s => s.StartY > 0 && s.StartY == s.EndY);
        var starts = new Dictionary<string, Spot>();
        var entry = new Dictionary<string, int>();
        var tracks = new Dictionary<string, Spot[]>();
        foreach (string team in new[]{"cyan","amber"})
        for (int slot=0; slot<8; slot++)
        foreach (bool markA in new[]{true,false})
        {
            string id = $"{team[0]}{slot+1}";
            var racer = new Racer(world, deck, team, slot, markA);
            starts[id] = new Spot(racer.Body);
            if (team=="amber" && slot!=5) continue;
            string key = $"{id}-{(markA?"A":"B")}";
            var track = new Spot[Last+1];
            track[0] = new Spot(racer.Body);
            for (int tick=1; tick<=Last; tick++)
            {
                racer.Move(world, mesh, deck, tick);
                track[tick] = new Spot(racer.Body);
            }
            entry[key] = racer.Entered ?? throw new InvalidDataException("No deck entry before cutoff.");
            tracks.Add(key,track);
        }
        File.WriteAllText(output,JsonSerializer.Serialize(new Tape(hash,world.MapRevision,tracks,starts,entry),Json));
    }

    [UnsafeAccessor(UnsafeAccessorKind.Field,Name="<X>k__BackingField")]
    private static extern ref double PositionX(Player p);
    [UnsafeAccessor(UnsafeAccessorKind.Field,Name="<Z>k__BackingField")]
    private static extern ref double PositionZ(Player p);
    [UnsafeAccessor(UnsafeAccessorKind.Field,Name="movement")]
    private static extern ref MovementPhysics Movement(Player p);

    private static void Place(WorldDefinition world, Player actor, Spot sample)
    {
        if (!world.CanOccupy(sample.X,sample.Z)) throw new InvalidDataException($"Blocked sample {sample}.");
        PositionX(actor) = sample.X;
        PositionZ(actor) = sample.Z;
        Movement(actor).ResetOnSpawn(world,sample.X,sample.Z);
        if (!actor.Grounded || sample != new Spot(actor)) throw new InvalidDataException($"Wrong feet {sample}.");
    }

    internal static void Replay(WorldDefinition world, string hash, string file, string output)
    {
        var tape = JsonSerializer.Deserialize<Tape>(File.ReadAllBytes(file),Json)!;
        var test = new StationaryDamageRoom(world,_=>"fitter");
        foreach (var (id,spot) in tape.Starts)
            if (spot!=new Spot(test[id])) throw new InvalidDataException($"Changed start at {id}.");
        var cases = new Dictionary<string, string[]>();
        foreach (string mark in new[]{"A","B"})
        foreach (string fixture in new[]{"parked","running"})
        for (int seat=1; seat<=8; seat++)
        {
            string cyan = $"c{seat}";
            var track = tape.Tracks[$"a6-{mark}"];
            var enemy = tape.Tracks[$"{cyan}-{(mark=="A"?"B":"A")}"];
            var outcomes = new char[2*Aim.Length][];
            for (int n=0;n<outcomes.Length;n++) outcomes[n] = new char[Last+1];
            for (int tick=0; tick<=Last; tick++)
            {
                var room = new StationaryDamageRoom(world,_=>"fitter");
                var c = room[cyan];
                var a = room["a6"];
                Place(world,a,track[tick]);
                if (fixture=="running") Place(world,c,enemy[tick]);
                void Sample(Player from,Player to,int first)
                {
                    var dx=to.X-from.X;
                    var dz=to.Z-from.Z;
                    var distance=double.Hypot(dx,dz);
                    var yaw=Math.Atan2(dx,dz);
                    for (int j=0;j<Aim.Length;j++)
                    {
                        string? victim=room.FireAt(from,yaw+Math.Atan2(Aim[j],distance),false);
                        outcomes[first+j][tick] = victim==null ? '.' : victim[1];
                    }
                }
                Sample(c,a,0);
                Sample(a,c,Aim.Length);
            }
            cases.Add($"{mark}/{fixture}/{cyan}",outcomes.Select(chars=>new string(chars)).ToArray());
        }
        var report = new {server=hash, tape.Hash, world.MapRevision, tape.Revision, last=Last, offsets=Aim, cases};
        File.WriteAllText(output,JsonSerializer.Serialize(report,Json));
    }
}
