using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

var before = Path.GetFullPath(args[0]);
var after = Path.GetFullPath(args[1]);
var output = Path.GetFullPath(args[2]);
Directory.CreateDirectory(output);
string Name(string stem) => Path.Combine(output, stem + ".json");

if (args[3] is "routes" or "probe")
{
    if (args[3] == "routes")
    {
        await KilnReturn.Write(before, Name("before"));
        await KilnReturn.Write(after, Name("after"));
        await Opening.Access(before, Name("access-before"));
    }
    else
        Opening.Dense(after, Name("dense-after"));
    await Opening.Access(after, Name("access-after"));
    // This existing regression gate also rejects changed tracks. Report its
    // actual verdict separately from the access and centre tests.
    string? issue = null;
    try
    {
        await OpeningRaces.CompareMovingSight("kiln-arcade", before, after, Name("moving"));
    }
    catch (InvalidDataException e) when (e.Message == "Unexpected track change, new exposure or ineffective spawn relocation.")
    {
        issue = e.Message;
    }
    File.WriteAllText(Name("verdict"), JsonSerializer.Serialize(new
    {
        issue
    }));
    return 0;
}
if (args[3] == "race")
{
    foreach (var (pub, label) in new[] { (before, "before"), (after, "after") })
    {
        var world = new WorldCatalog(Path.Combine(pub, "wwwroot")).Get("kiln-arcade");
        File.WriteAllText(Name("deck-" + label), JsonSerializer.Serialize(OpeningRaces.Kiln(world), new JsonSerializerOptions(JsonSerializerDefaults.Web)));
    }
    return 0;
}
if (args[3] == "damage")
{
    if (!Opening.Compare(before, after, Name("hits")))
        return 1;
    Opening.Dense(before, Name("dense-before"));
    Opening.Dense(after, Name("dense-after"));
    return 0;
}
throw new ArgumentException("Unknown exercise");

internal static class Opening
{
    private static readonly JsonSerializerOptions Json = new(JsonSerializerDefaults.Web);
    private static readonly string[] Teams = ["amber", "cyan"];
    private static readonly bool[] Stances = [false, true];
    private static readonly string[] Models = ["fitter", "wayfinder"];
    private static bool Selected(string a, string b)
    {
        if (a[0] == 'c')
            (a, b) = (b, a);
        return (a, b) is ("a1", "c8") or ("a5", "c6") or ("a6", "c7") or ("a7", "c6") or ("a8", "c8")
                     or ("a3", "c4") or ("a7", "c7") or ("a5", "c8");
    }
    private static readonly OccupiedOpeningDamage.Scenario Test = new("kiln-arcade", "mixedKiln", 16,
        "All 128 directed pairs plus five exposed and three historical pairs in both directions with nine model combinations and isolated seats.",
        Selected, IsolatePair: true, RequireNoInterceptions: true);

    private static string Capture(string pub) => OccupiedOpeningDamage.Capture(pub, Test);
    public static bool Compare(string before, string after, string file) =>
        OccupiedOpeningDamage.Write(before, after, file, typeof(Opening), nameof(Capture), Test);
    private static WorldDefinition Load(string pub) => new WorldCatalog(Path.Combine(pub, "wwwroot")).Get("kiln-arcade");

    // Millimetre chord sweep against both full rosters, including grazing directions.
    public static void Dense(string pub, string output)
    {
        var w = Load(pub);
        var rows = new List<object>();
        foreach (var model in Models)
            foreach (var reverse in Stances)
                foreach (var crouch in Stances)
                    foreach (var targetLow in Stances)
                    {
                        var room = new StationaryDamageRoom(w, _ => model);
                        var source = reverse ? "c7" : "a6";
                        var target = reverse ? "a6" : "c7";
                        var a = room[source];
                        var b = room[target];
                        b.SetMovementInput(0, 0, b.Yaw, targetLow, false);
                        double dx = b.X - a.X, dz = b.Z - a.Z, len = double.Hypot(dx, dz), yaw = Math.Atan2(dx, dz);
                        var damage = new List<int>();
                        int accepted = 0;
                        for (int mm = -450; mm <= 450; mm++)
                        {
                            // Each room has a finite round clock. Preserve cadence and start
                            // a fresh, fully occupied room before every 100-shot block.
                            if (accepted > 0 && accepted % 100 == 0)
                            {
                                room = new StationaryDamageRoom(w, _ => model);
                                a = room[source];
                                b = room[target];
                                b.SetMovementInput(0, 0, b.Yaw, targetLow, false);
                            }
                            var hit = room.FireAt(a, yaw + Math.Asin(mm * .001 / len), crouch);
                            accepted++;
                            if (hit == null)
                                continue;
                            if (hit != target)
                                throw new InvalidDataException("An intervening player was hit");
                            damage.Add(mm);
                        }
                        rows.Add(new
                        {
                            model,
                            source,
                            target,
                            crouch,
                            targetLow,
                            accepted,
                            damage
                        });
                    }
        File.WriteAllText(output, JsonSerializer.Serialize(new
        {
            w.MapRevision,
            rows
        }, Json));
    }

    public static async Task Access(string pub, string output)
    {
        var w = Load(pub);
        var mesh = await BotNavigationMesh.Load(w);
        BotPoint[] goals = [new(-6.204,-14.067),new(.077,7.155),new(-11.75,-21.5),new(9.875,-20),
            new(0,-27.25),new(8,26.9),new(16,-4.75),new(16,4.75),new(16,0),new(12,0)];
        var runs = new List<object>();
        foreach (var team in Teams)
            for (int slot = 0; slot < 8; slot++)
                foreach (var goal in goals)
                {
                    var body = new Player("Kiln approach", team, slot: slot);
                    body.Respawn(w);
                    var origin = BotPoint.At(body);
                    var route = new BotRoute();
                    int plans = 0, contacts = 0, step = 0;
                    for (; step < 2400; step++)
                    {
                        var now = TimeSpan.FromSeconds(step / 60d);
                        if (step % 24 == 0 && route.NeedsPlan(now, goal))
                        {
                            route.Plan(mesh, BotPoint.At(body), goal, new HashSet<int>(), now);
                            plans++;
                        }
                        int touch = body.WallContactSequence;
                        route.Steer(body, mesh, now, null);
                        body.Move(1d / 60, w);
                        if (!body.Grounded || !w.CanOccupy(body.X, body.Z))
                            throw new InvalidDataException("Bad footprint");
                        if (touch != body.WallContactSequence)
                            contacts++;
                        if (route.Arrived)
                            break;
                    }
                    var error = BotPoint.At(body).Distance(goal);
                    runs.Add(new
                    {
                        team,
                        seat = slot + 1,
                        goal,
                        origin,
                        plans,
                        contacts,
                        ticks = step + 1,
                        error,
                        arrived = route.Arrived
                    });
                }
        File.WriteAllText(output, JsonSerializer.Serialize(new
        {
            w.MapRevision,
            runs
        }, Json));
    }
}

internal static partial class OpeningRaces
{
    public static object Kiln(WorldDefinition world) => MeasureSector(world, "Kiln Arcade");
}
