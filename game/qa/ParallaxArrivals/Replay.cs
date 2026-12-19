using System.IO.Compression;
using System.Text.Json;
using PrismYard.Server;

await OpeningRaces.CompareArrivals(Path.GetFullPath(args[0]), Path.GetFullPath(args[1]),
    args[2], args.Length > 3 ? args[3] : "parallax");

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

    internal static async Task CompareArrivals(string publication, string prefix, string release, string location)
    {
        Directory.CreateDirectory(Path.GetDirectoryName(prefix)!);
        var serverSha256 = Hash(typeof(Player).Assembly.Location);
        if (serverSha256 != Hash(Path.Combine(publication, "PrismYard.Server.dll")))
        {
            throw new InvalidDataException("Rebuild the arrival checker against the selected publication.");
        }
        var web = Path.Combine(publication, "wwwroot");
        var (key, title, amberSeat) = location switch
        {
            "parallax" => ("observatory", "Parallax", 4),
            "switchyard" => ("depot", "Switchyard", 2),
            _ => throw new ArgumentException($"No signed routes for {location}.")
        };
        var world = new WorldCatalog(web).Get(key);
        var fileStem = prefix + "-" + location;
        var mesh = await BotNavigationMesh.Load(world);
        var deck = world.Frontline!.WalkSurfaces.Single(s => s.StartY > 0 && s.StartY == s.EndY);
        var pairings = new List<object>();
        var focus = new List<object>();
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
            var left = new Course(world, deck, "cyan", c, cyanA);
            var right = new Course(world, deck, "amber", a, !cyanA);
            var live = new Exposure();
            var held = new Exposure();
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
                if (c == 7 && a == amberSeat)
                {
                    samples.Add(new
                    {
                        tick,
                        seconds = tick / (double)Rate,
                        cyan = Pose(left.Body, "c7"),
                        amber = Pose(right.Body, $"a{amberSeat}"),
                        cyanToAmber = Direction(world, mesh, left.Body, right.Body),
                        amberToCyan = Direction(world, mesh, right.Body, left.Body)
                    });
                    if (location == "switchyard" || !cyanA)
                    {
                        stoppedSamples.Add(new
                        {
                            tick,
                            seconds = tick / (double)Rate,
                            cyan = Pose(left.AtEntry, "c7"),
                            amber = Pose(right.AtEntry, $"a{amberSeat}"),
                            cyanToAmber = Direction(world, mesh, left.AtEntry, right.AtEntry),
                            amberToCyan = Direction(world, mesh, right.AtEntry, left.AtEntry)
                        });
                    }
                }
                live.Sample(world, mesh, left.Body, right.Body, tick);
                held.Sample(world, mesh, left.AtEntry, right.AtEntry, tick);
                if (left.Live.Entered is int cyanDeckTick && right.Live.Entered is int amberDeckTick)
                {
                    pairings.Add(new
                    {
                        cyan = c, amber = a, cyanMark, amberMark, cyanDeckTick, amberDeckTick,
                        throughTick = tick,
                        first = live.First, cyanToAmber = live.Cyan, amberToCyan = live.Amber,
                        stopped = new { first = held.First, cyanToAmber = held.Cyan, amberToCyan = held.Amber }
                    });
                    if (samples.Count > 0)
                    {
                        focus.Add(new
                        {
                            cyanMark, amberMark, samples, first = live.First,
                            cyanWindows = live.Cyan, amberWindows = live.Amber
                        });
                        if (location == "switchyard")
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
        // The first Parallax release has one frozen case at the top level.
        object control = location == "parallax"
            ? new
            {
                release, world = world.Key, world.MapRevision, tickRate = Rate, cyanMark = "B", amberMark = "A",
                samples = parallaxSamples
            }
            : new { release, world = world.Key, world.MapRevision, tickRate = Rate, assignments = stoppedPairs };
        File.WriteAllText(fileStem + "-parked.json", JsonSerializer.Serialize(control, Format));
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
        if (location == "switchyard")
        {
            await SwitchyardReturn.Write(publication, fileStem + "-returns.json", sheltered: true);
        }
        else
        {
            await ParallaxReturn.Write(publication, fileStem + "-returns.json");
        }
    }
}
