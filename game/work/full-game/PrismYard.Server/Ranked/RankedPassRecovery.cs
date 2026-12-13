using PrismYard.Server.Pass;

namespace PrismYard.Server;

internal sealed class RankedPassRecovery(RankedService ranked, WebPassService pass, ILogger<RankedPassRecovery> logger) : BackgroundService
{
    protected override async Task ExecuteAsync(CancellationToken stoppingToken)
    {
        using var timer = new PeriodicTimer(TimeSpan.FromSeconds(5));
        do
        {
            try { ranked.RecoverPass(pass.RecordCompletedMatch, stoppingToken); }
            catch (IOException error) { logger.LogWarning(error, "Could not deliver completed ranked matches to Battle Pass."); }
        } while (await timer.WaitForNextTickAsync(stoppingToken));
    }
}
