using System.Net;
using PrismYard.Server.Identity;

namespace PrismYard.Server.Moderation;

internal static class OwnerBootstrap
{
    public static void BootstrapConfiguredOwner(this WebApplication app)
    {
        var ownerId = app.Configuration["Moderation:OwnerProfileId"];
        if (string.IsNullOrWhiteSpace(ownerId)) return;

        var urls = (app.Configuration["urls"] ?? "").Split(';',
            StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries);
        var endpoints = app.Configuration.GetSection("Kestrel:Endpoints").GetChildren()
            .Select(endpoint => endpoint["Url"]);
        var bindings = urls.Concat(app.Urls).Concat(endpoints).ToArray();
        if (bindings.Length == 0 || !bindings.All(IsLoopback))
            throw new InvalidOperationException("Owner bootstrap requires an explicit loopback HTTP or HTTPS binding for every listener.");

        var identity = app.Services.GetRequiredService<IPlayerIdentity>();
        if (!identity.IsClaimed(ownerId))
            throw new InvalidOperationException("Owner bootstrap requires an existing verified profile ID.");

        if (!app.Services.GetRequiredService<ModerationStore>().EnsureOwner(ownerId))
            throw new InvalidOperationException("Owner bootstrap found a different existing owner.");
    }

    private static bool IsLoopback(string? binding)
    {
        if (!Uri.TryCreate(binding, UriKind.Absolute, out var uri)
            || (uri.Scheme != Uri.UriSchemeHttp && uri.Scheme != Uri.UriSchemeHttps)
            || uri.UserInfo.Length != 0) return false;
        return uri.Host.Equals("localhost", StringComparison.OrdinalIgnoreCase)
            || (IPAddress.TryParse(uri.Host.Trim('[', ']'), out var ip) && IPAddress.IsLoopback(ip));
    }
}
