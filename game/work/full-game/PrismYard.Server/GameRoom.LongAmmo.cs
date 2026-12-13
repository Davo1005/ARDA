namespace PrismYard.Server;

internal sealed partial class GameRoom
{
    private readonly Dictionary<Player, LongEmitterCell> longCells = [];

    private void ResetLongAmmoRound() => longCells.Clear();

    private LongEmitterCell LongCellFor(Player player)
    {
        if (!longCells.TryGetValue(player, out var cell))
            longCells.Add(player, cell = new LongEmitterCell());
        return cell;
    }

    private void AdvanceLongReloads(TimeSpan stepEnd)
    {
        foreach (var (player, cell) in longCells)
        {
            if (cell.Reloading && (!players.Contains(player) || player.Loadout.ActiveSlot != 1 ||
                player.SpawnSequence != cell.ReloadSpawn))
                cell.CancelReload();
            else
                cell.Advance(stepEnd);
        }
    }

    private object SnapshotLongAmmo(Player player, TimeSpan roomElapsed) =>
        LongCellFor(player).Snapshot(roomElapsed, phase == "playing");

    private bool TryHandleLongAmmoCommand(Player source, ClientCommand command)
    {
        if (command.Type == "equip" && command.Slot is int slot && slot != 1 && DeviceCatalog.Supports(slot))
        {
            if (longCells.TryGetValue(source, out var previous)) previous.CancelReload();
            return false;
        }
        if (command.Type != "reload" && (command.Type != "pulse" || source.Loadout.ActiveSlot != 1))
            return false;
        if (phase != "playing" || source.Loadout.ActiveSlot != 1) return true;

        var cell = LongCellFor(source);
        if (command.Type == "reload")
        {
            if (cell.StartReload(lastMove, source.SpawnSequence)) BroadcastState();
            return true;
        }
        var outcome = cell.TryUse(lastMove, source.Loadout.WeaponCadence);
        if (outcome == LongCellUse.Accepted) ApplyPulse(source);
        else if (outcome == LongCellUse.Empty)
        {
            cell.StartReload(lastMove, source.SpawnSequence);
            BroadcastState();
        }
        return true;
    }
}

internal enum LongCellUse { Blocked, Empty, Accepted }

internal sealed class LongEmitterCell
{
    internal const int Capacity = 12;
    internal const int InitialReserve = 24;
    internal static readonly TimeSpan ReloadDuration = TimeSpan.FromMilliseconds(1200);
    private TimeSpan? reloadDue;

    internal int Loaded { get; private set; } = Capacity;
    internal int Reserve { get; private set; } = InitialReserve;
    internal bool Reloading => reloadDue.HasValue;
    internal int ReloadSpawn { get; private set; }
    internal int EmptySequence { get; private set; }
    internal int ReloadStartedSequence { get; private set; }
    internal int ReloadCompletedSequence { get; private set; }

    internal LongCellUse TryUse(TimeSpan now, WeaponPulseCadence cadence)
    {
        if (Reloading) return LongCellUse.Blocked;
        if (Loaded == 0)
        {
            if (Reserve == 0 && !cadence.IsReady(now)) return LongCellUse.Blocked;
            EmptySequence++;
            return LongCellUse.Empty;
        }
        if (!cadence.TryAccept(now)) return LongCellUse.Blocked;
        Loaded--;
        return LongCellUse.Accepted;
    }

    internal bool StartReload(TimeSpan now, int spawnSequence)
    {
        if (Reloading || Loaded == Capacity || Reserve == 0) return false;
        ReloadSpawn = spawnSequence;
        reloadDue = now + ReloadDuration;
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
        ReloadCompletedSequence++;
    }

    internal object Snapshot(TimeSpan now, bool playing)
    {
        var remaining = playing && reloadDue is { } due ? Math.Max(0, (due - now).TotalMilliseconds) : 0;
        return new
        {
            capacity = Capacity, loaded = Loaded, reserve = Reserve, reloading = playing && Reloading,
            reloadDurationMs = (int)ReloadDuration.TotalMilliseconds, reloadRemainingMs = (int)Math.Ceiling(remaining),
            emptySequence = EmptySequence, reloadStartedSequence = ReloadStartedSequence, reloadCompletedSequence = ReloadCompletedSequence
        };
    }
}
