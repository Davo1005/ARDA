namespace PrismYard.Server;

internal sealed class BotRoute
{
    internal const double ArrivalRadius = .075;
    internal List<int> Cells { get; private set; } = [];
    internal int Cursor { get; private set; }
    internal bool Arrived => Cells.Count > 0 && Cursor == Cells.Count;
    internal bool NeedsPlan(TimeSpan now, BotPoint goal) =>
        now >= retryAfter && (destination is null || destination.Value.Distance(goal) > 1);

    private BotPoint previous;
    private BotPoint? destination;
    private BotPoint? turnTarget;
    private int brakeAt = -1;
    private (BotPoint Corner, double Limit)? leavingTurn;
    private BotPoint? entryCorner;
    private bool reuseAnchor;
    private bool towardsRise;
    private int ledgeRun = -1;
    private int firstRun;
    private BotPoint? checkedFrom;
    private BotPoint progressPosition;
    private TimeSpan progressAt;
    private TimeSpan retryAfter;
    private int avoid = -1;

    internal void Plan(BotNavigationMesh mesh, BotPoint position, BotPoint goal, IReadOnlySet<int> busy, TimeSpan now)
    {
        Cells = mesh.Plan(position, goal, busy, avoid);
        previous = position;
        entryCorner = null;
        brakeAt = -1;
        leavingTurn = null;
        if (Cells.Count == 0 && mesh.EdgeEntry(position, goal, busy, avoid, out var corner) is { } entry)
        {
            Cells = mesh.Plan(entry, goal, busy, avoid);
            if (Cells.Count > 0) entryCorner = corner;
        }
        destination = Cells.Count == 0 ? null : goal;
        turnTarget = null;
        firstRun = 0;
        ledgeRun = -1;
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

    private bool TurnsIntoRun(int step)
    {
        if (Cursor + 2 >= Cells.Count) return false;
        var nextStep = Cells[Cursor + 1] - Cells[Cursor];
        return Math.Abs(step) != Math.Abs(nextStep) && Cells[Cursor + 2] - Cells[Cursor + 1] == nextStep;
    }

    private static bool BlockedAhead(BotNavigationMesh mesh, BotPoint origin, int step, double distance)
    {
        var margin = Math.CopySign(distance, step);
        var beyond = Math.Abs(step) == 1
            ? origin with { X = origin.X + margin }
            : origin with { Z = origin.Z + margin };
        return !mesh.CanWalk(origin, beyond);
    }

    private (BotPoint Corner, double Limit)? TurnExit(BotNavigationMesh mesh, BotPoint position)
    {
        if (Cursor == 0) return null;
        var corner = mesh.Point(Cells[Cursor]);
        if (Cursor == brakeAt) return (corner, .25);

        // A long step can carry the bot past a corner that was clear on
        // approach. Test the next two arrival radii from the actual feet.
        var step = Cells[Cursor] - Cells[Cursor - 1];
        if (!TurnsIntoRun(step)) return null;
        var offset = Math.Abs(step) == 1 ? position.X - corner.X : position.Z - corner.Z;
        if (offset * step <= 0 || !BlockedAhead(mesh, position, step, 2 * ArrivalRadius)) return null;
        return (corner, .5);
    }

    // Allow for travel at the requested pace during the longest update.
    // When slowing, include the extra distance covered before reaching it.
    private static double ApproachDistance(Player bot, double forward, double target, double scale)
    {
        const double maxStepSeconds = .1;
        var loss = Math.Max(0, forward - target);
        return target * maxStepSeconds * bot.Loadout.MoveScale + loss * loss * scale;
    }

    // A turn can be accepted just short of its grid point. The bot can
    // still carry enough speed to reach the wall on the far side.
    private bool NeedsTurnBrake(Player bot, BotNavigationMesh mesh, BotPoint position, BotPoint waypoint, ref double speed)
    {
        if (Cursor < 2 || !bot.Grounded) return false;
        const double clearance = .003;
        var step = Cells[Cursor] - Cells[Cursor - 1];
        var alongX = Math.Abs(step) == 1;
        var (vx, vz) = bot.WalkVelocity;
        var forward = (alongX ? vx : vz) * Math.Sign(step);
        var side = alongX ? vz : vx;
        var remaining = (alongX ? waypoint.X - position.X : waypoint.Z - position.Z) * Math.Sign(step);
        var scale = bot.Loadout.MoveScale / (2 * MovementPhysics.Acceleration);

        // While still walking, slowing to zero takes v/a seconds and covers
        // v²/(2a). Test the current line and the inside edge of the corner.
        var stoppingDistance = forward * forward * scale;
        // Near the final cell, a long stride can skip the entire arrival
        // circle. Release input only if the normal approach would overshoot
        // and braking along the current velocity stops inside that circle.
        if (Cursor == Cells.Count - 1 && forward > 0 && remaining > 0 &&
            remaining <= 2 * ArrivalRadius && stoppingDistance > remaining + ArrivalRadius)
        {
            var coast = double.Hypot(vx, vz) * bot.Loadout.MoveScale / (2 * MovementPhysics.Braking);
            var stop = new BotPoint(position.X + vx * coast, position.Z + vz * coast);
            if (stop.Distance(waypoint) < ArrivalRadius && mesh.CanWalk(position, stop)) return true;
        }

        if (forward > 0 && stoppingDistance > remaining && Cursor + 1 < Cells.Count)
        {
            var next = Cells[Cursor + 1] - Cells[Cursor];
            if (Math.Abs(next) != Math.Abs(step))
            {
                if (Cursor == brakeAt || BlockedAhead(mesh, position, step, stoppingDistance)) return true;
                var inset = Math.CopySign(clearance, next);
                var edge = alongX ? position with { Z = waypoint.Z - inset } : position with { X = waypoint.X - inset };
                var parallelExit = Cursor + 2 < Cells.Count && Cells[Cursor + 2] - Cells[Cursor + 1] == step;
                // A short offset leaves little room for the old velocity to
                // settle. Slow before the stride can reach the inside wall.
                if (parallelExit && remaining > 0 && remaining <= 2 * ArrivalRadius)
                {
                    var target = speed * MovementPhysics.WalkSpeed * bot.StanceSpeedScale;
                    var approach = ApproachDistance(bot, forward, target, scale) + clearance;
                    if (BlockedAhead(mesh, edge, step, approach)) speed *= .25;

                    // Sideways speed also takes time to shed. Estimate the
                    // forward drift while both axes slow together. Release
                    // input only if the braking stop is inside the turn.
                    var pace = double.Hypot(vx, vz);
                    var brakeScale = pace * bot.Loadout.MoveScale / (2 * MovementPhysics.Braking);
                    var rest = new BotPoint(position.X + vx * brakeScale, position.Z + vz * brakeScale);
                    if (rest.Distance(waypoint) < ArrivalRadius &&
                        BlockedAhead(mesh, edge, step, forward * pace * scale + clearance) &&
                        mesh.CanWalk(position, rest)) return true;
                }
                if (!BlockedAhead(mesh, edge, step, stoppingDistance)) return false;

                // A single sideways step can join two parallel runs. When the
                // feet are already on the exit side, keep rolling slowly only
                // if the projected drift stays clear of the inside edge.
                if (!parallelExit || remaining <= 0 || side * next >= 0) return true;
                // Reserve the slow roll for the last part of the approach.
                // Farther out it can carry the bot past the next offset
                // and cost a full update cycle at the stairs.
                if (remaining > 5 * ArrivalRadius) return true;
                var offset = alongX ? position.Z - waypoint.Z : position.X - waypoint.X;
                var room = offset * Math.Sign(next);
                if (room <= 2 * ArrivalRadius) return true;
                var coast = double.Hypot(vx, vz) * scale;
                if (Math.Abs(side) * coast + clearance >= room) return true;
                var stop = new BotPoint(position.X + vx * coast, position.Z + vz * coast);
                if (!mesh.CanWalk(position, stop)) return true;
                speed = Math.Min(speed, .25);
                return false;
            }
        }

        if (Cursor == brakeAt && forward > 0 && remaining <= 4 * ArrivalRadius &&
            stoppingDistance <= remaining)
        {
            var target = speed * MovementPhysics.WalkSpeed * bot.StanceSpeedScale;
            if (forward > target && ApproachDistance(bot, forward, target, scale) + clearance > remaining)
                speed *= .25;
        }

        // On a straight exit both axes share the acceleration budget. A
        // quarter-speed corner has less room for the usual slow approach.
        var lateral = Math.Abs(side);
        var threshold = leavingTurn is { Limit: .25 } ? .45 : .9;
        if (lateral <= threshold || Cells[Cursor - 1] - Cells[Cursor - 2] != step) return false;

        bool DriftsIntoWall(double pace)
        {
            var gain = Math.Max(0, pace * MovementPhysics.WalkSpeed - forward);
            var drift = lateral * double.Hypot(lateral, gain) * scale + clearance;
            var offset = Math.CopySign(drift, side);
            var limit = alongX ? position with { Z = position.Z + offset } : position with { X = position.X + offset };
            return !mesh.CanWalk(position, limit);
        }
        if (!DriftsIntoWall(speed)) return false;

        // Only roll through an overshoot if the old axis can settle
        // within one arrival radius and the slower turn clears the wall.
        // Hold the lower limit until SteeringSpeed releases the turn.
        if (leavingTurn is not { Limit: .5 } turn || speed <= .25 ||
            lateral * lateral * scale > ArrivalRadius || DriftsIntoWall(.25)) return true;
        speed = .25;
        leavingTurn = (turn.Corner, speed);
        return false;
    }

    private double SteeringSpeed(BotPoint position, BotPoint waypoint)
    {
        var distance = position.Distance(waypoint);
        var speed = Cursor == brakeAt
            ? Math.Min(1, distance / 1.05)
            : Math.Clamp(distance / .95, .15, 1);
        if (leavingTurn is not { } turn) return speed;

        // Both axes share one acceleration budget. Let the old velocity
        // decay before asking for full speed along the wall.
        var alongX = Math.Abs(Cells[Cursor] - Cells[Cursor - 1]) == 1;
        var travel = alongX ? position.X - turn.Corner.X : position.Z - turn.Corner.Z;
        if (Math.Abs(travel) < ArrivalRadius) return Math.Min(speed, turn.Limit);
        leavingTurn = null;
        return speed;
    }

    // Both samples can fall outside the arrival radius even though the
    // intervening stride went through the turn. Check the incoming leg
    // only. A later reversal or a new plan cannot complete the corner.
    private bool CrossedLedgeTurn(BotNavigationMesh mesh, BotPoint position)
    {
        if (Math.Abs(position.X - previous.X) < 2 * ArrivalRadius &&
            Math.Abs(position.Z - previous.Z) < 2 * ArrivalRadius) return false;
        if (Cursor < 2 || Cursor + 1 >= Cells.Count || Cursor == brakeAt || turnTarget.HasValue) return false;
        var corner = mesh.Point(Cells[Cursor]);
        var step = Cells[Cursor] - Cells[Cursor - 1];
        var alongX = Math.Abs(step) == 1;
        var beyond = alongX ? position.X - corner.X : position.Z - corner.Z;
        if (step * beyond <= 0 || Math.Abs(beyond) >= 2 * ArrivalRadius) return false;
        var before = alongX ? corner.X - previous.X : corner.Z - previous.Z;
        if (before * step <= 0 || Math.Abs(before + beyond) < 2 * ArrivalRadius) return false;
        if (Cells[Cursor - 1] - Cells[Cursor - 2] != step) return false;

        var across = alongX ? previous.Z - corner.Z : position.X - corner.X;
        if (Math.Abs(across) >= ArrivalRadius || position.Distance(corner) < ArrivalRadius) return false;

        var next = Cells[Cursor + 1] - Cells[Cursor];
        if (Math.Abs(next) == Math.Abs(step)) return false;
        if (Cursor != ledgeRun)
        {
            var exit = Cursor + 1;
            while (exit + 1 < Cells.Count && Cells[exit + 1] - Cells[exit] == next) exit++;
            if (exit == Cursor + 1 ||
                !mesh.FollowsLedge(Cells[Cursor], Cells[exit], ArrivalRadius, step, out _)) return false;
        }
        return mesh.ClearLevelTurn(previous, position, corner, mesh.Point(Cells[Cursor + 1]));
    }

    private static bool CanSlowAtExit(Player bot, bool alongX, double remaining)
    {
        var (vx, vz) = bot.WalkVelocity;
        var speed = alongX ? vx : vz;
        if (speed * remaining <= 0) return false;

        // Reserve half the arrival radius for the sideways correction.
        var distance = speed * speed * bot.Loadout.MoveScale / (2 * MovementPhysics.Acceleration);
        return Math.Abs(distance - Math.Abs(remaining)) <= ArrivalRadius / 2;
    }

    internal void Steer(Player bot, BotNavigationMesh mesh, TimeSpan now, double? facing)
    {
        var position = BotPoint.At(bot);
        var crossed = bot.Grounded && CrossedLedgeTurn(mesh, position);
        previous = position;
        while (Cursor < Cells.Count && (crossed || position.Distance(mesh.Point(Cells[Cursor])) < ArrivalRadius))
        {
            turnTarget = null;
            leavingTurn = crossed ? (mesh.Point(Cells[Cursor]), .25) : TurnExit(mesh, position);
            crossed = false;
            Cursor++;
            if (Cursor == Cells.Count) break;
            // A fresh destination can reuse the previous stop's anchor.
            // The bot never walks onto that cell before combining the run.
            var first = Cursor;
            var step = Cells[Cursor] - Cells[Cursor - 1];
            while (Cursor + 1 < Cells.Count && Cells[Cursor + 1] - Cells[Cursor] == step) Cursor++;
            brakeAt = TurnsIntoRun(step) && BlockedAhead(mesh, mesh.Point(Cells[Cursor]), step, ArrivalRadius / 2)
                ? Cursor : -1;
            if (first > 1 && Cursor > first && mesh.FollowsLedge(Cells[first - 1], Cells[Cursor],
                ArrivalRadius, Cells[first - 1] - Cells[first - 2], out towardsRise))
            {
                // Settle the incoming velocity before entering the narrow side of the run.
                ledgeRun = Cursor;
                leavingTurn ??= (mesh.Point(Cells[first - 1]), .25);
            }
            if (!reuseAnchor || first != 1 || Cursor == first) continue;
            var end = mesh.Point(Cells[Cursor]);
            // The mesh links cardinal neighbours only. A row step is ±1.
            var alongX = Math.Abs(step) == 1;
            var offset = alongX ? end.Z - position.Z : end.X - position.X;
            if (Cursor + 1 < Cells.Count) firstRun = Cursor;
            if (offset == 0)
            {
                if (firstRun != 0)
                    turnTarget = mesh.ClearTangent(position, end, mesh.Point(Cells[Cursor + 1]), alongX);
                continue;
            }
            if (mesh.CanWalk(position, end)) continue;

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
        if (Cursor == ledgeRun)
        {
            // Carry the current offset past the lip. Rejoin the planned
            // line at the exit, where there is room to move sideways again.
            var alongX = Math.Abs(Cells[Cursor] - Cells[Cursor - 1]) == 1;
            var remaining = alongX ? waypoint.X - position.X : waypoint.Z - position.Z;
            var offset = alongX ? position.Z - waypoint.Z : position.X - waypoint.X;
            var atExit = Math.Abs(remaining) <= ArrivalRadius;
            // From the open side, a wide offset takes several steps to
            // recover. Start aiming at the exit when normal slowing would
            // bring the runner level with it and the diagonal is walkable.
            if (!towardsRise && Math.Abs(offset) > 2 * ArrivalRadius &&
                (atExit || CanSlowAtExit(bot, alongX, remaining)) && mesh.CanWalk(position, waypoint))
                ledgeRun = -1;
            else if (!atExit)
            {
                // If the incoming stride ran towards the rise, aim just
                // ahead on the centre line while there is room to recover.
                // From the open side, keep the safe offset until the exit.
                if (towardsRise && Math.Abs(offset) >= ArrivalRadius)
                {
                    var distance = Math.CopySign(Math.Min(Math.Abs(remaining), 2 * ArrivalRadius), remaining);
                    waypoint = alongX ? waypoint with { X = position.X + distance } : waypoint with { Z = position.Z + distance };
                }
                else waypoint = alongX ? waypoint with { Z = position.Z } : waypoint with { X = position.X };
            }
        }
        var movementYaw = Math.Atan2(waypoint.X - bot.X, waypoint.Z - bot.Z);
        var yaw = facing ?? movementYaw;
        var speed = SteeringSpeed(position, waypoint);
        // Release input for the normal braking step. Recheck from the actual
        // feet on the next update without dropping the route or changing yaw.
        if (NeedsTurnBrake(bot, mesh, position, waypoint, ref speed)) speed = 0;
        bot.SetInput(speed * Math.Cos(movementYaw - yaw), speed * Math.Sin(movementYaw - yaw), yaw);
    }
}
