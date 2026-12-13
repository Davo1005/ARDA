namespace PrismYard.Server;

internal sealed partial class GameRoom
{
    private void SteerBotToZone(Player bot, ZoneDefinition zone)
    {
        if (zone.Contains(bot.X, bot.Z))
        {
            bot.SetInput(0, 0, bot.Yaw);
            return;
        }

        // On both objective maps the team's first spawn faces its entry lane.
        // The outer seats join that lane before turning toward the circle.
        var entry = world.Spawn(bot.Team, 0);
        var (forwardX, forwardZ) = Math.SinCos(entry.Yaw);
        var dx = bot.X - entry.X;
        var dz = bot.Z - entry.Z;
        var alongLane = dx * forwardX + dz * forwardZ;
        var acrossLane = dx * forwardZ - dz * forwardX;
        var joiningLane = alongLane < Arena.PlayerRadius && Math.Abs(acrossLane) > Arena.PlayerRadius;
        var targetX = joiningLane ? entry.X : zone.X;
        var targetZ = joiningLane ? entry.Z : zone.Z;
        bot.SetInput(1, 0, Math.Atan2(targetX - bot.X, targetZ - bot.Z));
    }
}
