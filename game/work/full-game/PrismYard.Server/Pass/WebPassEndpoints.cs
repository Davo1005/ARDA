using PrismYard.Server.Identity;

namespace PrismYard.Server.Pass;

internal static class WebPassEndpoints
{
    internal static void MapWebPass(this WebApplication app)
    {
        var pass = app.MapGroup("/api/pass");
        pass.AddEndpointFilter(async (invocation, next) =>
        {
            var context = invocation.HttpContext;
            context.Response.Headers.CacheControl = "no-store";
            var request = context.Request;
            if (HttpMethods.IsPost(request.Method) && request.Headers.TryGetValue("Origin", out var origin)
                && (!Uri.TryCreate(origin.ToString(), UriKind.Absolute, out var uri)
                    || !string.Equals(uri.Scheme, request.Scheme, StringComparison.OrdinalIgnoreCase)
                    || HostString.FromUriComponent(uri) != request.Host))
                return Results.StatusCode(StatusCodes.Status403Forbidden);
            return await next(invocation);
        });
        pass.MapGet("", (HttpContext context, IPlayerIdentity identity, WebPassService service) =>
            identity.AuthenticatedProfileId(context) is { } profileId ? Results.Ok(service.Read(profileId)) : Results.Unauthorized());
        pass.MapPost("/claim", (HttpContext context, IPlayerIdentity identity, WebPassService service) =>
        {
            if (identity.AuthenticatedProfileId(context) is not { } profileId) return Results.Unauthorized();
            var progress = service.Claim(profileId);
            return progress.Claimed ? Results.Ok(progress) : Results.Conflict(progress);
        });
    }
}
