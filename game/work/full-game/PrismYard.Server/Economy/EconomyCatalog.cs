using System.Collections.Frozen;
using System.Collections.Immutable;
using System.Security.Cryptography;
using System.Text.Json.Serialization;

namespace PrismYard.Server.Economy;

internal sealed record EconomySkin(string Id, string Name, int Weight, int Price, string ArtKey,
    [property: JsonIgnore(Condition = JsonIgnoreCondition.WhenWritingNull)] int? EquipSlot = null);

internal sealed record EconomyCatalogData(int CasePrice, ImmutableArray<EconomySkin> Skins, int SupportAmount, int FeePercent);

internal static class EconomyCatalog
{
    public static EconomyCatalogData Data { get; } = new(
        CasePrice: 100,
        Skins:
        [
            new("ember", "Ember", 60, 120, "kiln-stripe"),
            new("tide", "Tide", 30, 180, "night-grid"),
            new("aurora", "Aurora", 10, 300, "night-grid"),
            .. AuthoredFinishes.All
        ],
        SupportAmount: 25,
        FeePercent: 10);

    private static readonly FrozenDictionary<string, EconomySkin> ById = Data.Skins.ToFrozenDictionary(skin => skin.Id, StringComparer.Ordinal);
    private static readonly int TotalWeight = Data.Skins.Sum(skin => skin.Weight);

    public static bool SupportsSlot(string skinId, int slot) =>
        ById.GetValueOrDefault(skinId)?.EquipSlot is not int required || required == slot;

    public static EconomySkin DrawSkin() => SelectSkin(RandomNumberGenerator.GetInt32(TotalWeight));

    internal static EconomySkin SelectSkin(int roll)
    {
        ArgumentOutOfRangeException.ThrowIfNegative(roll);
        ArgumentOutOfRangeException.ThrowIfGreaterThanOrEqual(roll, TotalWeight);

        var upperBound = 0;
        foreach (var skin in Data.Skins)
        {
            upperBound += skin.Weight;
            if (roll < upperBound)
            {
                return skin;
            }
        }
        throw new InvalidOperationException("Drawing a case requires catalog weights that cover the roll.");
    }

    public static int CalculateFee(int price)
    {
        ArgumentOutOfRangeException.ThrowIfNegative(price);
        // Credit balances use whole units. Discard the fractional part after computing the percentage.
        return (int)((long)price * Data.FeePercent / 100);
    }
}
