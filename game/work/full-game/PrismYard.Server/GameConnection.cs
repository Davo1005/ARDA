using System.Net.WebSockets;
using System.Text.Json;
using PrismYard.Server.Identity;

namespace PrismYard.Server;

internal static class GameConnection
{
    private const int SendDeadlineMs = 5000;
    private const string SignInRequired = "Sign in with a verified account to play.";
    private static readonly JsonSerializerOptions JsonOptions = new() { PropertyNamingPolicy = JsonNamingPolicy.CamelCase };

    public static Task HandleAsync(HttpContext context, string room, RoomDirectory directory, WorldCatalog worlds, IPlayerIdentity identity, IHostApplicationLifetime lifetime)
        => EnterWebAsync(context, room, directory, worlds, identity, lifetime);

    public static Task HandleQueueAsync(HttpContext context, RoomDirectory directory, WorldCatalog worlds, IPlayerIdentity identity, IHostApplicationLifetime lifetime)
        => EnterWebAsync(context, null, directory, worlds, identity, lifetime);

    private static async Task EnterWebAsync(HttpContext context, string? room, RoomDirectory directory, WorldCatalog worlds,
        IPlayerIdentity identity, IHostApplicationLifetime lifetime)
    {
        if ((room is not null && (room.Length is < 1 or > 16 || !room.All(character => char.IsAsciiLetterOrDigit(character) || character == '-')))
            || !context.WebSockets.IsWebSocketRequest)
        {
            context.Response.StatusCode = StatusCodes.Status400BadRequest;
            return;
        }

        if (context.Request.Headers.TryGetValue("Origin", out var origin)
            && (!Uri.TryCreate(origin.ToString(), UriKind.Absolute, out var uri)
                || !string.Equals(uri.Scheme, context.Request.Scheme, StringComparison.OrdinalIgnoreCase)
                || HostString.FromUriComponent(uri) != context.Request.Host))
        {
            context.Response.StatusCode = StatusCodes.Status403Forbidden;
            return;
        }

        if (context.Request.Query.TryGetValue("platform", out var requestedPlatform) && requestedPlatform.ToString() != MatchPlatforms.Web)
        {
            await RejectChoiceAsync(context, "This entry point accepts web players only.");
            return;
        }
        var playSession = identity.PlaySession(context.User);
        if (playSession?.IsActive() != true)
        {
            context.Response.StatusCode = StatusCodes.Status401Unauthorized;
            context.Response.Headers.CacheControl = "no-store";
            await context.Response.WriteAsync(SignInRequired);
            return;
        }
        var code = room?.ToUpperInvariant();
        var selectedName = context.Request.Query["name"].ToString().Trim();
        if (selectedName.Length > 16)
        {
            context.Response.StatusCode = StatusCodes.Status400BadRequest;
            await context.Response.WriteAsync("Player name must contain at most 16 UTF-16 code units.");
            return;
        }

        var name = selectedName.Length == 0 ? "Player" : selectedName;

        var query = context.Request.Query;
        var worldKey = query.TryGetValue("world", out var worldValue) ? worldValue.ToString() : "depot";
        var world = worlds.Worlds.FirstOrDefault(candidate => candidate.Key == worldKey);
        if (world is null)
        {
            await RejectChoiceAsync(context, "Unknown world.");
            return;
        }

        var size = query.TryGetValue("size", out var sizeValue) ? sizeValue.ToString() : "1";
        var teamSize = size switch { "1" => 1, "2" => 2, "3" => 3, "5" => 5, "8" => 8, _ => 0 };
        if (teamSize == 0)
        {
            await RejectChoiceAsync(context, "Team size must be 1, 2, 3, 5 or 8.");
            return;
        }

        var modelId = query.TryGetValue("modelId", out var modelValue) ? modelValue.ToString() : PlayerModels.Default;
        if (!PlayerModels.IsSupported(modelId))
        {
            await RejectChoiceAsync(context, "Unknown modelId.");
            return;
        }

        var accessMode = query.TryGetValue("accessMode", out var mode) ? mode.ToString() : "open";
        if (accessMode is not ("open" or "verified"))
        {
            await RejectChoiceAsync(context, "Unknown room access mode.");
            return;
        }

        var gameMode = query.TryGetValue("gameMode", out var modeValue) ? modeValue.ToString() : GameRoom.ClassicMode;
        if (!GameRoom.SupportsMode(gameMode))
        {
            await RejectChoiceAsync(context, "Unknown game mode.");
            return;
        }

        const string returnPrefix = "py-return.v1.";
        var returnProtocols = context.WebSockets.WebSocketRequestedProtocols.Where(p => p.StartsWith(returnPrefix, StringComparison.Ordinal)).ToArray();
        if (returnProtocols.Length > 1)
        {
            await RejectChoiceAsync(context, "Choose one return session.");
            return;
        }
        var returnProtocol = returnProtocols.FirstOrDefault();
        var returnProof = returnProtocol?[returnPrefix.Length..];
        var preferredTeam = query.TryGetValue("preferredTeam", out var team) ? team.ToString() : null;
        if (preferredTeam is not (null or "cyan" or "amber"))
        {
            await RejectChoiceAsync(context, "Unknown previous team.");
            return;
        }
        // Only negotiate compression for larger rooms. Keep each state independently decodable.
        using var socket = await context.WebSockets.AcceptWebSocketAsync(new WebSocketAcceptContext
        {
            SubProtocol = returnProtocol,
            DangerousEnableCompression = teamSize >= 3,
            DisableServerContextTakeover = true
        });
        using var session = CancellationTokenSource.CreateLinkedTokenSource(context.RequestAborted, lifetime.ApplicationStopping);
        var logger = context.RequestServices.GetRequiredService<ILoggerFactory>().CreateLogger("PrismYard.Server.GameConnection");
        using var close = new CloseRecord(logger, socket, context.RequestAborted, lifetime.ApplicationStopping);
        var moderationClose = new TaskCompletionSource(TaskCreationOptions.RunContinuationsAsynchronously);
        close.ModerationClose = moderationClose.Task;
        GameRoom game;
        Player? player;
        try
        {
            (game, player) = directory.Join(code, name, world, teamSize, modelId, playSession, moderationClose,
                accessMode, returnProof, preferredTeam, gameMode, MatchPlatforms.Web);
        }
        catch (Exception error) when (error is ProfileBannedException or VerificationRequiredException or GameSeatException)
        {
            close.Category = error switch
            {
                ProfileBannedException => "profile_banned",
                VerificationRequiredException => "verification_required",
                _ => "seat_unavailable"
            };
            await socket.CloseOutputAsync(WebSocketCloseStatus.PolicyViolation, error.Message, session.Token);
            close.SentCode = WebSocketCloseStatus.PolicyViolation;
            return;
        }
        close.Peer = player;
        if (player is null)
        {
            close.Category = "room_full";
            await socket.CloseOutputAsync(WebSocketCloseStatus.PolicyViolation, "Room is full.", session.Token);
            close.SentCode = WebSocketCloseStatus.PolicyViolation;
            return;
        }

        try
        {
            if (returnProof is null)
                playSession.RememberAppearance(selectedName.Length > 0 ? player.Name : null, player.Model);
            await ExchangeAsync(socket, game, player, directory, session, close, moderationClose.Task, playSession);
        }
        catch (OperationCanceledException) when (session.IsCancellationRequested || socket.State == WebSocketState.Aborted)
        {
            // The connection ended during a pending read or write.
        }
        catch (WebSocketException)
        {
            // A peer can disappear before completing the closing handshake.
        }
        finally
        {
            var holdSeat = ShouldHoldSeat(close.Category, socket.CloseStatus, socket.CloseStatusDescription)
                && !moderationClose.Task.IsCompleted && !lifetime.ApplicationStopping.IsCancellationRequested;
            directory.Leave(game.Code, game, player, playSession, holdSeat);
        }
    }

    internal static bool ShouldHoldSeat(string category, WebSocketCloseStatus? status, string? description)
    {
        // The sender can finish first after it observes CloseReceived. Honor a
        // deliberate Leave even when that race classified the end as a send failure.
        if (status == WebSocketCloseStatus.NormalClosure && description == "Left room.") return false;
        if (category is "send_ended" or "receive_ended" or "outbox_full") return true;
        if (category != "peer_close") return false;

        // A page hide or reload may send an empty close frame.
        return status is null or WebSocketCloseStatus.Empty or WebSocketCloseStatus.EndpointUnavailable ||
            (status == WebSocketCloseStatus.NormalClosure && string.IsNullOrEmpty(description));
    }

    private static Task RejectChoiceAsync(HttpContext context, string reason)
    {
        context.Response.StatusCode = StatusCodes.Status400BadRequest;
        return context.Response.WriteAsync(reason);
    }

    private static async Task ExchangeAsync(WebSocket socket, GameRoom game, Player player, RoomDirectory directory,
        CancellationTokenSource session, CloseRecord close, Task moderationClose, VerifiedPlaySession playSession)
    {
        var sender = SendAsync(socket, player, session.Token, close, playSession.Revoked);
        var receiver = ReceiveAsync(socket, game, player, directory, playSession, session.Token);
        var first = await Task.WhenAny(sender, receiver, moderationClose, playSession.Revoked);
        close.ObserveCancellation();
        if (moderationClose.IsCompleted || playSession.Revoked.IsCompleted)
        {
            var banned = moderationClose.IsCompleted;
            if (!banned) directory.ReleaseSession(player, playSession);
            close.Category = banned ? "profile_banned" : "session_ended";
            try
            {
                await sender;
                if (socket.State is WebSocketState.Open or WebSocketState.CloseReceived)
                {
                    using var timeout = CancellationTokenSource.CreateLinkedTokenSource(session.Token);
                    timeout.CancelAfter(SendDeadlineMs);
                    await socket.CloseOutputAsync(WebSocketCloseStatus.PolicyViolation,
                        banned ? "This profile is banned from game rooms." : SignInRequired, timeout.Token);
                    close.SentCode = WebSocketCloseStatus.PolicyViolation;
                    // A command can detect the revoked session and finish its read loop before the close handshake.
                    try
                    {
                        await receiver.WaitAsync(timeout.Token);
                        var discard = new byte[2048];
                        while (socket.State == WebSocketState.CloseSent)
                            await socket.ReceiveAsync(discard.AsMemory(), timeout.Token);
                    }
                    catch (OperationCanceledException) when (timeout.IsCancellationRequested) { }
                }
            }
            finally
            {
                await session.CancelAsync();
                await receiver;
            }
            return;
        }
        if (first == sender)
        {
            close.Category = sender.IsCompletedSuccessfully && player.OutboxWasFull ? "outbox_full" : "send_ended";
            await session.CancelAsync();
        }
        else if (receiver.IsCompletedSuccessfully)
        {
            var (status, _) = await receiver;
            close.Category = status == WebSocketCloseStatus.NormalClosure ? "peer_close" : "protocol_close";
        }
        else
        {
            close.Category = "receive_ended";
        }
        close.TransportError = (first.Exception?.GetBaseException() as WebSocketException)?.WebSocketErrorCode;

        player.Complete();
        await Task.WhenAll(sender, receiver);
        if (socket.State is WebSocketState.Open or WebSocketState.CloseReceived)
        {
            var (status, description) = await receiver;
            await socket.CloseOutputAsync(status, description, session.Token);
            close.SentCode = status;
        }
    }

    // Welcome packets contain the return proof. Only full public game states are eligible.
    // Unknown packet layouts, private markers and replies default to uncompressed delivery.
    internal static WebSocketMessageFlags MessageFlags(ReadOnlySpan<byte> json)
    {
        var publicState = json.Length >= 4096
            && json.StartsWith("{\"type\":\"state\","u8)
            && json.IndexOf("\"teamPings\":[],"u8) >= 0;
        return publicState
            ? WebSocketMessageFlags.EndOfMessage
            : WebSocketMessageFlags.EndOfMessage | WebSocketMessageFlags.DisableCompression;
    }

    private static async Task SendAsync(WebSocket socket, Player player, CancellationToken token, CloseRecord close, Task sessionRevoked)
    {
        await foreach (var message in player.Outbox.ReadAllAsync(token))
        {
            if (close.ModerationClose?.IsCompleted == true || sessionRevoked.IsCompleted || socket.State != WebSocketState.Open)
            {
                return;
            }

            using var deadline = new CancellationTokenSource(SendDeadlineMs);
            using var sendCancellation = CancellationTokenSource.CreateLinkedTokenSource(token, deadline.Token);
            try
            {
                await socket.SendAsync(message.AsMemory(), WebSocketMessageType.Text, MessageFlags(message), sendCancellation.Token);
            }
            catch (Exception error) when (error is OperationCanceledException or WebSocketException)
            {
                close.SendDeadlineExpired = deadline.IsCancellationRequested;
                throw;
            }
        }
    }

    private sealed class CloseRecord(ILogger logger, WebSocket socket, CancellationToken requestAborted, CancellationToken stopping) : IDisposable
    {
        private bool serverStopping;
        private bool requestWasAborted;
        public Task? ModerationClose { get; set; }
        public Player? Peer { private get; set; }
        public string Category { get; set; } = "join_ended";
        public WebSocketCloseStatus? SentCode { private get; set; }
        public WebSocketError? TransportError { private get; set; }
        public bool SendDeadlineExpired { private get; set; }

        public void ObserveCancellation()
        {
            serverStopping = stopping.IsCancellationRequested;
            requestWasAborted = requestAborted.IsCancellationRequested;
        }

        public void Dispose()
        {
            var category = Category;
            if (category is "send_ended" or "receive_ended")
            {
                category = (SendDeadlineExpired, serverStopping, requestWasAborted) switch
                {
                    (true, _, _) => "send_deadline",
                    (_, true, _) => "server_stopping",
                    (_, _, true) => "request_aborted",
                    _ => category
                };
            }
            // Only protocol metadata is logged. The random welcome ID is shared with that run's QA observer.
            logger.LogInformation("ws_end utc={Utc:O} connectionId={ConnectionId} category={Category} code={Code} " +
                "sentCode={SentCode} transportError={TransportError} sendDeadlineMs={SendDeadlineMs} sendDeadlineExpired={SendDeadlineExpired} " +
                "outboxCapacity={OutboxCapacity} outboxDepth={OutboxDepth} outboxWasFull={OutboxWasFull}",
                DateTimeOffset.UtcNow, Peer?.Id ?? Guid.NewGuid().ToString("N"), category, (int?)(socket.CloseStatus ?? SentCode),
                (int?)SentCode, TransportError, SendDeadlineMs, SendDeadlineExpired,
                Player.OutboxCapacity, Peer?.Outbox.Count, Peer?.OutboxWasFull);
        }
    }

    private static async Task<(WebSocketCloseStatus, string)> ReceiveAsync(WebSocket socket, GameRoom game, Player player,
        RoomDirectory directory, VerifiedPlaySession playSession, CancellationToken token)
    {
        var budget = new ConnectionCommandBudget(TimeProvider.System);
        var guard = new FairPlayGuard(TimeProvider.System);
        var buffer = new byte[2048];
        var received = 0;
        while (true)
        {
            var frame = await socket.ReceiveAsync(buffer.AsMemory(received), token);
            if (frame.MessageType == WebSocketMessageType.Close)
            {
                return (WebSocketCloseStatus.NormalClosure, "Left room.");
            }

            if (frame.MessageType != WebSocketMessageType.Text)
            {
                return (WebSocketCloseStatus.InvalidMessageType, "Expected a JSON text message.");
            }

            received += frame.Count;
            if (frame.EndOfMessage)
            {
                try
                {
                    var command = JsonSerializer.Deserialize<ClientCommand>(buffer.AsSpan(0, received), JsonOptions);
                    if (command is not null && guard.IsCurrent(command) && await budget.AdmitAsync(command, token))
                    {
                        if (!directory.ApplyCommand(game, player, playSession, command, guard))
                            return (WebSocketCloseStatus.PolicyViolation, SignInRequired);
                    }
                }
                catch (JsonException)
                {
                    return (WebSocketCloseStatus.InvalidPayloadData, "Invalid game command.");
                }

                received = 0;
            }
            else if (received == buffer.Length)
            {
                return (WebSocketCloseStatus.MessageTooBig, "Game command exceeds 2048 bytes.");
            }
        }
    }
}
