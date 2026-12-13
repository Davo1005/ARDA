using PrismYard.Server.Economy;

namespace PrismYard.Server.Pass;

internal sealed record WebPassState(string SeasonId, string RewardId, string SkinId, int Xp, int XpPerMatch,
    int RequiredXp, int Level, bool CanClaim, bool Claimed, string? ItemId, string? ReceiptId);

internal sealed class WebPassService(EconomyStore store)
{
    private const string SeasonId = "arda-web-s1";
    private const string RewardId = "level-1-ember";
    private const string SkinId = "ember";
    private const string RewardKey = SeasonId + "/" + RewardId;
    private const string ClaimOperation = "pass-claim";
    private const int XpPerMatch = 25;
    private const int RequiredXp = 100;

    public void RecordCompletedMatch(string platform, string matchId, IReadOnlyCollection<string> participantProfileIds)
    {
        if (platform != "web" || participantProfileIds.Count == 0) return;
        ArgumentException.ThrowIfNullOrWhiteSpace(matchId);
        store.Write(state =>
        {
            var participants = participantProfileIds.ToHashSet(StringComparer.Ordinal);
            foreach (var account in state.Accounts.Where(account => participants.Contains(account.Id)))
            {
                var key = AccountSeasonKey(account.Id);
                if (!state.WebPassMatches.TryGetValue(key, out var matches))
                {
                    state.WebPassMatches.Add(key, matches = []);
                }
                matches.Add(matchId);
            }
            return true;
        });
    }

    public WebPassState Read(string profileId) => Progress(store.Read(), profileId);

    public WebPassState Claim(string profileId) => store.Write(state =>
    {
        var progress = Progress(state, profileId);
        if (!progress.CanClaim) return progress;

        var itemId = Guid.NewGuid().ToString("N");
        var receiptId = Guid.NewGuid().ToString("N");
        var receipt = new EconomyReceipt(receiptId, receiptId, profileId, ClaimOperation, RewardKey, DateTimeOffset.UtcNow)
        {
            ItemId = itemId, SkinId = SkinId, Sku = RewardKey, WalletDelta = 0, RealChargeCents = 0
        };
        state.Items.Add(new EconomyItem(itemId, SkinId, profileId, receiptId));
        state.Receipts.Add(receipt);
        return progress with { CanClaim = false, Claimed = true, ItemId = itemId, ReceiptId = receiptId };
    });

    private static string AccountSeasonKey(string profileId) => SeasonId + "/" + profileId;

    private static WebPassState Progress(EconomyState state, string profileId)
    {
        var completedMatches = state.WebPassMatches.GetValueOrDefault(AccountSeasonKey(profileId));
        var xp = checked((completedMatches?.Count ?? 0) * XpPerMatch);
        var receipt = state.Receipts.FirstOrDefault(entry => entry.Account == profileId
            && entry.Operation == ClaimOperation && entry.Sku == RewardKey);
        var unlocked = xp >= RequiredXp;
        return new WebPassState(SeasonId, RewardId, SkinId, xp, XpPerMatch, RequiredXp, unlocked ? 1 : 0,
            unlocked && receipt is null, receipt is not null, receipt?.ItemId, receipt?.ReceiptId);
    }
}
