namespace PrismYard.Server.Social;

internal static class SocialChat
{
    private sealed record ChatInput(string? Text);
    private sealed record ChatMessage(long Id, string ProfileId, string Text, DateTimeOffset SentAt);

    public static void Map(RouteGroupBuilder social, SocialStore store)
    {
        var gate = new Lock();
        var messages = new Queue<ChatMessage>();
        long next = 0;
        social.MapPost("/chat", (HttpContext context, ChatInput input) =>
        {
            if (!ProfileEndpoints.Verified(context))
            {
                return Results.StatusCode(StatusCodes.Status403Forbidden);
            }
            var text = input.Text?.Trim();
            if (string.IsNullOrEmpty(text) || text.Length > 300 || text.Any(char.IsControl))
            {
                return Results.BadRequest(new { error = "Enter a single line of 1 to 300 characters." });
            }
            lock (gate)
            {
                var now = DateTimeOffset.UtcNow;
                var sender = ProfileEndpoints.Identity(context);
                if (messages.Any(message => message.ProfileId == sender && now - message.SentAt < TimeSpan.FromMilliseconds(500)))
                {
                    return Results.StatusCode(StatusCodes.Status429TooManyRequests);
                }
                var entry = new ChatMessage(++next, sender, text, now);
                messages.Enqueue(entry);
                if (messages.Count > 100)
                {
                    messages.Dequeue();
                }
                return Results.Ok(entry);
            }
        });
        social.MapGet("/chat", (HttpContext context, long? after) =>
        {
            var recipient = ProfileEndpoints.Identity(context);
            lock (gate)
            {
                var policy = store.Read();
                var visible = messages.Where(entry => entry.Id > after.GetValueOrDefault() &&
                    entry.SentAt > DateTimeOffset.UtcNow.AddMinutes(-15) && !policy.HiddenFrom(recipient, entry.ProfileId)).ToArray();
                return Results.Ok(new { messages = visible, cursor = next });
            }
        });
    }
}
