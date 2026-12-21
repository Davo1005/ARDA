using System.Collections;
using System.Reflection;
using PrismYard.Server;

// Observe the public projection twice, without advancing the game clock.
// Keep the independent authoritative trace in the parent fixture intact.
internal sealed class WakebendHeadings(GameRoom room)
{
    const BindingFlags Private = BindingFlags.NonPublic | BindingFlags.Instance;
    readonly IDictionary minds = (IDictionary)typeof(GameRoom).GetField("botMinds", Private)!.GetValue(room)!;
    readonly Dictionary<Player, (int Spawn, double Display, bool Walk, bool Aim, int Ms)> prior = [];
    static readonly MethodInfo Snapshot = typeof(GameRoom).GetMethod("SnapshotPlayers", Private)!;
    static readonly FieldInfo Phase = typeof(GameRoom).GetField("phase", Private)!;
    int humans, aiming, acquired, stopped, stale, firstAfterSpawn, walking, steps, changed;
    double peak;

    static object? Read(object item, string key) =>
        item.GetType().GetProperty(key, Private | BindingFlags.Public)!.GetValue(item);

    public void Sample(TimeSpan now, int ms, Player[] players, Player host)
    {
        var playing = (string)Phase.GetValue(room)! == "playing";
        var current = (object[])Snapshot.Invoke(room, [now])!;
        var repeat = (object[])Snapshot.Invoke(room, [now])!;
        if (current.Length != players.Length || repeat.Length != players.Length)
            throw new InvalidDataException("Missing player");
        foreach (var p in players)
        {
            var pose = current.Single(s => (string)Read(s, "id")! == p.Id);
            var second = repeat.Single(s => (string)Read(s, "id")! == p.Id);
            var angle = (double)Read(pose, "yaw")!;
            if (!double.IsFinite(angle) || (double)Read(second, "yaw")! != angle ||
                (int)Read(pose, "spawnSequence")! != p.SpawnSequence ||
                (double)Read(pose, "x")! != p.X || (double)Read(pose, "y")! != p.Y ||
                (double)Read(pose, "z")! != p.Z || (bool)Read(pose, "isBot")! != (p != host))
                throw new InvalidDataException("Stale or inconsistent public snapshot");
            var mind = minds[p];
            bool expired = mind != null && (int)Read(mind, "Spawn")! != p.SpawnSequence;
            bool aim = mind != null && Read(mind, "Opponent") != null;
            bool walk = p != host && playing && p.IsMoving && mind != null && !expired && !aim;
            bool seen = prior.TryGetValue(p, out var previous);
            bool same = seen && previous.Spawn == p.SpawnSequence;
            if (!walk && angle != p.Yaw)
                throw new InvalidDataException("Changed human, aim, respawn, idle or non-playing heading");
            if (seen && !same)
            {
                if (angle != p.Yaw) throw new InvalidDataException("Turn carried across a respawn");
                firstAfterSpawn++;
            }
            if (p == host) humans++;
            else if (expired) stale++;
            else if (aim)
            {
                aiming++;
                if (same && !previous.Aim) acquired++;
            }
            else if (!walk) stopped++;
            else
            {
                walking++;
                if (angle != p.Yaw) changed++;
                if (same && previous.Walk)
                {
                    var step = Math.Abs(Math.IEEERemainder(angle - previous.Display, Math.Tau));
                    peak = Math.Max(peak, step * 180 / Math.PI);
                    steps++;
                    if (mind!.GetType().GetProperty("WalkHeading", Private) != null &&
                        step > Math.Tau * Math.Min(.1, (ms - previous.Ms) / 1000d) + 1e-9)
                        throw new InvalidDataException("Walking angle exceeds elapsed-time budget");
                }
            }
            prior[p] = (p.SpawnSequence, angle, walk, aim, ms);
        }
    }

    // In an isolated room, start walking on a new life before refreshing
    // the previous controller. A stationary respawn would also pass the
    // non-moving branch and would not test the spawn-generation guard.
    public static object MovingRespawn(WorldDefinition world)
    {
        var test = new GameRoom("wakebend-respawn", world, 2, mode: "classic");
        var clock = (System.Diagnostics.Stopwatch)typeof(GameRoom).GetField("clock", Private)!.GetValue(test)!;
        clock.Reset();
        var human = test.TryJoin("Moving host")!;
        test.Apply(human, new ClientCommand("console", null, null, null, Command:"bot add 3"));
        test.Tick();
        var minds = (IDictionary)typeof(GameRoom).GetField("botMinds", Private)!.GetValue(test)!;
        var bot = minds.Keys.Cast<Player>().First(p => Read(minds[p]!, "Opponent") == null);
        var oldMind = minds[bot]!;
        bot.Respawn(world);
        if ((int)Read(oldMind, "Spawn")! == bot.SpawnSequence || (string)Phase.GetValue(test)! != "playing")
            throw new InvalidDataException("Missing stale controller");
        var checkedPlayers = 0;
        foreach (var player in new[] {human, bot})
        {
            player.SetInput(1, 0, 1.234);
            player.Move(1d / 60, world);
            if (!player.IsMoving) throw new InvalidDataException("No first step");
            if (player == bot && oldMind.GetType().GetProperty("WalkHeading", Private)?.GetValue(oldMind) is double heading &&
                heading == player.Yaw) throw new InvalidDataException("Indistinguishable walk angle");
            var players = (object[])Snapshot.Invoke(test, [clock.Elapsed])!;
            var pose = players.Single(p => (string)Read(p, "id")! == player.Id);
            if ((double)Read(pose, "yaw")! != player.Yaw || (int)Read(pose, "spawnSequence")! != player.SpawnSequence)
                throw new InvalidDataException("Mismatched moving host or first step after respawn");
            checkedPlayers++;
        }
        return new { checkedPlayers, movingHuman = true, obsoleteMind = true };
    }

    public object Summary() => new {
        humans, aiming, acquired, stopped, stale, firstAfterSpawn, walking, steps, changed,
        maxWalkingStepDegrees = Math.Round(peak, 5)
    };
}
