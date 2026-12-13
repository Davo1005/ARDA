using System.Net.Mail;
using System.Security.Claims;
using Microsoft.AspNetCore.Authentication;
using Microsoft.AspNetCore.Identity;
using PrismYard.Server.Economy;

namespace PrismYard.Server.Identity;

internal sealed record IdentityRequest(string? Email = null, string? Password = null, string? Token = null,
    string? Code = null, string? RecoveryCode = null, Guid? RequestId = null);

internal static class IdentityEndpoints
{
    public static void MapPlayerIdentity(this WebApplication app)
    {
        var group = app.MapGroup("/api/identity");
        group.AddEndpointFilter(async (invocation, next) =>
        {
            var context = invocation.HttpContext;
            context.Response.Headers.CacheControl = "no-store";
            var request = context.Request;
            if (HttpMethods.IsPost(request.Method) && request.Headers.TryGetValue("Origin", out var origin)
                && (!Uri.TryCreate(origin.ToString(), UriKind.Absolute, out var uri)
                    || !string.Equals(uri.Scheme, request.Scheme, StringComparison.OrdinalIgnoreCase)
                    || HostString.FromUriComponent(uri) != request.Host))
                return Results.StatusCode(403);
            return await next(invocation);
        });
        group.MapPost("/register", Register).RequireRateLimiting("player-identity-write");
        group.MapPost("/resend", Resend).RequireRateLimiting("player-identity-write");
        group.MapGet("/mail-status", MailStatus);
        group.MapPost("/verify", Verify).RequireRateLimiting("player-identity-write");
        group.MapGet("/guest/preview", GuestClaims.Preview);
        group.MapPost("/guest/claim", GuestClaims.Choose).RequireRateLimiting("player-identity-write");
        group.MapPost("/login", Login).RequireRateLimiting("player-identity-write");
        group.MapPost("/logout", Logout);
        group.MapGet("/me", (HttpContext context, IPlayerIdentity identity, LocalProfiles profiles, IdentityStore store) =>
        {
            var id = identity.AuthenticatedProfileId(context);
            var account = id is null ? null : store.Read(ledger => ledger.Users.Find(u => u.ProfileId == id));
            var guest = id is null ? profiles.Find(context.Request) : null;
            var pending = guest is not null && store.Read(ledger => ledger.Pending.Any(p => p.ProfileId == guest && p.IsRetained(DateTimeOffset.UtcNow)));
            var status = id is not null ? "verified" : pending ? "registered-unverified" : "guest";
            return Results.Ok(new { authenticated = id is not null, verified = id is not null, status, profileId = id,
                displayName = account?.DisplayName, equippedModelId = account?.EquippedModelId,
                twoFactorEnabled = account?.Authenticator is not null });
        });
        group.MapGet("/local-mail", (HttpContext context, IdentityMail mail, LocalProfiles profiles, IdentityStore store) =>
            mail.IsLocal(context) && context.User.Identity?.IsAuthenticated != true && profiles.FindGuest(context.Request) is { } guest
                ? Results.Ok(new { messages = mail.Read(store.Read(ledger => ledger.Pending.Find(p => p.ProfileId == guest))) }) : Results.NotFound());
        group.MapPost("/totp/setup", Setup).RequireRateLimiting("player-identity-write");
        group.MapPost("/totp/enable", Enable).RequireRateLimiting("player-identity-write");
        app.MapGet("/identity/verify", VerificationPage);
    }

    private static async Task<IResult> Register(HttpContext context, IdentityRequest request, LocalProfiles profiles,
        IdentityStore store, PasswordHasher<string> passwords, IdentityMail mail)
    {
        if (context.User.Identity?.IsAuthenticated == true) return Requested();
        var email = Gmail(request.Email);
        if (email is null || request.Password is not { Length: >= 12 and <= 128 })
            return Results.BadRequest(new { error = "Enter a Gmail address and a password of 12 to 128 characters." });
        var guest = profiles.ResumeOrCreate(context);
        var initial = new Registration(email, passwords.HashPassword(email, request.Password), guest, "", DateTimeOffset.UtcNow);
        return await RequestDelivery(context, guest, request.RequestId, initial, store, mail);
    }

    private static IResult Requested() => Results.Json(new { status = "requested" }, statusCode: 202);

    private static Task<IResult> Resend(HttpContext context, IdentityRequest? request, LocalProfiles profiles, IdentityStore store, IdentityMail mail)
    {
        if (context.User.Identity?.IsAuthenticated == true || profiles.FindGuest(context.Request) is not { } guest)
            return Task.FromResult(Requested());
        return RequestDelivery(context, guest, request?.RequestId, null, store, mail);
    }

    private static IResult MailStatus(HttpContext context, LocalProfiles profiles, IdentityStore store)
    {
        var guest = context.User.Identity?.IsAuthenticated == true ? null : profiles.FindGuest(context.Request);
        var now = DateTimeOffset.UtcNow;
        var entry = guest is null ? null : store.Read(ledger => ledger.Pending.Find(p => p.ProfileId == guest && p.IsRetained(now)));
        var attempt = entry?.Delivery;
        var retry = entry is null ? 0 : Math.Max(0, (int)Math.Ceiling((entry.RetryAt - now).TotalSeconds));
        var outcome = attempt?.Outcome == "sending" && attempt.StartedUtc.AddSeconds(30) <= now ? "unknown" : attempt?.Outcome ?? "none";
        return Results.Ok(new { transport = attempt?.Transport, outcome, retryAfterSeconds = retry,
            expiresUtc = entry is { Digest.Length: > 0 } ? (DateTimeOffset?)entry.Expires : null });
    }

    private static async Task<IResult> RequestDelivery(HttpContext context, string guest, Guid? requestId, Registration? initial,
        IdentityStore store, IdentityMail mail)
    {
        var token = IdentityFactors.NewToken();
        var digest = IdentityFactors.Digest(token);
        var now = DateTimeOffset.UtcNow;
        var attempt = new MailAttempt(digest, mail.Transport, "sending", now);
        var pending = store.Change(ledger => Reserve(ledger, guest, requestId, initial, attempt));
        if (pending is null) return Requested();

        var code = IdentityMail.NewVerificationCode();
        while (pending.ProtectedVerificationCode is { } previous && mail.MatchesCode(previous, code))
            code = IdentityMail.NewVerificationCode();
        var result = await mail.Deliver(context, pending.Email, token, attempt.Transport, code);
        var expires = DateTimeOffset.UtcNow.AddMinutes(15);
        var activated = store.Change(ledger =>
        {
            var index = ledger.Pending.FindIndex(p => p.ProfileId == guest && p.Delivery?.Id == digest);
            if (index < 0) return false;
            var current = ledger.Pending[index];
            if (result.Accepted)
                current = current with { Digest = digest, Expires = expires, LocalEnvelope = result.LocalEnvelope,
                    ProtectedVerificationCode = mail.ProtectCode(code), CodeFailures = 0,
                    PasswordHash = initial?.PasswordHash ?? current.PasswordHash };
            ledger.Pending[index] = current with { Delivery = attempt with { Outcome = result.Outcome } };
            return result.Accepted;
        });
        if (activated) RegistrationContinuation.Issue(context, guest, digest, expires);
        return Requested();
    }

    private static Registration? Reserve(IdentityLedger ledger, string guest, Guid? requestId, Registration? initial, MailAttempt attempt)
    {
        var now = attempt.StartedUtc;
        ledger.Pending.RemoveAll(p => !p.IsRetained(now));
        var existing = ledger.Pending.Find(p => p.ProfileId == guest);
        var requestKey = requestId?.ToString("N");
        if (existing is not null && requestKey is not null && existing.RequestIds.ContainsKey(requestKey)) return null;
        if (existing is not null && existing.RetryAt > now)
        {
            if (initial is not null && existing.Email != initial.Email)
            {
                // A corrected address replaces the form's pending intent, retaining the browser's cooldown.
                ledger.Pending.Remove(existing);
                ledger.Pending.Add(initial with { RetryAt = existing.RetryAt });
            }
            return null;
        }
        var pending = initial is null || existing?.Email == initial.Email ? existing : initial;
        if (pending is null) return null;

        foreach (var key in ledger.MailLimits.Where(kv => kv.Value.Start <= now.AddMinutes(-15)).Select(kv => kv.Key).ToArray())
            ledger.MailLimits.Remove(key);
        // Equivalent Gmail aliases share a delivery budget; the account keeps its supplied address.
        var destination = IdentityFactors.Digest(pending.Email.Split('@')[0].Split('+')[0].Replace(".", ""));
        var window = ledger.MailLimits.GetValueOrDefault(destination) ?? new(now, now, 0);
        var allowedAt = window.Count >= 5 ? window.Start.AddMinutes(15) : window.Next;
        // Only this browser's submission starts its visible timer. A shared recipient window is private.
        pending = pending with { RetryAt = now.AddSeconds(30) };
        foreach (var key in pending.RequestIds.Where(kv => kv.Value <= now.AddDays(-1)).Select(kv => kv.Key).ToArray())
            pending.RequestIds.Remove(key);
        if (requestKey is not null) pending.RequestIds[requestKey] = now;
        if (existing is not null) ledger.Pending.Remove(existing);
        if (allowedAt > now)
        {
            ledger.Pending.Add(pending);
            return null;
        }
        ledger.MailLimits[destination] = window with { Count = window.Count + 1, Next = now.AddSeconds(30) };
        ledger.Pending.Add(pending with { Delivery = attempt });
        return pending;
    }

    private static async Task<IResult> Verify(HttpContext context, IdentityRequest request, LocalProfiles profiles, IdentityStore store,
        PasswordHasher<string> passwords, IdentityMail mail)
    {
        var byCode = request.Token is null && request.Code is { Length: 8 } && request.Code.All(char.IsAsciiDigit);
        if ((!byCode && request.Token is not { Length: 64 }) || context.User.Identity?.IsAuthenticated == true) return InvalidVerification();
        var browserGuest = profiles.FindGuest(context.Request);
        var digest = byCode ? null : IdentityFactors.Digest(request.Token!);
        var now = DateTimeOffset.UtcNow;
        var verified = false;
        LoginResult? login = null;
        store.Claim((ledger, economy) =>
        {
            var entry = ledger.Pending.Find(p => p.Expires > now && p.Digest.Length > 0 &&
                (byCode ? p.ProfileId == browserGuest : p.Digest == digest));
            if (entry is null) return false;
            if (byCode)
            {
                if (entry.ProtectedVerificationCode is null || entry.CodeFailures >= 5) return false;
                if (!mail.MatchesCode(entry.ProtectedVerificationCode, request.Code!))
                {
                    ledger.Pending[ledger.Pending.IndexOf(entry)] = entry with { CodeFailures = entry.CodeFailures + 1 };
                    return true;
                }
            }
            else if (!CanConfirm(entry, browserGuest, request.Password, passwords)) return false;
            if (ledger.Users.Any(u => u.Email == entry.Email))
            {
                // A valid mailbox confirmation for an existing address cannot change that account's credentials or assets.
                ledger.Pending.Remove(entry);
                verified = true;
                return true;
            }
            if (ledger.Users.Any(u => u.ProfileId == entry.ProfileId)) return false;
            var accountId = "p_" + IdentityFactors.NewToken();
            economy.Accounts.Add(new EconomyAccount(accountId, 0));
            var account = new PlayerAccount(entry.Email, entry.PasswordHash, accountId) { RegistrationGuest = entry.ProfileId };
            ledger.Users.Add(account);
            if (RegistrationContinuation.Matches(context, browserGuest, entry.ProfileId, entry.Digest))
                login = BeginSession(account, now);
            ledger.Pending.RemoveAll(p => p.ProfileId == entry.ProfileId || p.Email == entry.Email);
            verified = true;
            return true;
        });
        if (!verified) return InvalidVerification();
        RegistrationContinuation.Clear(context);
        if (login is not null) await SignIn(context, login, now);
        return Results.Ok(new { verified = true, signedIn = login is not null });
    }

    private static bool CanConfirm(Registration entry, string? browserGuest, string? password, PasswordHasher<string> passwords) =>
        browserGuest == entry.ProfileId || (password is { Length: >= 12 and <= 128 }
            && passwords.VerifyHashedPassword(entry.Email, entry.PasswordHash, password) != PasswordVerificationResult.Failed);

    private static IResult InvalidVerification() => Results.BadRequest(new { reason = "invalid-or-expired",
        error = "Request a fresh verification code in your registration browser or use a current link with your registration password." });

    private sealed record LoginResult(string? ProfileId = null, string? Session = null, bool RequiresTwoFactor = false);

    private static async Task<IResult> Login(HttpContext context, IdentityRequest request, IdentityStore store,
        PasswordHasher<string> passwords, IdentityFactors factors)
    {
        var email = Gmail(request.Email);
        if (email is null || request.Password is not { Length: > 0 and <= 128 }) return Results.Unauthorized();
        var now = DateTimeOffset.UtcNow;
        var result = store.Change(ledger =>
        {
            var player = ledger.Users.Find(user => user.Email == email);
            if (player is null || player.LockedUntil > now) return new LoginResult();
            if (!CheckPassword(player, request.Password, passwords)) return Failed(player);
            if (player.Authenticator is not null)
            {
                if (request.Code is null && request.RecoveryCode is null) return new LoginResult(RequiresTwoFactor: true);
                if (!factors.Consume(player, request.Code, request.RecoveryCode)) return Failed(player);
            }
            player.Failures = 0;
            return BeginSession(player, now);
        });
        if (result.RequiresTwoFactor) return Results.Json(new { requiresTwoFactor = true }, statusCode: 401);
        if (result.ProfileId is null) return Results.Unauthorized();
        await SignIn(context, result, now);
        return Results.Ok(new { profileId = result.ProfileId });
    }

    private static LoginResult BeginSession(PlayerAccount player, DateTimeOffset now)
    {
        foreach (var key in player.Sessions.Where(s => s.Value <= now).Select(s => s.Key).ToArray()) player.Sessions.Remove(key);
        var session = IdentityFactors.NewToken();
        player.Sessions.Add(session, now.AddDays(7));
        return new LoginResult(player.ProfileId, session);
    }

    private static Task SignIn(HttpContext context, LoginResult result, DateTimeOffset now)
    {
        var principal = new ClaimsPrincipal(new ClaimsIdentity(
            [new Claim(ClaimTypes.NameIdentifier, result.ProfileId!), new Claim(ClaimTypes.Sid, result.Session!)], PlayerIdentity.Scheme));
        return context.SignInAsync(PlayerIdentity.Scheme, principal,
            new AuthenticationProperties { IsPersistent = true, ExpiresUtc = now.AddDays(7) });
    }

    private static LoginResult Failed(PlayerAccount player)
    {
        if (++player.Failures >= 5)
        {
            player.LockedUntil = DateTimeOffset.UtcNow.AddMinutes(5);
            player.Failures = 0;
        }
        return new LoginResult();
    }

    private static async Task<IResult> Logout(HttpContext context, IdentityStore store, RoomDirectory rooms)
    {
        var session = context.User.FindFirstValue(ClaimTypes.Sid);
        if (session is not null && context.User.FindFirstValue(ClaimTypes.NameIdentifier) is { } profileId)
        {
            store.Change(ledger => ledger.Users.Find(u => u.ProfileId == profileId)?.Sessions.Remove(session));
            // The SQLite transaction has committed and released its lock before room admission is synchronized.
            rooms.RevokeSession(profileId, session);
        }
        await context.SignOutAsync(PlayerIdentity.Scheme);
        return Results.NoContent();
    }

    private static IResult Setup(HttpContext context, IdentityRequest request, IdentityStore store,
        PasswordHasher<string> passwords, IdentityFactors factors) =>
        Enroll(context, request, store, passwords, player =>
        {
            var secret = factors.Begin(player);
            var uri = $"otpauth://totp/Prism%20Yard:{Uri.EscapeDataString(player.Email)}?secret={secret}&issuer=Prism%20Yard&digits=6&period=30";
            return Results.Ok(new { secret, otpauthUri = uri });
        });

    private static IResult Enable(HttpContext context, IdentityRequest request, IdentityStore store,
        PasswordHasher<string> passwords, IdentityFactors factors) =>
        Enroll(context, request, store, passwords, player =>
        {
            var step = factors.Match(player.PendingAuthenticator, request.Code, -1);
            if (step < 0) return Results.BadRequest(new { error = "Enter the current authenticator code." });
            player.Authenticator = player.PendingAuthenticator;
            player.PendingAuthenticator = null;
            player.LastStep = step;
            var currentSession = context.User.FindFirstValue(ClaimTypes.Sid);
            foreach (var key in player.Sessions.Keys.Where(k => k != currentSession).ToArray()) player.Sessions.Remove(key);
            return Results.Ok(new { recoveryCodes = IdentityFactors.RecoveryCodes(player) });
        });

    private static IResult Enroll(HttpContext context, IdentityRequest request, IdentityStore store,
        PasswordHasher<string> passwords, Func<PlayerAccount, IResult> action)
    {
        if (context.User.FindFirstValue(ClaimTypes.NameIdentifier) is not { } id || request.Password is not { Length: > 0 and <= 128 })
            return Results.Unauthorized();
        return store.Change(ledger =>
        {
            var player = ledger.Users.Single(u => u.ProfileId == id);
            if (!CheckPassword(player, request.Password, passwords)) return Results.Unauthorized();
            if (player.Authenticator is not null) return Results.Conflict(new { error = "An authenticator is already enabled." });
            return action(player);
        });
    }

    private static bool CheckPassword(PlayerAccount player, string password, PasswordHasher<string> passwords) =>
        passwords.VerifyHashedPassword(player.Email, player.PasswordHash, password) != PasswordVerificationResult.Failed;

    private static string? Gmail(string? input)
    {
        var address = input?.Trim();
        if (address is not { Length: > 0 and <= 254 } || !MailAddress.TryCreate(address, out var mail)
            || mail.Address != address || !mail.Host.Equals("gmail.com", StringComparison.OrdinalIgnoreCase)
            || mail.User.Any(c => !char.IsAsciiLetterOrDigit(c) && c is not ('.' or '+' or '-' or '_'))) return null;
        return address.ToLowerInvariant();
    }

    private static IResult VerificationPage(HttpContext context)
    {
        context.Response.Headers.CacheControl = "no-store";
        context.Response.Headers["Referrer-Policy"] = "no-referrer";
        // Browsers inherit the original fragment when a redirect target omits it.
        return Results.Redirect("/account/");
    }
}
