using PrismYard.Server.Identity;
using PrismYard.Server.Economy;

namespace PrismYard.Server.Social;

internal static class ProfileEndpoints
{
    private const string Caller = "PrismYard.Social.ProfileId";

    public static void MapSocialEndpoints(this WebApplication app)
    {
        var store = new SocialStore();
        var social = app.MapGroup("/api/social");
        social.AddEndpointFilter(async (invocation, next) =>
        {
            var context = invocation.HttpContext;
            context.Response.Headers.CacheControl = "no-store";
            var request = context.Request;
            if (!HttpMethods.IsGet(request.Method) && request.Headers.TryGetValue("Origin", out var origin) &&
                (!Uri.TryCreate(origin.ToString(), UriKind.Absolute, out var uri) || uri.Scheme != request.Scheme ||
                 HostString.FromUriComponent(uri) != request.Host))
            {
                return Results.StatusCode(StatusCodes.Status403Forbidden);
            }
            var verified = context.RequestServices.GetRequiredService<IPlayerIdentity>().AuthenticatedProfileId(context);
            var id = verified ?? context.RequestServices.GetRequiredService<LocalProfiles>().Find(request);
            if (id is null)
            {
                return Results.Unauthorized();
            }
            context.Items[Caller] = id;
            context.Items[typeof(IPlayerIdentity)] = verified is not null;
            return await next(invocation);
        });
        social.MapGet("/me", (HttpContext context) => Self(store.Read(), Identity(context)));
        social.MapPut("/me", (HttpContext context, ProfileEdit edit) =>
        {
            if (edit.IsPublic == true && (edit.AvatarPublic is null || edit.DescriptionPublic is null))
            {
                return Results.BadRequest(new { error = "Choose picture and description visibility separately." });
            }
            var showAvatar = edit.AvatarPublic == true;
            var showDescription = edit.DescriptionPublic == true;
            if ((showAvatar || showDescription) && !Verified(context))
            {
                return Results.StatusCode(StatusCodes.Status403Forbidden);
            }
            if (edit.Avatar is not ("fitter" or "signal" or "custom" or "none") || edit.Description is null || edit.Description.Length > 240 ||
                edit.Description.Any(character => char.IsControl(character) && character != '\n'))
            {
                return Results.BadRequest(new { error = "Choose a supported avatar and enter up to 240 characters of description." });
            }
            var id = Identity(context);
            return store.Update(state =>
            {
                var previous = state.Card(id);
                if (edit.Avatar == "custom" && previous.ImageVersion is null)
                {
                    return Results.BadRequest(new { error = "Upload a picture before choosing it." });
                }
                state.Profiles[id] = previous with { Avatar = edit.Avatar, Description = edit.Description.Trim(),
                    AvatarPublic = showAvatar && edit.Avatar != "none", DescriptionPublic = showDescription };
                return Self(state, id);
            });
        });
        social.MapGet("/profiles/{target}", (HttpContext context, string target) =>
        {
            var state = store.Read();
            var id = Identity(context);
            var card = state.Card(target);
            if (target == id)
            {
                return Self(state, id);
            }
            if (!card.IsPublic || state.Blocked(id, target))
            {
                return Results.NotFound();
            }
            var visible = new Dictionary<string, string> { ["profileId"] = card.ProfileId };
            if (card.AvatarPublic)
            {
                visible["avatar"] = card.Avatar;
                if (card.AvatarUrl is not null)
                {
                    visible["avatarUrl"] = card.AvatarUrl;
                }
            }
            if (card.DescriptionPublic)
            {
                visible["description"] = card.Description;
            }
            return Results.Ok(visible);
        });
        ProfilePictures.Map(social, store);
        social.MapPost("/friends/{target}/{operation}", (HttpContext context, string target, string operation, IPlayerIdentity identity) =>
            !Verified(context) ? Results.StatusCode(StatusCodes.Status403Forbidden) :
                ChangeRelationship(context, target, identity.IsClaimed(target), store, (state, id) => Friend(state, id, target, operation)));
        social.MapPost("/controls/{target}/{operation}", (HttpContext context, string target, string operation, EconomyStore economy) =>
            ChangeRelationship(context, target, Exists(economy, target), store, (state, id) => Control(state, id, target, operation)));
        social.MapPost("/reports/{target}", (HttpContext context, string target, ReportInput input, EconomyStore economy) =>
            !Exists(economy, target) ? Results.NotFound() : SubmitReport(store, Identity(context), target, input.Reason, null));
        social.MapPost("/rooms/{room}/reports/{targetPlayerId}",
            (HttpContext context, string room, string targetPlayerId, GameReportInput input, RoomDirectory rooms) =>
            {
                if (rooms.FindReportContext(room, Identity(context), targetPlayerId) is not { } member)
                {
                    return Results.NotFound();
                }
                if (string.IsNullOrWhiteSpace(input.RoundId))
                {
                    return Results.BadRequest(new { error = "Select a player in the current round before reporting." });
                }
                if (input.Round != member.Round || input.RoundId != member.RoundId)
                {
                    return Results.Conflict(new { error = "The round changed. Select the player in the current roster." });
                }
                return SubmitReport(store, member.ReporterProfileId, member.TargetProfileId, input.Reason,
                    new ReportGame(member.Room, member.Round, member.RoundId));
            });
        SocialChat.Map(social, store);
        new TeamVoice(store).Map(social);
    }

    internal static string Identity(HttpContext context) => (string)context.Items[Caller]!;
    internal static bool Verified(HttpContext context) => context.Items[typeof(IPlayerIdentity)] is true;
    private static bool Exists(EconomyStore economy, string target) => target.StartsWith("p_", StringComparison.Ordinal) &&
        economy.Read().Accounts.Any(account => account.Id == target);
    private sealed record ReportInput(string? Reason);
    private sealed record GameReportInput(string? Reason, int Round, string? RoundId);

    private static IResult SubmitReport(SocialStore store, string reporter, string target, string? reason, ReportGame? game)
    {
        if (reporter == target)
        {
            return Results.BadRequest(new { error = "Choose another player." });
        }
        if (reason is not ("harassment" or "spam" or "voice" or "other"))
        {
            return Results.BadRequest(new { error = "Choose a report reason." });
        }
        return store.Update(state =>
        {
            var report = new SocialReport(Guid.NewGuid().ToString("N"), reporter, target, reason, DateTimeOffset.UtcNow, game);
            state.Reports.Add(report);
            return game is null ? Results.Ok(new { report.ReportId }) : Results.Ok(new { report.ReportId, game.Room, game.Round });
        });
    }

    internal static IResult Self(SocialState state, string id)
    {
        var card = state.Card(id);
        return Results.Ok(new
        {
            card.ProfileId, card.Avatar, card.Description, card.IsPublic, card.AvatarPublic, card.DescriptionPublic, card.AvatarUrl,
            incoming = state.Requests.Where(pair => pair.To == id).Select(pair => pair.From),
            outgoing = state.Requests.Where(pair => pair.From == id).Select(pair => pair.To),
            friends = state.Friends.Where(pair => pair.From == id || pair.To == id).Select(pair => pair.From == id ? pair.To : pair.From),
            muted = state.Mutes.Where(pair => pair.From == id).Select(pair => pair.To),
            blocked = state.Blocks.Where(pair => pair.From == id).Select(pair => pair.To)
        });
    }

    private static IResult ChangeRelationship(HttpContext context, string target, bool exists, SocialStore store,
        Func<SocialState, string, IResult> change)
    {
        var id = Identity(context);
        if (id == target)
        {
            return Results.BadRequest(new { error = "Choose another player." });
        }
        if (!exists)
        {
            return Results.NotFound();
        }
        return store.Update(state => change(state, id));
    }

    private static IResult Friend(SocialState state, string id, string target, string operation)
    {
        if (state.Blocked(id, target))
        {
            return Results.NotFound();
        }
        var outgoing = new SocialPair(id, target);
        var incoming = new SocialPair(target, id);
        var areFriends = state.Friends.Any(pair => pair.Connects(id, target));
        switch (operation)
        {
            case "request" when !areFriends && !state.Requests.Contains(incoming):
                if (!state.Requests.Contains(outgoing))
                {
                    state.Requests.Add(outgoing);
                }
                break;
            case "accept" when state.Requests.Remove(incoming):
                state.Friends.Add(incoming);
                break;
            case "decline" when state.Requests.Remove(incoming):
                break;
            case "remove" when areFriends:
                state.Friends.RemoveAll(pair => pair.Connects(id, target));
                break;
            default:
                return Results.Conflict(new { error = "That friendship action is unavailable." });
        }
        return Self(state, id);
    }

    private static IResult Control(SocialState state, string id, string target, string operation)
    {
        var edge = new SocialPair(id, target);
        switch (operation)
        {
            case "block":
                if (!state.Blocks.Contains(edge))
                {
                    state.Blocks.Add(edge);
                }
                state.Friends.RemoveAll(pair => pair.Connects(id, target));
                state.Requests.RemoveAll(pair => pair.Connects(id, target));
                break;
            case "mute":
                if (!state.Mutes.Contains(edge))
                {
                    state.Mutes.Add(edge);
                }
                break;
            case "unblock": state.Blocks.Remove(edge); break;
            case "unmute": state.Mutes.Remove(edge); break;
            default: return Results.BadRequest(new { error = "Unknown social control." });
        }
        return Self(state, id);
    }
}
