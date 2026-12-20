using System.IO.Compression;
using System.Text.Json;
using PrismYard.Server;

if (args is ["--opal-edges", var edgeBuild, var reference, var edgeFile])
{
    await OpeningRaces.OpalEdges(edgeBuild, reference, edgeFile);
    return;
}

if (args is ["--opal-guide", var opal, var guideFile, var opalReport])
{
    await OpeningRaces.GateWalk(opal, guideFile, opalReport);
    return;
}

if (args is ["--coil-walk", var walkBuild, var walkReport])
{
    await OpeningRaces.CoilWalk(walkBuild, walkReport);
    return;
}

if (args is ["--coil-couriers", var coilBuild, var coilPrefix, var coilRelease])
{
    await OpeningRaces.DeliveryCircuits(coilBuild, coilPrefix, coilRelease);
    return;
}

if (args is ["--spindle-shoulder" or "--spindle-doors", var quay, var prefix, var label])
{
    await OpeningRaces.ShoulderContacts(quay, prefix, label, args[0] == "--spindle-doors");
    return;
}

if (args is ["--spindle-story", var quayMap, var guide, var walkOutput])
{
    await OpeningRaces.BreaklineWalk(quayMap, guide, walkOutput);
    return;
}

if (args is ["--spindle-water", var quayBuild, var quayReport])
{
    await OpeningRaces.DeliveryCircuits(quayBuild, quayReport);
    return;
}

if (args is ["--frostwheel-lane", var publication, var report, var expectation])
{
    await OpeningRaces.FrostwheelLane(publication, report, expectation);
    return;
}

await OpeningRaces.CompareArrivals(Path.GetFullPath(args[0]), Path.GetFullPath(args[1]),
    args[2], args.Length > 3 ? args[3] : "parallax", args.Length > 4 && args[4] == "--north");

internal static partial class OpeningRaces
{
    private static readonly JsonSerializerOptions Format = new(JsonSerializerDefaults.Web);

    private sealed class Course(WorldDefinition world, WalkSurface deck, string team, int seat, bool markA)
    {
        internal readonly Racer Live = new(world, deck, team, seat - 1, markA);
        private readonly Racer stopped = new(world, deck, team, seat - 1, markA);
        internal readonly string Key = $"{team[0]}{seat}-{(markA ? "A" : "B")}";
        internal Player Body => Live.Body;
        internal Player AtEntry => stopped.Body;

        internal void Advance(BotNavigationMesh mesh, int tick)
        {
            Live.Move(world, mesh, deck, tick);
            if (stopped.Entered is null)
            {
                stopped.Move(world, mesh, deck, tick);
                if ((Body.X, Body.Y, Body.Z) != (AtEntry.X, AtEntry.Y, AtEntry.Z))
                {
                    throw new InvalidDataException($"Stopped control diverged on {Key} at tick {tick}.");
                }
            }
        }

        internal void Record(int tick, Dictionary<string, List<double[]>> tracks)
        {
            if (!tracks.TryGetValue(Key, out var rows))
            {
                tracks.Add(Key, rows = []);
            }
            double[] row = [Body.X, Body.Y, Body.Z, Body.Yaw, Body.TorsoY];
            if (tick == rows.Count)
            {
                rows.Add(row);
            }
            else if (!rows[tick].SequenceEqual(row))
            {
                throw new InvalidDataException($"Pairing changed {Key} at tick {tick}.");
            }
        }
    }

    private sealed class Exposure
    {
        internal readonly List<int[]> Cyan = [];
        internal readonly List<int[]> Amber = [];
        internal int? First => Cyan.Concat(Amber).Select(pair => (int?)pair[0]).Min();

        internal void Sample(WorldDefinition world, BotNavigationMesh mesh, Player cyan, Player amber, int tick)
        {
            // Aiming is a probe. Keep the original controller heading for the next step.
            double cyanYaw = cyan.Yaw, amberYaw = amber.Yaw;
            if (Sight(world, mesh, cyan, amber))
            {
                IncludeTick(Cyan, tick);
            }
            if (Sight(world, mesh, amber, cyan))
            {
                IncludeTick(Amber, tick);
            }
            cyan.SetInput(0, 0, cyanYaw);
            amber.SetInput(0, 0, amberYaw);
        }
    }

    // A separate ray-only probe. Keep every block, route and player in place.
    // Only the central water rectangle uses the height-aware cover test here.
    private static WorldDefinition ChannelProbe(string web, WorldDefinition world)
    {
        const int channel = 19;
        var block = world.Blocks[channel];
        if ((block.X, block.Z, block.W, block.D, block.H) != (0, -7.45, 9, 25.1, .1))
        {
            throw new InvalidDataException("Rime channel geometry changed.");
        }
        var layout = world.Frontline!;
        var legacy = world.Blocks.Take(world.Blocks.Count - layout.Cover.Length).Where((_, i) => i != channel);
        var surfaces = world.WalkSurfaces.Take(world.WalkSurfaces.Count - layout.WalkSurfaces.Length);
        return new WorldDefinition(web, world.Key, world.Name, world.MapId, world.HalfSize,
            legacy.ToArray(), [], [], null, surfaces.ToArray(), world.Rooms,
            layout with { Cover = [.. layout.Cover, block] });
    }

    internal static async Task CompareArrivals(string publication, string prefix, string release, string location,
        bool north = false)
    {
        Directory.CreateDirectory(Path.GetDirectoryName(prefix)!);
        var serverSha256 = Hash(typeof(Player).Assembly.Location);
        if (serverSha256 != Hash(Path.Combine(publication, "PrismYard.Server.dll")))
        {
            throw new InvalidDataException("Rebuild the arrival checker against the selected publication.");
        }
        var web = Path.Combine(publication, "wwwroot");
        var (key, title, primaryAmber) = location switch
        {
            "parallax" => ("observatory", "Parallax", 4),
            "switchyard" => ("depot", "Switchyard", 2),
            "rime" => ("stockholm", "Rime Ferry", 8),
            "kiln" => ("kiln-arcade", "Kiln Arcade", 7),
            "ink" => ("melbourne", "Ink Junction", 4),
            "saffron" => ("saffron-tideworks", "Saffron Tideworks", 6),
            "reedline" => ("reedline-conservatory", "Reedline Conservatory", 6),
            "cinder" => ("cinder-library", "Cinder Library", 8),
            "salt" => ("salt-archive", "Salt Archive", 3),
            "opal" => ("opal-viaduct", "Opal Viaduct", 6),
            "rain" => ("rain-gardens", "Rain Gardens", 7),
            "cloudbell" => ("cloudbell-conservatory", "Cloudbell Conservatory", 6),
            "frostwheel" => ("montreal", "Frostwheel", 2),
            "spindle" => ("cape-town", "Spindle Quay", 5),
            "coil" => ("tokyo", "Coil Market", 2),
            _ => throw new ArgumentException($"No signed routes for {location}.")
        };
        var world = new WorldCatalog(web).Get(key);
        var probe = location == "rime" ? ChannelProbe(web, world) : null;
        var probeMesh = probe is null ? null : await BotNavigationMesh.Load(probe);
        var controls = new List<object>();
        var fileStem = prefix + "-" + location;
        var mesh = await BotNavigationMesh.Load(world);
        var deck = world.Frontline!.WalkSurfaces.Single(s => s.StartY > 0 && s.StartY == s.EndY);
        var pairings = new List<object>();
        var focus = new List<object>();
        var extraCases = new List<object>();
        var stoppedPairs = new List<object>();
        var parallaxSamples = new List<object>();
        var tracks = new Dictionary<string, List<double[]>>();
        foreach (bool cyanA in new[] { true, false })
        {
            for (int c = 1; c <= 8; c++)
            {
                for (int a = 1; a <= 8; a++)
                {
                    Compare(c, a, cyanA);
                }
            }
        }

        void Compare(int c, int a, bool cyanA)
        {
            bool record = (c == 7 && a == primaryAmber) ||
                          (location == "kiln" && (c, a) is (8, 5) or (4, 3)) ||
                          (location == "ink" && (c, a) is (1, 6) or (5, 4) or (6, 4)) ||
                          (location == "saffron" && (c, a) is (2, 4) or (3, 6) or (8, 7)) ||
                          (location == "reedline" && (c, a) is (8, 6) or (8, 4) or (4, 8)) ||
                          (location == "cinder" && (c, a) is (6, 8) or (8, 6) or (7, 7)) ||
                          (location == "salt" && (c, a) is (5, 3) or (6, 3) or (4, 2) or (5, 2)) ||
                          (location == "opal" && (c, a) is (8, 1) or (8, 8) or (4, 6) or (8, 3) or (6, 7)) ||
                          (location == "rain" && (c, a) is (8, 7) or (8, 2) or (2, 3) or (5, 3) or (8, 8)) ||
                          (location == "cloudbell" && (c, a) is (6, 6) or (1, 1) or (2, 4) or (6, 4) or (6, 7)) ||
                          (location == "frostwheel" && (c, a) is (7, 8) or (7, 3) or (2, 8) or (8, 2) or (5, 5)) ||
                          (location == "spindle" && (c, a) is (5, 5) or (6, 3) or (4, 3) or (8, 8) or (1, 6)) ||
                          (location == "coil" && (c, a) is (3, 3) or (4, 6) or (7, 8) or (8, 8) or (2, 2));
            bool single = location == "saffron" && (c, a) == (7, 3) ||
                          north && location == "coil" && (c, a) is (2, 5) or (2, 7) or (4, 5) or (6, 3) or (6, 8);
            var left = new Course(world, deck, "cyan", c, cyanA);
            var right = new Course(world, deck, "amber", a, !cyanA);
            var live = new Exposure();
            var held = new Exposure();
            var high = new Exposure();
            var highHeld = new Exposure();
            var samples = new List<object>();
            var stoppedSamples = new List<object>();
            string cyanMark = cyanA ? "A" : "B", amberMark = cyanA ? "B" : "A";
            for (int tick = 0; tick <= Rate * 90; tick++)
            {
                if (tick > 0)
                {
                    left.Advance(mesh, tick);
                    right.Advance(mesh, tick);
                }
                left.Record(tick, tracks);
                right.Record(tick, tracks);
                if (record || single)
                {
                    samples.Add(new
                    {
                        tick,
                        seconds = tick / (double)Rate,
                        cyan = Pose(left.Body, $"c{c}"),
                        amber = Pose(right.Body, $"a{a}"),
                        cyanToAmber = Direction(world, mesh, left.Body, right.Body),
                        amberToCyan = Direction(world, mesh, right.Body, left.Body)
                    });
                    if (record && (location != "parallax" || !cyanA))
                    {
                        stoppedSamples.Add(new
                        {
                            tick,
                            seconds = tick / (double)Rate,
                            cyan = Pose(left.AtEntry, $"c{c}"),
                            amber = Pose(right.AtEntry, $"a{a}"),
                            cyanToAmber = Direction(world, mesh, left.AtEntry, right.AtEntry),
                            amberToCyan = Direction(world, mesh, right.AtEntry, left.AtEntry)
                        });
                    }
                }
                live.Sample(world, mesh, left.Body, right.Body, tick);
                held.Sample(world, mesh, left.AtEntry, right.AtEntry, tick);
                if (probe is not null)
                {
                    high.Sample(probe, probeMesh!, left.Body, right.Body, tick);
                    highHeld.Sample(probe, probeMesh!, left.AtEntry, right.AtEntry, tick);
                }
                if (left.Live.Entered is int cyanDeckTick && right.Live.Entered is int amberDeckTick)
                {
                    if (probe is not null)
                    {
                        controls.Add(new
                        {
                            cyan = c, amber = a, cyanMark, amberMark,
                            first = high.First, cyanToAmber = high.Cyan, amberToCyan = high.Amber,
                            stopped = new { first = highHeld.First, cyanToAmber = highHeld.Cyan, amberToCyan = highHeld.Amber }
                        });
                    }
                    pairings.Add(new
                    {
                        cyan = c, amber = a, cyanMark, amberMark, cyanDeckTick, amberDeckTick,
                        throughTick = tick,
                        first = live.First, cyanToAmber = live.Cyan, amberToCyan = live.Amber,
                        stopped = new { first = held.First, cyanToAmber = held.Cyan, amberToCyan = held.Amber }
                    });
                    if (samples.Count > 0)
                    {
                        (single ? extraCases : focus).Add(new
                        {
                            cyanMark, amberMark, samples, first = live.First,
                            cyanWindows = live.Cyan, amberWindows = live.Amber
                        });
                        if (single) return;
                        if (location != "parallax")
                        {
                            stoppedPairs.Add(new
                            {
                                cyanMark, amberMark, samples = stoppedSamples, first = held.First,
                                cyanWindows = held.Cyan, amberWindows = held.Amber
                            });
                        }
                        else if (!cyanA)
                        {
                            parallaxSamples = stoppedSamples;
                        }
                    }
                    return;
                }
            }
            throw new InvalidDataException($"Pair {left.Key} and {right.Key} failed to enter the deck.");
        }

        File.WriteAllText(fileStem + "-contact.json", JsonSerializer.Serialize(new
        {
            release, world = world.Key, world.MapRevision, tickRate = Rate, assignments = focus
        }, Format));
        // These early controls precede the first deck entry. Keep the archived recordings intact.
        if (extraCases.Count > 0)
        {
            File.WriteAllText(fileStem + (location == "coil" ? "-north.json" : "-single.json"), JsonSerializer.Serialize(new
            {
                release, world = world.Key, world.MapRevision, tickRate = Rate, assignments = extraCases
            }, Format));
        }
        // The first Parallax release has one frozen case at the top level.
        object control = location == "parallax"
            ? new
            {
                release, world = world.Key, world.MapRevision, tickRate = Rate, cyanMark = "B", amberMark = "A",
                samples = parallaxSamples
            }
            : new { release, world = world.Key, world.MapRevision, tickRate = Rate, assignments = stoppedPairs };
        File.WriteAllText(fileStem + "-parked.json", JsonSerializer.Serialize(control, Format));
        if (probe is not null)
        {
            File.WriteAllText(fileStem + "-channel.json", JsonSerializer.Serialize(new
            {
                release, world.MapRevision, serverSha256, tickRate = Rate,
                method = "Ray-only control. Block 19 uses its actual height in both directions. All movement and steering use the released world.",
                block = world.Blocks[19], contacts = controls
            }, Format));
        }
        var race = MeasureSector(world, title);
        File.WriteAllText(fileStem + "-openings.json", JsonSerializer.Serialize(new
        {
            release, world.MapRevision, serverSha256, tickRate = Rate, race, contacts = pairings
        }, Format));
        using (var zip = new GZipStream(File.Create(fileStem + "-tracks.json.gz"), CompressionLevel.Optimal))
        {
            JsonSerializer.Serialize(zip, new
            {
                release, world.MapRevision, serverSha256, tickRate = Rate, deck,
                fields = new[] { "x", "y", "z", "yawRad", "torsoY" }, tracks
            }, Format);
        }
        string returns = fileStem + "-returns.json";
        if (location == "frostwheel")
            MarketSeats(world, mesh, web, fileStem, release, serverSha256);
        await (location switch
        {
            "switchyard" => SwitchyardReturn.Write(publication, returns, sheltered: true),
            "rime" => FerryReturn.Rime(publication, returns),
            "kiln" => KilnReturn.Write(publication, returns),
            "ink" => InkReturn.Write(publication, returns),
            "saffron" => SaffronReturn.Write(publication, returns),
            "reedline" => ReedlineReturn.Write(publication, returns),
            "cinder" => CinderReturn.Write(publication, returns),
            "salt" => SaltReturn.Write(publication, returns),
            "opal" => OpalReturn.Write(publication, returns),
            "rain" => RainReturn.Write(publication, returns),
            "cloudbell" => CloudbellReturn.Write(publication, returns),
            "frostwheel" => FrostwheelReturn.Write(publication, returns),
            "spindle" => SpindleReturn.Write(publication, returns),
            "coil" => CoilReturn.Write(publication, returns),
            _ => ParallaxReturn.Write(publication, returns)
        });
    }
}
