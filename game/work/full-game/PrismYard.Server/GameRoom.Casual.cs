namespace PrismYard.Server;

internal sealed partial class GameRoom
{
    private void ScoreDeviceDefeat(Player source)
    {
        if (GameMode is ZoneControlMode or RelayMode) return;
        ref var score = ref (source.Team == "cyan" ? ref cyanScore : ref amberScore);
        score++;
        if (GameMode == GunGameMode) AdvanceGunGame(source);
        else if (score == WinningScore) FinishRound();
    }
}
