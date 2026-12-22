using System.Security.Claims;
using System.Threading.RateLimiting;
using Microsoft.AspNetCore.Authentication;
using Microsoft.AspNetCore.Authentication.Cookies;
using Microsoft.AspNetCore.Identity;

namespace PrismYard.Server.Identity;

internal interface IPlayerIdentity
{
    string? AuthenticatedProfileId(HttpContext context);
    VerifiedPlaySession? PlaySession(ClaimsPrincipal principal);
    bool IsClaimed(string profileId);
}

internal sealed class VerifiedPlaySession(string profileId, string sessionId, Func<bool> isActive,
    Action<string?, string>? rememberAppearance = null)
{
    private readonly IdentityStore? source;

    internal VerifiedPlaySession(string profileId, string sessionId, IdentityStore store)
        : this(profileId, sessionId,
            () => store.Read(ledger => ledger.Users.Any(user => user.ProfileId == profileId && Current(user, sessionId))),
            (name, modelId) => store.RememberAppearance(profileId, sessionId, name, modelId))
    {
        source = store;
    }

    private static bool Current(PlayerAccount user, string sessionId) =>
        user.Sessions.GetValueOrDefault(sessionId) > DateTimeOffset.UtcNow;

    // One directory pass only. Never share a snapshot with commands, joins or later passes.
    internal sealed class Sweep
    {
        private readonly Dictionary<IdentityStore, ILookup<string, PlayerAccount>> byStore = [];

        internal bool Contains(IdentityStore store, string profile, string session)
        {
            if (!byStore.TryGetValue(store, out var users))
            {
                // Publish only a successful read. On failure the next binding retries.
                users = store.Read(ledger => ledger.Users.ToLookup(user => user.ProfileId, StringComparer.Ordinal));
                byStore.Add(store, users);
            }
            return users[profile].Any(user => Current(user, session));
        }
    }

    private readonly TaskCompletionSource revoked = new(TaskCreationOptions.RunContinuationsAsynchronously);
    internal string ProfileId { get; } = profileId;
    internal Task Revoked => revoked.Task;
    internal bool Matches(string profile, string session) => ProfileId == profile && sessionId == session;
    internal void Revoke() => revoked.TrySetResult();
    internal void RememberAppearance(string? name, string modelId) => rememberAppearance?.Invoke(name, modelId);

    internal bool IsActive() => IsActive(null);

    internal bool IsActive(Sweep? sweep)
    {
        if (revoked.Task.IsCompleted) return false;
        try
        {
            bool active = sweep != null && source != null
                ? sweep.Contains(source, ProfileId, sessionId)
                : isActive();
            if (active) return !revoked.Task.IsCompleted;
        }
        catch (IOException) { }
        catch (System.Text.Json.JsonException) { }
        Revoke();
        return false;
    }
}

internal sealed class PlayerIdentity(IdentityStore store) : IPlayerIdentity
{
    public const string Scheme = "PrismPlayer";
    public string? AuthenticatedProfileId(HttpContext context) =>
        context.User.Identity?.IsAuthenticated == true ? context.User.FindFirstValue(ClaimTypes.NameIdentifier) : null;
    public bool IsClaimed(string profileId) => store.Read(ledger => ledger.Users.Any(user => user.ProfileId == profileId));

    public VerifiedPlaySession? PlaySession(ClaimsPrincipal principal)
    {
        if (principal.Identity?.IsAuthenticated != true || principal.FindFirstValue(ClaimTypes.NameIdentifier) is not { Length: > 0 } id
            || principal.FindFirstValue(ClaimTypes.Sid) is not { Length: > 0 } sid) return null;
        return new VerifiedPlaySession(id, sid, store);
    }

    public static void AddPlayerIdentity(IServiceCollection services)
    {
        services.AddDataProtection();
        services.AddSingleton<IdentityStore>();
        services.AddSingleton<IPlayerIdentity, PlayerIdentity>();
        services.AddSingleton<PasswordHasher<string>>();
        services.AddSingleton<IdentityFactors>();
        services.AddSingleton<IdentityMail>();
        services.AddRateLimiter(options =>
        {
            options.RejectionStatusCode = StatusCodes.Status429TooManyRequests;
            options.AddPolicy("player-identity-write", context => RateLimitPartition.GetFixedWindowLimiter(
                (context.Connection.RemoteIpAddress, context.Request.Path), _ => new FixedWindowRateLimiterOptions
                {
                    PermitLimit = 20,
                    Window = TimeSpan.FromMinutes(1)
                }));
        });
        services.AddAuthentication(Scheme).AddCookie(Scheme, options =>
        {
            options.Cookie.Name = "prism_player_identity";
            options.Cookie.HttpOnly = true;
            options.Cookie.SameSite = SameSiteMode.Strict;
            options.Cookie.Path = "/";
            options.SlidingExpiration = false;
            options.ExpireTimeSpan = TimeSpan.FromDays(7);
            options.Events.OnValidatePrincipal = context =>
            {
                var valid = context.Principal is { } principal && context.HttpContext.RequestServices.GetRequiredService<IPlayerIdentity>()
                    .PlaySession(principal)?.IsActive() == true;
                if (!valid) context.RejectPrincipal();
                return Task.CompletedTask;
            };
        });
    }
}
