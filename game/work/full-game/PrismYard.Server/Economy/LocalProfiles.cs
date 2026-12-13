using System.Security.Cryptography;
using PrismYard.Server.Identity;

namespace PrismYard.Server.Economy;

internal sealed class LocalProfiles(EconomyStore store, IPlayerIdentity identity)
{
    private const string CookieName = "prism_full_profile";

    public string? Find(HttpRequest request)
    {
        return identity.AuthenticatedProfileId(request.HttpContext) ?? FindGuest(request);
    }

    public string? FindGuest(HttpRequest request)
    {
        if (!request.Cookies.TryGetValue(CookieName, out var token) || token.Length != 64 || !token.All(char.IsAsciiHexDigit))
        {
            return null;
        }

        var id = AccountId(Convert.FromHexString(token));
        return store.Read().Accounts.Any(account => account.Id == id) && !identity.IsClaimed(id) ? id : null;
    }

    public string ResumeOrCreate(HttpContext context)
    {
        if (Find(context.Request) is { } existing)
        {
            return existing;
        }

        var secret = RandomNumberGenerator.GetBytes(32);
        var id = AccountId(secret);
        store.Write(state =>
        {
            state.Accounts.Add(new EconomyAccount(id, 1000));
            return id;
        });
        context.Response.Cookies.Append(CookieName, Convert.ToHexStringLower(secret), new CookieOptions
        {
            HttpOnly = true,
            SameSite = SameSiteMode.Strict,
            Secure = context.Request.IsHttps,
            Path = "/",
            MaxAge = TimeSpan.FromDays(365)
        });
        return id;
    }

    private static string AccountId(byte[] secret) => "p_" + Convert.ToHexStringLower(SHA256.HashData(secret));

    public static void ForgetGuest(HttpContext context) =>
        context.Response.Cookies.Delete(CookieName, new CookieOptions { Path = "/", SameSite = SameSiteMode.Strict });
}
