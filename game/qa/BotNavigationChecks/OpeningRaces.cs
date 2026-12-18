using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

internal static partial class OpeningRaces
{
    private const int Rate = 60;
    private const string Protocol = "standing-deck-marks-v1";
    private static readonly HashSet<int> EmptyLane = [];
    private static (string Key, string Name)[] SectorsFor(string suite) => suite switch
    {
        "openings" => [("yerevan", "Rosevault"), ("harbor", "Breakwater"), ("stockholm", "Rime Ferry")],
        "exposed-approaches" => [("tideglass-works", "Tideglass Works"), ("reedline-conservatory", "Reedline Conservatory"), ("harbor", "Breakwater")],
        "sightlines" => [("seoul", "Glaze Circuit"), ("salt-archive", "Salt Archive"), ("montreal", "Frostwheel")],
        "relay" => [("depot", "Switchyard"), ("kestrel-cableway", "Kestrel Cableway"), ("cape-town", "Spindle Quay")],
        "signal" => [("melbourne", "Ink Junction"), ("rio-de-janeiro", "Resonance"), ("lisbon", "Cerulean Lift")],
        "dispatch" => [("tokyo", "Coil Market"), ("observatory", "Parallax"), ("opal-viaduct", "Opal Viaduct")],
        "coalclay" => [("gyumri", "Coalclay")],
        "saffron" => [("saffron-tideworks", "Saffron Tideworks")],
        "canopy" => [("rain-gardens", "Rain Gardens"), ("kiln-arcade", "Kiln Arcade"), ("cloudbell-conservatory", "Cloudbell Conservatory"), ("marrakesh", "Dyer’s Cut")],
        "folio" => [("cinder-library", "Cinder Library"), ("harbor", "Breakwater"), ("depot", "Switchyard")],
        _ => throw new ArgumentException($"Unknown opening suite '{suite}'. Choose openings, exposed-approaches, sightlines, relay, signal, dispatch, coalclay, saffron, canopy or folio.")
    };

    internal static void Write(string suite, string baseline, string output, string? candidate, string? navReport)
    {
        var selected = SectorsFor(suite);
        (string World, string Field)? centre = suite switch
        {
            "sightlines" => ("montreal", "frostwheelCentre"),
            "relay" => ("cape-town", "spindleQuayCentre"),
            "signal" => ("lisbon", "ceruleanLiftCentre"),
            "saffron" => ("saffron-tideworks", "saffronTideworksCentre"),
            "canopy" => ("marrakesh", "dyersCutCentre"),
            "folio" => ("cinder-library", "cinderLibraryCentre"),
            _ => null
        };
        object Measure(string folder)
        {
            var assembly = Hash(Path.Combine(folder, "PrismYard.Server.dll"));
            if (assembly != Hash(typeof(Player).Assembly.Location))
                throw new InvalidDataException("Run the checker with the server DLL from the named publication.");
            var web = Path.Combine(folder, "wwwroot");
            var catalog = new WorldCatalog(web);
            var capture = new Dictionary<string, object>
            {
                ["serverSha256"] = assembly,
                ["geometrySha256"] = Hash(Path.Combine(web, "assets", "frontlines.json")),
                ["sectors"] = selected.Select(s => MeasureSector(catalog.Get(s.Key), s.Name)).ToArray()
            };
            if (centre is { } target) capture.Add(target.Field, MeasureCentre(catalog.Get(target.World)));
            return capture;
        }
        object ReadBaseline()
        {
            if (!File.Exists(baseline)) return Measure(baseline);
            // Separate editions can have different engine assemblies. Capture the
            // baseline using its own server DLL, then read its measured results here.
            using var saved = JsonDocument.Parse(File.ReadAllBytes(baseline));
            if (saved.RootElement.GetProperty("protocol").GetString() != Protocol ||
                saved.RootElement.GetProperty("tickRate").GetInt32() != Rate)
                throw new InvalidDataException("The recorded baseline uses a different race protocol.");
            var capture = saved.RootElement.GetProperty("baseline");
            var names = capture.GetProperty("sectors").EnumerateArray().Select(s => s.GetProperty("name").GetString());
            if (!names.SequenceEqual(selected.Select(s => s.Name)))
                throw new InvalidDataException("The recorded baseline belongs to a different sector suite.");
            if (centre is { } target && !capture.TryGetProperty(target.Field, out _))
                throw new InvalidDataException($"The {suite} baseline requires its {target.Field} measurement.");
            return capture.Clone();
        }
        var report = new
        {
            protocol = Protocol, suite,
            method = "Every A/B seat pairing runs twice. A and B swap teams while keeping their seat numbers and their marks, one quarter of the deck length to each side of its centre. Both use standing walk input, the same navigator and authoritative grounded movement at 60 Hz. Slot numbers in this report start at one.",
            metrics = "Exposure counts the opposing standing seats with unobstructed torso sight and an aimed server pulse at spawn. The worst-two list orders equal counts by seat number, then team. Contact is the first tick either racer has that line to the other, including tick zero. Deck control is first grounded occupancy of the raised flat footprint. Distance to deck sums horizontal movement through that tick. Earliest entry wins the race; simultaneous entries tie. Tick matrices have cyan seats as rows and amber seats as columns. A null contact means the racers remained occluded through both arrivals.",
            scope = "These paired races do not deal damage. Elapsed-time bot-room gameplay is measured separately by BotNavigationChecks. The race clock and spawn exposure do not measure human reaction, aim, decision making or match win rates.",
            command = $"BotNavigationChecks --openings --suite {suite} <baseline-publication-or-baseline-report.json> <output.json> [candidate-publication [candidate-navigation-report.json]]. Use each publication's server DLL when capturing it.",
            tickRate = Rate, baseline = ReadBaseline(), candidate = candidate == null ? null : Measure(candidate),
            candidateBotGameplay = navReport == null ? null : ReadGameplay(candidate!, navReport, selected)
        };
        var fullPath = Path.GetFullPath(output);
        Directory.CreateDirectory(Path.GetDirectoryName(fullPath)!);
        var format = new JsonSerializerOptions(JsonSerializerDefaults.Web) { WriteIndented = true, NewLine = "\n" };
        File.WriteAllText(fullPath, JsonSerializer.Serialize(report, format) + "\n");
    }

    private static string Hash(string file) => Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(file)));

    private static object ReadGameplay(string publication, string navReport, (string Key, string Name)[] selected)
    {
        using var data = JsonDocument.Parse(File.ReadAllBytes(navReport));
        var root = data.RootElement;
        var catalog = new WorldCatalog(Path.Combine(publication, "wwwroot"));
        var sectors = root.GetProperty("results").EnumerateArray().ToArray();
        if (root.GetProperty("errors").GetArrayLength() != 0 || sectors.Length != catalog.Worlds.Count ||
            sectors.Any(s => catalog.Get(s.GetProperty("world").GetString()!).MapRevision != s.GetProperty("geometryRevision").GetString()))
            throw new InvalidDataException("The gameplay report must pass all worlds of the candidate publication.");
        var rooms = root.GetProperty("liveRooms").EnumerateArray().ToArray();
        var matches = from sector in selected from room in rooms
                      where room.GetProperty("world").GetString() == sector.Key
                      select new {sector = sector.Name, mode = room.GetProperty("mode").GetString(),
                          bots = room.GetProperty("botCount").GetInt32(), elapsedSeconds = Math.Round(room.GetProperty("elapsedSeconds").GetDouble(), 2),
                          botsUsingADevice = room.GetProperty("botsUsingDevice").GetInt32(), highestScore = room.GetProperty("highestScore").GetInt32()};
        var trips = sectors.SelectMany(s => s.GetProperty("visits").EnumerateArray()).ToArray();
        return new { method = "A stationary host adds bots using the room console. The server ticks real elapsed time and the test reads host snapshots.",
            worlds = sectors.Length, navigationTrips = trips.Length, maximumTargetOffsetMetres = trips.Max(t => t.GetProperty("missMetres").GetDouble()),
            actualDeckRays = sectors.Sum(s => s.GetProperty("deckTraces").GetInt32()),
            pulseGeometryChecks = root.GetProperty("pulseGeometry").GetArrayLength(), failures = 0,
            rooms = rooms.Length, selectedSectorMatches = matches.ToArray(), navReportSha256 = Hash(navReport) };
    }

    private sealed class Racer
    {
        internal Player Body { get; }
        internal int? Entered { get; private set; }
        internal double MetresToDeck { get; private set; }
        internal double MetresWalked { get; private set; }
        private readonly BotRoute route = new();
        internal BotRoute Route => route;
        private readonly BotPoint mark;
        private readonly bool targetCentre;

        internal Racer(WorldDefinition world, WalkSurface deck, string team, int slot, bool markA, bool targetCentre = false)
        {
            Body = new Player(markA ? "A" : "B", team, slot:slot);
            Body.Respawn(world);
            this.targetCentre = targetCentre;
            var offset = targetCentre ? 0 : markA ? -.25 : .25;
            mark = new(deck.X + (deck.Axis == "x" ? deck.Width * offset : 0),
                deck.Z + (deck.Axis == "z" ? deck.Depth * offset : 0));
            ObserveDeck(deck, 0);
        }

        internal void Move(WorldDefinition world, BotNavigationMesh mesh, WalkSurface deck, int tick)
        {
            var now = TimeSpan.FromSeconds((tick - 1d) / Rate);
            if (route.NeedsPlan(now, mark))
            {
                route.Plan(mesh, BotPoint.At(Body), mark, EmptyLane, now);
                if (route.Cells.Count == 0) throw new InvalidDataException($"No route in {world.Key} from {Body.Team} seat {Body.Slot + 1}.");
            }
            route.Steer(Body, mesh, now, null);
            var previous = BotPoint.At(Body);
            if (targetCentre && route.Arrived)
            {
                var yaw = Math.Atan2(mark.X - Body.X, mark.Z - Body.Z);
                Body.SetInput(Math.Clamp(previous.Distance(mark) / .95, .15, 1), 0, yaw);
            }
            Body.Move(1d / Rate, world);
            MetresWalked += previous.Distance(BotPoint.At(Body));
            if (!Entered.HasValue) MetresToDeck = MetresWalked;
            if (!Body.Grounded || !world.CanOccupy(Body.X, Body.Z))
                throw new InvalidDataException($"Invalid footing in {world.Key} at tick {tick}.");
            ObserveDeck(deck, tick);
        }

        private void ObserveDeck(WalkSurface deck, int tick)
        {
            if (Entered is null && deck.Contains(Body.X, Body.Z) && Math.Abs(Body.Y - deck.StartY) < 1e-7)
                Entered = tick;
        }
    }

    private static object MeasureCentre(WorldDefinition world)
    {
        const double tolerance = .04;
        var deck = world.Frontline!.WalkSurfaces.Single(s => s.StartY > 0 && s.StartY == s.EndY);
        var centre = new BotPoint(deck.X, deck.Z);
        var mesh = BotNavigationMesh.Load(world).GetAwaiter().GetResult();
        var sides = new[] { "cyan", "amber" }.Select(team =>
        {
            var seats = Enumerable.Range(0, 8).Select(slot =>
            {
                var racer = new Racer(world, deck, team, slot, markA:true, targetCentre:true);
                for (var tick = 0; tick <= 90 * Rate; tick++)
                {
                    if (tick > 0) racer.Move(world, mesh, deck, tick);
                    var error = BotPoint.At(racer.Body).Distance(centre);
                    if (error <= tolerance && racer.Body.Grounded && Math.Abs(racer.Body.Y - deck.StartY) < 1e-7)
                        return new { slot = slot + 1, ticks = tick, metres = Math.Round(racer.MetresWalked, 3),
                            offsetMetres = Math.Round(error, 4) };
                }
                throw new InvalidDataException($"Missed the deck centre in {world.Key} from {team} seat {slot + 1}.");
            }).ToArray();
            var lengths = seats.Select(s => s.metres).Order().ToArray();
            return new { team, medianMetres = Math.Round((lengths[3] + lengths[4]) / 2, 3),
                medianSeconds = MedianSeconds(seats.Select(s => s.ticks)), seats };
        }).ToArray();
        return new { method = "Each standing seat follows a route to the same deck centre at 60 Hz, then walks from the final navigation cell towards the centre until within tolerance and grounded at deck height. Single-seat centre trials measure time and horizontal distance. Paired quarter-deck races measure first contact and first flat-deck entry.",
            target = new { deck.X, deck.Z, Y = deck.StartY }, toleranceMetres = tolerance, sides };
    }

    private static bool Sight(WorldDefinition world, BotNavigationMesh mesh, Player observer, Player other)
    {
        if (!mesh.Visible(BotPoint.At(observer), BotPoint.At(other), observer.TorsoY, other.TorsoY)) return false;
        // The sight probe faces the other player. Steer supplies the actual movement input before each physics tick.
        observer.SetInput(0, 0, Math.Atan2(other.X - observer.X, other.Z - observer.Z));
        return world.PulseReaches(observer, other);
    }

    private sealed class Seat(int index)
    {
        public int Slot { get; } = index + 1;
        public int OpponentsWithSight { get; set; }
        public int MarkADeckTicks { get; private set; } = -1;
        public int MarkBDeckTicks { get; private set; } = -1;
        public double MarkADeckMetres { get; private set; }
        public double MarkBDeckMetres { get; private set; }

        internal void RecordArrival(bool markA, int tick, double metres)
        {
            var prior = markA ? MarkADeckTicks : MarkBDeckTicks;
            if (prior >= 0 && prior != tick) throw new InvalidDataException("A seat's route time changed with the opposing seat.");
            if (markA)
            {
                MarkADeckTicks = tick;
                MarkADeckMetres = Math.Round(metres, 3);
            }
            else
            {
                MarkBDeckTicks = tick;
                MarkBDeckMetres = Math.Round(metres, 3);
            }
        }
    }

    private static object MeasureSector(WorldDefinition world, string name)
    {
        var mesh = BotNavigationMesh.Load(world).GetAwaiter().GetResult();
        var deck = world.Frontline!.WalkSurfaces.Single(s => s.StartY > 0 && s.StartY == s.EndY);
        var seats = Enumerable.Range(0, 16).Select(i => new Seat(i % 8)).ToArray();
        var starts = Enumerable.Range(0, 16).Select(i =>
        {
            var p = new Player("Spawn observation", i < 8 ? "cyan" : "amber", slot:i % 8);
            p.Respawn(world);
            return p;
        }).ToArray();
        for (var c = 0; c < 8; c++)
            for (var a = 8; a < 16; a++)
            {
                if (Sight(world, mesh, starts[c], starts[a])) seats[a].OpponentsWithSight++;
                if (Sight(world, mesh, starts[a], starts[c])) seats[c].OpponentsWithSight++;
            }

        var legs = new List<object>();
        var allContacts = new List<int>();
        var allFirstEntries = new List<int>();
        int cyanWins = 0, amberWins = 0, ties = 0;
        foreach (var cyanIsA in new[] {true, false})
        {
            var contacts = Enumerable.Range(0, 8).Select(_ => new int?[8]).ToArray();
            var deckTicks = new List<int>();
            int cyanFirst = 0, amberFirst = 0, tied = 0;
            for (var c = 0; c < 8; c++)
                for (var a = 0; a < 8; a++)
                {
                    var cyan = new Racer(world, deck, "cyan", c, cyanIsA);
                    var amber = new Racer(world, deck, "amber", a, !cyanIsA);
                    int? contact = null;
                    for (var tick = 0; tick <= 90 * Rate; tick++)
                    {
                        if (tick > 0)
                        {
                            cyan.Move(world, mesh, deck, tick);
                            amber.Move(world, mesh, deck, tick);
                        }
                        if (contact == null && (Sight(world, mesh, cyan.Body, amber.Body) || Sight(world, mesh, amber.Body, cyan.Body)))
                            contact = tick;
                        if (cyan.Entered.HasValue && amber.Entered.HasValue) break;
                    }
                    if (cyan.Entered is not int cyanTick || amber.Entered is not int amberTick)
                        throw new InvalidDataException($"Unfinished deck race in {name}, cyan seat {c + 1}, amber seat {a + 1}.");
                    seats[c].RecordArrival(cyanIsA, cyanTick, cyan.MetresToDeck);
                    seats[8 + a].RecordArrival(!cyanIsA, amberTick, amber.MetresToDeck);
                    contacts[c][a] = contact;
                    deckTicks.Add(Math.Min(cyanTick, amberTick));
                    if (cyanTick < amberTick) cyanFirst++;
                    else if (amberTick < cyanTick) amberFirst++;
                    else tied++;
                }
            var observed = contacts.SelectMany(row => row).OfType<int>().ToArray();
            allContacts.AddRange(observed);
            allFirstEntries.AddRange(deckTicks);
            cyanWins += cyanFirst;
            amberWins += amberFirst;
            ties += tied;
            legs.Add(new { cyanMark = cyanIsA ? "A" : "B", rounds = 64, cyanFirst, amberFirst, tied,
                spawnContacts = observed.Count(t => t == 0), duringRaceContacts = observed.Length,
                medianFirstContactSeconds = MedianSeconds(observed), medianFirstDeckSeconds = MedianSeconds(deckTicks),
                contactTicksByStartingSeat = contacts });
        }
        var sides = new[] {"cyan", "amber"}.Select((team, index) =>
        {
            var group = seats.Skip(index * 8).Take(8).ToArray();
            var ranked = group.OrderByDescending(s => s.OpponentsWithSight).ThenBy(s => s.Slot);
            var lengths = group.SelectMany(s => new[] {s.MarkADeckMetres, s.MarkBDeckMetres}).Order().ToArray();
            return new {team, worstTwoSlots = ranked.Take(2).Select(s => s.Slot).ToArray(),
                medianDeckSeconds = MedianSeconds(group.SelectMany(s => new[] {s.MarkADeckTicks, s.MarkBDeckTicks})),
                medianDeckMetres = Math.Round((lengths[7] + lengths[8]) / 2, 3), seats = group};
        });
        var worst = seats.Select((s, i) => new {team = i < 8 ? "cyan" : "amber", s.Slot, s.OpponentsWithSight})
            .OrderByDescending(s => s.OpponentsWithSight).ThenBy(s => s.Slot).ThenBy(s => s.team, StringComparer.Ordinal)
            .Take(2).ToArray();
        var summary = new { pairedRounds = 64, races = 128, cyanFirstEntries = cyanWins, amberFirstEntries = amberWins,
            tiedEntries = ties, medianFirstContactSeconds = MedianSeconds(allContacts),
            medianFirstDeckSeconds = MedianSeconds(allFirstEntries), worstExposedSeats = worst,
            seatsTiedAtMaximumExposure = seats.Count(s => s.OpponentsWithSight == worst[0].OpponentsWithSight) };
        Console.WriteLine($"PASS {name}: 64 paired rounds, 128 races, both teams and eight seats.");
        return new {name, mapRevision = world.MapRevision, summary, sides, legs};
    }

    private static double? MedianSeconds(IEnumerable<int> ticks)
    {
        var sorted = ticks.Order().ToArray();
        if (sorted.Length == 0) return null;
        var middle = sorted.Length / 2;
        return Math.Round((sorted[middle] + sorted[(sorted.Length - 1) / 2]) / (2d * Rate), 3);
    }
}
