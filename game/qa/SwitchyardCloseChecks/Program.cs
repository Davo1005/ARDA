using System.Net.WebSockets;
using PrismYard.Server;

var checkedCases = 0;
void ExpectHold(bool expected, string category, WebSocketCloseStatus? status, string? description)
{
    var actual = GameConnection.ShouldHoldSeat(category, status, description);
    if (actual != expected)
    {
        throw new InvalidOperationException($"Incorrect reservation decision for {category} and {status}.");
    }
    checkedCases++;
}

foreach (var category in new[] { "peer_close", "send_ended", "receive_ended", "outbox_full" })
{
    ExpectHold(false, category, WebSocketCloseStatus.NormalClosure, "Left room.");
    ExpectHold(true, category, WebSocketCloseStatus.NormalClosure, "");
    ExpectHold(true, category, WebSocketCloseStatus.NormalClosure, null);
    ExpectHold(true, category, WebSocketCloseStatus.Empty, null);
    ExpectHold(true, category, WebSocketCloseStatus.EndpointUnavailable, null);
    ExpectHold(true, category, null, null);
}

foreach (var category in new[] { "session_ended", "profile_banned", "protocol_close" })
{
    ExpectHold(false, category, null, null);
    ExpectHold(false, category, WebSocketCloseStatus.NormalClosure, "");
}

ExpectHold(false, "peer_close", WebSocketCloseStatus.PolicyViolation, null);
ExpectHold(false, "peer_close", WebSocketCloseStatus.NormalClosure, "Finished");
Console.WriteLine($"Verified {checkedCases} server reservation decisions.");
