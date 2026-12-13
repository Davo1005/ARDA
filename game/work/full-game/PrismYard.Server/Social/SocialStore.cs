using System.Security.Cryptography;
using System.Text;
using System.Text.Json;
using System.Text.Json.Serialization;

namespace PrismYard.Server.Social;

internal sealed record ProfileCard(string ProfileId, string Avatar = "fitter", string Description = "",
    bool AvatarPublic = false, bool DescriptionPublic = false, string? ImageVersion = null)
{
    public bool IsPublic => AvatarPublic || DescriptionPublic;
    public string? AvatarUrl => Avatar == "custom" && ImageVersion != null ? $"/api/social/profiles/{ProfileId}/avatar/{ImageVersion}" : null;
}

internal sealed record ProfileEdit(string? Avatar, string? Description, bool? AvatarPublic, bool? DescriptionPublic, bool? IsPublic);
internal sealed record SocialPair(string From, string To)
{
    internal bool Connects(string a, string b) => (From == a && To == b) || (From == b && To == a);
}
internal sealed record SocialReport(string ReportId, string ReporterId, string SubjectId, string Reason, DateTimeOffset CreatedAt,
    [property: JsonIgnore(Condition = JsonIgnoreCondition.WhenWritingNull)] ReportGame? Game = null);

internal sealed record ReportGame(string Room, int Round, string RoundId);
internal sealed class SocialState
{
    public Dictionary<string, ProfileCard> Profiles { get; set; } = [];
    public List<SocialPair> Requests { get; set; } = [];
    public List<SocialPair> Friends { get; set; } = [];
    public List<SocialPair> Blocks { get; set; } = [];
    public List<SocialPair> Mutes { get; set; } = [];
    public List<SocialReport> Reports { get; set; } = [];

    internal bool Blocked(string a, string b) => Blocks.Any(pair => pair.Connects(a, b));
    internal bool HiddenFrom(string recipient, string sender) =>
        Blocked(recipient, sender) || Mutes.Contains(new SocialPair(recipient, sender));
    internal ProfileCard Card(string id) => Profiles.GetValueOrDefault(id) ?? new ProfileCard(id);
}

internal sealed class SocialStore
{
    private readonly string file;
    private readonly string lockName;
    internal string AvatarDirectory => file + ".avatars";

    internal SocialStore()
    {
        var economyFile = Environment.GetEnvironmentVariable("ECONOMY_DB_PATH");
        var defaultFile = string.IsNullOrWhiteSpace(economyFile)
            ? Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "PrismYard", "full-game", "social.json")
            : economyFile + ".social.json";
        file = Path.GetFullPath(Environment.GetEnvironmentVariable("SOCIAL_DB_PATH") ?? defaultFile);
        Directory.CreateDirectory(Path.GetDirectoryName(file)!);
        var key = OperatingSystem.IsWindows() ? file.ToUpperInvariant() : file;
        lockName = "PrismYardSocial-" + Convert.ToHexString(SHA256.HashData(Encoding.UTF8.GetBytes(key)));
    }

    public SocialState Read()
    {
        if (!File.Exists(file))
        {
            return new SocialState();
        }
        using var stream = new FileStream(file, FileMode.Open, FileAccess.Read, FileShare.ReadWrite | FileShare.Delete);
        return JsonSerializer.Deserialize<SocialState>(stream) ?? throw new InvalidDataException("Cannot read the social account store.");
    }

    public T Update<T>(Func<SocialState, T> change)
    {
        using var mutex = new Mutex(false, lockName);
        try { mutex.WaitOne(); }
        catch (AbandonedMutexException) { /* A prior writer stopped. Only a completed rename is visible. */ }
        try
        {
            var state = Read();
            var result = change(state);
            var temporary = file + "." + Guid.NewGuid().ToString("N") + ".tmp";
            try
            {
                using (var stream = new FileStream(temporary, FileMode.CreateNew, FileAccess.Write, FileShare.None))
                {
                    JsonSerializer.Serialize(stream, state);
                    stream.Flush(flushToDisk: true);
                }
                Commit(temporary);
            }
            finally
            {
                File.Delete(temporary);
            }
            return result;
        }
        finally
        {
            mutex.ReleaseMutex();
        }
    }

    private void Commit(string temporary)
    {
        // The named mutex covers first creation and all subsequent replacements across server processes.
        if (!File.Exists(file))
        {
            File.Move(temporary, file);
            return;
        }

        // ReplaceFile on Windows allows our delete-sharing readers to finish on the previous snapshot.
        // Briefly wait for other readers that did not share delete. Reuse the already serialized transaction.
        for (var attempt = 0; ; attempt++)
        {
            try
            {
                File.Replace(temporary, file, destinationBackupFileName: null);
                return;
            }
            catch (Exception error) when (OperatingSystem.IsWindows() && attempt < 5 &&
                error is IOException or UnauthorizedAccessException && (error.HResult & 0xffff) is 5 or 32 or 33)
            {
                Thread.Sleep(15 << attempt);
            }
        }
    }
}
