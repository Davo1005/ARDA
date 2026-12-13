using System.Net;
using System.Net.Mail;
using System.Net.Sockets;
using System.Security.Cryptography;
using System.Globalization;
using System.Text;
using Microsoft.AspNetCore.DataProtection;

namespace PrismYard.Server.Identity;

internal sealed record LocalMessage(string VerificationUrl, DateTimeOffset Expires, string Subject);
internal sealed record MailResult(string Outcome, string? LocalEnvelope = null)
{
    public bool Accepted => Outcome is "local-ready" or "smtp-accepted";
}

internal sealed class IdentityMail(IConfiguration config, IDataProtectionProvider protection)
{
    private readonly IDataProtector mailbox = protection.CreateProtector("PrismYard.Identity.LocalMailbox.v1");
    private readonly IDataProtector verificationCodes = protection.CreateProtector("ARDA.Identity.RegistrationCode.v1");
    internal static string NewVerificationCode() =>
        RandomNumberGenerator.GetInt32(100_000_000).ToString("D8", CultureInfo.InvariantCulture);

    internal string ProtectCode(string code) => verificationCodes.Protect(code);

    internal bool MatchesCode(string protectedCode, string code)
    {
        try
        {
            var expected = verificationCodes.Unprotect(protectedCode);
            return CryptographicOperations.FixedTimeEquals(Encoding.ASCII.GetBytes(expected), Encoding.ASCII.GetBytes(code));
        }
        catch (CryptographicException) { return false; }
    }
    internal const string VerificationSubject = "Verify your ARDA account";
    public string? Transport => (config["Identity:Mail:Mode"] ?? "Smtp").ToLowerInvariant() switch
    {
        "loopback" => "loopback",
        "localsmtp" => "local-smtp",
        "smtp" => "smtp",
        _ => null
    };

    public bool IsLocal(HttpContext context) => Transport == "loopback" && LoopbackRequest(context);

    private static bool LoopbackRequest(HttpContext context) =>
        context.Connection.RemoteIpAddress is { } remote && IPAddress.IsLoopback(remote)
        && context.Connection.LocalIpAddress is { } local && IPAddress.IsLoopback(local)
        && (context.Request.Host.Host.Equals("localhost", StringComparison.OrdinalIgnoreCase)
            || IPAddress.TryParse(context.Request.Host.Host.Trim('[', ']'), out var host) && IPAddress.IsLoopback(host));

    public LocalMessage[] Read(Registration? entry)
    {
        if (entry?.LocalEnvelope is null || entry.Expires <= DateTimeOffset.UtcNow) return [];
        try { return [new(mailbox.Unprotect(entry.LocalEnvelope), entry.Expires, VerificationSubject)]; }
        catch (CryptographicException) { return []; }
    }

    public async Task<MailResult> Deliver(HttpContext context, string email, string token, string? transport, string? code = null)
    {
        var settings = config.GetSection("Identity:Mail");
        if (!DeliveryAllowed(context, email, settings)) return new("unavailable");
        var requestOrigin = $"{context.Request.Scheme}://{context.Request.Host}";
        if (transport == "loopback")
            return IsLocal(context) ? new("local-ready", mailbox.Protect(Link(requestOrigin, token))) : new("unavailable");

        var local = transport == "local-smtp";
        if (local && (!LoopbackRequest(context) || !IPAddress.TryParse(settings["Host"], out var address) || !IPAddress.IsLoopback(address)))
            return new("unavailable");
        var origin = local ? requestOrigin : settings["PublicOrigin"];
        Uri? uri = null;
        if (!string.IsNullOrWhiteSpace(origin) && (!Uri.TryCreate(origin, UriKind.Absolute, out uri)
            || (!local && uri.Scheme != Uri.UriSchemeHttps) || uri.UserInfo.Length != 0
            || uri.PathAndQuery != "/" || uri.Fragment.Length != 0))
            return new("unavailable");
        if ((!local && transport != "smtp") || (uri is null && code is null) || string.IsNullOrWhiteSpace(settings["Host"])
            || !MailAddress.TryCreate(settings["From"], out var sender)
            || !int.TryParse(settings["Port"] ?? "587", out var port) || port is < 1 or > 65535)
            return new("unavailable");

        try
        {
            using var smtp = new SmtpClient(settings["Host"], port) { EnableSsl = !local };
            if (!local && !string.IsNullOrEmpty(settings["User"]))
                smtp.Credentials = new NetworkCredential(settings["User"], settings["Password"]);
            using var message = new MailMessage(sender, new MailAddress(email))
            {
                Subject = VerificationSubject,
                Body = VerificationBody(code, uri, token)
            };
            // A browser disconnect does not cancel an already submitted delivery.
            using var timeout = new CancellationTokenSource(TimeSpan.FromSeconds(12));
            await smtp.SendMailAsync(message, timeout.Token);
            return new("smtp-accepted");
        }
        catch (SmtpException error) when ((int)error.StatusCode is >= 400 and < 600) { return new("rejected"); }
        catch (SmtpFailedRecipientException) { return new("rejected"); }
        catch (SmtpException error)
        {
            var cause = error.GetBaseException();
            if (cause is SocketException { SocketErrorCode: SocketError.ConnectionRefused or SocketError.HostNotFound
                or SocketError.NetworkUnreachable or SocketError.HostUnreachable }
                or System.Security.Authentication.AuthenticationException) return new("unavailable");
            // No final SMTP reply was seen. The remote side may already have accepted DATA.
            return new("unknown");
        }
        catch (OperationCanceledException) { return new("unknown"); }
        catch (Exception error) when (error is ArgumentException or InvalidOperationException or FormatException) { return new("unavailable"); }
    }

    private static bool DeliveryAllowed(HttpContext context, string email, IConfiguration settings)
    {
        var recipient = settings["AllowedRecipient"];
        var origin = settings["RestrictedOrigin"];
        if (recipient is null && origin is null) return true;
        if (!string.Equals(recipient?.Trim(), email, StringComparison.OrdinalIgnoreCase)
            || !Uri.TryCreate(origin, UriKind.Absolute, out var allowed)
            || allowed.Scheme is not ("http" or "https") || allowed.UserInfo.Length != 0
            || allowed.PathAndQuery != "/" || allowed.Fragment.Length != 0)
            return false;

        var request = context.Request;
        var host = request.Host.Host.Trim('[', ']');
        var port = request.Host.Port ?? (request.IsHttps ? 443 : 80);
        if (!string.Equals(request.Scheme, allowed.Scheme, StringComparison.OrdinalIgnoreCase)
            || !string.Equals(host, allowed.IdnHost, StringComparison.OrdinalIgnoreCase)
            || port != allowed.Port || context.Connection.LocalPort != allowed.Port)
            return false;
        if (allowed.IsLoopback && !LoopbackRequest(context)) return false;
        return !IPAddress.TryParse(allowed.IdnHost, out var ip)
            || context.Connection.LocalIpAddress?.MapToIPv6().Equals(ip.MapToIPv6()) == true;
    }

    private static string VerificationBody(string? code, Uri? origin, string token)
    {
        var body = "A registration was requested for ARDA.";
        if (code is not null)
            body += "\nEnter this code on the registration page in the browser where you started: " + code;
        if (origin is not null)
            body += "\nYou can also open this link. In another browser enter the registration password.\n"
                + Link(origin.GetLeftPart(UriPartial.Authority), token);
        return body + "\nThe confirmation expires in 15 minutes.";
    }

    private static string Link(string origin, string token) => origin + "/account/#token=" + token;
}
