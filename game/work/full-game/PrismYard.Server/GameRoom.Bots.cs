namespace PrismYard.Server;

internal sealed partial class GameRoom
{
    private sealed class BotMind(int spawn)
    {
        internal int Spawn { get; } = spawn;
        internal BotRoute Route { get; } = new();
        internal int PatrolIndex { get; set; }
        internal double? WalkHeading { get; set; }
        internal TimeSpan NextDecision { get; set; }
        internal TimeSpan NextAction { get; set; }
        internal Player? Opponent { get; set; }
        internal BotPoint? LastSeen { get; set; }
        internal BotPoint? Cover { get; set; }
        internal TimeSpan HoldCoverUntil { get; set; }
    }

    private readonly Dictionary<Player, BotMind> botMinds = [];
    private static readonly ClientCommand botPulse = new("pulse", null, null, null);
    private static readonly ClientCommand botReload = new("reload", null, null, null);
    private readonly HashSet<int> busyBotCells = [];

    // Follow the shorter arc around a corner. Only the idle weapon pose and
    // body seen by other players turn gradually. The controller retains its
    // exact input, and acquiring a target immediately restores the aim angle.
    internal static double TurnOnFoot(double previous, double heading, double seconds)
    {
        var delta = Math.IEEERemainder(heading - previous, Math.Tau);
        var limit = Math.Tau * seconds;
        if (Math.Abs(delta) <= limit) return heading;
        return Math.IEEERemainder(previous + Math.CopySign(limit, delta), Math.Tau);
    }

    private BotMind? HarborBot(Player player) =>
        world.Key == "harbor" && phase == "playing" && IsConsoleBot(player) &&
        botMinds.TryGetValue(player, out var mind) && mind.Spawn == player.SpawnSequence ? mind : null;

    private double SnapshotHeading(Player player) =>
        player.IsMoving && HarborBot(player) is { Opponent: null, WalkHeading: double heading }
            ? heading : player.Yaw;

    private void PrepareBotMovement(TimeSpan now)
    {
        if (consoleBots.Count == 0) return;
        var loading = BotNavigationMesh.Load(world);
        if (!loading.IsCompleted) return;
        var mesh = loading.GetAwaiter().GetResult();
        foreach (var bot in consoleBots)
        {
            if (!botMinds.TryGetValue(bot, out var mind) || mind.Spawn != bot.SpawnSequence)
                botMinds[bot] = mind = new(bot.SpawnSequence);
            if (now >= mind.NextDecision)
            {
                mind.NextDecision = now + TimeSpan.FromMilliseconds(400 + bot.Slot * 19);
                var here = BotPoint.At(bot);
                var opponent = players.Where(p => p.Team != bot.Team && here.Distance(BotPoint.At(p)) <= 22 &&
                        mesh.Visible(here, BotPoint.At(p), bot.TorsoY, p.TorsoY)).MinBy(p => here.Distance(BotPoint.At(p)));
                if (opponent != mind.Opponent) mind.NextAction = now + TimeSpan.FromMilliseconds(600 + bot.Slot * 43);
                mind.Opponent = opponent;
                mind.LastSeen = opponent == null ? null : BotPoint.At(opponent);
                var goal = BotGoal(bot, mind, mesh, now);
                if (mind.Route.NeedsPlan(now, goal))
                {
                    busyBotCells.Clear();
                    foreach (var (ally, other) in botMinds)
                    {
                        if (ally == bot || ally.Team != bot.Team) continue;
                        for (var i = other.Route.Cursor; i < other.Route.Cells.Count; i++)
                            busyBotCells.Add(other.Route.Cells[i]);
                    }
                    mind.Route.Plan(mesh, here, goal, busyBotCells, now);
                }
            }
            var yaw = mind.LastSeen is { } target ? Math.Atan2(target.X - bot.X, target.Z - bot.Z) : (double?)null;
            mind.Route.Steer(bot, mesh, now, yaw);
            // The open apron at Breakwater has several short, alternating
            // grid runs. Keep their timing without snapping at each bend.
            if (world.Key == "harbor")
                mind.WalkHeading = yaw is null && bot.IsMoving && mind.WalkHeading is { } previous
                    ? TurnOnFoot(previous, bot.Yaw, Math.Clamp((now - lastMove).TotalSeconds, 0, .1))
                    : bot.Yaw;
        }
    }

    private BotPoint BotGoal(Player bot, BotMind mind, BotNavigationMesh mesh, TimeSpan now)
    {
        if (GameMode == ZoneControlMode && ZoneCatalog.ForWorld(world.Key) is { } zone)
        {
            var angle = bot.Slot * Math.Tau / 8;
            return new(zone.X + Math.Cos(angle) * zone.Radius * .45, zone.Z + Math.Sin(angle) * zone.Radius * .45);
        }
        if (GameMode == RelayMode && RelayCatalog.ForWorld(world.Key) is { } relay)
        {
            var target = HasCurrentCarrier() ? relay.Targets.ForTeam(relayCarrier!.Team) : relay.Beacon;
            if (relayCarrier is { } carrier && carrier != bot && carrier.Team != bot.Team && mind.Opponent == carrier)
                return BotPoint.At(carrier);
            return new(target.X, target.Z);
        }
        var position = BotPoint.At(bot);
        if (mind.Cover is { } previous && now < mind.HoldCoverUntil) return previous;
        mind.Cover = null;
        if (mind.Opponent is { } opponent &&
            (bot.Loadout.Hp < 60 || bot.Loadout.ActiveMagazine is { Reloading: true }) &&
            mesh.CoverNear(position, BotPoint.At(opponent), opponent.TorsoY, bot.TorsoHeight) is { } cover)
        {
            mind.Cover = cover;
            mind.HoldCoverUntil = now + TimeSpan.FromSeconds(2);
            return cover;
        }
        foreach (var (ally, ping) in teamPings)
            if (ally.Team == bot.Team && now - ping.Placed < PingLifetime) return new(ping.X, ping.Z);
        if (mind.Opponent is null)
            foreach (var (ally, other) in botMinds)
                if (ally.Team == bot.Team && other.Opponent is not null && position.Distance(BotPoint.At(ally)) < 12)
                    return BotPoint.At(ally);

        if (mind.Route.Arrived) mind.PatrolIndex++;
        var stop = bot.Slot + mind.PatrolIndex;
        if (world.Rooms.Count > 0 && stop % (world.Rooms.Count + 1) < world.Rooms.Count)
        {
            var room = world.Rooms[stop % (world.Rooms.Count + 1)];
            return new(room.X, room.Z);
        }
        var spawn = world.Spawn(bot.Team == "cyan" ? "amber" : "cyan", stop % 8);
        return new(spawn.X, spawn.Z);
    }

    private void AdvanceBotActions(TimeSpan now)
    {
        if (consoleBots.Count == 0) return;
        // A scoring action can finish the round or revoke a disconnected seat.
        foreach (var bot in consoleBots.ToArray())
        {
            if (phase != "playing") break;
            if (!botMinds.TryGetValue(bot, out var mind) || mind.Spawn != bot.SpawnSequence || now < mind.NextAction)
                continue;
            mind.NextAction = now + TimeSpan.FromMilliseconds(680 + bot.Slot * 37);
            if (bot.Loadout.ActiveMagazine is { Loaded: 0, Reserve: > 0 })
                TryApplyDeviceCommand(bot, botReload);
            else if (mind.Opponent is { } target && players.Contains(target) && world.PulseReaches(bot, target))
                TryApplyDeviceCommand(bot, botPulse);
        }
    }
}
