using System.Globalization;
using System.Text.Json;

namespace PrismYard.Server;

internal sealed record PersonalRankedResult(string MatchId, string Outcome, int Before, int After, int Delta);
internal sealed record RankedRating(string Platform, int Rating, PersonalRankedResult? LastResult);

internal sealed class RankedService
{
    private readonly string databasePath;

    public RankedService(IConfiguration config) : this(ResolvePath(config)) { }

    internal RankedService(string path)
    {
        databasePath = Path.GetFullPath(path);
        Directory.CreateDirectory(Path.GetDirectoryName(databasePath)!);
        using var db = new RankedDatabase(databasePath);
        db.Execute("BEGIN IMMEDIATE");
        db.Execute("""
            CREATE TABLE IF NOT EXISTS ranked_matches (
                platform TEXT NOT NULL, match_id TEXT NOT NULL, roster TEXT NOT NULL, result TEXT,
                PRIMARY KEY (platform, match_id))
            """);
        db.Execute("""
            CREATE TABLE IF NOT EXISTS ranked_profiles (
                platform TEXT NOT NULL, profile_id TEXT NOT NULL, rating INTEGER NOT NULL CHECK (rating >= 0),
                last_result TEXT NOT NULL, PRIMARY KEY (platform, profile_id))
            """);
        db.Execute("""
            CREATE TABLE IF NOT EXISTS ranked_pass_delivery (
                platform TEXT NOT NULL, match_id TEXT NOT NULL, delivered INTEGER NOT NULL DEFAULT 0,
                PRIMARY KEY (platform, match_id))
            """);
        // Older ranked stores already contain the immutable result and the original ten accounts.
        db.Execute("""
            INSERT OR IGNORE INTO ranked_pass_delivery (platform,match_id)
            SELECT platform,match_id FROM ranked_matches WHERE result IS NOT NULL
            """);
        db.Execute("COMMIT");
    }

    private static string ResolvePath(IConfiguration config)
    {
        if (!string.IsNullOrWhiteSpace(config["Ranked:StorePath"])) return config["Ranked:StorePath"]!;
        var economy = config["ECONOMY_DB_PATH"];
        return string.IsNullOrWhiteSpace(economy)
            ? Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "PrismYard", "full-game", "ranked.sqlite3")
            : Path.ChangeExtension(economy, "ranked.sqlite3");
    }

    internal void BeginMatch(string platform, string matchId, IReadOnlyList<RankedMember> roster)
    {
        ValidateMatch(platform, matchId);
        RankedRules.ValidateRoster(roster);
        var members = roster.OrderBy(member => member.ProfileId, StringComparer.Ordinal).ToArray();
        var json = JsonSerializer.Serialize(members);
        using var db = new RankedDatabase(databasePath);
        db.Execute("BEGIN IMMEDIATE");
        db.Execute("INSERT OR IGNORE INTO ranked_matches (platform,match_id,roster) VALUES (?1,?2,?3)", platform, matchId, json);
        if (db.Scalar("SELECT roster FROM ranked_matches WHERE platform=?1 AND match_id=?2", platform, matchId) != json)
            throw new InvalidOperationException("A ranked match cannot replace its original roster.");
        db.Execute("COMMIT");
    }

    internal RankedResult CompleteMatch(string platform, string matchId, string? winner)
    {
        ValidateMatch(platform, matchId);
        if (winner is not (null or "cyan" or "amber")) throw new ArgumentException("Unknown ranked winner.", nameof(winner));
        using var db = new RankedDatabase(databasePath);
        db.Execute("BEGIN IMMEDIATE");
        var completed = db.Scalar("SELECT result FROM ranked_matches WHERE platform=?1 AND match_id=?2", platform, matchId);
        if (completed is not null)
        {
            db.Execute("COMMIT");
            return JsonSerializer.Deserialize<RankedResult>(completed)!;
        }
        var storedRoster = db.Scalar("SELECT roster FROM ranked_matches WHERE platform=?1 AND match_id=?2", platform, matchId)
            ?? throw new InvalidOperationException("Finishing a ranked match requires its original starting roster.");
        var roster = JsonSerializer.Deserialize<RankedMember[]>(storedRoster)!;
        var changes = new List<RankedChange>(roster.Length);
        foreach (var member in roster)
        {
            var before = ReadRating(db, platform, member.ProfileId);
            var after = RankedRules.RatingAfter(before, member.Team, winner);
            var outcome = winner is null ? "draw" : winner == member.Team ? "win" : "loss";
            var personal = new PersonalRankedResult(matchId, outcome, before, after, after - before);
            db.Execute("""
                INSERT OR REPLACE INTO ranked_profiles (platform,profile_id,rating,last_result)
                VALUES (?1,?2,?3,?4)
                """, platform, member.ProfileId, after.ToString(CultureInfo.InvariantCulture), JsonSerializer.Serialize(personal));
            changes.Add(new(member.ProfileId, member.Team, before, after));
        }
        var result = new RankedResult(platform, matchId, winner, changes.ToArray());
        db.Execute("UPDATE ranked_matches SET result=?3 WHERE platform=?1 AND match_id=?2", platform, matchId, JsonSerializer.Serialize(result));
        db.Execute("INSERT INTO ranked_pass_delivery (platform,match_id) VALUES (?1,?2)", platform, matchId);
        db.Execute("COMMIT");
        return result;
    }

    internal bool DeliverPass(string platform, string matchId, Action<string, string, IReadOnlyCollection<string>> deliver)
    {
        using var db = new RankedDatabase(databasePath);
        var json = db.Scalar("""
            SELECT m.result FROM ranked_matches m JOIN ranked_pass_delivery d USING(platform,match_id)
            WHERE m.platform=?1 AND m.match_id=?2 AND d.delivered=0
            """, platform, matchId);
        if (json is null) return false;
        var original = JsonSerializer.Deserialize<RankedResult>(json)!;
        // A crash after the Pass commit leaves this pending. Pass deduplicates by account, season and match.
        deliver(platform, matchId, original.Changes.Select(c => c.ProfileId).ToArray());
        db.Execute("UPDATE ranked_pass_delivery SET delivered=1 WHERE platform=?1 AND match_id=?2", platform, matchId);
        return true;
    }

    internal void RecoverPass(Action<string, string, IReadOnlyCollection<string>> deliver, CancellationToken token)
    {
        using var db = new RankedDatabase(databasePath);
        for (var count = 0; count < 64 && !token.IsCancellationRequested; count++)
        {
            var pending = db.Scalar("SELECT match_id FROM ranked_pass_delivery WHERE platform='web' AND delivered=0 ORDER BY rowid LIMIT 1");
            if (pending is null) break;
            DeliverPass("web", pending, deliver);
        }
    }

    internal RankedRating GetRating(string platform, string profileId)
    {
        ArgumentException.ThrowIfNullOrWhiteSpace(profileId);
        using var db = new RankedDatabase(databasePath);
        var json = db.Scalar("SELECT last_result FROM ranked_profiles WHERE platform=?1 AND profile_id=?2", platform, profileId);
        var last = json is null ? null : JsonSerializer.Deserialize<PersonalRankedResult>(json);
        return new(platform, last?.After ?? RankedRules.StartingRating, last);
    }

    private static int ReadRating(RankedDatabase db, string platform, string id)
    {
        var rating = db.Scalar("SELECT rating FROM ranked_profiles WHERE platform=?1 AND profile_id=?2", platform, id);
        return rating is null ? RankedRules.StartingRating : int.Parse(rating, CultureInfo.InvariantCulture);
    }

    private static void ValidateMatch(string platform, string matchId)
    {
        if (platform != "web") throw new InvalidOperationException("Only server-hosted web ranked matches are available.");
        ArgumentException.ThrowIfNullOrWhiteSpace(matchId);
    }
}
