namespace PrismYard.Server;

internal sealed record RankedMember(string ProfileId, string Team);
internal sealed record RankedChange(string ProfileId, string Team, int Before, int After);
internal sealed record RankedResult(string Platform, string MatchId, string? Winner, RankedChange[] Changes);

internal static class RankedRules
{
    internal const int TeamSize = 5;
    internal const int StartingRating = 1000;
    internal const int WinPoints = 20;
    internal const int LossPoints = -20;
    internal const int DrawPoints = 0;
    internal const int Floor = 0;

    internal static void ValidateRoster(IReadOnlyList<RankedMember> members)
    {
        if (members.Count != 2 * TeamSize ||
            members.Any(member => string.IsNullOrWhiteSpace(member.ProfileId)) ||
            members.Select(member => member.ProfileId).Distinct(StringComparer.Ordinal).Count() != members.Count ||
            members.Count(member => member.Team == "cyan") != TeamSize ||
            members.Count(member => member.Team == "amber") != TeamSize)
            throw new ArgumentException("Starting a ranked match requires ten distinct profiles on two teams of five.", nameof(members));
    }

    internal static int RatingAfter(int before, string team, string? winner)
    {
        if (before < Floor || team is not ("cyan" or "amber") || winner is not (null or "cyan" or "amber"))
            throw new ArgumentException("Calculating a ranked result requires a valid rating, team and winner.");
        var change = winner is null ? DrawPoints : winner == team ? WinPoints : LossPoints;
        return Math.Max(Floor, checked(before + change));
    }
}
