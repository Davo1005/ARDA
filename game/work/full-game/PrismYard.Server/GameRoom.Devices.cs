namespace PrismYard.Server;

internal sealed partial class GameRoom
{
    private static readonly TimeSpan EchoDuration = TimeSpan.FromSeconds(2);
    private readonly Dictionary<(Player Source, Player Target), EchoMark> echoMarks = new();
    private sealed record EchoMark(TimeSpan Expires, int SourceSpawn, int TargetSpawn);

    private sealed record TimedDevice(string WeaponId, Player Source, Player? Target, int SourceSpawn, int? TargetSpawn,
        double X, double Z, TimeSpan Due, string Round)
    {
        public int Slot { get; } = Source.Loadout.ActiveSlot;
        public string SkinId { get; } = Source.ActiveSkinId;
        public int ShieldPoints { get; set; }
        public int PulseSequence { get; } = Source.Loadout.PulseSequence;
        public ExpansionUse? Expansion { get; init; }
    }
    private readonly List<TimedDevice> timedDevices = [];
    private const double MosaicSize = 1.5;

    private void ClearEchoMarks()
    {
        echoMarks.Clear();
        timedDevices.Clear();
    }

    private void CancelDeviceEffects(Player player)
    {
        timedDevices.RemoveAll(effect => effect.Source == player || effect.Target == player);
        foreach (var pair in echoMarks.Keys.Where(pair => pair.Source == player || pair.Target == player).ToArray())
            echoMarks.Remove(pair);
    }

    private object[] GetEchoMarks()
    {
        var now = clock.Elapsed;
        PruneEchoMarks(now);
        return echoMarks.Select(pair => new
        {
            sourceId = pair.Key.Source.Id,
            targetId = pair.Key.Target.Id,
            remainingMs = (int)Math.Ceiling((pair.Value.Expires - now).TotalMilliseconds)
        }).ToArray();
    }

    private void PruneEchoMarks(TimeSpan now)
    {
        if (phase != "playing")
        {
            echoMarks.Clear();
            return;
        }
        if (echoMarks.Count == 0) return;
        foreach (var (pair, mark) in echoMarks.ToArray())
        {
            if (mark.Expires <= now || pair.Source.SpawnSequence != mark.SourceSpawn
                || pair.Target.SpawnSequence != mark.TargetSpawn || !players.Contains(pair.Source) || !players.Contains(pair.Target))
            {
                echoMarks.Remove(pair);
            }
        }
    }
    private bool TryApplyDeviceCommand(Player source, ClientCommand command)
    {
        if (TryHandleFirearmCommand(source, command)) return true;
        if (command.Type == "equip")
        {
            if (command.Slot is int slot && DeviceCatalog.IsMatchSlot(slot))
            {
                source.Loadout.Equip(slot);
                BroadcastState();
            }
            return true;
        }
        if (command.Type != "pulse")
        {
            return false;
        }
        if (phase != "playing" || !DeviceCatalog.Get(source.Loadout.ActiveSlot).CanUse)
        {
            return true;
        }
        if (DeviceCatalog.Get(source.Loadout.ActiveSlot).ExpansionRuleSlot.HasValue)
        {
            UseExpansionGear(source, clock.Elapsed);
            return true;
        }
        if (DeviceCatalog.Get(source.Loadout.ActiveSlot).IsWeapon && !source.Loadout.WeaponCadence.TryAccept(clock.Elapsed))
        {
            return true;
        }
        if (source.Loadout.DeviceKey == "echo-prism")
        {
            ApplyEchoPrism(source);
            return true;
        }
        if (DeviceCatalog.Get(source.Loadout.ActiveSlot).DirectPulseStrength > 0)
        {
            ApplyPulse(source);
            return true;
        }
        if (DeviceCatalog.Get(source.Loadout.ActiveSlot).IsWeapon)
        {
            ApplyCatalogWeapon(source);
            return true;
        }
        if (source.Loadout.TryUseUtility(source.Yaw))
        {
            ApplyUtility(source);
            BroadcastState();
        }
        return true;
    }

    private void ApplyEchoPrism(Player source)
    {
        source.Loadout.EmitPulse(source.Yaw);
        var now = clock.Elapsed;
        PruneEchoMarks(now);
        var target = FindDeviceTarget(source, ally: false);
        if (target is not null)
        {
            var pair = (source, target);
            if (echoMarks.Remove(pair))
            {
                ResolveDeviceHit(source, target, 20, "consume");
                return;
            }
            echoMarks[pair] = new EchoMark(now + EchoDuration, source.SpawnSequence, target.SpawnSequence);
            RecordImpact(source, target, source.Loadout.DeviceKey, source.Loadout.PulseSequence, "mark");
        }
        BroadcastState();
    }

    private void ResolveDeviceHit(Player source, Player? target, int strength, string? outcome)
    {
        ApplyDeviceDamage(source, target, strength, outcome);
        if (phase == "playing") BroadcastState();
    }

    private void ApplyDeviceDamage(Player source, Player? target, int strength, string? outcome, TimedDevice? effect = null)
    {
        if (target is null) return;
        var armor = target.Loadout.Armor;
        var hp = target.Loadout.Hp;
        var remaining = AfterAegis(target, strength);
        var defeated = target.Loadout.AbsorbPulse(remaining);
        if (outcome is not null)
            RecordImpact(source, target, effect?.WeaponId ?? source.Loadout.DeviceKey,
                effect?.PulseSequence ?? source.Loadout.PulseSequence, outcome,
                strength - remaining, armor - target.Loadout.Armor, hp - target.Loadout.Hp, effect);
        if (defeated)
        {
            if (!CanAwardGameplay()) return;
            source.Loadout.AwardDefeat();
            var defeatedSlot = target.Loadout.ActiveSlot;
            target.RespawnAt(world, (long)clock.Elapsed.TotalMilliseconds);
            if (GameMode == GunGameMode) target.Loadout.Equip(defeatedSlot);
            ScoreDeviceDefeat(source);
        }
    }

    private void ApplyCatalogWeapon(Player source)
    {
        source.Loadout.EmitPulse(source.Yaw);
        var target = FindDeviceTarget(source, ally: false);
        switch (source.Loadout.DeviceKey)
        {
            case "chime-loom":
                var strength = source.Loadout.NextChimeStrength();
                ApplyDeviceDamage(source, target, strength, $"beat-{source.Loadout.ChimeBeat}");
                break;
            case "mosaic-halo":
                var (x, z) = target is null ? ReachableFloorPoint(source) : (target.X, target.Z);
                ScheduleDevice(source, null, x, z, TimeSpan.FromSeconds(1));
                break;
            case "lunar-shuttle" when target is not null:
                ScheduleDevice(source, target, target.X, target.Z, TimeSpan.FromMilliseconds(500));
                ApplyDeviceDamage(source, target, 8, "first");
                break;
            case "chorus-knot" when target is not null:
                var secondary = players.Where(p => p != target && p.Team != source.Team)
                    .Select(p => (Player: p, Distance: double.Hypot(p.X - target.X, p.Z - target.Z)))
                    .Where(p => p.Distance <= 2).OrderBy(p => p.Distance).Select(p => p.Player).FirstOrDefault();
                ApplyDeviceDamage(source, target, 12, "primary");
                if (phase == "playing") ApplyDeviceDamage(source, secondary, 8, "secondary");
                break;
            case "lantern-fold" when target is not null:
                var moving = target.IsMoving;
                ApplyDeviceDamage(source, target, source.Loadout.RecordLanternHit(moving), moving ? "moving" : "still");
                break;
        }
        if (phase == "playing") BroadcastState();
    }

    private (double X, double Z) ReachableFloorPoint(Player source)
    {
        var (dx, dz) = Math.SinCos(source.Yaw);
        var point = (X: source.X, Z: source.Z);
        for (var distance = 0.25; distance <= 3; distance += 0.25)
        {
            var next = (X: source.X + dx * distance, Z: source.Z + dz * distance);
            if (!world.CanOccupy(next.X, next.Z)) break;
            point = next;
        }
        return point;
    }

    private void ScheduleDevice(Player source, Player? target, double x, double z, TimeSpan delay) =>
        timedDevices.Add(new(source.Loadout.DeviceKey, source, target, source.SpawnSequence, target?.SpawnSequence,
            x, z, clock.Elapsed + delay, roundId));

    private bool IsCurrent(TimedDevice effect) => phase == "playing" && effect.Round == roundId &&
        players.Contains(effect.Source) && effect.Source.SpawnSequence == effect.SourceSpawn &&
        (effect.Target is null || (players.Contains(effect.Target) && effect.Target.SpawnSequence == effect.TargetSpawn));

    private object[] SnapshotTimedDevices()
    {
        var now = clock.Elapsed;
        return timedDevices.Where(effect => IsCurrent(effect) && effect.Due > now).Select(effect =>
            effect.Expansion is { } use ? ExpansionSnapshot(effect, use, now) : new
        {
            weaponId = effect.WeaponId, sourceId = effect.Source.Id, targetId = effect.Target?.Id,
            x = effect.Target?.X ?? effect.X, z = effect.Target?.Z ?? effect.Z,
            size = effect.WeaponId == "mosaic-halo" ? MosaicSize : 0,
            remainingMs = (int)Math.Ceiling((effect.Due - now).TotalMilliseconds)
        }).ToArray();
    }

    private void AdvanceTimedDevices(TimeSpan now)
    {
        if (timedDevices.Count == 0) return;
        ActivateArrivedOrbs(now);
        foreach (var effect in timedDevices.OrderBy(effect => effect.Due).ToArray())
        {
            if (!IsCurrent(effect))
            {
                timedDevices.Remove(effect);
                continue;
            }
            if (effect.Due > now) continue;
            timedDevices.Remove(effect);
            if (effect.WeaponId == "lunar-shuttle" && effect.Target is not null)
            {
                ApplyDeviceDamage(effect.Source, effect.Target, 8, "second", effect);
                continue;
            }
            if (effect.WeaponId != "mosaic-halo") continue;
            foreach (var rival in players.Where(p => p.Team != effect.Source.Team &&
                Math.Abs(p.X - effect.X) <= MosaicSize / 2 && Math.Abs(p.Z - effect.Z) <= MosaicSize / 2))
            {
                ApplyDeviceDamage(effect.Source, rival, 15, "tile", effect);
                if (phase != "playing") break;
            }
        }
    }

    private void ApplyUtility(Player source)
    {
        switch (source.Loadout.ActiveSlot)
        {
            case 3:
                (FindDeviceTarget(source, ally: true) ?? source).Loadout.RestoreArmor(25);
                break;
            case 4:
                (FindDeviceTarget(source, ally: true) ?? source).Loadout.RestoreHealth(30);
                break;
            case 5:
                source.MoveByDevice(source.Yaw, 1.5, world);
                break;
            case 6:
                FindDeviceTarget(source, ally: false)?.MoveByDevice(source.Yaw, 1.25, world);
                break;
            case 7:
                source.Loadout.SetMoveScale(1.5);
                break;
            case 8:
                FindDeviceTarget(source, ally: false)?.Loadout.SetMoveScale(0.5);
                break;
        }
    }

    private Player? FindDeviceTarget(Player source, bool ally, double? shotYaw = null)
    {
        var yaw = shotYaw ?? source.Yaw;
        var (directionX, directionZ) = Math.SinCos(yaw);
        return players.Where(player => player != source && (player.Team == source.Team) == ally && world.PulseReaches(source, player, yaw))
            .MinBy(player => (player.X - source.X) * directionX + (player.Z - source.Z) * directionZ);
    }
}
