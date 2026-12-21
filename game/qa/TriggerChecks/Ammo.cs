using PrismYard.Server;

internal static partial class Program
{
    private static int Cadence(int slot) => DeviceCatalog.IsKnife(slot)
        ? 300 : FirearmProfile.For(slot).CadenceMs;

    private static void Cooldowns(WorldDefinition close)
    {
        foreach (var from in Slots)
        foreach (var to in Slots)
        {
            currentSlot = from;
            var d = new Duel(close, from);
            var label = $"swap {from} -> {to}";
            d.Fire();
            Require(d.Gear.PulseSequence == 1, $"{label} first use");
            d.Target.Loadout.RestoreOnSpawn();
            d.Equip(to);
            var loaded = d.Gear.ActiveMagazine?.Loaded;
            d.Fire(Cadence(from) - 1);
            Require(d.Gear.PulseSequence == 1 && d.Gear.ActiveMagazine?.Loaded == loaded &&
                d.Loss == 0 && !d.State.GetProperty("weaponReady").GetBoolean(), $"{label} early");
            d.Fire(1);
            Require(d.Gear.PulseSequence == 2 && d.Gear.ActiveSlot == to &&
                d.Gear.ActiveMagazine?.Loaded == loaded - 1, $"{label} due");
        }
    }

    private static void Ammo(WorldDefinition open, int slot, FirearmProfile profile)
    {
        var d = new Duel(open, slot);
        var mag = d.Mag;
        int size = profile.Capacity, period = profile.CadenceMs, reload = profile.ReloadMs;
        int total = 3 * size;
        d.Source.SetInput(0, 0, Math.PI); // A miss also spends ammunition.
        var info = d.State.GetProperty("longAmmo");
        Require(info.GetProperty("capacity").GetInt32() == size &&
            info.GetProperty("reloadDurationMs").GetInt32() == reload &&
            info.GetProperty("cadenceMs").GetInt32() == period &&
            info.GetProperty("automatic").GetBoolean() == profile.Automatic &&
            mag.Loaded == size && mag.Reserve == size * 2, "profile snapshot");
        d.Reload();
        Require(!mag.Reloading, "reload on full");
        d.Fire();
        d.Reload();
        d.Equip(slot);
        d.Equip(0);
        d.Equip(39);
        Require(d.Gear.ActiveSlot == slot && mag.Reloading, "no-op switches");
        d.Fire(reload - 1);
        Require(d.Gear.PulseSequence == 1 && mag.Reloading && mag.Loaded == size - 1 &&
            d.State.GetProperty("longAmmo").GetProperty("reloadRemainingMs").GetInt32() == 1, "in-flight reload");
        d.Equip(35);
        Require(!mag.Reloading && d.Gear.ActiveMagazine is null, "knife interrupts");
        int other = slot == 18 ? 19 : 18;
        d.Equip(other);
        Require(d.Mag != mag && d.Mag.Loaded == FirearmProfile.For(other).Capacity, "independent magazines");
        d.Tick(1);
        d.Equip(slot);
        Require(d.Mag == mag && mag.Loaded == size - 1 && mag.Reserve == size * 2 &&
            mag.ReloadCompletedSequence == 0, "interrupted transfer");
        d.Reload();
        d.Tick(reload - 1);
        d.Reload();
        d.Tick(1);
        Require(mag.Loaded == size && mag.Reserve == size * 2 - 1 &&
            mag.ReloadStartedSequence == 2 && mag.ReloadCompletedSequence == 1 && mag.BurstLength == 0,
            "partial reload deadline");
        while (d.Gear.PulseSequence < total)
        {
            var count = d.Gear.PulseSequence;
            d.Fire(period);
            Require(d.Gear.PulseSequence == count + 1 && d.Loss == 0 && mag.Loaded + mag.Reserve == total - count - 1,
                $"shot budget at {count + 1}");
            if (mag.Loaded != 0 || mag.Reserve == 0) continue;
            int left = mag.Reserve, empty = mag.EmptySequence;
            d.Fire(period);
            Require(mag.EmptySequence == empty + 1 && mag.Reloading, "empty click starts reload");
            d.Fire(reload - 1);
            Require(mag.Loaded == 0 && mag.Reserve == left && mag.EmptySequence == empty + 1 &&
                mag.Reloading && d.Gear.PulseSequence == count + 1, "duplicate empty request");
            d.Tick(1);
            Require(!mag.Reloading && mag.Loaded == Math.Min(size, left) &&
                mag.Reserve == Math.Max(0, left - size), "reserve transfer");
        }
        d.Fire(period - 1);
        Require(mag.EmptySequence == 2, "empty cooldown");
        d.Fire(1);
        d.Reload();
        Require(mag.EmptySequence == 3 && d.Gear.PulseSequence == total && mag.Loaded == 0 &&
            mag.Reserve == 0 && !mag.Reloading && mag.ReloadCompletedSequence == 3, "dry fire");
        d.Fire();
        Require(mag.EmptySequence == 3, "dry click rate limit");
        d.Equip(other);
        d.Fire(period - 1);
        Require(d.Gear.PulseSequence == total, "dry cooldown after swap");
        d.Fire(1);
        Require(d.Gear.PulseSequence == total + 1, "dry cooldown release");
        d.Source.Respawn(open);
        d.Equip(slot);
        Require(d.Mag != mag && d.Mag.Loaded == size && d.Mag.Reserve == size * 2 &&
            d.Mag.EmptySequence == 0 && !d.Mag.Reloading, "fresh ammunition on spawn");
    }
}
