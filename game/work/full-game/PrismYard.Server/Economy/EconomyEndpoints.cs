using System.Text.Json;
using PrismYard.Server.Payments;

namespace PrismYard.Server.Economy;

internal static class EconomyEndpoints
{
    public static void MapEconomyEndpoints(this WebApplication app)
    {
        var profile = app.MapGroup("/api/profile");
        profile.AddEndpointFilter(PrivateResponse);
        profile.MapGet("", (HttpContext context, LocalProfiles profiles) => profiles.Find(context.Request) is { } id
            ? Results.Ok(new { profileId = id }) : Results.Unauthorized());
        profile.MapPost("", (HttpContext context, LocalProfiles profiles) =>
            Results.Ok(new { profileId = profiles.ResumeOrCreate(context) }));

        var economy = app.MapGroup("/api/economy");
        economy.MapGet("/catalog", () => Results.Ok(EconomyCatalog.Data));
        economy.MapGet("/listings", (EconomyService service) => Results.Ok(new { listings = Listings(service.Read(), null) }));
        economy.MapGet("/state", ReadState).AddEndpointFilter(PrivateResponse);
        economy.MapPost("/actions", ExecuteActionAsync).AddEndpointFilter(PrivateResponse);
        var checkout = economy.MapGroup("/checkout");
        checkout.AddEndpointFilter(PrivateResponse);
        checkout.MapGet("/catalog", () => Results.Ok(new
        {
            pricingVersion = CheckoutPricing.Version, currency = "USD", provider = CheckoutPricing.Provider,
            realPaymentsEnabled = false, offers = CheckoutPricing.Offers
        }));
        checkout.MapPost("", (CheckoutRequest terms, HttpRequest request, LocalProfiles profiles, EconomyStore store) =>
            Checkout(request, profiles, store, (service, id) => service.Open(id, terms)));
        checkout.MapPost("/{orderId}/confirm", (string orderId, HttpRequest request, LocalProfiles profiles, EconomyStore store) =>
            Checkout(request, profiles, store, (service, id) => service.Confirm(id, orderId)));
        checkout.MapPost("/{orderId}/cancel", (string orderId, HttpRequest request, LocalProfiles profiles, EconomyStore store) =>
            Checkout(request, profiles, store, (service, id) => service.Cancel(id, orderId)));
        checkout.MapPost("/{orderId}/refund", (string orderId, HttpRequest request, LocalProfiles profiles, EconomyStore store) =>
            Checkout(request, profiles, store, (service, id) => service.Refund(id, orderId)));
    }

    private static IResult Checkout(HttpRequest request, LocalProfiles profiles, EconomyStore store, Func<CheckoutService, string, object> execute)
    {
        if (profiles.Find(request) is not { } profileId)
        {
            return Results.Unauthorized();
        }
        try
        {
            var result = execute(new CheckoutService(store), profileId);
            return Results.Ok(result is EconomyReceipt receipt ? ToReceiptResponse(receipt) : result);
        }
        catch (EconomyRuleException error)
        {
            return Results.Json(new { error = error.Message }, statusCode: error.StatusCode);
        }
    }

    private static async ValueTask<object?> PrivateResponse(EndpointFilterInvocationContext invocation, EndpointFilterDelegate next)
    {
        var context = invocation.HttpContext;
        context.Response.Headers.CacheControl = "no-store";
        var request = context.Request;
        if (HttpMethods.IsPost(request.Method) && request.Headers.TryGetValue("Origin", out var origin)
            && (!Uri.TryCreate(origin.ToString(), UriKind.Absolute, out var uri)
                || !string.Equals(uri.Scheme, request.Scheme, StringComparison.OrdinalIgnoreCase)
                || HostString.FromUriComponent(uri) != request.Host))
        {
            return Results.StatusCode(StatusCodes.Status403Forbidden);
        }
        return await next(invocation);
    }

    private static IResult ReadState(HttpRequest request, LocalProfiles profiles, EconomyService service)
    {
        if (profiles.Find(request) is not { } profileId)
        {
            return Results.Unauthorized();
        }
        var state = service.Read();
        return Results.Ok(new
        {
            profileId,
            accounts = state.Accounts.Where(account => account.Id == profileId),
            items = state.Items.Where(item => item.Owner == profileId)
                .Select(item => new { item.Id, item.SkinId, item.Owner, item.AcquisitionReceiptId }),
            listings = Listings(state, profileId),
            receipts = state.Receipts.Where(receipt => receipt.Account == profileId).Select(ToReceiptResponse)
        });
    }

    private static IEnumerable<object> Listings(EconomyState state, string? profileId)
    {
        return state.Listings.Where(listing => listing.Status == "active" || listing.Seller == profileId)
            .GroupJoin(state.Items, listing => listing.ItemId, item => item.Id, (listing, items) => new
            {
                listing.Id, listing.ItemId, listing.Seller, listing.Price, listing.Status,
                skinId = items.FirstOrDefault()?.SkinId
            });
    }

    private static async Task<IResult> ExecuteActionAsync(HttpRequest request, LocalProfiles profiles, EconomyService service, RoomDirectory rooms, CancellationToken cancellationToken)
    {
        if (profiles.Find(request) is not { } profileId)
        {
            return Results.Unauthorized();
        }
        if (!request.HasJsonContentType())
        {
            return Results.BadRequest(new { error = "Send the economy action as application/json." });
        }

        EconomyAction? action;
        try
        {
            action = await JsonSerializer.DeserializeAsync<EconomyAction>(request.Body, JsonSerializerOptions.Web, cancellationToken);
        }
        catch (JsonException)
        {
            return Results.BadRequest(new { error = "The economy action must be a valid JSON object with the expected field types." });
        }

        if (action is null)
        {
            return Results.BadRequest(new { error = "An economy action is required." });
        }

        if (action.Account is not null && action.Account != profileId)
        {
            return Results.BadRequest(new { error = "The action account must match the current profile." });
        }

        try
        {
            var receipt = service.Execute(action with { Account = profileId });
            if (receipt.Operation is "equip" or "list" or "buy" or "refund")
            {
                rooms.RefreshEquippedSkins();
            }
            return Results.Ok(ToReceiptResponse(receipt));
        }
        catch (EconomyRuleException error)
        {
            return Results.Json(new { error = error.Message }, statusCode: error.StatusCode);
        }
    }

    private static object ToReceiptResponse(EconomyReceipt receipt) => new
    {
        receipt.ReceiptId,
        receipt.RequestId,
        receipt.Account,
        receipt.Operation,
        receipt.CreatedAtUtc,
        receipt.ItemId,
        receipt.SkinId,
        receipt.Slot,
        receipt.ListingId,
        receipt.Seller,
        receipt.Price,
        receipt.Amount,
        receipt.Fee,
        receipt.ReferenceReceiptId,
        receipt.OrderId, receipt.Sku, receipt.Units, receipt.UsdCents, receipt.PricingVersion,
        receipt.Provider, receipt.Status, receipt.WalletDelta, receipt.SettledCents, receipt.RealChargeCents
    };
}
