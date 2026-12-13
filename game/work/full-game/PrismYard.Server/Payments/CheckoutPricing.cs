using System.Text.Json;
using PrismYard.Server.Economy;

namespace PrismYard.Server.Payments;

internal sealed record CheckoutOffer(string Sku, int Units, int UsdCents);
internal sealed record CheckoutRequest(string? RequestId, string? Sku, int? Units, int? UsdCents, string? PricingVersion);

internal static class CheckoutPricing
{
    public const string Provider = "local-simulator";
    public static readonly string Version;
    public static readonly IReadOnlyList<CheckoutOffer> Offers;

    static CheckoutPricing()
    {
        using var source = typeof(CheckoutPricing).Assembly.GetManifestResourceStream("PrismYard.CheckoutPricing.json")
            ?? throw new InvalidDataException("Loading the approved checkout catalog failed.");
        using var document = JsonDocument.Parse(source);
        var catalog = document.RootElement;
        if (catalog.GetProperty("mode").GetString() != "local_test" || catalog.GetProperty("realPaymentsEnabled").GetBoolean()
            || catalog.GetProperty("currency").GetString() != "USD")
        {
            throw new InvalidDataException("Loading checkout prices requires the USD local-test catalog.");
        }
        Version = catalog.GetProperty("priceVersion").GetString() ?? throw new InvalidDataException("Missing checkout pricing version.");
        var offers = new List<CheckoutOffer>();
        foreach (var row in catalog.GetProperty("offers").EnumerateArray())
        {
            var sku = row.GetProperty("sku").GetString()!;
            var units = row.GetProperty("credits").GetInt32();
            if (row.GetProperty("kind").GetString() == "topup")
            {
                var price = row.GetProperty("usdCents").GetInt32();
                if (units <= 0 || price <= 0 || price != checked(units * catalog.GetProperty("usdCentsPerCredit").GetInt32()))
                {
                    throw new InvalidDataException($"Invalid wallet units or price for {sku}.");
                }
                offers.Add(new(sku, units, price));
            }
            else if (sku == "support-usd-test")
            {
                foreach (var amount in row.GetProperty("allowedUsdCents").EnumerateArray())
                {
                    if (units != 0 || amount.GetInt32() <= 0)
                    {
                        throw new InvalidDataException($"Invalid direct support offer for {sku}.");
                    }
                    offers.Add(new(sku, units, amount.GetInt32()));
                }
            }
        }
        Offers = offers.AsReadOnly();
    }

    public static void RequireCurrent(string? sku, int? units, int? usdCents, string? version)
    {
        if (version != Version || !Offers.Any(offer => offer.Sku == sku && offer.Units == units && offer.UsdCents == usdCents))
        {
            throw new EconomyRuleException(409, "Review the current checkout offer and confirm its price again.");
        }
    }
}
