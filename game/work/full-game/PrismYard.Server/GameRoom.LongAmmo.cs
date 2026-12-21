namespace PrismYard.Server;

internal sealed partial class GameRoom
{
    private void AdvanceReloads(TimeSpan stepEnd)
    {
        foreach (var player in players) player.Loadout.ActiveMagazine?.Advance(stepEnd);
    }

    private bool TryHandleFirearmCommand(Player source, ClientCommand command)
    {
        if (command.Type is not ("reload" or "pulse")) return false;
        var magazine = source.Loadout.ActiveMagazine;
        if (magazine is null) return command.Type == "reload";
        if (phase != "playing") return true;

        if (command.Type == "reload")
        {
            if (magazine.StartReload(lastMove)) BroadcastState();
            return true;
        }
        var outcome = magazine.TryUse(lastMove, source.Loadout.WeaponCadence);
        if (outcome == MagazineUse.Accepted) ApplyPulse(source);
        else if (outcome == MagazineUse.Empty)
        {
            magazine.StartReload(lastMove);
            BroadcastState();
        }
        return true;
    }
}

internal enum MagazineUse { Blocked, Empty, Accepted }

internal sealed class WeaponMagazine(FirearmProfile profile)
{
    private readonly TimeSpan interval = TimeSpan.FromMilliseconds(profile.CadenceMs);
    private readonly TimeSpan reloadDuration = TimeSpan.FromMilliseconds(profile.ReloadMs);
    private TimeSpan? lastShot;
    internal int BurstLength { get; private set; }
    internal int Capacity => profile.Capacity;
    private TimeSpan? reloadDue;

    internal int Loaded { get; private set; } = profile.Capacity;
    internal int Reserve { get; private set; } = profile.Capacity * 2;
    internal bool Reloading => reloadDue.HasValue;
    internal int EmptySequence { get; private set; }
    internal int ReloadStartedSequence { get; private set; }
    internal int ReloadCompletedSequence { get; private set; }

    internal MagazineUse TryUse(TimeSpan now, WeaponPulseCadence cadence)
    {
        if (Reloading) return MagazineUse.Blocked;
        if (Loaded == 0)
        {
            if (Reserve == 0 && !cadence.TryAccept(now, interval)) return MagazineUse.Blocked;
            EmptySequence++;
            return MagazineUse.Empty;
        }
        if (!cadence.TryAccept(now, interval)) return MagazineUse.Blocked;
        BurstLength = lastShot is { } prior && now - prior <= interval * 1.6 ? BurstLength + 1 : 1;
        lastShot = now;
        Loaded--;
        return MagazineUse.Accepted;
    }

    internal bool StartReload(TimeSpan now)
    {
        if (Reloading || Loaded == Capacity || Reserve == 0) return false;
        reloadDue = now + reloadDuration;
        ReloadStartedSequence++;
        return true;
    }

    internal void CancelReload() => reloadDue = null;

    internal void Advance(TimeSpan now)
    {
        if (reloadDue is not { } due || now < due) return;
        var transferred = Math.Min(Capacity - Loaded, Reserve);
        Loaded += transferred;
        Reserve -= transferred;
        reloadDue = null;
        lastShot = null;
        BurstLength = 0;
        ReloadCompletedSequence++;
    }

    internal object Snapshot(TimeSpan now, bool playing, Player shooter)
    {
        var remaining = playing && reloadDue is { } due ? Math.Max(0, (due - now).TotalMilliseconds) : 0;
        return new
        {
            capacity = Capacity, loaded = Loaded, reserve = Reserve, reloading = playing && Reloading,
            automatic = profile.Automatic, cadenceMs = profile.CadenceMs, accuracy = FirearmProfile.Accuracy(shooter),
            reloadDurationMs = profile.ReloadMs, reloadRemainingMs = (int)Math.Ceiling(remaining),
            emptySequence = EmptySequence, reloadStartedSequence = ReloadStartedSequence, reloadCompletedSequence = ReloadCompletedSequence
        };
    }
}
