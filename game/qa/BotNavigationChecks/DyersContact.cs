using System.Collections;
using System.Diagnostics;
using System.Reflection;
using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

internal static class DyersContact
{
    private const BindingFlags Private = BindingFlags.Instance | BindingFlags.NonPublic;
    private static readonly FieldInfo RoomClock = Field(typeof(GameRoom), "clock");
    private static readonly FieldInfo Elapsed = Field(typeof(Stopwatch), "_elapsed");
    private static readonly FieldInfo Players = Field(typeof(GameRoom), "players");
    private static readonly FieldInfo Minds = Field(typeof(GameRoom), "botMinds");
    private static readonly FieldInfo Phase = Field(typeof(GameRoom), "phase");
    private static readonly Type Mind = Minds.FieldType.GetGenericArguments()[1];
    private static readonly PropertyInfo Target = Property("Opponent"), NextAction = Property("NextAction");
    private static readonly PropertyInfo Spawn = Property("Spawn");

    private static FieldInfo Field(Type type, string name) => type.GetField(name, Private)
        ?? throw new MissingFieldException(type.FullName, name);
    private static PropertyInfo Property(string name) => Mind.GetProperty(name, Private)
        ?? throw new MissingMemberException(Mind.FullName, name);
    private static string Hash(string file) => Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(file)));
    private static string Seat(Player p) => $"{p.Team}/{p.Slot}";
    private static double Round(double n) => Math.Round(n, 4);

    private sealed record Contact(int Milliseconds, string Target, double Metres, double YawErrorDegrees,
        double PerpendicularMissMetres, bool TorsoVisible, bool WithinAcquisitionRadius, bool AimIntersects,
        bool PulseReaches, bool RespawnOnTick, double[] SourceXZ, double[] TargetXZ);
    private static Contact Inspect(Player bot, Player target, int ms, BotNavigationMesh mesh, WorldDefinition world, bool reset)
    {
        var dx = target.X - bot.X;
        var dz = target.Z - bot.Z;
        var range = double.Hypot(dx, dz);
        var error = Math.IEEERemainder(Math.Atan2(dx, dz) - bot.Yaw, Math.Tau);
        var (sn, cs) = Math.SinCos(bot.Yaw);
        return new(ms, Seat(target), Round(range), Round(error * 180 / Math.PI), Round(Math.Abs(dx*cs - dz*sn)),
            mesh.Visible(BotPoint.At(bot), BotPoint.At(target), bot.TorsoY, target.TorsoY), range <= 22,
            Arena.TryTargetDistance(bot, target, sn, cs, out _, out _), world.PulseReaches(bot, target), reset,
            [Round(bot.X), Round(bot.Z)], [Round(target.X), Round(target.Z)]);
    }

    private sealed record Impact(int Milliseconds, string Victim, int PulseSequence, string Outcome);

    private sealed class Track
    {
        public Contact? FirstSight { get; set; }
        public Contact? FirstVisibleInRange { get; set; }
        public Contact? FirstAcquired { get; set; }
        public int? FirstAcquisitionActionDueMs { get; set; }
        public Contact? FirstShot { get; set; }
        public int? FirstPublishedPlayingShotMs { get; set; }
        public Impact? FirstPublishedImpact { get; set; }
        public Contact? ClosestVisible { get; set; }
        public int VisibleTicks { get; set; }
        public int VisibleInRangeTicks { get; set; }
        public int TargetHeldTicks { get; set; }
        public int AcquisitionChanges { get; set; }
        public int Shots { get; set; }
        public int Respawns { get; set; }
        public Dictionary<string,int> ActionChecks { get; } = [];
        public Dictionary<string,Contact> FirstActionExample { get; } = [];
        internal Player? LastTarget;
        internal int LastPulses;
        internal void Count(string gate, Contact? example)
        {
            ActionChecks[gate] = ActionChecks.GetValueOrDefault(gate) + 1;
            if (example != null) FirstActionExample.TryAdd(gate, example);
        }
    }

    public static async Task Write(string publication, string output)
    {
        var server = Hash(Path.Combine(publication, "PrismYard.Server.dll"));
        if (server != Hash(typeof(GameRoom).Assembly.Location))
            throw new InvalidDataException("Load the server DLL from the named publication.");
        var web = Path.Combine(publication, "wwwroot");
        var world = new WorldCatalog(web).Get("marrakesh");
        var mesh = await BotNavigationMesh.Load(world);
        // The adjacent 40/41 ms fixtures and the variable pattern were selected on Cadence
        // to reproduce both observed user counts. Keep them fixed for later publications.
        int[][] schedules = [[35], [40], [41], [35, 44, 42, 37, 36, 43]];
        var trials = schedules.Select(steps => Run(world, mesh, steps)).ToArray();
        var options = new JsonSerializerOptions(JsonSerializerDefaults.Web) {WriteIndented = true, NewLine = "\n"};
        foreach (var index in new[]{1,2})
        {
            var repeat = Run(world, mesh, schedules[index]);
            if (JsonSerializer.Serialize(trials[index], options) != JsonSerializer.Serialize(repeat, options))
                throw new InvalidDataException($"The {schedules[index][0]} ms repeat diverged.");
        }
        var receipt = new
        {
            sector = world.Key, world.MapRevision, serverSha256 = server,
            mapSha256 = Hash(Path.Combine(web,"assets","maps","marrakesh.json")),
            layoutSha256 = Hash(Path.Combine(web,"assets","frontlines.json")),
            method = "Native classic room, stationary cyan slot 0 host, three console bots and identical spawns. Advance the stopped QA room clock by the specified millisecond pattern before GameRoom.Tick. Read production bot selection and action timers and cumulative pulse sequence. Distances and signed yaw errors use end-of-tick torso positions. Sight alone has no range limit. Target acquisition examines opponents within 22 m; aim intersection and unobstructed pulse reach use native collision. Action counts partition scheduled checks. Positions on a respawn tick are flagged. FirstShot records the selected opponent at emission. FirstPublishedImpact records the victim named by the server. The historical metric only counts playing-state pulse sequences. It is measured independently from the host outbox. The 40 and 41 ms rooms must each repeat identically.",
            limits = "Synthetic tick schedules control elapsed time. These reproduce possible room outcomes and can be compared between publications; they do not identify the wall-clock history of an earlier uninstrumented match.",
            matchedRepeatPatternsMs = new[]{40,41}, trials
        };
        Directory.CreateDirectory(Path.GetDirectoryName(Path.GetFullPath(output))!);
        File.WriteAllText(output, JsonSerializer.Serialize(receipt, options) + "\n");
    }

    private static object Run(WorldDefinition world, BotNavigationMesh mesh, int[] steps)
    {
        var room = new GameRoom("dyers-contact", world, 2, mode:"classic");
        var clock = (Stopwatch)RoomClock.GetValue(room)!;
        clock.Reset();
        var host = room.TryJoin("Stationary host") ?? throw new InvalidOperationException("Host join failed");
        room.Apply(host, new ClientCommand("console", null, null, null, Command:"bot add 3"));
        var players = (List<Player>)Players.GetValue(room)!;
        var minds = (IDictionary)Minds.GetValue(room)!;
        var bots = players.Where(p => p != host).ToArray();
        if (bots.Length != 3) throw new InvalidDataException("Expected three bots.");
        var starts = players.Select(p => new {seat=Seat(p), p.Name, p.Model, p.X, p.Z, p.Yaw, p.Loadout.ActiveSlot}).ToArray();
        var tracks = bots.ToDictionary(p => p, p => new Track { LastPulses = p.Loadout.PulseSequence });
        int tick = 0, ms = 0, usersAt14 = 0, cyanScore = 0, amberScore = 0;
        var byId = players.ToDictionary(p => p.Id);
        var publishedUsers = new HashSet<Player>();
        var impacted = new HashSet<long>();
        var spawns = players.ToDictionary(p => p, p => p.SpawnSequence);
        while (ms < 90000 && (string?)Phase.GetValue(room) == "playing")
        {
            ms = Math.Min(90000, ms + steps[tick++ % steps.Length]);
            Elapsed.SetValue(clock, (long)Math.Round(ms * (double)Stopwatch.Frequency / 1000));
            if (Math.Abs(clock.Elapsed.TotalMilliseconds - ms) > .001)
                throw new InvalidOperationException("The QA clock did not advance by the requested interval.");
            room.Tick();
            foreach (var bot in bots)
            {
                var track = tracks[bot];
                var reset = spawns[bot] != bot.SpawnSequence;
                if (reset) track.Respawns++;
                var observations = players.Where(p => p.Team != bot.Team).ToDictionary(p => p,
                    p => Inspect(bot,p,ms,mesh,world,reset || spawns[p] != p.SpawnSequence));
                var visible = observations.Values.Where(o => o.TorsoVisible).MinBy(o => o.Metres);
                if (visible != null)
                {
                    track.VisibleTicks++;
                    track.FirstSight ??= visible;
                    if (track.ClosestVisible == null || visible.Metres < track.ClosestVisible.Metres) track.ClosestVisible = visible;
                    if (visible.WithinAcquisitionRadius) { track.VisibleInRangeTicks++; track.FirstVisibleInRange ??= visible; }
                }
                var mind = minds[bot];
                var target = mind == null ? null : (Player?)Target.GetValue(mind);
                var contact = target == null ? null : observations[target];
                var shot = bot.Loadout.PulseSequence > track.LastPulses;
                track.Shots += bot.Loadout.PulseSequence - track.LastPulses;
                track.LastPulses = bot.Loadout.PulseSequence;
                if (shot && contact == null) throw new InvalidDataException("Native pulse without an observed target.");
                if (shot) track.FirstShot ??= contact;
                if (mind == null || (int)Spawn.GetValue(mind)! != bot.SpawnSequence) { track.LastTarget=null; continue; }
                if (contact != null)
                {
                    track.TargetHeldTicks++;
                    if (track.FirstAcquired == null)
                    {
                        track.FirstAcquired = contact;
                        track.FirstAcquisitionActionDueMs = (int)((TimeSpan)NextAction.GetValue(mind)!).TotalMilliseconds;
                    }
                    if (target != track.LastTarget) track.AcquisitionChanges++;
                }
                track.LastTarget = target;
                // Only the native action pass sets exactly this deadline. Target acquisition sets a shorter delay.
                if ((TimeSpan)NextAction.GetValue(mind)! != clock.Elapsed + TimeSpan.FromMilliseconds(680 + bot.Slot * 37)) continue;
                var gate = shot ? "emitted" : contact == null ? "noSelectedTarget" : contact.RespawnOnTick ? "respawnOnTick"
                    : !contact.AimIntersects ? "yawMiss" : !contact.PulseReaches ? "lineBlocked" : "otherDeviceGate";
                track.Count(gate, contact);
            }
            foreach (var p in players) spawns[p] = p.SpawnSequence;
            if (ms<=14000) usersAt14 = tracks.Values.Count(t => t.Shots>0);
            while (host.Outbox.TryRead(out var message))
            {
                using var json = JsonDocument.Parse(message);
                var state = json.RootElement;
                if (state.GetProperty("type").GetString() != "state") continue;
                var scores = state.GetProperty("scores");
                cyanScore = scores.GetProperty("cyan").GetInt32();
                amberScore = scores.GetProperty("amber").GetInt32();
                if (state.GetProperty("phase").GetString() == "playing")
                {
                    foreach (var player in state.GetProperty("players").EnumerateArray())
                    {
                        var who = byId[player.GetProperty("id").GetString()!];
                        if (who == host || player.GetProperty("pulseSequence").GetInt32() == 0) continue;
                        publishedUsers.Add(who);
                        tracks[who].FirstPublishedPlayingShotMs ??= ms;
                    }
                }
                foreach (var hit in state.GetProperty("deviceImpacts").EnumerateArray())
                {
                    if (!impacted.Add(hit.GetProperty("sequence").GetInt64())) continue;
                    var source = byId[hit.GetProperty("sourceId").GetString()!];
                    if (source == host) continue;
                    tracks[source].FirstPublishedImpact ??= new(ms, Seat(byId[hit.GetProperty("targetId").GetString()!]),
                        hit.GetProperty("pulseSequence").GetInt32(), hit.GetProperty("outcome").GetString()!);
                }
            }
        }
        var users = tracks.Values.Count(t => t.Shots>0);
        Console.WriteLine($"Dyer's Cut [{string.Join(',',steps)}] {ms} ms: {usersAt14}/3 by 14 s, {users}/3 overall");
        return new { tickPatternMs = steps, starts, ticks = tick, elapsedMs = ms, finalPhase = Phase.GetValue(room),
            scores = new {cyan = cyanScore, amber = amberScore}, deviceUsersAt14Seconds = usersAt14,
            deviceUsers = users, playingStateDeviceUsers = publishedUsers.Count, bots = tracks.ToDictionary(t=>Seat(t.Key), t=>t.Value) };
    }
}
