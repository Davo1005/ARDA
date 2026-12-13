namespace PrismYard.Server;

internal sealed partial class GameRoom
{
    private const int MaxRecentImpacts = 64;
    private readonly Queue<(TimeSpan Applied, object Wire)> recentImpacts = new();
    private long impactSequence;

    private void RecordImpact(Player source, Player target, string deviceKey, int pulseSequence,
        string outcome, int shieldLost = 0, int armorLost = 0, int hpLost = 0, TimedDevice? effect = null)
    {
        var sequence = ++impactSequence;
        if (recentImpacts.Count == MaxRecentImpacts) recentImpacts.Dequeue();
        recentImpacts.Enqueue((clock.Elapsed, new
        {
            id = $"{roundId}:{sequence}", sequence,
            sourceId = source.Id, sourceSpawnSequence = source.SpawnSequence, deviceKey, pulseSequence,
            slot = effect?.Slot ?? source.Loadout.ActiveSlot, skinId = effect?.SkinId ?? source.ActiveSkinId,
            targetId = target.Id, targetSpawnSequence = target.SpawnSequence, outcome,
            x = target.X, y = target.Y + TorsoHeight(target.Model), z = target.Z,
            shieldLost, armorLost, hpLost
        }));
    }

    private object[] RecentDeviceImpacts()
    {
        var earliest = clock.Elapsed - TimeSpan.FromSeconds(2);
        while (recentImpacts.TryPeek(out var impact) && impact.Applied < earliest) recentImpacts.Dequeue();
        return recentImpacts.Select(impact => impact.Wire).ToArray();
    }

    private void ResetDeviceImpacts()
    {
        recentImpacts.Clear();
        impactSequence = 0;
    }
}
