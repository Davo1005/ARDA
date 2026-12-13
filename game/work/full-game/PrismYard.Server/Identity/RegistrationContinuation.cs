using System.Security.Cryptography;
using Microsoft.AspNetCore.DataProtection;

namespace PrismYard.Server.Identity;

internal static class RegistrationContinuation
{
    private const string CookieName = "prism_registration_intent";
    private const string CookiePath = "/api/identity";
    private const string Purpose = "PrismYard.Identity.RegistrationContinuation.v1";
    private const string Marker = "registration";

    internal static void Issue(HttpContext context, string guestProfileId, string acceptedDigest, DateTimeOffset expiresUtc)
    {
        ArgumentException.ThrowIfNullOrWhiteSpace(guestProfileId);
        ArgumentException.ThrowIfNullOrWhiteSpace(acceptedDigest);
        var now = DateTimeOffset.UtcNow;
        if (expiresUtc <= now) return;
        var deadline = now.AddMinutes(15);
        var expiry = expiresUtc < deadline ? expiresUtc : deadline;
        var options = CookieOptionsFor(context);
        options.Expires = expiry;
        var intent = Protector(context, guestProfileId, acceptedDigest).Protect(Marker, expiry);
        context.Response.Cookies.Append(CookieName, intent, options);
    }

    // The caller consumes the matching pending registration in the same transaction that creates the account.
    internal static bool Matches(HttpContext context, string? browserGuest, string expectedGuest, string acceptedDigest)
    {
        if (context.User.Identity?.IsAuthenticated == true || string.IsNullOrEmpty(expectedGuest)
            || browserGuest != expectedGuest || string.IsNullOrEmpty(acceptedDigest)
            || !context.Request.Cookies.TryGetValue(CookieName, out var intent) || intent.Length is 0 or > 1024)
            return false;
        try
        {
            return Protector(context, expectedGuest, acceptedDigest).Unprotect(intent) == Marker;
        }
        catch (CryptographicException)
        {
            return false;
        }
    }

    internal static void Clear(HttpContext context) => context.Response.Cookies.Delete(CookieName, CookieOptionsFor(context));

    private static ITimeLimitedDataProtector Protector(HttpContext context, string guest, string digest) =>
        context.RequestServices.GetRequiredService<IDataProtectionProvider>().CreateProtector(Purpose, guest, digest)
            .ToTimeLimitedDataProtector();

    private static CookieOptions CookieOptionsFor(HttpContext context) => new()
    {
        Path = CookiePath, HttpOnly = true, Secure = context.Request.IsHttps, SameSite = SameSiteMode.Strict, IsEssential = true
    };
}
