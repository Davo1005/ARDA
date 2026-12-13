using PrismYard.Server.Economy;

namespace PrismYard.Server.Payments;

internal sealed record CheckoutOrder(string OrderId, string RequestId, string Account, string Sku, int Units,
    int UsdCents, string PricingVersion, string Provider, DateTimeOffset CreatedAtUtc)
{
    public string Status { get; set; } = "pending";
    public int RealChargeCents => 0;
}

internal sealed class CheckoutService(EconomyStore store)
{
    public CheckoutOrder Open(string profileId, CheckoutRequest request)
    {
        if (string.IsNullOrWhiteSpace(request.RequestId) || request.RequestId.Length > 128)
        {
            throw new EconomyRuleException(400, "Opening checkout requires a requestId of 1 to 128 characters.");
        }
        return store.Write(state =>
        {
            var existing = state.CheckoutOrders.FirstOrDefault(o => o.Account == profileId && o.RequestId == request.RequestId);
            if (existing is not null)
            {
                if (existing.Sku != request.Sku || existing.Units != request.Units || existing.UsdCents != request.UsdCents
                    || existing.PricingVersion != request.PricingVersion)
                {
                    throw new EconomyRuleException(409, "This checkout requestId already identifies different terms.");
                }
                return existing;
            }
            CheckoutPricing.RequireCurrent(request.Sku, request.Units, request.UsdCents, request.PricingVersion);
            RequireAccount(state, profileId);
            if (state.Receipts.Any(r => r.Account == profileId && r.RequestId == request.RequestId))
            {
                throw new EconomyRuleException(409, "This requestId already identifies an economy receipt.");
            }
            var order = new CheckoutOrder(Guid.NewGuid().ToString("N"), request.RequestId, profileId, request.Sku!,
                request.Units!.Value, request.UsdCents!.Value, request.PricingVersion!, CheckoutPricing.Provider, DateTimeOffset.UtcNow);
            state.CheckoutOrders.Add(order);
            return order;
        });
    }

    public object Cancel(string profileId, string orderId) => store.Write<object>(state =>
    {
        var order = FindOrder(state, profileId, orderId);
        if (order.Status is not ("pending" or "cancelled"))
        {
            throw new EconomyRuleException(409, "Only a pending checkout can be cancelled.");
        }
        var prior = state.Receipts.FirstOrDefault(r => r.OrderId == order.OrderId && r.Status == "cancelled");
        if (prior is not null)
        {
            return prior;
        }
        order.Status = "cancelled";
        if (order.Sku != "support-usd-test")
        {
            return order;
        }
        RequireUnusedRequest(state, order);
        return Record(state, order, null);
    });

    public EconomyReceipt Confirm(string profileId, string orderId) => store.Write(state =>
    {
        var order = FindOrder(state, profileId, orderId);
        var capture = Capture(state, order);
        if (capture is not null)
        {
            return capture;
        }
        if (order.Status != "pending")
        {
            throw new EconomyRuleException(409, "Confirming checkout requires a pending order.");
        }
        CheckoutPricing.RequireCurrent(order.Sku, order.Units, order.UsdCents, order.PricingVersion);
        RequireUnusedRequest(state, order);
        var account = RequireAccount(state, profileId);
        account.Balance = checked(account.Balance + order.Units);
        order.Status = "succeeded";
        return Record(state, order, null);
    });

    public EconomyReceipt Refund(string profileId, string orderId) => store.Write(state =>
    {
        var order = FindOrder(state, profileId, orderId);
        var capture = Capture(state, order) ?? throw new EconomyRuleException(409, "Refunding checkout requires a successful payment.");
        var previous = state.Receipts.FirstOrDefault(r => r.ReferenceReceiptId == capture.ReceiptId);
        if (previous is not null)
        {
            return previous;
        }
        var account = RequireAccount(state, profileId);
        if (account.Balance < order.Units)
        {
            throw new EconomyRuleException(409, "Refunding this top-up requires its original credit amount in the wallet.");
        }
        account.Balance -= order.Units;
        order.Status = "refunded";
        return Record(state, order, capture);
    });

    private static EconomyReceipt Record(EconomyState state, CheckoutOrder order, EconomyReceipt? original)
    {
        var refund = original is not null;
        var operation = refund ? "checkout-refund" : order.Units > 0 ? "wallet-topup" : "direct-support";
        var receipt = new EconomyReceipt(Guid.NewGuid().ToString("N"), refund ? $"refund-{order.OrderId}" : order.RequestId,
            order.Account, operation, order.OrderId, DateTimeOffset.UtcNow)
        {
            OrderId = order.OrderId, Sku = order.Sku, Units = order.Units, UsdCents = order.UsdCents,
            PricingVersion = order.PricingVersion, Provider = order.Provider, Status = order.Status,
            WalletDelta = refund ? -order.Units : order.Units,
            SettledCents = order.Status == "cancelled" ? 0 : refund ? -order.UsdCents : order.UsdCents,
            RealChargeCents = 0, ReferenceReceiptId = original?.ReceiptId
        };
        state.Receipts.Add(receipt);
        return receipt;
    }

    private static CheckoutOrder FindOrder(EconomyState state, string profileId, string orderId) =>
        state.CheckoutOrders.FirstOrDefault(o => o.OrderId == orderId && o.Account == profileId)
            ?? throw new EconomyRuleException(404, "Checkout order was not found for this profile.");

    private static EconomyAccount RequireAccount(EconomyState state, string profileId) =>
        state.Accounts.FirstOrDefault(a => a.Id == profileId) ?? throw new EconomyRuleException(401, "Checkout requires a current profile.");

    private static EconomyReceipt? Capture(EconomyState state, CheckoutOrder order) =>
        state.Receipts.FirstOrDefault(r => r.OrderId == order.OrderId && r.Status == "succeeded");

    private static void RequireUnusedRequest(EconomyState state, CheckoutOrder order)
    {
        if (state.Receipts.Any(r => r.Account == order.Account && r.RequestId == order.RequestId))
        {
            throw new EconomyRuleException(409, "This requestId already identifies another economy receipt.");
        }
    }
}
