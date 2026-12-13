using System.Runtime.InteropServices;
using System.Text.Json;
using PrismYard.Server.Economy;

namespace PrismYard.Server.Identity;

internal sealed record MailAttempt(string Id, string? Transport, string Outcome, DateTimeOffset StartedUtc);
internal sealed record MailWindow(DateTimeOffset Start, DateTimeOffset Next, int Count);
internal sealed record Registration(string Email, string PasswordHash, string ProfileId, string Digest, DateTimeOffset Expires)
{
    public MailAttempt? Delivery { get; init; }
    public string? LocalEnvelope { get; init; }
    public string? ProtectedVerificationCode { get; init; }
    public int CodeFailures { get; init; }
    public DateTimeOffset RetryAt { get; init; }
    public Dictionary<string, DateTimeOffset> RequestIds { get; init; } = [];

    // The verification link expires first. Its browser can still request a replacement.
    public bool IsRetained(DateTimeOffset now) => (Delivery?.StartedUtc ?? Expires) > now.AddDays(-1);
}
internal sealed record PlayerAccount(string Email, string PasswordHash, string ProfileId)
{
    public string? DisplayName { get; set; }
    public string? EquippedModelId { get; set; }
    public string? RegistrationGuest { get; init; }
    public GuestClaimReceipt? GuestClaim { get; set; }
    public string? PendingAuthenticator { get; set; }
    public string? Authenticator { get; set; }
    public long LastStep { get; set; } = -1;
    public List<string> RecoveryDigests { get; set; } = [];
    public Dictionary<string, DateTimeOffset> Sessions { get; init; } = [];
    public int Failures { get; set; }
    public DateTimeOffset LockedUntil { get; set; }
}

internal sealed record GuestClaimReceipt(string ReceiptId, string RequestId, string Choice, string ProfileId);

internal sealed class IdentityLedger
{
    public Dictionary<string, MailWindow> MailLimits { get; init; } = [];
    public List<Registration> Pending { get; init; } = [];
    public List<PlayerAccount> Users { get; init; } = [];
}

internal sealed class IdentityStore
{
    private readonly string path;

    public IdentityStore()
    {
        var configured = Environment.GetEnvironmentVariable("ECONOMY_DB_PATH");
        path = Path.GetFullPath(string.IsNullOrWhiteSpace(configured)
            ? Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "PrismYard", "full-game", "economy.sqlite3")
            : configured);
        Directory.CreateDirectory(Path.GetDirectoryName(path)!);
        using var db = new Connection(path);
        db.Execute("CREATE TABLE IF NOT EXISTS player_identity (id INTEGER PRIMARY KEY CHECK(id=1), ledger TEXT NOT NULL)");
        db.Execute("INSERT OR IGNORE INTO player_identity VALUES(1,'{}')");
    }

    public T Read<T>(Func<IdentityLedger, T> read)
    {
        using var db = new Connection(path);
        return read(db.Load());
    }

    public void RememberAppearance(string profileId, string sessionId, string? selectedName, string modelId)
    {
        if (!PlayerModels.IsSupported(modelId)) return;
        var name = selectedName?.Trim();
        Change(ledger =>
        {
            var account = ledger.Users.Find(u => u.ProfileId == profileId);
            if (account is null || account.Sessions.GetValueOrDefault(sessionId) <= DateTimeOffset.UtcNow) return false;
            account.EquippedModelId = modelId;
            if (name is { Length: > 0 and <= 16 } && !name.Any(char.IsControl))
                account.DisplayName = System.Net.Mail.MailAddress.TryCreate(name, out _) ? null : name;
            return true;
        });
    }

    public T Change<T>(Func<IdentityLedger, T> change)
    {
        using var db = new Connection(path);
        db.Execute("BEGIN IMMEDIATE");
        var ledger = db.Load();
        var result = change(ledger);
        db.Execute("UPDATE player_identity SET ledger=?1 WHERE id=1", JsonSerializer.Serialize(ledger));
        db.Execute("COMMIT");
        return result;
    }

    public bool Claim(Func<IdentityLedger, EconomyState, bool> claim)
    {
        using var db = new Connection(path);
        db.Execute("BEGIN IMMEDIATE");
        var ledger = db.Load();
        var economy = db.LoadRow<EconomyState>("SELECT state_json FROM economy_snapshot WHERE id=1", JsonSerializerOptions.Web);
        if (!claim(ledger, economy)) return false;
        db.Execute("UPDATE economy_snapshot SET state_json=?1 WHERE id=1", JsonSerializer.Serialize(economy, JsonSerializerOptions.Web));
        db.Execute("UPDATE player_identity SET ledger=?1 WHERE id=1", JsonSerializer.Serialize(ledger));
        db.Execute("COMMIT");
        return true;
    }

    private sealed class Connection : IDisposable
    {
        private readonly nint handle;
        public Connection(string path)
        {
            var status = Native.Open(path, out handle, 6, 0);
            try
            {
                Check(status, 0);
                Check(Native.Busy(handle, 15000), 0);
            }
            catch { Dispose(); throw; }
        }

        public void Execute(string sql, string? value = null)
        {
            var command = Prepare(sql);
            try
            {
                if (value is not null) Check(Native.Bind(command, 1, value, -1, -1), 0);
                Check(Native.Step(command), 101);
            }
            finally { Native.FinalizeStatement(command); }
        }

        public IdentityLedger Load() => LoadRow<IdentityLedger>("SELECT ledger FROM player_identity WHERE id=1", null);

        public T LoadRow<T>(string query, JsonSerializerOptions? options) where T : class
        {
            var command = Prepare(query);
            try
            {
                Check(Native.Step(command), 100);
                var json = Marshal.PtrToStringUTF8(Native.Text(command, 0));
                return JsonSerializer.Deserialize<T>(json!, options) ?? throw new InvalidDataException("Could not read the stored profile ledger.");
            }
            finally { Native.FinalizeStatement(command); }
        }

        private nint Prepare(string sql)
        {
            Check(Native.Prepare(handle, sql, -1, out var command, 0), 0);
            return command;
        }
        private static void Check(int actual, int expected)
        {
            if (actual != expected) throw new IOException($"Identity database operation failed (SQLite {actual}).");
        }
        public void Dispose() => Native.Close(handle);
    }

    private static class Native
    {
        private const string Library = "winsqlite3.dll";
        [DllImport(Library, EntryPoint = "sqlite3_open_v2")] internal static extern int Open([MarshalAs(UnmanagedType.LPUTF8Str)] string path, out nint db, int flags, nint vfs);
        [DllImport(Library, EntryPoint = "sqlite3_busy_timeout")] internal static extern int Busy(nint db, int ms);
        [DllImport(Library, EntryPoint = "sqlite3_prepare_v2")] internal static extern int Prepare(nint db, [MarshalAs(UnmanagedType.LPUTF8Str)] string sql, int bytes, out nint command, nint tail);
        [DllImport(Library, EntryPoint = "sqlite3_bind_text")] internal static extern int Bind(nint command, int index, [MarshalAs(UnmanagedType.LPUTF8Str)] string value, int bytes, nint destructor);
        [DllImport(Library, EntryPoint = "sqlite3_step")] internal static extern int Step(nint command);
        [DllImport(Library, EntryPoint = "sqlite3_column_text")] internal static extern nint Text(nint command, int index);
        [DllImport(Library, EntryPoint = "sqlite3_finalize")] internal static extern int FinalizeStatement(nint command);
        [DllImport(Library, EntryPoint = "sqlite3_close")] internal static extern int Close(nint db);
    }
}
