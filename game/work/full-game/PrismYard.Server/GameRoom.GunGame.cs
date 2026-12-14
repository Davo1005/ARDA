namespace PrismYard.Server;

internal sealed partial class GameRoom
{
    private const string GunGameMode = "gun-game";
    private static readonly int[] GunGameSlots = [DeviceCatalog.DefaultMatchSlot, 18, 33];
    private string? gunGameWinnerId;

    private void ResetGunGame()
    {
        if (GameMode != GunGameMode) return;
        gunGameWinnerId = null;
        foreach (var player in players) player.Loadout.Equip(GunGameSlots[0]);
    }

    private void AdvanceGunGame(Player source)
    {
        var stage = Array.IndexOf(GunGameSlots, source.Loadout.ActiveSlot);
        if (stage < 0) throw new InvalidOperationException("Scoring a Gun Game defeat requires a progression device.");
        if (stage + 1 < GunGameSlots.Length)
        {
            source.Loadout.Equip(GunGameSlots[stage + 1]);
            return;
        }
        gunGameWinnerId = source.Id;
        FinishRound(source.Team);
    }

    private object? SnapshotGunGame() => GameMode == GunGameMode
        ? new { slots = GunGameSlots, winnerId = gunGameWinnerId }
        : null;
}
