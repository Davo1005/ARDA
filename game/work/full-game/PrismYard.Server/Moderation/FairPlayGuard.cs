namespace PrismYard.Server;

internal readonly record struct FairPlayDecision(bool Allowed, string? SignalReason = null,
    DateTimeOffset? SignalUtc = null);

// One ordered receive loop owns this instance for the lifetime of its WebSocket connection.
internal sealed class FairPlayGuard(TimeProvider clock)
{
    private const long MaxClientSequence = 9_007_199_254_740_991; // Largest exact JavaScript integer.
    private static readonly HashSet<string> ServerFields = new(StringComparer.OrdinalIgnoreCase)
    {
        "x", "y", "z", "position", "scores", "score", "winner", "damage", "hit", "hp", "armor", "xp", "cooldown",
        "grounded", "spawnSequence", "wallContactSequence", "landingSequence", "pulseSequence", "moveScale", "crouching", "sprinting"
    };

    private long lastSequence;
    private bool reportedStateClaim;

    // Check before spending rate credit. Once numbered, every command on this connection uses that stream.
    public bool IsCurrent(ClientCommand command) => command.Sequence is long sequence
        ? sequence > lastSequence && sequence <= MaxClientSequence
        : lastSequence == 0;

    public FairPlayDecision Evaluate(ClientCommand command)
    {
        if (!IsCurrent(command))
        {
            return new(false);
        }
        if (command.Sequence is long sequence)
        {
            lastSequence = sequence;
        }

        if (command.ExtraFields?.Keys.Any(ServerFields.Contains) == true)
        {
            // A retry or several fields in one command must not create multiple moderation records.
            if (reportedStateClaim)
            {
                return new(false);
            }
            reportedStateClaim = true;
            return new(false, "client_claimed_authoritative_state", clock.GetUtcNow());
        }

        var allowed = command.Type switch
        {
            "input" => command.TryGetMovement(out _, out _, out _),
            "equip" => command.Slot is int slot && DeviceCatalog.IsMatchSlot(slot),
            "pulse" or "reload" or "jump" or "restart" or "console" or "ping" => true,
            _ => false
        };
        return new(allowed);
    }
}
