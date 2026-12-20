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
    private BotPoint? turnTarget;
    private BotPoint? entryCorner;
    private bool reuseAnchor;
    private int firstRun;
    private BotPoint? checkedFrom;
    private BotPoint progressPosition;
    private TimeSpan progressAt;
    private TimeSpan retryAfter;
    private int avoid = -1;

    internal void Plan(BotNavigationMesh mesh, BotPoint position, BotPoint goal, IReadOnlySet<int> busy, TimeSpan now)
    {
        Cells = mesh.Plan(position, goal, busy, avoid);
        entryCorner = null;
        if (Cells.Count == 0 && mesh.EdgeEntry(position, goal, busy, avoid, out var corner) is { } entry)
        {
            Cells = mesh.Plan(entry, goal, busy, avoid);
            if (Cells.Count > 0) entryCorner = corner;
        }
        destination = Cells.Count == 0 ? null : goal;
        turnTarget = null;
        firstRun = 0;
        checkedFrom = null;
        Cursor = 0;
        reuseAnchor = Cells.Count > 2 && position.Distance(mesh.Point(Cells[0])) < ArrivalRadius;
        progressAt = now;
        progressPosition = position;
        retryAfter = now + TimeSpan.FromMilliseconds(400);
        avoid = -1;
    }

    // A small amount of lateral speed carried into a turn can change the
    // line beside a deck. Reuse only the part still ahead on the same line.
    private bool ClearAlongEdge(BotNavigationMesh mesh, BotPoint position, BotPoint parallel, BotPoint end, bool alongX)
    {
        if (checkedFrom is { } start)
        {
            var sameLine = alongX ? position.Z == start.Z : position.X == start.X;
            var between = alongX
                ? (position.X - start.X) * (position.X - end.X) <= 0
                : (position.Z - start.Z) * (position.Z - end.Z) <= 0;
            if (sameLine && between) return true;
        }

        checkedFrom = null;
        if (!mesh.CanWalk(position, parallel) || !mesh.CanWalk(parallel, end) ||
            !mesh.CanWalk(parallel, mesh.Point(Cells[Cursor + 1]))) return false;
        checkedFrom = position;
        return true;
    }

    internal void Steer(Player bot, BotNavigationMesh mesh, TimeSpan now, double? facing)
    {
        var position = BotPoint.At(bot);
        while (Cursor < Cells.Count && position.Distance(mesh.Point(Cells[Cursor])) < ArrivalRadius)
        {
            turnTarget = null;
            Cursor++;
            if (Cursor == Cells.Count) break;
            // A fresh destination can reuse the previous stop's anchor.
            // The bot never walks onto that cell before combining the run.
            var first = Cursor;
            var step = Cells[Cursor] - Cells[Cursor - 1];
            while (Cursor + 1 < Cells.Count && Cells[Cursor + 1] - Cells[Cursor] == step) Cursor++;
            if (!reuseAnchor || first != 1 || Cursor == first) continue;
            var end = mesh.Point(Cells[Cursor]);
            // The mesh links cardinal neighbours only. A row step is ±1.
            var alongX = Math.Abs(step) == 1;
            var offset = alongX ? end.Z - position.Z : end.X - position.X;
            if (Cursor + 1 < Cells.Count) firstRun = Cursor;
            if (offset == 0 || mesh.CanWalk(position, end)) continue;

            var next = mesh.Point(Cells[first]);
            if (firstRun != 0 && !mesh.CanWalk(position, next))
            {
                var parallel = alongX ? end with { Z = position.Z } : end with { X = position.X };
                if (ClearAlongEdge(mesh, position, parallel, end, alongX)) continue;
            }
            firstRun = 0;

            // Take the first step on the clear side, still inside that cell's
            // arrival tolerance. Leave both the grid and the final goal intact.
            Cursor = first;
            var margin = Math.CopySign(ArrivalRadius / 2, offset);
            var safe = alongX ? next with { Z = next.Z + margin } : next with { X = next.X + margin };
            if (mesh.CanWalk(position, safe) && mesh.CanWalk(safe, end))
                turnTarget = safe;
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
        var waypoint = turnTarget ?? mesh.Point(Cells[Cursor]);
        if (entryCorner is { } corner)
        {
            if (Cursor == 0 && position.Distance(corner) >= ArrivalRadius)
                waypoint = corner;
            else entryCorner = null;
        }
        if (firstRun != 0 && Cursor == firstRun)
        {
            // A diagonal sweep can start beyond the lip. Check the transverse
            // step at the actual feet before steering back to the grid line.
            var alongX = Math.Abs(Cells[Cursor] - Cells[Cursor - 1]) == 1;
            var inward = alongX ? position with { Z = waypoint.Z } : position with { X = waypoint.X };
            if (position != inward && !mesh.CanWalk(position, inward))
            {
                var parallel = alongX ? waypoint with { Z = position.Z } : waypoint with { X = position.X };
                if (ClearAlongEdge(mesh, position, parallel, waypoint, alongX)) waypoint = parallel;
            }
            else checkedFrom = null;
        }
        var movementYaw = Math.Atan2(waypoint.X - bot.X, waypoint.Z - bot.Z);
        var yaw = facing ?? movementYaw;
        var speed = Math.Clamp(position.Distance(waypoint) / .95, .15, 1);
        bot.SetInput(speed * Math.Cos(movementYaw - yaw), speed * Math.Sin(movementYaw - yaw), yaw);
    }
}
