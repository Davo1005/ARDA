using System.Text.Json;

namespace PrismYard.Server.Social;

internal sealed class TeamVoice(SocialStore store)
{
    private sealed record VoiceChoice(bool Enabled);
    private sealed record SignalInput(string? TargetPlayerId, string? Kind, JsonElement Payload);
    private sealed record Listener(string Room, string PlayerId, string ProfileId, DateTimeOffset LastSeen);
    private sealed record Signal(long Id, string Room, string FromPlayerId, string ToPlayerId,
        string Kind, JsonElement Payload, DateTimeOffset Expires);

    private readonly Lock gate = new();
    private readonly Dictionary<string, Listener> listeners = [];
    private readonly List<Signal> signals = [];
    private long sequence;

    internal void Map(RouteGroupBuilder social)
    {
        var voice = social.MapGroup("/rooms/{room}/voice/{playerId}");
        voice.MapPut("", (HttpContext context, string room, string playerId, VoiceChoice choice, RoomDirectory rooms) =>
            ReadOrSet(context, rooms, room, playerId, choice.Enabled, null));
        voice.MapGet("", (HttpContext context, string room, string playerId, long? after, RoomDirectory rooms) =>
            ReadOrSet(context, rooms, room, playerId, null, after));
        voice.MapPost("/signals", (HttpContext context, string room, string playerId, SignalInput signal, RoomDirectory rooms) =>
            Relay(context, rooms, room.ToUpperInvariant(), playerId, signal));
    }

    private IResult ReadOrSet(HttpContext context, RoomDirectory rooms, string room, string playerId, bool? choice, long? after)
    {
        room = room.ToUpperInvariant();
        var id = ProfileEndpoints.Identity(context);
        lock (gate)
        {
            Prune();
            var member = rooms.FindActiveMember(room, playerId, id);
            if (member is null || (choice == true && !ProfileEndpoints.Verified(context)))
            {
                return Results.StatusCode(StatusCodes.Status403Forbidden);
            }
            if (choice == false)
            {
                listeners.Remove(playerId);
                signals.RemoveAll(s => s.FromPlayerId == playerId || s.ToPlayerId == playerId);
            }
            else if (choice == true || listeners.ContainsKey(playerId))
            {
                listeners[playerId] = new Listener(room, playerId, id, DateTimeOffset.UtcNow);
            }
            var enabled = listeners.ContainsKey(playerId);
            var policy = store.Read();
            var peers = enabled ? listeners.Values.Where(peer => peer.PlayerId != playerId && peer.Room == room &&
                CanConnect(rooms, member.Value, peer, policy)).Select(peer => new { peer.PlayerId, peer.ProfileId }).ToArray() : [];
            var peerIds = peers.Select(peer => peer.PlayerId).ToHashSet();
            var inbox = signals.Where(s => s.Room == room && s.ToPlayerId == playerId && s.Id > after.GetValueOrDefault() &&
                peerIds.Contains(s.FromPlayerId)).Select(s => new { s.Id, s.FromPlayerId, s.Kind, s.Payload }).ToArray();
            return Results.Ok(new { enabled, peers, signals = inbox, cursor = sequence });
        }
    }

    private IResult Relay(HttpContext context, RoomDirectory rooms, string room, string playerId, SignalInput input)
    {
        var id = ProfileEndpoints.Identity(context);
        lock (gate)
        {
            Prune();
            var member = rooms.FindActiveMember(room, playerId, id);
            if (!ProfileEndpoints.Verified(context) || member is null || !listeners.ContainsKey(playerId) || input.TargetPlayerId is not { } targetId ||
                targetId == playerId || !listeners.TryGetValue(targetId, out var target) || target.Room != room ||
                !CanConnect(rooms, member.Value, target, store.Read()))
            {
                return Results.StatusCode(StatusCodes.Status403Forbidden);
            }
            if (!ValidSignal(input))
            {
                return Results.BadRequest(new { error = "Expected an audio offer, answer or ICE candidate." });
            }
            if (signals.Count >= 4096 || signals.Count(signal => signal.FromPlayerId == playerId) >= 128)
            {
                return Results.StatusCode(StatusCodes.Status429TooManyRequests);
            }
            var signal = new Signal(++sequence, room, playerId, targetId, input.Kind!, input.Payload.Clone(),
                DateTimeOffset.UtcNow.AddSeconds(30));
            signals.Add(signal);
            return Results.Ok(new { signal.Id });
        }
    }

    private static bool CanConnect(RoomDirectory rooms, (string ProfileId, string Team) member, Listener peer, SocialState policy) =>
        peer.ProfileId != member.ProfileId && rooms.FindActiveMember(peer.Room, peer.PlayerId, peer.ProfileId)?.Team == member.Team &&
        !policy.HiddenFrom(peer.ProfileId, member.ProfileId) && !policy.HiddenFrom(member.ProfileId, peer.ProfileId);

    private static bool ValidSignal(SignalInput signal)
    {
        var data = signal.Payload;
        if (data.ValueKind != JsonValueKind.Object || data.GetRawText().Length > 32768)
        {
            return false;
        }
        if (signal.Kind is "offer" or "answer")
        {
            if (data.EnumerateObject().Any(field => field.Name is not ("type" or "sdp")) ||
                !data.TryGetProperty("type", out var type) || type.ValueKind != JsonValueKind.String ||
                type.GetString() != signal.Kind || !data.TryGetProperty("sdp", out var sdp) || sdp.ValueKind != JsonValueKind.String)
            {
                return false;
            }
            var lines = sdp.GetString()!.Split('\n', StringSplitOptions.TrimEntries);
            var media = lines.Where(line => line.StartsWith("m=", StringComparison.Ordinal)).ToArray();
            return lines.Contains("v=0") && media.Length > 0 && media.All(line => line.StartsWith("m=audio ", StringComparison.Ordinal));
        }
        return signal.Kind == "ice" && data.TryGetProperty("candidate", out var candidate) &&
            candidate.ValueKind == JsonValueKind.String && candidate.GetString() is { Length: <= 2048 } line &&
            (line.Length == 0 || line.StartsWith("candidate:", StringComparison.Ordinal)) &&
            data.EnumerateObject().All(field => field.Name is "candidate" or "sdpMid" or "sdpMLineIndex" or "usernameFragment");
    }

    private void Prune()
    {
        var now = DateTimeOffset.UtcNow;
        foreach (var listener in listeners.Values.Where(peer => peer.LastSeen < now.AddMinutes(-2)).ToArray())
        {
            listeners.Remove(listener.PlayerId);
        }
        signals.RemoveAll(signal => signal.Expires <= now || !listeners.ContainsKey(signal.FromPlayerId) || !listeners.ContainsKey(signal.ToPlayerId));
    }
}
