namespace PrismYard.Server.Economy;

internal static class DeviceSkinBindings
{
    // Called on a freshly read snapshot. The next successful write persists the normalized map.
    public static void Normalize(EconomyState state)
    {
        var items = state.Items.ToDictionary(item => item.Id);
        var listed = state.Listings.Where(listing => listing.Status == "active")
            .Select(listing => listing.ItemId).ToHashSet();
        foreach (var account in state.Accounts)
        {
            var bindings = Materialize(account);
            foreach (var (slot, itemId) in bindings.ToArray())
            {
                if (!DeviceCatalog.Supports(slot) || string.IsNullOrEmpty(itemId)
                    || !items.TryGetValue(itemId, out var item) || item.Owner != account.Id || listed.Contains(itemId)
                    || !EconomyCatalog.SupportsSlot(item.SkinId, slot))
                {
                    bindings.Remove(slot);
                }
            }
            account.EquippedItemId = bindings.GetValueOrDefault(1);
        }
    }

    public static Dictionary<string, Dictionary<int, string>> ReadSkins(EconomyState state)
    {
        Normalize(state);
        var items = state.Items.ToDictionary(item => item.Id);
        return state.Accounts.ToDictionary(account => account.Id, account =>
            Materialize(account).ToDictionary(binding => binding.Key, binding => items[binding.Value].SkinId));
    }

    public static void Equip(EconomyState state, EconomyAccount account, int slot, EconomyItem item)
    {
        if (!DeviceCatalog.Supports(slot))
        {
            throw new EconomyRuleException(400, $"Equipping a skin requires a device slot from 1 through {DeviceCatalog.SlotCount}.");
        }
        if (item.Owner != account.Id || !state.Items.Contains(item)
            || state.Listings.Any(listing => listing.ItemId == item.Id && listing.Status == "active"))
        {
            throw new EconomyRuleException(409, "Equipping a device requires an owned, unlisted item.");
        }
        if (!EconomyCatalog.SupportsSlot(item.SkinId, slot))
            throw new EconomyRuleException(409, "This finish belongs to a different device slot.");
        var bindings = Materialize(account);
        bindings[slot] = item.Id;
        account.EquippedItemId = bindings.GetValueOrDefault(1);
    }

    public static void Clear(EconomyAccount account, string itemId)
    {
        var bindings = Materialize(account);
        foreach (var slot in bindings.Where(binding => binding.Value == itemId).Select(binding => binding.Key).ToArray())
        {
            bindings.Remove(slot);
        }
        account.EquippedItemId = bindings.GetValueOrDefault(1);
    }

    private static Dictionary<int, string> Materialize(EconomyAccount account) =>
        account.EquippedItemIdsBySlot ??= account.EquippedItemId is { } firstItem ? new() { [1] = firstItem } : [];
}
