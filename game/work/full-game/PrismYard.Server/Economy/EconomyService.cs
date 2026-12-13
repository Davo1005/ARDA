using System.Security.Cryptography;
using System.Text.Json;

namespace PrismYard.Server.Economy;

internal sealed class EconomyService(EconomyStore store)
{
    public EconomyState Read()
    {
        var state = store.Read();
        DeviceSkinBindings.Normalize(state);
        return state;
    }

    public EconomyReceipt Execute(EconomyAction action)
    {
        if (string.IsNullOrWhiteSpace(action.RequestId))
        {
            throw new EconomyRuleException(400, "Submitting an economy action requires a requestId.");
        }

        return store.Write(state =>
        {
            DeviceSkinBindings.Normalize(state);
            var account = state.Accounts.FirstOrDefault(account => account.Id == action.Account)
                ?? throw new EconomyRuleException(400, "Submitting an economy action requires a valid account.");
            var hash = Convert.ToHexStringLower(SHA256.HashData(JsonSerializer.SerializeToUtf8Bytes(action)));
            var previous = state.Receipts.FirstOrDefault(receipt => receipt.Account == account.Id && receipt.RequestId == action.RequestId);
            if (previous is not null)
            {
                if (previous.RequestHash != hash)
                {
                    throw new EconomyRuleException(409, "This requestId was used for a different economy action.");
                }
                return previous;
            }

            var receipt = new EconomyReceipt(NewId(), action.RequestId, account.Id, action.Operation ?? "", hash, DateTimeOffset.UtcNow);
            receipt = action.Operation switch
            {
                "open-case" => AcquireSkin(state, account, receipt, null),
                "buy-skin" => AcquireSkin(state, account, receipt, FindSkin(action.SkinId)),
                "support" => Support(state, account, receipt),
                "list" => ListItem(state, account, receipt, action),
                "cancel" => CancelListing(state, account, receipt, action.ListingId),
                "buy" => BuyListing(state, account, receipt, action.ListingId),
                "equip" => Equip(state, account, receipt, action),
                "refund" => Refund(state, account, receipt, action.ReceiptId),
                _ => throw new EconomyRuleException(400, "Unknown economy operation.")
            };
            state.Receipts.Add(receipt);
            return receipt;
        });
    }

    private static EconomyReceipt AcquireSkin(EconomyState state, EconomyAccount account, EconomyReceipt receipt, EconomySkin? selected)
    {
        var amount = selected?.Price ?? EconomyCatalog.Data.CasePrice;
        Debit(account, amount, receipt.Operation);
        var skin = selected ?? EconomyCatalog.DrawSkin();
        var item = new EconomyItem(NewId(), skin.Id, account.Id, receipt.ReceiptId);
        state.Items.Add(item);
        if (selected is null)
        {
            state.CaseRevenue += amount;
        }
        else
        {
            state.SkinRevenue += amount;
        }
        return receipt with { ItemId = item.Id, SkinId = skin.Id, Amount = amount };
    }

    private static EconomyReceipt Support(EconomyState state, EconomyAccount account, EconomyReceipt receipt)
    {
        var amount = EconomyCatalog.Data.SupportAmount;
        Debit(account, amount, "support");
        state.SupportRevenue += amount;
        return receipt with { Amount = amount };
    }

    private static EconomyReceipt ListItem(EconomyState state, EconomyAccount account, EconomyReceipt receipt, EconomyAction action)
    {
        var item = AvailableItem(state, account, action.ItemId);
        if (action.Price is not int price || price <= 0)
        {
            throw new EconomyRuleException(400, "Listing an item requires a positive whole-credit price.");
        }
        var listing = new EconomyListing(NewId(), item.Id, account.Id, price, item.AcquisitionReceiptId);
        state.Listings.Add(listing);
        DeviceSkinBindings.Clear(account, item.Id);
        return receipt with { ItemId = item.Id, SkinId = item.SkinId, ListingId = listing.Id, Seller = account.Id, Price = price };
    }

    private static EconomyReceipt CancelListing(EconomyState state, EconomyAccount account, EconomyReceipt receipt, string? listingId)
    {
        var listing = ActiveListing(state, listingId);
        if (listing.Seller != account.Id)
        {
            throw new EconomyRuleException(409, "Only the seller can cancel their listing.");
        }
        listing.Status = "cancelled";
        return receipt with { ListingId = listing.Id, ItemId = listing.ItemId, Seller = account.Id, Price = listing.Price };
    }

    private static EconomyReceipt Equip(EconomyState state, EconomyAccount account, EconomyReceipt receipt, EconomyAction action)
    {
        var item = AvailableItem(state, account, action.ItemId);
        var slot = action.Slot ?? 1;
        DeviceSkinBindings.Equip(state, account, slot, item);
        return receipt with { ItemId = item.Id, SkinId = item.SkinId, Slot = slot };
    }

    private static EconomyReceipt BuyListing(EconomyState state, EconomyAccount buyer, EconomyReceipt receipt, string? listingId)
    {
        var listing = ActiveListing(state, listingId);
        var item = FindItem(state, listing.ItemId);
        if (listing.Seller == buyer.Id || item.Owner != listing.Seller || item.AcquisitionReceiptId != listing.SellerAcquisitionReceiptId)
        {
            throw new EconomyRuleException(409, "Buying requires an active listing from another current owner.");
        }
        var seller = state.Accounts.Single(a => a.Id == listing.Seller);
        var fee = EconomyCatalog.CalculateFee(listing.Price);
        Debit(buyer, listing.Price, "buy");
        seller.Balance += listing.Price - fee;
        state.Fees += fee;
        DeviceSkinBindings.Clear(seller, item.Id);
        item.Owner = buyer.Id;
        item.AcquisitionReceiptId = receipt.ReceiptId;
        listing.Status = "sold";
        return receipt with { ItemId = item.Id, SkinId = item.SkinId, ListingId = listing.Id, Seller = seller.Id,
            Price = listing.Price, Amount = listing.Price, Fee = fee };
    }

    private static EconomyReceipt Refund(EconomyState state, EconomyAccount payer, EconomyReceipt receipt, string? receiptId)
    {
        var original = state.Receipts.FirstOrDefault(r => r.ReceiptId == receiptId)
            ?? throw new EconomyRuleException(404, "Refunding requires an existing receipt.");
        if (original.Account != payer.Id || original.Operation is not ("buy" or "buy-skin" or "open-case" or "support"))
        {
            throw new EconomyRuleException(409, "Only the original payer can reverse a paid transaction.");
        }
        if (state.Receipts.Any(r => r.ReferenceReceiptId == original.ReceiptId))
        {
            throw new EconomyRuleException(409, "This receipt was already refunded.");
        }

        if (original.Operation == "support")
        {
            state.SupportRevenue -= original.Amount;
        }
        else
        {
            var item = AvailableItem(state, payer, original.ItemId);
            // The same player can acquire the same item again in a later sale.
            if (item.AcquisitionReceiptId != original.ReceiptId)
            {
                throw new EconomyRuleException(409, "Refunding requires the item acquired by this specific receipt.");
            }
            if (original.Operation == "buy")
            {
                var listing = state.Listings.Single(l => l.Id == original.ListingId);
                var seller = state.Accounts.Single(a => a.Id == listing.Seller);
                Debit(seller, original.Amount - original.Fee, "refund seller proceeds");
                state.Fees -= original.Fee;
                listing.Status = "refunded";
                item.Owner = seller.Id;
                // A return starts a new ownership period; it cannot revive an older refundable sale.
                item.AcquisitionReceiptId = receipt.ReceiptId;
            }
            else
            {
                state.Items.Remove(item);
                if (original.Operation == "open-case")
                {
                    state.CaseRevenue -= original.Amount;
                }
                else
                {
                    state.SkinRevenue -= original.Amount;
                }
            }
            DeviceSkinBindings.Clear(payer, item.Id);
        }
        payer.Balance += original.Amount;
        return receipt with { ReferenceReceiptId = original.ReceiptId, ItemId = original.ItemId, SkinId = original.SkinId,
            ListingId = original.ListingId, Seller = original.Seller, Price = original.Price,
            Amount = original.Amount, Fee = original.Fee };
    }

    private static EconomySkin FindSkin(string? id) => EconomyCatalog.Data.Skins.FirstOrDefault(skin => skin.Id == id)
        ?? throw new EconomyRuleException(400, "Buying a skin requires a catalog skinId.");

    private static EconomyItem FindItem(EconomyState state, string? id) =>
        state.Items.FirstOrDefault(item => item.Id == id) ?? throw new EconomyRuleException(404, "The requested item does not exist.");

    private static EconomyItem AvailableItem(EconomyState state, EconomyAccount owner, string? id)
    {
        var item = FindItem(state, id);
        if (item.Owner != owner.Id || state.Listings.Any(listing => listing.ItemId == id && listing.Status == "active"))
        {
            throw new EconomyRuleException(409, "This action requires an unlisted item owned by the requesting account.");
        }
        return item;
    }

    private static EconomyListing ActiveListing(EconomyState state, string? id)
    {
        var listing = state.Listings.FirstOrDefault(l => l.Id == id)
            ?? throw new EconomyRuleException(404, "The requested listing does not exist.");
        if (listing.Status != "active")
        {
            throw new EconomyRuleException(409, "The requested listing is no longer active.");
        }
        return listing;
    }

    private static void Debit(EconomyAccount account, int amount, string operation)
    {
        if (account.Balance < amount)
        {
            throw new EconomyRuleException(409, $"Cannot complete {operation} with the current account balance.");
        }
        account.Balance -= amount;
    }

    private static string NewId() => Guid.NewGuid().ToString("N");
}
