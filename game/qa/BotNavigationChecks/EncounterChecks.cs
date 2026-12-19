using System.Diagnostics;
using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

internal static class EncounterChecks
{
    // Consecutive snapshots can include respawns. Count modest advances only,
    // and report observations before the short-room cutoff separately.
    private sealed class Activity(string team, BotPoint origin)
    {
        private readonly BotPoint start = origin;
        private BotPoint last = origin;
        private double earlyMetres, observedMetres;
        private double? firstUse;
        private int advances;

        public void Sample(BotPoint point, double now, bool used)
        {
            var step = last.Distance(point);
            if (step is > .01 and <= 1.5)
            {
                observedMetres += step;
                if (now <= 14) earlyMetres += step;
                advances++;
            }
            if (used) firstUse ??= now;
            last = point;
        }

        public object Report() => new {team, origin = start, advances, observedMetres = Math.Round(observedMetres,3),
            first14SecondsMetres = Math.Round(earlyMetres,3), firstUseSeconds = firstUse};
    }

    internal static async Task Write(string publication, string output, string? sectorKey = null)
    {
        static string Hash(string path) => Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(path)));
        var server = Hash(Path.Combine(publication, "PrismYard.Server.dll"));
        if (server != Hash(typeof(GameRoom).Assembly.Location))
            throw new InvalidDataException("Run the checker with the server DLL from the named publication.");
        var web = Path.Combine(publication, "wwwroot");
        var catalog = new WorldCatalog(web);
        // Short samples can end before either side has fired on these maps.
        // Use the same three bots and clock across modes and publications.
        var label = sectorKey switch {
            "cloudbell-conservatory" => "Cloudbell Conservatory",
            "montreal" => "Frostwheel",
            "cape-town" => "Spindle Quay",
            "marrakesh" => "Dyer’s Cut",
            "rain-gardens" => "Rain Gardens",
            "kiln-arcade" => "Kiln Arcade",
            "melbourne" => "Ink Junction",
            "yerevan" => "Rosevault",
            "gyumri" => "Coalclay",
            "stockholm" => "Rime Ferry",
            "rio-de-janeiro" => "Resonance",
            "harbor" => "Breakwater",
            "tokyo" => "Coil Market",
            "seoul" => "Glaze Circuit",
            "lisbon" => "Cerulean Lift",
            "depot" => "Switchyard",
            "saffron-tideworks" => "Saffron Tideworks",
            "reedline-conservatory" => "Reedline Conservatory",
            "tideglass-works" => "Tideglass Works",
            "observatory" => "Parallax",
            "kestrel-cableway" => "Kestrel Cableway",
            "opal-viaduct" => "Opal Viaduct",
            "cinder-library" => "Cinder Library",
            "salt-archive" => "Salt Archive",
            null => "",
            _ => throw new ArgumentOutOfRangeException(nameof(sectorKey))
        };
        (string Key, string Name, string Mode)[] sectors = sectorKey is null
            ? [("cinder-library", "Cinder Library", "classic"), ("marrakesh", "Dyer’s Cut", "classic")]
            : [(sectorKey, label, "gun-game"), (sectorKey, label, "classic")];
        var observations = await Task.WhenAll(from sector in sectors
            from sample in new[]{1, 2} select Observe(catalog.Get(sector.Key), sector.Name, sector.Mode, sample));
        var receipt = new {
            method = (sectorKey is not null ? "Two independent 90-second rooms per mode, classic and gun-game."
                                : "Two independent 90-second classic rooms per sector.") +
                " A stationary host adds three normal bots with team size two. Times start at the console command. Playing-state snapshots supply positions, stance and event sequence. Sight uses the navigation mesh torso ray without aim or range limits. Impacts require a server event between opponents. Locations are the first published bot positions for each event, in x and z metres. Per-bot activity sums consecutive horizontal steps over 0.01 and up to 1.5 metres, excluding larger jumps such as respawns. Sampled distances can undercount long steps.",
            rendererSha256 = Hash(Path.Combine(web, "world-renderer.js")),
            serverSha256 = server,
            layoutSha256 = Hash(Path.Combine(web, "assets/frontlines.json")),
            observations
        };
        Directory.CreateDirectory(Path.GetDirectoryName(Path.GetFullPath(output))!);
        File.WriteAllText(output, JsonSerializer.Serialize(receipt,
            new JsonSerializerOptions{WriteIndented=true, NewLine="\n"})+"\n");
    }

    private static async Task<object> Observe(WorldDefinition world, string sector, string mode, int repeat)
    {
        var mesh = await BotNavigationMesh.Load(world);
        var room = new GameRoom("encounter-" + world.Key + "-" + mode + "-" + repeat, world, 2, mode:mode);
        var host = room.TryJoin("Stationary host") ?? throw new InvalidOperationException("Host failed to join");
        room.Apply(host, new ClientCommand("console", null, null, null, Command:"bot add 3"));
        var clock = Stopwatch.StartNew();
        var fired = new HashSet<string>();
        var pulses = new Dictionary<string,int>();
        var activity = new Dictionary<string,Activity>();
        var impacts = new HashSet<string>();
        var elapsed = new Dictionary<string,double>();
        var locations = new Dictionary<string,object>();
        var score = new Dictionary<string,int>{{"cyan",0},{"amber",0}};
        int snapshots=0, botHits=0, hostHits=0;
        var seat = world.Key is "kiln-arcade" or "melbourne" or "rain-gardens" or "salt-archive" or "tideglass-works" or "reedline-conservatory" or "saffron-tideworks" or "yerevan" or "gyumri" or "stockholm" or "depot" or "seoul" or "tokyo" or "harbor" or "rio-de-janeiro" or "lisbon" ? new AmberSeatTrace(world) : null;
        while (clock.Elapsed.TotalSeconds < 90)
        {
            room.Tick();
            seat?.Observe(room, world, mesh, Math.Round(clock.Elapsed.TotalSeconds, 3));
            while (host.Outbox.TryRead(out var raw))
            {
                using var json = JsonDocument.Parse(raw);
                var state = json.RootElement;
                if (state.GetProperty("type").GetString()!="state" || state.GetProperty("phase").GetString()!="playing") continue;
                var now = Math.Round(clock.Elapsed.TotalSeconds,3);
                snapshots++;
                elapsed.TryAdd("firstPlayingSnapshot",now);
                var players = state.GetProperty("players").EnumerateArray().Select(p => {
                    var id = p.GetProperty("id").GetString()!;
                    var bot = p.GetProperty("isBot").GetBoolean();
                    var point = new BotPoint(p.GetProperty("x").GetDouble(),p.GetProperty("z").GetDouble());
                    var torso = p.GetProperty("modelId").GetString() switch {"wayfinder"=>1.25, "signal"=>1.24, _=>1.21};
                    if (p.GetProperty("crouching").GetBoolean()) torso -= .38;
                    var team = p.GetProperty("team").GetString()!;
                    if (bot)
                    {
                        var n = p.GetProperty("pulseSequence").GetInt32();
                        if (!activity.TryGetValue(id, out var track))
                            activity.Add(id, track = new Activity(team,point));
                        var used = n > pulses.GetValueOrDefault(id);
                        track.Sample(point,now,used);
                        if (used)
                        {
                            fired.Add(id);
                            elapsed.TryAdd("firstBotDeviceUse",now);
                        }
                        pulses[id] = n;
                    }
                    return (id,bot,team,point,y:p.GetProperty("y").GetDouble()+torso);
                }).ToArray();

                void Record(string label, string team, BotPoint one, BotPoint other)
                {
                    if (elapsed.TryAdd(label, now))
                        locations.Add(label, new { cyan = team=="cyan" ? one : other, amber = team=="cyan" ? other : one });
                }
                if (!elapsed.ContainsKey("firstBotToBotSight"))
                {
                    foreach (var a in players.Where(p=>p.bot && p.team=="cyan"))
                    foreach (var b in players.Where(p=>p.bot && p.team=="amber"))
                        if (mesh.Visible(a.point,b.point,a.y,b.y))
                            Record("firstBotToBotSight",a.team,a.point,b.point);
                }
                foreach (var h in state.GetProperty("deviceImpacts").EnumerateArray())
                {
                    if (!impacts.Add(h.GetProperty("id").GetString()!)) continue;
                    var source = players.Single(p=>p.id==h.GetProperty("sourceId").GetString());
                    var target = players.Single(p=>p.id==h.GetProperty("targetId").GetString());
                    if (!source.bot || source.team==target.team) continue;
                    if (target.bot)
                    {
                        botHits++;
                        Record("firstBotToBotImpact",source.team,source.point,target.point);
                    }
                    else hostHits++;
                }
                foreach (var team in score.Keys)
                {
                    int current = state.GetProperty("scores").GetProperty(team).GetInt32();
                    if (current>0) elapsed.TryAdd("firstPositiveTeamScore",now);
                    score[team] = Math.Max(score[team],current);
                }
            }
            await Task.Delay(35);
        }
        if (pulses.Count!=3 || snapshots==0) throw new InvalidOperationException("Missing bots or states");
        Console.WriteLine($"{sector} {mode} sample {repeat} {snapshots} states, {fired.Count} device users, {botHits} bot-on-bot impacts");
        return new {sector,mode,world.Key,world.MapRevision,sample=repeat,elapsedSeconds=Math.Round(clock.Elapsed.TotalSeconds,3),
            amberSeat = seat?.Report(), snapshots,firstObservedSeconds=elapsed,locations,deviceUsers=fired.Count,botToBotImpacts=botHits,
            botToStationaryHostImpacts=hostHits,peakTeamScores=score,activity=activity.Values.Select(a=>a.Report()).ToArray()};
    }
}
