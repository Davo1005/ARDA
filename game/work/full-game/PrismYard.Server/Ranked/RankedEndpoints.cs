using PrismYard.Server.Identity;

namespace PrismYard.Server;

internal static class RankedEndpoints
{
    internal static void MapRankedEndpoints(this WebApplication app)
    {
        app.MapGet("/api/ranked/me", (HttpContext context, IPlayerIdentity identity, RankedService ranked) =>
        {
            context.Response.Headers.CacheControl = "no-store";
            var profile = identity.AuthenticatedProfileId(context);
            return profile is null ? Results.Unauthorized() : Results.Ok(ranked.GetRating(MatchPlatforms.Web, profile));
        });
    }
}
