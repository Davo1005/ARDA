namespace PrismYard.Server;

internal sealed record RelayPoint(double X, double Z)
{
    internal double DistanceSquared(Player player)
    {
        var dx = player.X - X;
        var dz = player.Z - Z;
        return dx * dx + dz * dz;
    }

    internal object Wire() => new { x = X, z = Z };
}

internal sealed record RelayTargets(RelayPoint Cyan, RelayPoint Amber)
{
    internal RelayPoint ForTeam(string team) => team == "cyan" ? Cyan : Amber;
}

internal sealed record RelayDefinition(RelayPoint Beacon, RelayTargets Targets, double PickupRadius,
    double TargetRadius, int WinningScore);

internal static class RelayCatalog
{
    private static readonly RelayDefinition Opal = new(new(0, 0), new(new(0, 16), new(0, -16)), 1.5, 1.5, 3);

    internal static RelayDefinition? ForWorld(string worldKey) => worldKey == "opal-viaduct" ? Opal : null;
}

internal sealed partial class GameRoom
{
    internal const string RelayMode = "relay-run";
    private Player? relayCarrier;
    private int carrierSpawnSequence;

    private void ResetRelay()
    {
        relayCarrier = null;
        carrierSpawnSequence = 0;
    }

    private bool HasCurrentCarrier() => relayCarrier is not null && players.Contains(relayCarrier)
        && relayCarrier.SpawnSequence == carrierSpawnSequence;

    private void AdvanceRelay()
    {
        if (GameMode != RelayMode || phase != "playing" || RelayCatalog.ForWorld(world.Key) is not { } relay)
            return;

        if (relayCarrier is null)
        {
            var next = FindRelayCarrier(relay);
            if (next is null) return;
            relayCarrier = next;
            carrierSpawnSequence = next.SpawnSequence;
            BroadcastState();
            return;
        }
        if (!HasCurrentCarrier())
        {
            ResetRelay();
            BroadcastState();
            return;
        }
        var destination = relay.Targets.ForTeam(relayCarrier.Team);
        if (destination.DistanceSquared(relayCarrier) > relay.TargetRadius * relay.TargetRadius) return;
        if (!CanAwardGameplay()) return;

        ref var score = ref (relayCarrier.Team == "cyan" ? ref cyanScore : ref amberScore);
        score++;
        ResetRelay();
        if (score >= relay.WinningScore) FinishRound();
        else BroadcastState();
    }

    private Player? FindRelayCarrier(RelayDefinition relay)
    {
        var limit = relay.PickupRadius * relay.PickupRadius;
        var nearest = double.PositiveInfinity;
        Player? candidate = null;
        foreach (var player in players)
        {
            var distance = relay.Beacon.DistanceSquared(player);
            if (distance > limit || distance > nearest) continue;
            // Equidistant players leave the beacon free until one moves closer.
            candidate = distance == nearest ? null : player;
            nearest = distance;
        }
        return candidate;
    }

    private object? SnapshotRelay()
    {
        if (GameMode != RelayMode || RelayCatalog.ForWorld(world.Key) is not { } relay) return null;
        var carrier = HasCurrentCarrier() ? relayCarrier : null;
        return new
        {
            status = carrier is null ? "free" : "carried",
            beacon = new { x = carrier?.X ?? relay.Beacon.X, z = carrier?.Z ?? relay.Beacon.Z },
            carrierId = carrier?.Id, carrierTeam = carrier?.Team,
            target = carrier is null ? null : relay.Targets.ForTeam(carrier.Team).Wire(),
            targets = new { cyan = relay.Targets.Cyan.Wire(), amber = relay.Targets.Amber.Wire() },
            pickupRadius = relay.PickupRadius, targetRadius = relay.TargetRadius, winningScore = relay.WinningScore
        };
    }
}
