using System.Buffers.Binary;
using System.Security.Cryptography;
using System.Text;
using Microsoft.AspNetCore.DataProtection;

namespace PrismYard.Server.Identity;

internal sealed class IdentityFactors(IDataProtectionProvider provider)
{
    private readonly IDataProtector protector = provider.CreateProtector("PrismYard.PlayerAuthenticator.v1");
    public static string NewToken() => Convert.ToHexStringLower(RandomNumberGenerator.GetBytes(32));
    public static string Digest(string value) => Convert.ToHexStringLower(SHA256.HashData(Encoding.UTF8.GetBytes(value)));

    public string Begin(PlayerAccount player)
    {
        var secret = RandomNumberGenerator.GetBytes(20);
        player.PendingAuthenticator = Convert.ToBase64String(protector.Protect(secret));
        const string alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ234567";
        var result = new StringBuilder(32);
        var bits = 0;
        var buffer = 0;
        foreach (var value in secret)
        {
            buffer = (buffer << 8) | value;
            bits += 8;
            while (bits >= 5)
            {
                bits -= 5;
                result.Append(alphabet[(buffer >> bits) & 31]);
            }
        }
        return result.ToString();
    }

    public long Match(string? protectedSecret, string? code, long lastStep)
    {
        if (protectedSecret is null || code?.Length != 6 || !code.All(char.IsAsciiDigit)) return -1;
        var key = protector.Unprotect(Convert.FromBase64String(protectedSecret));
        var now = DateTimeOffset.UtcNow.ToUnixTimeSeconds() / 30;
        Span<byte> counter = stackalloc byte[8];
        for (var step = now - 1; step <= now + 1; step++)
        {
            if (step <= lastStep) continue;
            BinaryPrimitives.WriteInt64BigEndian(counter, step);
            var mac = HMACSHA1.HashData(key, counter);
            var offset = mac[^1] & 15;
            var value = BinaryPrimitives.ReadUInt32BigEndian(mac.AsSpan(offset)) & 0x7fffffff;
            var expected = (value % 1_000_000).ToString("D6", System.Globalization.CultureInfo.InvariantCulture);
            if (CryptographicOperations.FixedTimeEquals(Encoding.ASCII.GetBytes(expected), Encoding.ASCII.GetBytes(code))) return step;
        }
        return -1;
    }

    public bool Consume(PlayerAccount player, string? code, string? recovery)
    {
        var step = Match(player.Authenticator, code, player.LastStep);
        if (step >= 0)
        {
            player.LastStep = step;
            return true;
        }
        return recovery is { Length: 24 } && player.RecoveryDigests.Remove(Digest(recovery));
    }

    public static string[] RecoveryCodes(PlayerAccount player)
    {
        var codes = Enumerable.Range(0, 8).Select(_ => Convert.ToHexStringLower(RandomNumberGenerator.GetBytes(12))).ToArray();
        player.RecoveryDigests = codes.Select(Digest).ToList();
        return codes;
    }
}
