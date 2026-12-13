using System.Globalization;
using System.Runtime.InteropServices;
using Microsoft.Extensions.Configuration;

namespace PrismYard.Server.Moderation;

internal sealed record ModerationAuditEntry(long Id, string Actor, string Target, string Action, string Reason,
    DateTimeOffset Utc, string? Room, int? Round, string? Rule, string? RoundId = null, string? CaseId = null,
    string? ReportId = null, string? Assignee = null);

internal sealed record ModerationChange(bool Changed, string Role, bool IsBanned, ModerationAuditEntry? Audit, string? CaseId = null);

internal sealed record ModerationCaseView(string CaseId, string Scope, string Reason, DateTimeOffset StartedUtc,
    DateTimeOffset ReviewUtc, DateTimeOffset? EndedUtc, string Status, string AppealStatus, string? AppealReason,
    string? DecisionReason, DateTimeOffset? DecidedUtc, string Notification, DateTimeOffset? ExpiresUtc);

internal sealed record ModerationReviewCase(string Target, ModerationCaseView Case);
internal sealed record ModerationLiveSignal(string PlayerId, string Rule, string Reason, DateTimeOffset Utc);
internal sealed record ModerationDecisionAssignment(string Assignee, string Room, string ReportId, string Target);

internal sealed class ModerationException(int statusCode, string message) : Exception(message)
{
    public int StatusCode { get; } = statusCode;
}

internal sealed class ModerationStore : IDisposable
{
    private const string AuditColumns = "id, actor, target, action, reason, utc, room, round, rule, round_id, case_id, report_id, assignee";
    private const string CaseColumns = "case_id,target,moderator,room,reason,started,review_at,ended,appeal_status,appeal_reason,decision_reason,decided,reviewer,expires,close_kind,report_id";
    private const int ReadLimit = 100;
    private const int SignalLimit = 2048;
    private readonly string path;
    private readonly TimeSpan reviewInterval;
    private readonly Timer expiryTimer;

    public ModerationStore(IConfiguration configuration)
    {
        var configured = configuration["Moderation:StorePath"];
        var economyFile = configuration["ECONOMY_DB_PATH"] ?? Environment.GetEnvironmentVariable("ECONOMY_DB_PATH");
        var defaultPath = string.IsNullOrWhiteSpace(economyFile)
            ? Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "PrismYard", "full-game", "moderation.sqlite3")
            : economyFile + ".moderation.sqlite3";
        path = Path.GetFullPath(string.IsNullOrWhiteSpace(configured) ? defaultPath : configured);
        var hours = configuration.GetValue<int?>("Moderation:ReviewAfterHours") ?? 24;
        if (hours is < 1 or > 8760) throw new InvalidDataException("Moderation review interval must be between 1 and 8760 hours.");
        reviewInterval = TimeSpan.FromHours(hours);
        Directory.CreateDirectory(Path.GetDirectoryName(path)!);
        Write(db =>
        {
            db.Execute("""
                CREATE TABLE IF NOT EXISTS moderation_profiles (
                    id TEXT PRIMARY KEY NOT NULL, role TEXT NOT NULL CHECK(role IN ('owner','admin','player')), ban_reason TEXT)
                """);
            db.Execute("CREATE UNIQUE INDEX IF NOT EXISTS moderation_single_owner ON moderation_profiles(role) WHERE role='owner'");
            db.Execute("""
                CREATE TABLE IF NOT EXISTS moderation_audit (
                    id INTEGER PRIMARY KEY, actor TEXT NOT NULL, target TEXT NOT NULL, action TEXT NOT NULL,
                    reason TEXT NOT NULL, utc TEXT NOT NULL, room TEXT, round INTEGER, rule TEXT)
                """);
            db.Execute("CREATE INDEX IF NOT EXISTS moderation_signal_lookup ON moderation_audit(target,room,round,id) WHERE action='fair-play-signal'");
            db.Execute("CREATE INDEX IF NOT EXISTS moderation_signal_age ON moderation_audit(id) WHERE action='fair-play-signal'");
            var columns = new HashSet<string>(StringComparer.Ordinal);
            using (var info = db.Prepare("PRAGMA table_info(moderation_audit)"))
            {
                while (info.Read()) columns.Add(info.Text(1)!);
            }
            if (!columns.Contains("round_id")) db.Execute("ALTER TABLE moderation_audit ADD COLUMN round_id TEXT");
            if (!columns.Contains("case_id")) db.Execute("ALTER TABLE moderation_audit ADD COLUMN case_id TEXT");
            if (!columns.Contains("report_id")) db.Execute("ALTER TABLE moderation_audit ADD COLUMN report_id TEXT");
            if (!columns.Contains("assignee")) db.Execute("ALTER TABLE moderation_audit ADD COLUMN assignee TEXT");
            if (!columns.Contains("source_player")) db.Execute("ALTER TABLE moderation_audit ADD COLUMN source_player TEXT");
            db.Execute("CREATE INDEX IF NOT EXISTS moderation_live_signals ON moderation_audit(room,round,round_id,id) WHERE action='fair-play-signal'");
            db.Execute("CREATE TABLE IF NOT EXISTS moderation_rooms (profile TEXT PRIMARY KEY NOT NULL, room TEXT NOT NULL)");
            db.Execute("CREATE TABLE IF NOT EXISTS moderation_assignments (report_id TEXT PRIMARY KEY NOT NULL,assignee TEXT NOT NULL,room TEXT NOT NULL,target TEXT NOT NULL)");
            db.Execute("""
                CREATE TABLE IF NOT EXISTS moderation_cases (
                    case_id TEXT PRIMARY KEY NOT NULL, target TEXT NOT NULL, moderator TEXT NOT NULL, room TEXT, report_id TEXT,
                    reason TEXT NOT NULL, started TEXT NOT NULL, review_at TEXT NOT NULL, ended TEXT,
                    appeal_status TEXT NOT NULL DEFAULT 'none', appeal_reason TEXT, decision_reason TEXT, decided TEXT, reviewer TEXT,
                    expires TEXT, close_kind TEXT)
                """);
            db.Execute("CREATE UNIQUE INDEX IF NOT EXISTS moderation_active_case ON moderation_cases(target) WHERE ended IS NULL");
            db.Execute("CREATE INDEX IF NOT EXISTS moderation_case_by_target ON moderation_cases(target)");
            db.Execute("CREATE INDEX IF NOT EXISTS moderation_due ON moderation_cases(expires) WHERE ended IS NULL AND expires IS NOT NULL");
            MigrateActiveBans(db);
            return true;
        }, handleExpiry: false);
        expiryTimer = new Timer(_ =>
        {
            try { ReconcileExpiry(); }
            catch (IOException error) { System.Diagnostics.Trace.TraceError("Moderation expiry check failed: {0}", error.Message); }
        }, null, TimeSpan.FromSeconds(1), TimeSpan.FromSeconds(1));
    }

    public string RoleOf(string id) => ReadProfile(id).Role;
    public bool IsBanned(string id) => BanReason(id) is not null;
    public string? BanReason(string id) => ReadProfile(id).BanReason;

    public bool EnsureOwner(string target)
    {
        ValidateId(target);
        return Write(db =>
        {
            using (var owner = db.Prepare("SELECT id FROM moderation_profiles WHERE role='owner'"))
            {
                if (owner.Read()) return owner.Text(0) == target;
            }
            EnsureProfile(db, target);
            db.Execute("UPDATE moderation_profiles SET role='owner' WHERE id=?1", target);
            Append(db, "system:bootstrap", target, "owner-bootstrap", "Configured owner bootstrap.", DateTimeOffset.UtcNow);
            return true;
        });
    }

    public ModerationChange SetAdmin(string actor, string target, bool enabled, string reason, string? room = null)
    {
        ValidateId(actor);
        ValidateId(target);
        reason = ValidateReason(reason);
        var assignedRoom = enabled && room is not null ? RoomKey(room, 1) : null;
        return Write(db =>
        {
            RequireOwner(db, actor);
            var subject = Profile(db, target);
            if (subject.Role == "owner")
            {
                throw new ModerationException(403, "The owner cannot be reassigned.");
            }
            var role = enabled ? "admin" : "player";
            var currentRoom = AssignedRoom(db, target);
            if (role == subject.Role && currentRoom == assignedRoom)
            {
                return new ModerationChange(false, role, subject.BanReason is not null, null);
            }
            EnsureProfile(db, target);
            db.Execute("UPDATE moderation_profiles SET role=?2 WHERE id=?1", target, role);
            db.Execute("DELETE FROM moderation_rooms WHERE profile=?1", target);
            db.Execute("DELETE FROM moderation_assignments WHERE assignee=?1", target);
            if (assignedRoom is not null)
            {
                db.Execute("INSERT INTO moderation_rooms(profile,room) VALUES(?1,?2)", target, assignedRoom);
            }
            // End all review access with the grant. Audit entries preserve the historical decision maker.
            db.Execute("UPDATE moderation_cases SET reviewer=NULL WHERE reviewer=?1", target);
            var audit = Append(db, actor, target, enabled ? "admin-grant" : "admin-revoke", reason, DateTimeOffset.UtcNow, assignedRoom ?? currentRoom);
            return new ModerationChange(true, role, subject.BanReason is not null, audit);
        });
    }

    public bool CanViewRoom(string actor, string room)
    {
        ValidateId(actor);
        var key = RoomKey(room, 1);
        using var db = OpenRead();
        return MayReadRoom(db, actor, key);
    }

    public string? AssignedRoomOf(string profileId)
    {
        ValidateId(profileId);
        using var db = OpenRead();
        return Profile(db, profileId) is ("admin", null) ? AssignedRoom(db, profileId) : null;
    }

    public ModerationDecisionAssignment AssignDecision(string owner, string assignee, string room, string reportId, string target, string reason)
    {
        ValidateId(owner);
        ValidateId(assignee);
        ValidateId(target);
        ValidateId(reportId);
        var key = RoomKey(room, 1);
        reason = ValidateReason(reason);
        return Write(db =>
        {
            RequireOwner(db, owner);
            if (assignee == target || Profile(db, assignee) is not ("admin", null) || AssignedRoom(db, assignee) != key
                || Profile(db, target).Role != "player")
                throw new ModerationException(403, "Assign a room moderator to a player in that report.");
            var result = new ModerationDecisionAssignment(assignee, key, reportId, target);
            using (var existing = db.Prepare("SELECT room,target,assignee FROM moderation_assignments WHERE report_id=?1", reportId))
            {
                if (existing.Read())
                {
                    if (existing.Text(0) != key || existing.Text(1) != target)
                        throw new ModerationException(409, "The report already identifies a different room or target.");
                    if (existing.Text(2) == assignee) return result;
                }
            }
            db.Execute("INSERT OR REPLACE INTO moderation_assignments(report_id,assignee,room,target) VALUES(?1,?2,?3,?4)", reportId, assignee, key, target);
            Append(db, owner, target, "decision-assigned", reason, DateTimeOffset.UtcNow, key, reportId: reportId, assignee: assignee);
            return result;
        });
    }

    public bool CanDecide(string actor, string room, string reportId, string target)
    {
        ValidateId(actor);
        ValidateId(reportId);
        ValidateId(target);
        using var db = OpenRead();
        return MayDecide(db, actor, RoomKey(room, 1), reportId, target);
    }

    public ModerationChange SetBan(string actor, string target, bool enabled, string reason, string? room = null, string? reportId = null,
        DateTimeOffset? expiresUtc = null)
    {
        ValidateId(actor);
        ValidateId(target);
        reason = ValidateReason(reason);
        var key = room is null ? null : RoomKey(room, 1);
        if (reportId is not null && !ValidKey(reportId, 128)) throw new ModerationException(400, "Invalid moderation report ID.");
        return Write(db =>
        {
            var caller = Profile(db, actor);
            var subject = Profile(db, target);
            if (caller.BanReason is not null || caller.Role == "player" || target == actor || subject.Role == "owner"
                || (caller.Role == "admin" && subject.Role == "admin"))
                throw new ModerationException(403, "The current role cannot moderate this target.");
            var active = ActiveCase(db, target);
            if (caller.Role == "admin")
            {
                var assigned = AssignedRoom(db, actor);
                if (assigned is null || (enabled && (assigned != key || reportId is null || !MayDecide(db, actor, key!, reportId, target)))
                    || (active is not null && (active.ReportId is null || !MayDecide(db, actor, active.Room!, active.ReportId, target)))
                    || (!enabled && active is null))
                    throw new ModerationException(403, "This target or case is outside the assigned room.");
            }
            if (enabled == (active is not null)) return new ModerationChange(false, subject.Role, enabled, null, active?.View.CaseId);
            if (!enabled && active!.View.AppealStatus == "pending")
                throw new ModerationException(409, "This pending appeal requires an independent review decision.");
            var now = DateTimeOffset.UtcNow;
            if (enabled && expiresUtc <= now) throw new ModerationException(400, "The ban expiry must be in the future.");
            var caseId = enabled ? CreateCase(db, actor, target, key, reportId, reason, now, expiresUtc) : active!.View.CaseId;
            EnsureProfile(db, target);
            db.Execute("UPDATE moderation_profiles SET ban_reason=?2 WHERE id=?1", target, enabled ? reason : null);
            if (!enabled)
            {
                db.Execute("UPDATE moderation_cases SET ended=?2,decided=?2,decision_reason=?3,close_kind='lifted' WHERE case_id=?1", caseId, Stamp(now), reason);
            }
            var audit = Append(db, actor, target, enabled ? "ban" : "unban", reason, now, active?.Room ?? key, caseId: caseId);
            return new ModerationChange(true, subject.Role, enabled, audit, caseId);
        });
    }

    public ModerationCaseView? OwnCase(string profileId)
    {
        ValidateId(profileId);
        using var db = OpenRead();
        using var query = db.Prepare($"SELECT {CaseColumns} FROM moderation_cases WHERE target=?1 ORDER BY rowid DESC LIMIT 1", profileId);
        return query.Read() ? CaseRow(query).View : null;
    }

    public ModerationCaseView Appeal(string profileId, string caseId, string reason)
    {
        ValidateId(profileId);
        ValidateId(caseId);
        reason = ValidateReason(reason);
        return Write(db =>
        {
            var item = FindCase(db, caseId);
            if (item.Target != profileId) throw MissingCase();
            if (item.View.AppealStatus != "none")
            {
                if (item.View.AppealReason == reason) return item.View;
                throw new ModerationException(409, "An appeal has already been submitted for this case.");
            }
            if (item.View.EndedUtc is not null) throw new ModerationException(409, "Only an active restriction can be appealed.");
            db.Execute("UPDATE moderation_cases SET appeal_status='pending',appeal_reason=?2 WHERE case_id=?1", caseId, reason);
            Append(db, profileId, profileId, "appeal-submitted", reason, DateTimeOffset.UtcNow, item.Room, caseId: caseId);
            return FindCase(db, caseId).View;
        });
    }

    public ModerationCaseView AssignReviewer(string owner, string caseId, string reviewer, string reason)
    {
        ValidateId(owner);
        ValidateId(caseId);
        ValidateId(reviewer);
        reason = ValidateReason(reason);
        return Write(db =>
        {
            RequireOwner(db, owner);
            var item = FindCase(db, caseId);
            if (item.View.AppealStatus != "pending") throw new ModerationException(409, "Assignment requires a pending appeal.");
            if (reviewer == item.Moderator || reviewer == item.Target || Profile(db, reviewer) is not ("admin", null)
                || AssignedRoom(db, reviewer) is not null)
                throw new ModerationException(403, "Assign an independent, active review-only administrator.");
            if (item.Reviewer == reviewer) return item.View;
            db.Execute("UPDATE moderation_cases SET reviewer=?2 WHERE case_id=?1", caseId, reviewer);
            Append(db, owner, item.Target, "review-assigned", reason, DateTimeOffset.UtcNow, item.Room, caseId: caseId, assignee: reviewer);
            return item.View;
        });
    }

    public IReadOnlyList<ModerationReviewCase> PendingAppeals(string actor)
    {
        ValidateId(actor);
        using var db = OpenRead();
        var caller = RequireModerator(db, actor);
        using var query = db.Prepare($"""
            SELECT {CaseColumns} FROM moderation_cases WHERE appeal_status='pending' AND (?1='owner' OR reviewer=?2)
            ORDER BY rowid DESC LIMIT {ReadLimit}
            """, caller, actor);
        var cases = new List<ModerationReviewCase>();
        while (query.Read())
        {
            var item = CaseRow(query);
            cases.Add(new(item.Target, item.View));
        }
        return cases;
    }

    public ModerationCaseView ReviewAppeal(string actor, string caseId, bool lift, string reason)
    {
        ValidateId(actor);
        ValidateId(caseId);
        reason = ValidateReason(reason);
        return Write(db =>
        {
            var caller = RequireModerator(db, actor);
            var item = FindCase(db, caseId);
            if (caller != "admin" || item.Moderator == actor || item.Target == actor || item.Reviewer != actor
                || AssignedRoom(db, actor) is not null)
                throw new ModerationException(403, "Only the independently assigned reviewer can decide this appeal.");
            var verdict = lift ? "granted" : "upheld";
            if (item.View.AppealStatus != "pending")
            {
                if (item.View.AppealStatus == verdict && item.View.DecisionReason == reason) return item.View;
                throw new ModerationException(409, "The appeal is not awaiting a decision.");
            }
            var now = DateTimeOffset.UtcNow;
            db.Execute("UPDATE moderation_cases SET appeal_status=?2,decision_reason=?3,decided=?4 WHERE case_id=?1", caseId, verdict, reason, Stamp(now));
            // An expired, older case may still have a pending appeal; it must never clear a newer restriction.
            if (lift && item.View.EndedUtc is null)
            {
                db.Execute("UPDATE moderation_profiles SET ban_reason=NULL WHERE id=?1", item.Target);
                db.Execute("UPDATE moderation_cases SET ended=?2,close_kind='lifted' WHERE case_id=?1", caseId, Stamp(now));
            }
            Append(db, actor, item.Target, lift ? "unban" : "appeal-upheld", reason, now, item.Room, caseId: caseId);
            return FindCase(db, caseId).View;
        });
    }

    private sealed record CaseData(string Target, string Moderator, string? Room, string? Reviewer, string? ReportId, ModerationCaseView View);

    private string CreateCase(Database db, string moderator, string target, string? room, string? reportId,
        string reason, DateTimeOffset started, DateTimeOffset? expiresUtc)
    {
        var id = Guid.NewGuid().ToString("N");
        db.Execute("""
            INSERT INTO moderation_cases(case_id,target,moderator,room,report_id,reason,started,review_at,expires)
            VALUES(?1,?2,?3,?4,?5,?6,?7,?8,?9)
            """, id, target, moderator, room, reportId, reason, Stamp(started), Stamp(started + reviewInterval),
            expiresUtc is { } end ? Stamp(end) : null);
        return id;
    }

    private static CaseData CaseRow(Statement row)
    {
        var status = row.Text(14) ?? "active";
        var appeal = row.Text(8)!;
        var notice = (status, appeal) switch
        {
            ("expired", _) => "Your game-room restriction has expired.",
            ("lifted", _) => "Your game-room restriction has been lifted.",
            (_, "upheld") => "Your appeal was reviewed. The restriction remains in effect.",
            (_, "pending") => "Your appeal is awaiting independent review.",
            _ => "Your game-room access is restricted. You can appeal this decision."
        };
        var view = new ModerationCaseView(row.Text(0)!, "game-rooms", row.Text(4)!, ParseStamp(row.Text(5)!)!.Value,
            ParseStamp(row.Text(6)!)!.Value, ParseStamp(row.Text(7)), status, appeal, row.Text(9), row.Text(10),
            ParseStamp(row.Text(11)), notice, ParseStamp(row.Text(13)));
        return new(row.Text(1)!, row.Text(2)!, row.Text(3), row.Text(12), row.Text(15), view);
    }

    private static CaseData FindCase(Database db, string id)
    {
        using var query = db.Prepare($"SELECT {CaseColumns} FROM moderation_cases WHERE case_id=?1", id);
        return query.Read() ? CaseRow(query) : throw MissingCase();
    }

    private static ModerationException MissingCase() => new(404, "Moderation case was not found.");

    private static CaseData? ActiveCase(Database db, string id)
    {
        using var query = db.Prepare($"SELECT {CaseColumns} FROM moderation_cases WHERE target=?1 AND ended IS NULL", id);
        return query.Read() ? CaseRow(query) : null;
    }

    private void MigrateActiveBans(Database db)
    {
        // A pre-case ban keeps its original reason, moderator and timestamp.
        using var pending = db.Prepare("""
            SELECT p.id,p.ban_reason,a.actor,a.utc,a.id FROM moderation_profiles p
            LEFT JOIN moderation_audit a ON a.id=(SELECT max(id) FROM moderation_audit WHERE target=p.id AND action='ban')
            WHERE p.ban_reason IS NOT NULL AND NOT EXISTS (SELECT 1 FROM moderation_cases c WHERE c.target=p.id AND c.ended IS NULL)
            """);
        var oldBans = new List<(string Target,string Reason,string? Actor,string? Utc,string? AuditId)>();
        while (pending.Read()) oldBans.Add((pending.Text(0)!,pending.Text(1)!,pending.Text(2),pending.Text(3),pending.Text(4)));
        foreach (var entry in oldBans)
        {
            var caseId = CreateCase(db, entry.Actor ?? "system:migration", entry.Target, null, null, entry.Reason,
                ParseStamp(entry.Utc) ?? DateTimeOffset.UtcNow, null);
            db.Execute("UPDATE moderation_audit SET case_id=?2 WHERE id=?1", entry.AuditId, caseId);
        }
    }

    private static string Stamp(DateTimeOffset time) => time.ToUniversalTime().ToString("O", CultureInfo.InvariantCulture);
    private static DateTimeOffset? ParseStamp(string? text) => text is null ? null : DateTimeOffset.ParseExact(text, "O", CultureInfo.InvariantCulture);

    private static string RequireModerator(Database db, string actor)
    {
        var caller = Profile(db, actor);
        if (caller.BanReason is not null || caller.Role == "player")
            throw new ModerationException(403, "An active moderator role is required.");
        return caller.Role;
    }

    private static void RequireOwner(Database db, string actor)
    {
        if (RequireModerator(db, actor) != "owner") throw new ModerationException(403, "Only the owner can assign moderation authority.");
    }

    private static string? AssignedRoom(Database db, string actor)
    {
        using var query = db.Prepare("SELECT room FROM moderation_rooms WHERE profile=?1", actor);
        return query.Read() ? query.Text(0) : null;
    }

    private static bool MayReadRoom(Database db, string actor, string room)
    {
        var caller = Profile(db, actor);
        return caller.BanReason is null && (caller.Role == "owner" || (caller.Role == "admin" && AssignedRoom(db, actor) == room));
    }

    private static bool MayDecide(Database db, string actor, string room, string reportId, string target)
    {
        if (!MayReadRoom(db, actor, room)) return false;
        if (Profile(db, actor).Role == "owner") return true;
        using var query = db.Prepare("SELECT 1 FROM moderation_assignments WHERE assignee=?1 AND room=?2 AND report_id=?3 AND target=?4",
            actor, room, reportId, target);
        return query.Read();
    }

    public void RecordSignal(string profileId, string reason) =>
        SaveSignal(profileId, null, null, null, null, reason, DateTimeOffset.UtcNow);

    public void RecordSignal(string profileId, string room, int round, string rule, string reason, DateTimeOffset? utc = null)
    {
        var key = RoomKey(room, round);
        if (!ValidKey(rule, 64, allowDot: true))
        {
            throw new ModerationException(400, "Recording a fair-play signal requires a valid rule key.");
        }
        SaveSignal(profileId, key, round, null, rule, reason, utc ?? DateTimeOffset.UtcNow);
    }

    public void RecordSignal(string profileId, string room, int round, string roundId, string rule, string reason, DateTimeOffset? utc = null)
        => RecordRoundSignal(profileId, room, round, roundId, rule, reason, utc, null);

    public void RecordSignal(string profileId, string room, int round, string roundId, string rule, string reason, DateTimeOffset? utc, string playerId)
    {
        ValidateId(playerId);
        RecordRoundSignal(profileId, room, round, roundId, rule, reason, utc, playerId);
    }

    private void RecordRoundSignal(string profileId, string room, int round, string roundId, string rule, string reason,
        DateTimeOffset? utc, string? playerId)
    {
        var key = RoomKey(room, round);
        ValidateId(roundId);
        if (!ValidKey(rule, 64, allowDot: true)) throw new ModerationException(400, "Recording evidence requires a valid rule key.");
        SaveSignal(profileId, key, round, roundId, rule, reason, utc ?? DateTimeOffset.UtcNow, playerId);
    }

    private void SaveSignal(string profileId, string? room, int? round, string? roundId, string? rule, string reason,
        DateTimeOffset utc, string? playerId = null)
    {
        ValidateId(profileId);
        reason = ValidateReason(reason);
        Write(db =>
        {
            var entry = Append(db, "system:fair-play", profileId, "fair-play-signal", reason, utc, room, round, rule, roundId, sourcePlayer: playerId);
            // Bound evidence independently. A burst of signals cannot evict an operator's role or ban decision.
            db.Execute($"""
                DELETE FROM moderation_audit WHERE action='fair-play-signal' AND id <= (
                    SELECT id FROM moderation_audit WHERE action='fair-play-signal' ORDER BY id DESC LIMIT 1 OFFSET {SignalLimit})
                """);
            return entry;
        });
    }

    public IReadOnlyList<ModerationLiveSignal> LiveSignals(string actor, string room, int round, string roundId,
        IReadOnlyDictionary<string, string> profileByPlayerId)
    {
        ValidateId(actor);
        ValidateId(roundId);
        var key = RoomKey(room, round);
        using var db = OpenRead();
        if (!MayReadRoom(db, actor, key))
            throw new ModerationException(403, "Live signals require authority to watch this room.");

        using var rows = db.Prepare("""
            SELECT source_player, target, rule, reason, utc FROM moderation_audit
            WHERE action='fair-play-signal' AND room=?1 AND round=?2 AND round_id=?3 AND source_player IS NOT NULL
            ORDER BY id DESC
            """, key, round.ToString(CultureInfo.InvariantCulture), roundId);
        var result = new List<ModerationLiveSignal>();
        // A rejoin has a fresh player ID. Also match the account to the authoritative live roster.
        while (result.Count < 20 && rows.Read())
        {
            var player = rows.Text(0)!;
            if (profileByPlayerId.TryGetValue(player, out var profile) && profile == rows.Text(1))
                result.Add(new(player, rows.Text(2)!, rows.Text(3)!, ParseStamp(rows.Text(4))!.Value));
        }
        return result;
    }

    public IReadOnlyList<ModerationAuditEntry> RecentAudit()
    {
        using var db = OpenRead();
        using var query = db.Prepare($"SELECT {AuditColumns} FROM moderation_audit ORDER BY id DESC LIMIT {ReadLimit}");
        return Entries(query);
    }

    public IReadOnlyList<ModerationAuditEntry> RecentAudit(string actor)
    {
        ValidateId(actor);
        using var db = OpenRead();
        var role = RequireModerator(db, actor);
        using var query = db.Prepare($"""
            SELECT {AuditColumns} FROM moderation_audit a
            WHERE ?2='owner'
                OR case_id IN (SELECT case_id FROM moderation_cases WHERE reviewer=?1)
                OR (room=(SELECT room FROM moderation_rooms WHERE profile=?1) AND (
                    report_id IN (SELECT report_id FROM moderation_assignments WHERE assignee=?1)
                    OR case_id IN (SELECT c.case_id FROM moderation_cases c JOIN moderation_assignments d
                        ON d.report_id=c.report_id AND d.room=c.room AND d.target=c.target WHERE d.assignee=?1)
                ))
            ORDER BY id DESC LIMIT {ReadLimit}
            """, actor, role);
        return Entries(query);
    }

    public IReadOnlyList<ModerationAuditEntry> SignalsFor(string profileId, string room, int round)
        => ReadSignals(null, profileId, room, round, null);

    public IReadOnlyList<ModerationAuditEntry> SignalsFor(string profileId, string room, int round, string roundId)
        => ReadSignals(null, profileId, room, round, roundId);

    public IReadOnlyList<ModerationAuditEntry> SignalsFor(string actor, string profileId, string room, int round, string roundId)
        => ReadSignals(actor, profileId, room, round, roundId);

    private IReadOnlyList<ModerationAuditEntry> ReadSignals(string? actor, string profileId, string room, int round, string? roundId)
    {
        ValidateId(profileId);
        var key = RoomKey(room, round);
        if (roundId is not null) ValidateId(roundId);
        using var db = OpenRead();
        if (actor is not null)
        {
            ValidateId(actor);
            var role = RequireModerator(db, actor);
            if (role != "owner")
            {
                using var permitted = db.Prepare("""
                    SELECT 1 FROM moderation_assignments WHERE assignee=?1 AND target=?2 AND room=?3
                    AND room=(SELECT room FROM moderation_rooms WHERE profile=?1) LIMIT 1
                    """, actor, profileId, key);
                if (!permitted.Read()) throw new ModerationException(403, "This evidence is outside the decision assignment.");
            }
        }
        using var query = db.Prepare($"""
            SELECT {AuditColumns} FROM moderation_audit
            WHERE action='fair-play-signal' AND target=?1 AND room=?2 AND round=?3 AND round_id IS ?4 ORDER BY id DESC LIMIT {ReadLimit}
            """, profileId, key, round.ToString(CultureInfo.InvariantCulture), roundId);
        return Entries(query);
    }

    private static List<ModerationAuditEntry> Entries(Statement query)
    {
        var result = new List<ModerationAuditEntry>();
        while (query.Read())
        {
            var round = query.Text(7);
            result.Add(new(query.Integer(0), query.Text(1)!, query.Text(2)!, query.Text(3)!, query.Text(4)!,
                DateTimeOffset.ParseExact(query.Text(5)!, "O", CultureInfo.InvariantCulture), query.Text(6),
                round is null ? null : int.Parse(round, CultureInfo.InvariantCulture), query.Text(8), query.Text(9), query.Text(10), query.Text(11), query.Text(12)));
        }
        return result;
    }

    private static ModerationAuditEntry Append(Database db, string actor, string target, string action, string reason,
        DateTimeOffset utc, string? room = null, int? round = null, string? rule = null, string? roundId = null,
        string? caseId = null, string? reportId = null, string? assignee = null, string? sourcePlayer = null)
    {
        utc = utc.ToUniversalTime();
        db.Execute("""
            INSERT INTO moderation_audit(actor,target,action,reason,utc,room,round,rule,round_id,case_id,report_id,assignee,source_player)
            VALUES(?1,?2,?3,?4,?5,?6,?7,?8,?9,?10,?11,?12,?13)
            """, actor, target, action, reason, utc.ToString("O", CultureInfo.InvariantCulture), room,
            round?.ToString(CultureInfo.InvariantCulture), rule, roundId, caseId, reportId, assignee, sourcePlayer);
        return new(db.LastId, actor, target, action, reason, utc, room, round, rule, roundId, caseId, reportId, assignee);
    }

    private (string Role, string? BanReason) ReadProfile(string id)
    {
        ValidateId(id);
        using var db = OpenRead();
        return Profile(db, id);
    }

    private static (string Role, string? BanReason) Profile(Database db, string id)
    {
        using var query = db.Prepare("SELECT role, ban_reason FROM moderation_profiles WHERE id=?1", id);
        return query.Read() ? (query.Text(0)!, query.Text(1)) : ("player", null);
    }

    private static void EnsureProfile(Database db, string id) =>
        db.Execute("INSERT OR IGNORE INTO moderation_profiles(id,role) VALUES(?1,'player')", id);

    private Database OpenRead()
    {
        var db = new Database(path);
        try
        {
            if (HasExpired(db)) ExpireTransaction(db);
            db.Execute("BEGIN");
            return db;
        }
        catch { db.Dispose(); throw; }
    }

    private void ReconcileExpiry()
    {
        using var db = new Database(path);
        if (HasExpired(db)) ExpireTransaction(db);
    }

    private static bool HasExpired(Database db)
    {
        using var query = db.Prepare("SELECT 1 FROM moderation_cases WHERE ended IS NULL AND expires<=?1 LIMIT 1", Stamp(DateTimeOffset.UtcNow));
        return query.Read();
    }

    private static void ExpireTransaction(Database db)
    {
        db.Execute("BEGIN IMMEDIATE");
        ExpireWithin(db);
        db.Execute("COMMIT");
    }

    private static void ExpireWithin(Database db)
    {
        var now = DateTimeOffset.UtcNow;
        var due = new List<(string Id,string Target,string? Room)>();
        using (var query = db.Prepare("SELECT case_id,target,room FROM moderation_cases WHERE ended IS NULL AND expires<=?1", Stamp(now)))
        {
            while (query.Read()) due.Add((query.Text(0)!,query.Text(1)!,query.Text(2)));
        }
        foreach (var item in due)
        {
            db.Execute("UPDATE moderation_cases SET ended=expires,close_kind='expired' WHERE case_id=?1", item.Id);
            db.Execute("UPDATE moderation_profiles SET ban_reason=NULL WHERE id=?1", item.Target);
            Append(db, "system:expiry", item.Target, "ban-expired", "The configured game-room restriction expired.", now, item.Room, caseId: item.Id);
        }
    }

    public void Dispose() => expiryTimer.Dispose();

    private T Write<T>(Func<Database, T> change, bool handleExpiry = true)
    {
        using var db = new Database(path);
        db.Execute("BEGIN IMMEDIATE");
        if (handleExpiry) ExpireWithin(db);
        var result = change(db);
        db.Execute("COMMIT");
        return result;
    }

    private static void ValidateId(string id)
    {
        if (!ValidKey(id, 128)) throw new ModerationException(400, "Moderation requires a valid profile ID.");
    }

    private static string RoomKey(string room, int round)
    {
        if (round < 1 || !ValidKey(room, 16) || room.Contains('_'))
        {
            throw new ModerationException(400, "Fair-play evidence requires a valid room and positive round.");
        }
        return room.ToUpperInvariant();
    }

    private static bool ValidKey(string? value, int maximum, bool allowDot = false) =>
        !string.IsNullOrEmpty(value) && value.Length <= maximum
        && value.All(c => char.IsAsciiLetterOrDigit(c) || c is '-' or '_' || (allowDot && c == '.'));

    private static string ValidateReason(string reason)
    {
        if (string.IsNullOrWhiteSpace(reason) || reason.Length > 256 || reason.Any(char.IsControl))
        {
            throw new ModerationException(400, "Moderation requires a reason of 1 to 256 printable characters.");
        }
        return reason.Trim();
    }

    // Each operation owns one connection. SQLite rolls back an uncommitted transaction on close.
    private sealed class Database : IDisposable
    {
        private readonly nint handle;
        internal long LastId => Native.sqlite3_last_insert_rowid(handle);

        internal Database(string file)
        {
            var status = Native.sqlite3_open_v2(file, out handle, 6, 0);
            try
            {
                Check(status, "open moderation store");
                Check(Native.sqlite3_busy_timeout(handle, 5000), "set moderation lock timeout");
            }
            catch { Dispose(); throw; }
        }

        internal Statement Prepare(string sql, params string?[] values)
        {
            Check(Native.sqlite3_prepare_v2(handle, sql, -1, out var statement, 0), "prepare moderation statement");
            var result = new Statement(statement);
            try
            {
                for (var i = 0; i < values.Length; i++)
                {
                    // A new statement's unbound parameters are SQL NULL.
                    if (values[i] is { } value)
                    {
                        Check(Native.sqlite3_bind_text(statement, i + 1, value, -1, -1), "bind moderation value");
                    }
                }
                return result;
            }
            catch { result.Dispose(); throw; }
        }

        internal void Execute(string sql, params string?[] values)
        {
            using var statement = Prepare(sql, values);
            if (statement.Read()) throw new InvalidDataException("Writing moderation state returned an unexpected row.");
        }

        public void Dispose() => Native.sqlite3_close(handle);
    }

    private sealed class Statement(nint handle) : IDisposable
    {
        internal bool Read()
        {
            var status = Native.sqlite3_step(handle);
            if (status == 100) return true;
            if (status == 101) return false;
            throw new IOException($"Executing moderation statement failed (SQLite {status}).");
        }
        internal string? Text(int index) => Marshal.PtrToStringUTF8(Native.sqlite3_column_text(handle, index));
        internal long Integer(int index) => Native.sqlite3_column_int64(handle, index);
        public void Dispose() => Native.sqlite3_finalize(handle);
    }

    private static void Check(int status, string operation)
    {
        if (status != 0) throw new IOException($"Failed to {operation} (SQLite {status}).");
    }

    private static class Native
    {
        private const string Library = "winsqlite3.dll";
        [DllImport(Library)] internal static extern int sqlite3_open_v2([MarshalAs(UnmanagedType.LPUTF8Str)] string path, out nint db, int flags, nint vfs);
        [DllImport(Library)] internal static extern int sqlite3_busy_timeout(nint db, int milliseconds);
        [DllImport(Library)] internal static extern int sqlite3_prepare_v2(nint db, [MarshalAs(UnmanagedType.LPUTF8Str)] string sql, int size, out nint statement, nint tail);
        [DllImport(Library)] internal static extern int sqlite3_bind_text(nint statement, int index, [MarshalAs(UnmanagedType.LPUTF8Str)] string value, int size, nint destructor);
        [DllImport(Library)] internal static extern int sqlite3_step(nint statement);
        [DllImport(Library)] internal static extern nint sqlite3_column_text(nint statement, int index);
        [DllImport(Library)] internal static extern long sqlite3_column_int64(nint statement, int index);
        [DllImport(Library)] internal static extern long sqlite3_last_insert_rowid(nint db);
        [DllImport(Library)] internal static extern int sqlite3_finalize(nint statement);
        [DllImport(Library)] internal static extern int sqlite3_close(nint db);
    }
}
