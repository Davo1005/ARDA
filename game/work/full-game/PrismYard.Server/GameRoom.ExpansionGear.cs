namespace PrismYard.Server;

internal sealed partial class GameRoom
{
    private const double TintRadius = 3;
    private const double AegisRange = 3;
    private static readonly TimeSpan OrbFlight = TimeSpan.FromMilliseconds(600);
    private sealed record ExpansionUse(string Id, int Sequence, TimeSpan Start, TimeSpan Activate,
        double FromX, double FromY, double FromZ, double ToX, double ToY, double ToZ)
    {
        public bool Active { get; set; }
    }

    private Player? GleamOpponent(Player source) => NearbyGearTarget(source, allied: false, range: 2);
    private Player? AegisAlly(Player source) => NearbyGearTarget(source, allied: true, range: AegisRange);

    private string? ExpansionStatus(Player source, TimeSpan now)
    {
        if (phase != "playing") return null;
        var loadout = source.Loadout;
        return DeviceCatalog.Get(loadout.ActiveSlot).ExpansionRuleSlot switch
        {
            15 when !loadout.WeaponCadence.IsReady(now) => "recharging",
            15 => GleamOpponent(source) is null ? "needsOpponent" : "ready",
            16 or 17 when !loadout.IsOrbReady(now) => "recharging",
            16 => "ready",
            17 => AegisAlly(source) is null ? "needsAlly" : "ready",
            _ => null
        };
    }

    private void UseExpansionGear(Player source, TimeSpan now)
    {
        switch (DeviceCatalog.Get(source.Loadout.ActiveSlot).ExpansionRuleSlot)
        {
            case 15:
                var opponent = GleamOpponent(source);
                if (opponent is null || !source.Loadout.WeaponCadence.TryAccept(now)) return;
                timedDevices.RemoveAll(e => e.Source == source && e.Target == opponent && DeviceCatalog.Get(e.Slot).ExpansionRuleSlot == 15);
                StartExpansionEffect(source, opponent, opponent.X, opponent.Y, opponent.Z, now, TimeSpan.Zero, TimeSpan.FromSeconds(2));
                break;
            case 16:
                if (!source.Loadout.TryUseOrb(now)) return;
                var (x, z) = ReachableFloorPoint(source);
                StartExpansionEffect(source, null, x, 0, z, now, OrbFlight, TimeSpan.FromSeconds(4));
                break;
            case 17:
                var ally = AegisAlly(source);
                if (ally is null || !source.Loadout.TryUseOrb(now)) return;
                StartExpansionEffect(source, ally, ally.X, ally.Y + TorsoHeight(ally), ally.Z, now, OrbFlight, TimeSpan.FromSeconds(5));
                break;
        }
        BroadcastState();
    }

    private void StartExpansionEffect(Player source, Player? target, double x, double y, double z, TimeSpan now,
        TimeSpan travel, TimeSpan lifetime)
    {
        var (fromX, fromY, fromZ) = travel == TimeSpan.Zero ? (source.X, source.Y, source.Z) : OrbReleasePoint(source);
        source.Loadout.EmitPulse(source.Yaw);
        var use = new ExpansionUse(Guid.NewGuid().ToString("N"), source.Loadout.PulseSequence, now, now + travel,
            fromX, fromY, fromZ, x, y, z) { Active = travel == TimeSpan.Zero };
        timedDevices.Add(new TimedDevice(source.Loadout.DeviceKey, source, target, source.SpawnSequence, target?.SpawnSequence,
            x, z, use.Activate + lifetime, roundId) { Expansion = use });
    }

    private static (double X, double Y, double Z) OrbReleasePoint(Player source)
    {
        // The renderer's authored right-hand socket is expressed as right, up, forward.
        const double right = 0.295;
        const double forward = 0.12;
        var up = source.Model switch { "wayfinder" => 0.96, "signal" => 0.95, _ => 0.91 };
        var (sin, cos) = Math.SinCos(source.Yaw);
        return (source.X + right * cos + forward * sin, source.Y + up - source.StanceLowering, source.Z - right * sin + forward * cos);
    }

    private static double TorsoHeight(Player player) =>
        (player.Model switch { "wayfinder" => 1.25, "signal" => 1.24, _ => 1.21 }) - player.StanceLowering;

    private static object ExpansionSnapshot(TimedDevice effect, ExpansionUse use, TimeSpan now) => new
    {
        weaponId = effect.WeaponId, deviceKey = effect.WeaponId, slot = effect.Slot, skinId = effect.SkinId,
        sourceId = effect.Source.Id, targetId = effect.Target?.Id,
        x = use.Active ? effect.Target?.X ?? effect.X : effect.X, z = use.Active ? effect.Target?.Z ?? effect.Z : effect.Z,
        size = effect.WeaponId == "tint-orb" ? TintRadius : 0,
        remainingMs = (int)Math.Ceiling((effect.Due - now).TotalMilliseconds),
        effectId = use.Id, pulseSequence = use.Sequence, phase = use.Active ? "active" : "flight",
        startMs = use.Start.TotalMilliseconds, activateMs = use.Activate.TotalMilliseconds,
        endMs = effect.Due.TotalMilliseconds, serverMs = now.TotalMilliseconds,
        fromX = use.FromX, fromY = use.FromY, fromZ = use.FromZ,
        toX = use.ToX, toY = use.ToY, toZ = use.ToZ, shieldPoints = effect.ShieldPoints
    };

    private void ActivateArrivedOrbs(TimeSpan now)
    {
        // Snapshot the arriving uses because one shield may replace a previously active shield.
        foreach (var effect in timedDevices.Where(e => e.Expansion is { Active: false } use && use.Activate <= now &&
            e.Due > now && IsCurrent(e)).ToArray())
        {
            if (effect.WeaponId == "aegis-orb")
            {
                var ally = effect.Target!;
                if (!WithinGearReach(effect.Source, ally, AegisRange))
                {
                    timedDevices.Remove(effect);
                    continue;
                }
                timedDevices.RemoveAll(e => e.WeaponId == "aegis-orb" && e.Target == ally && e.Expansion!.Active);
                effect.ShieldPoints = 15;
            }
            effect.Expansion!.Active = true;
        }
    }

    private Player? NearbyGearTarget(Player source, bool allied, double range)
    {
        Player? closest = null;
        var closestDistance = range;
        foreach (var candidate in players)
        {
            if (candidate == source || (candidate.Team == source.Team) != allied) continue;
            var distance = GearDistance(source, candidate);
            if (distance > closestDistance || !ClearGearPath(source, candidate)) continue;
            if (!allied && !world.PulseReaches(source, candidate)) continue;
            closest = candidate;
            closestDistance = distance;
        }
        return closest;
    }

    private static double GearDistance(Player a, Player b) =>
        double.Hypot(double.Hypot(a.X - b.X, a.Z - b.Z), a.Y - b.Y);

    private bool WithinGearReach(Player source, Player target, double range) =>
        GearDistance(source, target) <= range && ClearGearPath(source, target);

    private bool ClearGearPath(Player source, Player target)
    {
        var dx = target.X - source.X;
        var dz = target.Z - source.Z;
        var steps = (int)Math.Ceiling(double.Hypot(dx, dz) / (Arena.PlayerRadius / 2));
        for (var i = 1; i < steps; i++)
        {
            if (!world.CanOccupy(source.X + dx * i / steps, source.Z + dz * i / steps)) return false;
        }
        return true;
    }

    private int AfterAegis(Player target, int strength)
    {
        var now = clock.Elapsed;
        var shield = timedDevices.Find(e => e.WeaponId == "aegis-orb" && e.Target == target && e.ShieldPoints > 0 && e.Due > now && IsCurrent(e));
        if (shield is null) return strength;
        var absorbed = Math.Min(shield.ShieldPoints, strength);
        shield.ShieldPoints -= absorbed;
        if (shield.ShieldPoints == 0) timedDevices.Remove(shield);
        return strength - absorbed;
    }
}
