using PrismYard.Server.Identity;
using PrismYard.Server.Social;

namespace PrismYard.Server.Moderation;

internal static class AdminEndpoints
{
    private static readonly object ActorKey = new();
    private enum Action { Grant, Revoke, Ban, Unban }
    private sealed record TargetChange(string? TargetProfileId, string? Reason, string? Room, string? ReportId, DateTimeOffset? ExpiresUtc);
    private sealed record DecisionAssignment(string? AssigneeProfileId, string? Room, string? ReportId, string? Reason);
    private sealed record AppealRequest(string? Reason);
    private sealed record ReviewerAssignment(string? ReviewerProfileId, string? Reason);
    private sealed record ReviewDecision(string? Decision, string? Reason);

    public static void MapAdminEndpoints(this WebApplication app)
    {
        app.MapGet("/api/rooms/{room}/access", (HttpContext context, string room, RoomDirectory directory) =>
        {
            context.Response.Headers.CacheControl = "no-store";
            if (!ValidRoom(room)) return InvalidRoom();
            var access = directory.RoomAccessInfo(room);
            return access is null
                ? Results.Ok(new { exists = false, accessMode = (string?)null })
                : Results.Ok(new { exists = true, access.AccessMode, access.ActiveCount, access.HeldCount, access.RoomConfig });
        });

        var admin = app.MapGroup("/api/admin");
        admin.AddEndpointFilter(VerifiedSession);
        admin.MapGet("/me", (HttpContext context, ModerationStore store) =>
        {
            var id = Actor(context);
            var role = store.RoleOf(id);
            var room = store.AssignedRoomOf(id);
            return Results.Ok(new { profileId = id, role, banned = store.IsBanned(id), room, reviewOnly = role == "admin" && room is null });
        });
        admin.MapGet("/cases/me", (HttpContext context, ModerationStore store) =>
            Results.Ok(new { @case = store.OwnCase(Actor(context)) }));
        admin.MapPost("/cases/{caseId}/appeal", (HttpContext context, string caseId, AppealRequest request, ModerationStore store) =>
            Results.Ok(new { @case = store.Appeal(Actor(context), caseId, request.Reason ?? "") }));

        var moderators = admin.MapGroup("");
        moderators.AddEndpointFilter(ModeratorAccess);
        moderators.MapGet("/audit", (HttpContext context, ModerationStore store) => Results.Ok(new { entries = store.RecentAudit(Actor(context)) }));
        moderators.MapGet("/rooms", (HttpContext context, ModerationStore store, RoomDirectory directory) =>
            Results.Ok(new { rooms = directory.AdminRooms().Where(room => store.CanViewRoom(Actor(context), room.Room)).ToArray() }));
        moderators.MapGet("/rooms/{room}", (HttpContext context, string room, ModerationStore store, RoomDirectory directory) =>
        {
            if (!ValidRoom(room)) return InvalidRoom();
            if (!store.CanViewRoom(Actor(context), room.ToUpperInvariant())) return Results.StatusCode(403);
            var snapshot = directory.AdminView(room.ToUpperInvariant());
            return snapshot is null ? Results.NotFound() : Results.Ok(snapshot);
        });
        moderators.MapGet("/rooms/{room}/reports", RoomReports);
        moderators.MapGet("/rooms/{room}/signals", RoomSignals);
        moderators.MapPost("/assign-decision", AssignDecision);
        moderators.MapGet("/cases/assigned", (HttpContext context, ModerationStore store) =>
            Results.Ok(new { cases = store.PendingAppeals(Actor(context)) }));
        moderators.MapPost("/cases/{caseId}/assign", (HttpContext context, string caseId, ReviewerAssignment request,
            IPlayerIdentity identity, ModerationStore store) =>
        {
            var actor = Actor(context);
            if (store.RoleOf(actor) != "owner") return Results.StatusCode(403);
            if (string.IsNullOrWhiteSpace(request.ReviewerProfileId)) return Results.BadRequest(new { error = "A reviewer profile ID is required." });
            var reviewer = request.ReviewerProfileId.Trim();
            if (!identity.IsClaimed(reviewer)) return UnknownProfile();
            return Results.Ok(new { @case = store.AssignReviewer(actor, caseId, reviewer, request.Reason ?? "") });
        });
        moderators.MapPost("/cases/{caseId}/review", (HttpContext context, string caseId, ReviewDecision request, ModerationStore store) =>
        {
            if (request.Decision is not ("uphold" or "lift"))
                return Results.BadRequest(new { error = "Choose uphold or lift for this appeal." });
            return Results.Ok(new { @case = store.ReviewAppeal(Actor(context), caseId, request.Decision == "lift", request.Reason ?? "") });
        });
        MapChange(moderators, "/grant", Action.Grant);
        MapChange(moderators, "/revoke", Action.Revoke);
        MapChange(moderators, "/ban", Action.Ban);
        MapChange(moderators, "/unban", Action.Unban);
    }

    private static IResult RoomSignals(HttpContext context, string room, ModerationStore store, RoomDirectory directory)
    {
        if (!ValidRoom(room)) return InvalidRoom();
        var code = room.ToUpperInvariant();
        var actor = Actor(context);
        if (!store.CanViewRoom(actor, code)) return Results.StatusCode(403);
        var view = directory.AdminView(code);
        if (view is null) return Results.NotFound();
        var profileByPlayerId = view.Players.Where(player => !player.IsBot && player.ProfileId is not null)
            .ToDictionary(player => player.Id, player => player.ProfileId!);
        var signals = store.LiveSignals(actor, view.Room, view.Round, view.RoundId, profileByPlayerId);
        return Results.Ok(new { view.Room, view.Round, view.RoundId, signals });
    }

    private static IResult RoomReports(HttpContext context, string room, ModerationStore store)
    {
        if (!ValidRoom(room)) return InvalidRoom();
        var code = room.ToUpperInvariant();
        var actor = Actor(context);
        if (!store.CanViewRoom(actor, code)) return Results.StatusCode(403);
        var owner = store.RoleOf(actor) == "owner";
        var reports = SocialReportReader.ReadForRoom(code)
            .Where(report => owner || store.CanDecide(actor, code, report.ReportId, report.TargetProfileId))
            .Select(report => new
            {
                report.ReportId, report.Room, report.Round, report.RoundId, report.TargetProfileId, report.Reason, report.CreatedAt,
                canDecide = true,
                signals = store.SignalsFor(actor, report.TargetProfileId, code, report.Round, report.RoundId)
            }).ToArray();
        return Results.Ok(new { reports });
    }

    private static IResult AssignDecision(HttpContext context, DecisionAssignment request, IPlayerIdentity identity, ModerationStore store)
    {
        var actor = Actor(context);
        if (store.RoleOf(actor) != "owner") return Results.StatusCode(403);
        var room = request.Room?.Trim().ToUpperInvariant();
        if (room is null || !ValidRoom(room)) return InvalidRoom();
        if (string.IsNullOrWhiteSpace(request.AssigneeProfileId) || string.IsNullOrWhiteSpace(request.ReportId))
            return Results.BadRequest(new { error = "Select a moderator and a recorded report." });
        var moderator = request.AssigneeProfileId.Trim();
        if (!identity.IsClaimed(moderator)) return UnknownProfile();
        var report = SocialReportReader.ReadForRoom(room).FirstOrDefault(r => r.ReportId == request.ReportId);
        if (report is null) return Results.NotFound(new { error = "Unknown report in this room." });
        var assignment = store.AssignDecision(actor, moderator, room, report.ReportId, report.TargetProfileId, request.Reason ?? "");
        return Results.Ok(new { assignment });
    }

    private static void MapChange(RouteGroupBuilder group, string path, Action action)
    {
        group.MapPost(path, (HttpContext context, TargetChange input, IPlayerIdentity identity, ModerationStore store, RoomDirectory rooms) =>
        {
            var actor = Actor(context);
            var owner = store.RoleOf(actor) == "owner";
            var roleChange = action is Action.Grant or Action.Revoke;
            if (roleChange && !owner) return Results.StatusCode(403);
            var target = input.TargetProfileId?.Trim();
            if (string.IsNullOrEmpty(target)) return Results.BadRequest(new { error = "A target profile ID is required." });
            var room = input.Room?.Trim().ToUpperInvariant();
            if (room is not null && !ValidRoom(room)) return InvalidRoom();
            if (!owner && (room is null || !store.CanViewRoom(actor, room))) return Results.StatusCode(403);
            var reportId = input.ReportId;
            if (!roleChange && ((!owner && action == Action.Ban) || reportId is not null))
            {
                if (room is null || string.IsNullOrWhiteSpace(reportId))
                    return Results.BadRequest(new { error = "Select a recorded report for the target in this room." });
                if (!SocialReportReader.ReadForRoom(room).Any(r => r.ReportId == reportId && r.TargetProfileId == target))
                    return Results.NotFound(new { error = "No matching report for this target in the selected room." });
            }
            if (!identity.IsClaimed(target)) return UnknownProfile();
            var result = roleChange
                ? store.SetAdmin(actor, target, action == Action.Grant, input.Reason ?? "", room)
                : store.SetBan(actor, target, action == Action.Ban, input.Reason ?? "", room, reportId, input.ExpiresUtc);
            var disconnected = action == Action.Ban ? rooms.DisconnectAccount(target) : 0;
            return Results.Ok(new { result.Changed, result.Role, result.IsBanned, result.Audit, result.CaseId, disconnected });
        });
    }

    private static bool ValidRoom(string room) => room.Length is >= 1 and <= 16 && room.All(c => char.IsAsciiLetterOrDigit(c) || c == '-');
    private static IResult InvalidRoom() => Results.BadRequest(new { error = "Enter a valid room code." });
    private static IResult UnknownProfile() => Results.NotFound(new { error = "Unknown verified profile." });

    private static async ValueTask<object?> VerifiedSession(EndpointFilterInvocationContext invocation, EndpointFilterDelegate next)
    {
        var context = invocation.HttpContext;
        context.Response.Headers.CacheControl = "no-store";
        var request = context.Request;
        var identity = context.RequestServices.GetRequiredService<IPlayerIdentity>();
        if (identity.AuthenticatedProfileId(context) is not { } id) return Results.Unauthorized();
        var origins = request.Headers.Origin;
        if (origins.Count != 0 || !HttpMethods.IsGet(request.Method))
        {
            if (origins.Count != 1 || !Uri.TryCreate(origins[0], UriKind.Absolute, out var origin)
                || origin.UserInfo.Length != 0 || origin.PathAndQuery != "/" || origin.Fragment.Length != 0
                || !Uri.TryCreate($"{request.Scheme}://{request.Host.ToUriComponent()}", UriKind.Absolute, out var server)
                || Uri.Compare(origin, server, UriComponents.SchemeAndServer, UriFormat.UriEscaped, StringComparison.OrdinalIgnoreCase) != 0)
                return Results.StatusCode(403);
        }
        context.Items[ActorKey] = id;
        try { return await next(invocation); }
        catch (ModerationException error)
        {
            return Results.Json(new { error = error.Message }, statusCode: error.StatusCode);
        }
    }

    private static ValueTask<object?> ModeratorAccess(EndpointFilterInvocationContext invocation, EndpointFilterDelegate next)
    {
        var context = invocation.HttpContext;
        var store = context.RequestServices.GetRequiredService<ModerationStore>();
        var id = Actor(context);
        return store.RoleOf(id) is "owner" or "admin" && !store.IsBanned(id)
            ? next(invocation) : ValueTask.FromResult<object?>(Results.StatusCode(403));
    }

    private static string Actor(HttpContext context) => (string)context.Items[ActorKey]!;
}
