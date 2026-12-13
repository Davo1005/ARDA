using PrismYard.Server.Payments;

using System.Text.Json.Serialization;

namespace PrismYard.Server.Economy;

internal sealed class EconomyState
{
    public List<EconomyAccount> Accounts { get; init; } = [];
    public List<EconomyItem> Items { get; init; } = [];
    public List<EconomyListing> Listings { get; init; } = [];
    public List<EconomyReceipt> Receipts { get; init; } = [];
    public List<CheckoutOrder> CheckoutOrders { get; init; } = [];
    public Dictionary<string, HashSet<string>> WebPassMatches { get; init; } = [];
    public int CaseRevenue { get; set; }
    public int SkinRevenue { get; set; }
    public int SupportRevenue { get; set; }
    public int Fees { get; set; }

    public static EconomyState CreateInitial() => new();
}

internal sealed record EconomyAccount(string Id, int Balance)
{
    public int Balance { get; set; } = Balance;
    public string? EquippedItemId { get; set; }
    public Dictionary<int, string>? EquippedItemIdsBySlot { get; set; }
}

internal sealed record EconomyItem(string Id, string SkinId, string Owner, string AcquisitionReceiptId)
{
    public string Owner { get; set; } = Owner;
    public string AcquisitionReceiptId { get; set; } = AcquisitionReceiptId;
}

internal sealed record EconomyListing(string Id, string ItemId, string Seller, int Price, string SellerAcquisitionReceiptId)
{
    public string Status { get; set; } = "active";
}

internal sealed record EconomyAction(string? Account, string? Operation, string? RequestId,
    string? ItemId = null, string? ListingId = null, string? SkinId = null, int? Price = null, string? ReceiptId = null,
    [property: JsonIgnore(Condition = JsonIgnoreCondition.WhenWritingNull)] int? Slot = null);

internal sealed record EconomyReceipt(string ReceiptId, string RequestId, string Account, string Operation,
    string RequestHash, DateTimeOffset CreatedAtUtc)
{
    public string? ItemId { get; init; }
    public string? SkinId { get; init; }
    public int? Slot { get; init; }
    public string? ListingId { get; init; }
    public string? Seller { get; init; }
    public int? Price { get; init; }
    public int Amount { get; init; }
    public int Fee { get; init; }
    public string? ReferenceReceiptId { get; init; }
    public string? OrderId { get; init; }
    public string? Sku { get; init; }
    public int? Units { get; init; }
    public int? UsdCents { get; init; }
    public string? PricingVersion { get; init; }
    public string? Provider { get; init; }
    public string? Status { get; init; }
    public int? WalletDelta { get; init; }
    public int? SettledCents { get; init; }
    public int? RealChargeCents { get; init; }
}

internal sealed class EconomyRuleException(int statusCode, string message) : Exception(message)
{
    public int StatusCode { get; } = statusCode;
}
