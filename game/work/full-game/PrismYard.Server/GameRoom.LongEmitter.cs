namespace PrismYard.Server;

internal sealed partial class GameRoom
{
    private readonly Dictionary<Player, LongUse> lastLongUses = [];

    private sealed record LongUse(string SourceId, int PulseSequence, int Slot, string WeaponId, string SkinId, string? TargetId, double X, double Y, double Z)
    {
        internal object Snapshot() => new { sourceId = SourceId, pulseSequence = PulseSequence,
            slot = Slot, weaponId = WeaponId, skinId = SkinId, outcome = TargetId is null ? "miss" : "hit", targetId = TargetId, x = X, y = Y, z = Z };
    }

    private void RecordLongUse(Player source, Player? opponent, double yaw)
    {
        if (opponent is not null)
        {
            lastLongUses[source] = new(source.Id, source.Loadout.PulseSequence, source.Loadout.ActiveSlot,
                source.Loadout.DeviceKey, source.ActiveSkinId, opponent.Id,
                opponent.X, opponent.Y + TorsoHeight(opponent), opponent.Z);
            return;
        }
        var (dx, dz) = Math.SinCos(yaw);
        var distance = Math.Min(DistanceToEdge(source.X, dx), DistanceToEdge(source.Z, dz));
        var height = source.TorsoY;
        var hit = world.TracePulse(source.X, height, source.Z, dx, dz, 0, distance);
        distance = hit?.Distance ?? distance;
        var endY = hit?.Y ?? height;
        lastLongUses[source] = new(source.Id, source.Loadout.PulseSequence, source.Loadout.ActiveSlot,
            source.Loadout.DeviceKey, source.ActiveSkinId, null,
            source.X + dx * distance, endY, source.Z + dz * distance);
    }

    private double DistanceToEdge(double position, double direction)
    {
        if (Math.Abs(direction) < 1e-12) return double.PositiveInfinity;
        return (Math.CopySign(world.HalfSize, direction) - position) / direction;
    }
}
