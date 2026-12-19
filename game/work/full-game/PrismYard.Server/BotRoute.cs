namespace PrismYard.Server;

internal sealed class BotRoute
{
    internal const double ArrivalRadius = .075;
    internal List<int> Cells { get; private set; } = [];
    internal int Cursor { get; private set; }
    internal bool Arrived => Cells.Count > 0 && Cursor == Cells.Count;
    internal bool NeedsPlan(TimeSpan now, BotPoint goal) =>
        now >= retryAfter && (destination is null || destination.Value.Distance(goal) > 1);

    private BotPoint? destination;
    private BotPoint progressPosition;
    private TimeSpan progressAt;
    private TimeSpan retryAfter;
    private int avoid = -1;

    internal void Plan(BotNavigationMesh mesh, BotPoint position, BotPoint goal, IReadOnlySet<int> busy, TimeSpan now)
    {
        Cells = mesh.Plan(position, goal, busy, avoid);
        destination = Cells.Count == 0 ? null : goal;
        Cursor = 0;
        progressAt = now;
        progressPosition = position;
        retryAfter = now + TimeSpan.FromMilliseconds(400);
        avoid = -1;
    }

    internal void Steer(Player bot, BotNavigationMesh mesh, TimeSpan now, double? facing)
    {
        var position = BotPoint.At(bot);
        while (Cursor < Cells.Count && position.Distance(mesh.Point(Cells[Cursor])) < ArrivalRadius)
        {
            Cursor++;
            if (Cursor == Cells.Count) break;
            // Combine straight runs, stopping accurately at every corner.
            var step = Cells[Cursor] - Cells[Cursor - 1];
            while (Cursor + 1 < Cells.Count && Cells[Cursor + 1] - Cells[Cursor] == step) Cursor++;
        }
        if (Cursor >= Cells.Count)
        {
            bot.SetInput(0, 0, facing ?? bot.Yaw);
            return;
        }
        if (position.Distance(progressPosition) > .20)
        {
            progressPosition = position;
            progressAt = now;
        }
        if (now - progressAt >= TimeSpan.FromSeconds(1))
        {
            avoid = Cells[Cursor];
            destination = null;
            Cells.Clear();
            Cursor = 0;
            bot.SetInput(0, 0, facing ?? bot.Yaw);
            return;
        }
        var waypoint = mesh.Point(Cells[Cursor]);
        var movementYaw = Math.Atan2(waypoint.X - bot.X, waypoint.Z - bot.Z);
        var yaw = facing ?? movementYaw;
        var speed = Math.Clamp(position.Distance(waypoint) / .95, .15, 1);
        bot.SetInput(speed * Math.Cos(movementYaw - yaw), speed * Math.Sin(movementYaw - yaw), yaw);
    }
}
