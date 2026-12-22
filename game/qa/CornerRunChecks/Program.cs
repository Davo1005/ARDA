using System.Diagnostics;
using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

if (args.Length != 2) throw new ArgumentException("Supply extracted player directory and new JSON file.");
var root = Path.GetFullPath(args[0]);
var web = Path.Combine(root, "wwwroot");
string Digest(string name) => Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(name)));
var server = Digest(Path.Combine(root, "PrismYard.Server.dll"));
if (server != Digest(typeof(Player).Assembly.Location))
    throw new InvalidOperationException("Measured assembly does not match the requested release.");
var catalog = new WorldCatalog(web);
var starts = new[] {
    new Start("yerevan", "amber", 0, 320, 355),
    new Start("melbourne", "cyan", 6, 245, 270)
};
var clocks = new Dictionary<string, double[]> {
    ["10"] = [100], ["20"] = [50], ["mixed"] = [13,43,7,84,35,18],
    ["60"] = [1000d / 60], ["240"] = [1000d / 240]
};
var contacts = new List<object>();
foreach (var start in starts)
{
    var world = catalog.Worlds.Single(w => w.Key == start.World);
    foreach (var slot in new[] { 35, 19 })
    foreach (var action in new[] { "sprint", "brake", "crouch", "walk" })
    foreach (var (clock, ticks) in clocks)
    {
        int changeMs = action == "sprint" ? 1000 : slot == 35 ? start.KnifeMs : start.RifleMs;
        Outcome Replay(int eventMs)
        {
            var p = new Player("Runner", start.Team, slot:start.Seat);
            p.Respawn(world);
            p.Loadout.Equip(slot);
            p.SetMovementInput(1, 0, p.Yaw, false, true);
            var previous = p.WallContactSequence;
            int? firstMs = null;
            var from = Point(p);
            // Match input time across all clocks. Truncate the approach at the
            // input event, then start a fresh full interval on each schedule.
            void Phase(int begin, int end)
            {
                double elapsed = begin;
                for (int i = 0; elapsed < end - 1e-8; i++)
                {
                    double dt = Math.Min(ticks[i % ticks.Length], end - elapsed);
                    p.Move(dt / 1000, world);
                    elapsed += dt;
                    if (!p.Grounded || !world.CanOccupy(p.X,p.Z))
                        throw new InvalidDataException("Invalid corner endpoint.");
                    if (p.WallContactSequence != previous) firstMs ??= (int)Math.Round(elapsed);
                }
            }
            Phase(0, eventMs);
            var change = Point(p);
            if (eventMs < 1000)
            {
                if (eventMs == changeMs && firstMs != null) throw new InvalidDataException("Late change of stance.");
                p.SetMovementInput(action == "brake" ? 0 : 1, 0, p.Yaw, action == "crouch", false);
                Phase(eventMs, 1000);
            }
            if (action == "brake" && (p.IsMoving || p.WalkVelocity != (0d, 0d)))
                throw new InvalidDataException("Failed to brake.");
            return new Outcome(from,change,Point(p),p.WallContactSequence - previous,firstMs);
        }
        var sample = Replay(changeMs);
        if (Replay(changeMs) != sample || Replay(changeMs) != sample)
            throw new InvalidDataException("Non-repeatable corner.");
        // Sweep adjacent release times so that passing a single well-timed switch
        // cannot hide misses during the rest of the approach.
        int[] windowCounts = action == "sprint" ? [] :
            Enumerable.Range(changeMs - 100, 111).Select(ms => Replay(ms).Count).ToArray();
        contacts.Add(new { start.World, start.Team, start.Seat, slot, action, changeMs, clock, sample, windowCounts });
        Console.WriteLine($"{start.World} {slot} {action} {clock}: {sample.Count}");
    }
}
var timings = Measure(catalog, clocks, starts);
using var file = File.Open(args[1], FileMode.CreateNew);
JsonSerializer.Serialize(file, new {
    server, inventory = Digest(Path.Combine(root,"SHA256SUMS")),
    maps = starts.ToDictionary(s=>s.World, s=>Digest(Path.Combine(web,"assets","maps",s.World+".json"))),
    frontlines = Digest(Path.Combine(web,"assets","frontlines.json")),
    clocksMs = clocks, repeats = 3, contacts, timings
}, new JsonSerializerOptions { PropertyNamingPolicy = JsonNamingPolicy.CamelCase });

static Position Point(Player p) => new((int)Math.Round(p.X*1000), (int)Math.Round(p.Z*1000));

static object Measure(WorldCatalog catalog, Dictionary<string,double[]> clocks, Start[] starts)
{
    const int warmups = 16, repeats = 100;
    var rows = new List<object>();
    foreach (var start in starts)
    foreach (int seats in new[] {10, 16})
    foreach (var clock in new[] {"20", "10", "mixed"})
    foreach (var pattern in new[] {"allSprint", "varied"})
    {
        var world = catalog.Worlds.Single(w => w.Key == start.World);
        // Match the zero-based seats available in an actual full room.
        int[] slots = Enumerable.Range(0, seats / 2).ToArray();
        var players = (from slot in slots from team in new[] {"cyan", "amber"}
                       select new Player("Runner", team, slot:slot)).ToArray();
        var ticks = clocks[clock];
        int steps = (int)Math.Round(1000/ticks.Sum()) * ticks.Length;
        var durations = new long[steps * repeats];
        for (int run = -warmups; run < repeats; run++)
        {
            for (int i=0; i<seats; i++)
            {
                var p = players[i];
                p.Respawn(world);
                p.Loadout.Equip((i + i/2) % 2 == 0 ? 19 : 35);
                int stance = pattern == "allSprint" ? 0 : i % 4;
                p.SetMovementInput(1,0,p.Yaw,stance == 3,stance < 2);
            }
            for (int step=0; step<steps; step++)
            {
                // In varied runs one group releases movement and a second
                // group crouches after the opening sprint. Input cost excluded.
                if (pattern == "varied" && step == steps / 3)
                {
                    for (int i=0; i<seats; i+=4)
                    {
                        players[i].SetInput(0,0,players[i].Yaw);
                        players[i+1].SetMovementInput(1,0,players[i+1].Yaw,true,false);
                    }
                }
                double dt = ticks[step % ticks.Length] / 1000;
                long begin = Stopwatch.GetTimestamp();
                foreach (var player in players) player.Move(dt,world);
                long cost = Stopwatch.GetTimestamp() - begin;
                if (run >= 0) durations[run * steps + step] = cost;
            }
        }
        Array.Sort(durations);
        double Micros(long t) => Math.Round(t * 1e6 / Stopwatch.Frequency, 3);
        double Rank(double q) => Micros(durations[(int)Math.Ceiling(durations.Length*q) - 1]);
        rows.Add(new { start.World, seats, slots, clock, pattern, samples = durations.Length,
            p50Us = Rank(.5), p95Us = Rank(.95), p99Us = Rank(.99), maxUs = Micros(durations[^1]) });
    }
    return new { runtime = Environment.Version.ToString(), timerHz = Stopwatch.Frequency,
        tieredCompilation = Environment.GetEnvironmentVariable("DOTNET_TieredCompilation"),
        warmups, repeats, rows };
}

record Position(int Xmm, int Zmm);
record Outcome(Position From, Position Change, Position End, int Count, int? FirstMs);
record Start(string World, string Team, int Seat, int KnifeMs, int RifleMs);
