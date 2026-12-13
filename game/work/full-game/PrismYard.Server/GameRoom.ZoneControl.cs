namespace PrismYard.Server;

internal sealed partial class GameRoom
{
    private const int ZoneWinningScore = 10;
    private readonly ZoneHoldClock zoneHold = new();
    private ZonePresence lastZonePresence;

    private readonly record struct ZonePresence(int Cyan, int Amber)
    {
        public string? Owner => (Cyan > 0, Amber > 0) switch
        {
            (true, false) => "cyan",
            (false, true) => "amber",
            _ => null
        };

        public string Status => Cyan > 0 && Amber > 0 ? "contested" : Owner is null ? "empty" : "controlled";
    }

    private ZonePresence MeasureZone(ZoneDefinition zone)
    {
        var cyan = 0;
        var amber = 0;
        foreach (var player in players)
        {
            // Held seats and spectators have no active Player in this roster.
            if (!zone.Contains(player.X, player.Z)) continue;
            if (player.Team == "cyan") cyan++;
            else if (player.Team == "amber") amber++;
        }
        return new(cyan, amber);
    }

    private void ResetZoneControl(TimeSpan now)
    {
        zoneHold.Reset(now);
        lastZonePresence = default;
        if (GameMode == ZoneControlMode && phase == "playing" && ZoneCatalog.ForWorld(world.Key) is { } zone)
        {
            lastZonePresence = MeasureZone(zone);
            zoneHold.ObserveOwner(lastZonePresence.Owner, now);
        }
    }

    private void AdvanceZoneControl(TimeSpan stepEnd)
    {
        if (GameMode != ZoneControlMode || phase != "playing" || ZoneCatalog.ForWorld(world.Key) is not { } zone) return;

        var previous = lastZonePresence;
        lastZonePresence = MeasureZone(zone);
        var previousOwner = zoneHold.Owner;
        var earned = zoneHold.Advance(lastZonePresence.Owner, stepEnd);
        if (earned > 0)
        {
            if (!CanAwardGameplay()) return;
            ref var score = ref (previousOwner == "cyan" ? ref cyanScore : ref amberScore);
            score = Math.Min(ZoneWinningScore, score + earned);
            if (score == ZoneWinningScore)
            {
                FinishRound();
                return;
            }
        }
        if (earned > 0 || previous != lastZonePresence) BroadcastState();
    }

    private object? SnapshotZoneControl()
    {
        if (GameMode != ZoneControlMode || ZoneCatalog.ForWorld(world.Key) is not { } zone) return null;
        if (phase == "playing")
        {
            // A seat change, respawn or device move can be broadcast between ticks. Latch the
            // new owner then, so a brief interruption cannot carry a partial second forward.
            lastZonePresence = MeasureZone(zone);
            zoneHold.ObserveOwner(lastZonePresence.Owner, lastMove);
        }
        // The round result is frozen, but the active roster can still change on a disconnect.
        var presence = phase == "finished" ? MeasureZone(zone) : lastZonePresence;
        return new
        {
            x = zone.X, z = zone.Z, radius = zone.Radius,
            status = presence.Status, owner = presence.Owner,
            counts = new { cyan = presence.Cyan, amber = presence.Amber }
        };
    }
}
