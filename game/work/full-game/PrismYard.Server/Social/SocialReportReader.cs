namespace PrismYard.Server.Social;

internal sealed record RoomReportSummary(string ReportId, string Room, int Round, string RoundId,
    string TargetProfileId, string Reason, DateTimeOffset CreatedAt);

internal static class SocialReportReader
{
    // The admin endpoint checks the caller's room permission before using this read-only projection.
    internal static RoomReportSummary[] ReadForRoom(string room)
    {
        var canonicalRoom = room.ToUpperInvariant();
        return new SocialStore().Read().Reports
            .Where(report => report.Game?.Room == canonicalRoom)
            .OrderByDescending(report => report.CreatedAt)
            .Select(report => new RoomReportSummary(report.ReportId, report.Game!.Room, report.Game.Round,
                report.Game.RoundId, report.SubjectId, report.Reason, report.CreatedAt))
            .ToArray();
    }
}
