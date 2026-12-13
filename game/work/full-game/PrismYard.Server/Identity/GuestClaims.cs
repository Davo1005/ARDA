using PrismYard.Server.Economy;

namespace PrismYard.Server.Identity;

internal sealed record GuestDecision(string? Choice, string? RequestId);

internal static class GuestClaims
{
    public static IResult Preview(HttpContext context, IPlayerIdentity identity, LocalProfiles profiles,
        IdentityStore store, EconomyService service)
    {
        if (identity.AuthenticatedProfileId(context) is not { } id) return Results.Unauthorized();
        var user = store.Read(ledger => ledger.Users.Single(u => u.ProfileId == id));
        var guest = profiles.FindGuest(context.Request);
        var proven = guest is not null && guest == user.RegistrationGuest;
        var economy = service.Read();
        return Results.Ok(new
        {
            targetEmail = user.Email, target = Wallet(economy, id), canTransfer = proven && user.GuestClaim is null,
            guest = proven ? Wallet(economy, guest!) : null, receipt = user.GuestClaim
        });
    }

    private static object Wallet(EconomyState economy, string id)
    {
        var account = economy.Accounts.Single(a => a.Id == id);
        return new { profileId = id, account.Balance, items = economy.Items.Where(i => i.Owner == id).Select(i => new { i.Id, i.SkinId }) };
    }

    public static IResult Choose(HttpContext context, GuestDecision request, IPlayerIdentity identity, LocalProfiles profiles,
        IdentityStore store, RoomDirectory rooms)
    {
        if (identity.AuthenticatedProfileId(context) is not { } id) return Results.Unauthorized();
        if (request.Choice is not ("transfer-once" or "keep-separate") || string.IsNullOrWhiteSpace(request.RequestId) || request.RequestId.Length > 128)
            return Results.BadRequest(new { error = "Choose transfer-once or keep-separate and supply a requestId." });
        var guest = profiles.FindGuest(context.Request);
        GuestClaimReceipt? receipt = null;
        var status = 409;
        var changed = store.Claim((ledger, economy) =>
        {
            var user = ledger.Users.Single(u => u.ProfileId == id);
            if (user.GuestClaim is { } previous)
            {
                if (previous.Choice == request.Choice && previous.RequestId == request.RequestId) receipt = previous;
                return false;
            }
            if (guest is null || user.RegistrationGuest != guest)
            {
                status = 403;
                return false;
            }
            if (request.Choice == "transfer-once")
            {
                if (ledger.Users.Any(u => u.RegistrationGuest == guest && u.GuestClaim?.Choice == "transfer-once")) return false;
                if (!Transfer(economy, guest, id)) return false;
            }
            receipt = new GuestClaimReceipt(Guid.NewGuid().ToString("N"), request.RequestId, request.Choice, id);
            user.GuestClaim = receipt;
            return true;
        });
        if (changed && request.Choice == "transfer-once") rooms.RefreshEquippedSkins();
        return receipt is null ? Results.Json(new { error = "The guest decision could not be applied." }, statusCode: status) : Results.Ok(receipt);
    }

    private static bool Transfer(EconomyState economy, string guest, string id)
    {
        var source = economy.Accounts.Single(a => a.Id == guest);
        var target = economy.Accounts.Single(a => a.Id == id);
        if ((long)source.Balance + target.Balance > int.MaxValue) return false;
        var keys = economy.Receipts.Where(r => r.Account == id).Select(r => r.RequestId).ToHashSet();
        if (economy.Receipts.Any(r => r.Account == guest && keys.Contains(r.RequestId))) return false;
        target.Balance += source.Balance;
        source.Balance = 0;
        target.EquippedItemId ??= source.EquippedItemId;
        source.EquippedItemId = null;
        if (source.EquippedItemIdsBySlot is { } slots)
        {
            target.EquippedItemIdsBySlot ??= [];
            foreach (var (slot, item) in slots) target.EquippedItemIdsBySlot.TryAdd(slot, item);
            source.EquippedItemIdsBySlot = null;
        }
        foreach (var item in economy.Items.Where(i => i.Owner == guest)) item.Owner = id;
        for (var i = 0; i < economy.CheckoutOrders.Count; i++)
            if (economy.CheckoutOrders[i].Account == guest) economy.CheckoutOrders[i] = economy.CheckoutOrders[i] with { Account = id };
        for (var i = 0; i < economy.Listings.Count; i++)
            if (economy.Listings[i].Seller == guest) economy.Listings[i] = economy.Listings[i] with { Seller = id };
        for (var i = 0; i < economy.Receipts.Count; i++)
        {
            var receipt = economy.Receipts[i];
            if (receipt.Account == guest || receipt.Seller == guest)
                economy.Receipts[i] = receipt with { Account = receipt.Account == guest ? id : receipt.Account, Seller = receipt.Seller == guest ? id : receipt.Seller };
        }
        return true;
    }
}
