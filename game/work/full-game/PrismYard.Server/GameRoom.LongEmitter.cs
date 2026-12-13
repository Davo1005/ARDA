namespace PrismYard.Server;

internal sealed partial class GameRoom
{
    private readonly Dictionary<Player, LongUse> lastLongUses = [];

    private sealed record LongUse(string SourceId, int PulseSequence, string? TargetId, double X, double Y, double Z)
    {
        internal object Snapshot() => new { sourceId = SourceId, pulseSequence = PulseSequence,
            outcome = TargetId is null ? "miss" : "hit", targetId = TargetId, x = X, y = Y, z = Z };
    }

    private void RecordLongUse(Player source, Player? opponent)
    {
        if (opponent is not null)
        {
            lastLongUses[source] = new(source.Id, source.Loadout.PulseSequence, opponent.Id,
                opponent.X, opponent.Y + TorsoHeight(opponent.Model), opponent.Z);
            return;
        }
        var (dx, dz) = Math.SinCos(source.Yaw);
        var distance = Math.Min(DistanceToEdge(source.X, dx), DistanceToEdge(source.Z, dz));
        var height = source.Y + TorsoHeight(source.Model);
        var endY = height;
        foreach (var block in world.Blocks)
        {
            if (Arena.PulseBlockEntry(source.X, source.Z, dx, dz, distance, block) is not { } entry) continue;
            distance = entry;
            endY = Math.Min(height, block.H);
        }
        lastLongUses[source] = new(source.Id, source.Loadout.PulseSequence, null,
            source.X + dx * distance, endY, source.Z + dz * distance);
    }

    private double DistanceToEdge(double position, double direction)
    {
        if (Math.Abs(direction) < 1e-12) return double.PositiveInfinity;
        return (Math.CopySign(world.HalfSize, direction) - position) / direction;
    }
}
