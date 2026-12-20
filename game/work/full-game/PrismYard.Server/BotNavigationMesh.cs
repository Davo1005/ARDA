using System.Buffers;
using System.Runtime.CompilerServices;

namespace PrismYard.Server;

internal readonly record struct BotPoint(double X, double Z)
{
    internal double Distance(BotPoint other) => double.Hypot(other.X - X, other.Z - Z);
    internal static BotPoint At(Player player) => new(player.X, player.Z);
}

// A cardinal square mesh in player-foot coordinates. Each edge is usable in both
// directions, so a route never asks a grounded bot to climb the side of a deck.
internal sealed class BotNavigationMesh
{
    private const double Cell = .4;
    private const double LimitTolerance = 1e-8;
    private static readonly ConditionalWeakTable<WorldDefinition, Lazy<Task<BotNavigationMesh>>> meshes = new();
    private readonly WorldDefinition world;
    private readonly int half;
    private readonly int width;
    private readonly int[] offsets;
    private readonly byte[] edges;
    private readonly byte[] narrow;
    private readonly int[] component;
    private readonly bool[] nearCover;

    internal static Task<BotNavigationMesh> Load(WorldDefinition world) =>
        meshes.GetValue(world, w => new(() => Task.Run(() => new BotNavigationMesh(w)))).Value;

    private BotNavigationMesh(WorldDefinition world)
    {
        this.world = world;
        half = (int)Math.Floor((world.HalfSize - Arena.PlayerRadius) / Cell);
        width = half * 2 + 1;
        offsets = [1, width, -1, -width];
        edges = new byte[width * width];
        narrow = new byte[edges.Length];
        component = new int[edges.Length];
        nearCover = new bool[edges.Length];
        var open = new bool[edges.Length];
        var surfaceEdge = new bool[edges.Length];
        for (var i = 0; i < open.Length; i++)
        {
            var p = Point(i);
            open[i] = world.CanOccupy(p.X, p.Z);
            surfaceEdge[i] = world.WalkSurfaces.Any(s =>
                Math.Abs(p.X - s.X) <= s.Width / 2 + Cell + Arena.PlayerRadius &&
                Math.Abs(p.Z - s.Z) <= s.Depth / 2 + Cell + Arena.PlayerRadius);
        }
        for (var i = 0; i < open.Length; i++)
        {
            if (!open[i]) continue;
            if (i % width < width - 1) Link(i, 0);
            if (i / width < width - 1) Link(i, 1);
        }
        void Link(int i, int direction)
        {
            var next = i + offsets[direction];
            if (!open[next]) return;
            // A radius-expanded wall is at least .9 m wide. Flat .4 m edges
            // with free endpoints therefore cannot cross an unseen wall.
            if (surfaceEdge[i] || surfaceEdge[next])
            {
                var a = Point(i);
                var b = Point(next);
                if (!CanWalk(a, b) || !CanWalk(b, a)) return;
                // Human movement has inertia. Keep a small margin for a turn
                // beside a vertical drop, including the two sides of a ramp toe.
                const double margin = .17;
                for (var side = -1; side <= 1; side += 2)
                {
                    var dx = direction == 1 ? side * margin : 0;
                    var dz = direction == 0 ? side * margin : 0;
                    var from = new BotPoint(a.X + dx, a.Z + dz);
                    var to = new BotPoint(b.X + dx, b.Z + dz);
                    if (!CanWalk(from, to) || !CanWalk(to, from))
                    {
                        narrow[i] |= (byte)(1 << direction);
                        narrow[next] |= (byte)(1 << (direction + 2));
                        break;
                    }
                }
            }
            edges[i] |= (byte)(1 << direction);
            edges[next] |= (byte)(1 << (direction + 2));
        }
        var queue = new Queue<int>();
        var region = 0;
        for (var start = 0; start < edges.Length; start++)
        {
            if (edges[start] == 0 || component[start] != 0) continue;
            component[start] = ++region;
            queue.Enqueue(start);
            while (queue.TryDequeue(out var current))
                for (var d = 0; d < 4; d++)
                {
                    if ((edges[current] & (1 << d)) == 0) continue;
                    var next = current + offsets[d];
                    if (component[next] != 0) continue;
                    component[next] = region;
                    queue.Enqueue(next);
                }
        }
        foreach (var block in world.Blocks)
        {
            var bounds = Bounds(new(block.X, block.Z), block.W / 2 + 1.8, block.D / 2 + 1.8);
            for (var row = bounds.Top; row <= bounds.Bottom; row++)
                for (var col = bounds.Left; col <= bounds.Right; col++)
                {
                    var id = row * width + col;
                    var p = Point(id);
                    if (component[id] != 0 && block.H > world.GroundHeight(p.X, p.Z) + .6)
                        nearCover[id] = true;
                }
        }
    }

    internal BotPoint Point(int cell) => new((cell % width - half) * Cell, (cell / width - half) * Cell);

    private (int Left, int Right, int Top, int Bottom) Bounds(BotPoint p, double rx, double rz)
    {
        int Index(double position) => Math.Clamp((int)Math.Round(position / Cell) + half, 0, width - 1);
        return (Index(p.X-rx), Index(p.X+rx), Index(p.Z-rz), Index(p.Z+rz));
    }

    // A run can pass lengthwise beside a raised floor but be too close to
    // correct sideways. Check the centre and leave space to turn at both ends.
    internal bool FollowsLedge(int first, int last, double margin, int incoming, out bool towardsRise)
    {
        var from = Point(first);
        var to = Point(last);
        var acrossX = from.X == to.X;
        var middle = new BotPoint((from.X + to.X) / 2, (from.Z + to.Z) / 2);
        var axis = acrossX ? from.X : from.Z;
        var across = acrossX ? middle.Z : middle.X;
        var floor = world.GroundHeight(middle.X, middle.Z);
        var positive = world.SweepGround(axis, axis + margin, across, acrossX, floor, out _) == axis;
        var negative = world.SweepGround(axis, axis - margin, across, acrossX, floor, out _) == axis;
        towardsRise = incoming > 0 ? positive : negative;
        return (positive || negative) && CanTurn(from) && CanTurn(to);

        bool CanTurn(BotPoint point)
        {
            var at = acrossX ? point.Z : point.X;
            var height = world.GroundHeight(point.X, point.Z);
            return world.SweepGround(axis, axis + margin, at, acrossX, height, out _) == axis + margin &&
                   world.SweepGround(axis, axis - margin, at, acrossX, height, out _) == axis - margin;
        }
    }

    // Movement resolves X before Z. Keep both legs of the actual stride
    // and the turn on one floor, including the elbow between samples.
    internal bool ClearLevelTurn(BotPoint from, BotPoint to, BotPoint corner, BotPoint next)
    {
        var floor = world.GroundHeight(from.X, from.Z);
        bool Level(BotPoint p) => Math.Abs(world.GroundHeight(p.X, p.Z) - floor) < LimitTolerance;
        var elbow = new BotPoint(to.X, from.Z);
        return from.Distance(to) <= Cell && Level(elbow) && Level(to) && Level(corner) && Level(next) &&
               CanWalk(from, elbow) && CanWalk(elbow, to) && CanWalk(to, corner) && CanWalk(to, next);
    }

    // A valid grid line may lie exactly on the boundary of cover. Only
    // offset a straight approach with room both before and after the wall.
    internal BotPoint? ClearTangent(BotPoint start, BotPoint end, BotPoint next, bool alongX)
    {
        var line = alongX ? end.Z : end.X;
        var from = alongX ? start.X : start.Z;
        var to = alongX ? end.X : end.Z;
        foreach (var block in world.SweepBlocks)
        {
            var center = alongX ? block.Z : block.X;
            var side = (alongX ? block.D : block.W) / 2 + Arena.PlayerRadius;
            // Use the same inclusive boundary as Arena.TouchesWall.
            if (line != center + side && line != center - side) continue;

            var middle = alongX ? block.X : block.Z;
            var half = (alongX ? block.W : block.D) / 2 + Arena.PlayerRadius;
            if (Math.Min(from, to) >= middle - half || Math.Max(from, to) <= middle + half) continue;
            var floor = alongX ? world.GroundHeight(middle, line) : world.GroundHeight(line, middle);
            if (floor >= block.H) continue;

            // One centimetre at the exit stays well inside the arrival radius.
            const double clearance = .01;
            var offset = line + Math.CopySign(clearance, line - center);
            var exit = alongX ? end with { Z = offset } : end with { X = offset };
            return CanWalk(start, exit) && CanWalk(exit, end) && CanWalk(exit, next) ? exit : null;
        }
        return null;
    }

    internal bool CanWalk(BotPoint a, BotPoint b)
    {
        var count = Math.Max(1, (int)Math.Ceiling(a.Distance(b) / .23));
        var p = a;
        for (var i = 1; i <= count; i++)
        {
            var x = double.Lerp(a.X, b.X, (double)i / count);
            var z = double.Lerp(a.Z, b.Z, (double)i / count);
            var floor = world.GroundHeight(p.X, p.Z);
            var wx = Arena.SweepPlayerAxis(p.X, x, p.Z, true, world, floor);
            var sx = world.SweepGround(p.X, wx, p.Z, true, floor, out var dropX);
            var wz = Arena.SweepPlayerAxis(p.Z, z, x, false, world, floor);
            var sz = world.SweepGround(p.Z, wz, x, false, floor, out var dropZ);
            if (dropX || dropZ || Math.Abs(x - sx) + Math.Abs(z - sz) > LimitTolerance) return false;
            p = new(x, z);
        }
        return true;
    }

    private int Anchor(BotPoint point, int region)
    {
        for (var radius = .5; radius <= 128; radius *= 2)
        {
            var bounds = Bounds(point, radius, radius);
            var closest = -1;
            var distance = double.PositiveInfinity;
            for (var r = bounds.Top; r <= bounds.Bottom; r++)
                for (var c = bounds.Left; c <= bounds.Right; c++)
                {
                    var cell = r * width + c;
                    if (component[cell] == 0 || (region != 0 && component[cell] != region)) continue;
                    var p = Point(cell);
                    var d = p.Distance(point);
                    if (d >= distance || (region == 0 && !CanWalk(point, p))) continue;
                    closest = cell;
                    distance = d;
                }
            if (closest >= 0) return closest;
            if (region == 0 && radius >= 2) break;
        }
        return -1;
    }

    internal List<int> Plan(BotPoint position, BotPoint target, IReadOnlySet<int> busy, int avoid = -1)
    {
        var start = Anchor(position, 0);
        // A bot can finish just short of a cell beside a raised deck. The
        // sweep back toward the deck then rejects the last few centimetres.
        // Reuse only a cell Steer already considers reached, on the same
        // floor, with an unobstructed exit. Never move the player here.
        if (start < 0 && world.CanOccupy(position.X, position.Z))
        {
            var nearest = Bounds(position, 0, 0);
            var id = nearest.Top * width + nearest.Left;
            var cell = Point(id);
            if (component[id] != 0 && cell.Distance(position) < BotRoute.ArrivalRadius &&
                Math.Abs(world.GroundHeight(position.X, position.Z) - world.GroundHeight(cell.X, cell.Z)) < LimitTolerance &&
                CanWalk(cell, position))
                start = id;
        }
        if (start < 0) return [];
        var finish = Anchor(target, component[start]);
        if (finish < 0) return [];
        var cost = ArrayPool<int>.Shared.Rent(edges.Length);
        var parent = ArrayPool<int>.Shared.Rent(edges.Length);
        try
        {
            Array.Fill(cost, int.MaxValue, 0, edges.Length);
            cost[start] = 0;
            var queue = new PriorityQueue<int, int>();
            queue.Enqueue(start, 0);
            while (queue.TryDequeue(out var current, out _))
            {
                if (current == finish)
                {
                    var path = new List<int> { finish };
                    while (current != start)
                    {
                        current = parent[current];
                        path.Add(current);
                    }
                    path.Reverse();
                    return path;
                }
                for (var dir = 0; dir < 4; dir++)
                {
                    if ((edges[current] & (1 << dir)) == 0) continue;
                    var next = current + offsets[dir];
                    var score = cost[current] + 10 + (edges[next] == 15 ? 0 : 3) +
                        ((narrow[current] & (1 << dir)) == 0 ? 0 : 26) +
                        (busy.Contains(next) ? 6 : 0) + (next == avoid ? 100 : 0);
                    if (score >= cost[next]) continue;
                    cost[next] = score;
                    parent[next] = current;
                    var estimate = Math.Abs(next % width - finish % width) + Math.Abs(next / width - finish / width);
                    queue.Enqueue(next, score + estimate * 10);
                }
            }
            return [];
        }
        finally
        {
            ArrayPool<int>.Shared.Return(parent);
            ArrayPool<int>.Shared.Return(cost);
        }
    }

    // A shove beside a raised edge can leave no straight way onto the mesh.
    // Try a short parallel approach toward the new goal, then step across
    // onto the same row. Only the ordinary planner can continue from there.
    internal BotPoint? EdgeEntry(BotPoint position, BotPoint goal, IReadOnlySet<int> busy,
        int avoid, out BotPoint corner)
    {
        corner = default;
        if (!world.CanOccupy(position.X, position.Z) || !world.CanOccupy(goal.X, goal.Z)) return null;
        var bounds = Bounds(position, 0, 0);
        var cell = bounds.Top * width + bounds.Left;
        var nearest = Point(cell);
        var floor = world.GroundHeight(position.X, position.Z);
        if (component[cell] == 0 || cell == avoid || busy.Contains(cell) || !CanWalk(nearest, position) ||
            Math.Abs(world.GroundHeight(nearest.X, nearest.Z) - floor) > LimitTolerance) return null;

        var dx = goal.X - position.X;
        var dz = goal.Z - position.Z;
        var alongX = Math.Abs(dx) > Math.Abs(dz);
        var advance = alongX ? dx : dz;
        var sign = Math.Sign(advance);
        if (sign == 0) return null;
        var inward = alongX ? position with { Z = nearest.Z } : position with { X = nearest.X };
        if (CanWalk(position, inward)) return null;

        // Limit the approach to six metres of connected cells. A teammate reserving
        // the passage, a break in the row or a ledge rules it out entirely.
        var direction = (alongX ? 0 : 1) + (sign < 0 ? 2 : 0);
        var reach = Math.Min(Math.Abs(advance), 6);
        for (var i = 0; i * Cell < reach; i++)
        {
            if ((edges[cell] & (1 << direction)) == 0) break;
            cell += offsets[direction];
            var entry = Point(cell);
            if (cell == avoid || busy.Contains(cell) ||
                Math.Abs(world.GroundHeight(entry.X, entry.Z) - floor) > LimitTolerance) break;
            corner = alongX ? entry with { Z = position.Z } : entry with { X = position.X };
            if (corner.Distance(position) > reach) break;
            if (!CanWalk(corner, entry)) continue;
            // Steering can begin its turn a little before reaching the corner.
            var margin = sign * BotRoute.ArrivalRadius;
            var early = alongX ? corner with { X = corner.X - margin } : corner with { Z = corner.Z - margin };
            var across = alongX ? early with { Z = entry.Z } : early with { X = entry.X };
            if (CanWalk(early, across) && CanWalk(early, entry))
                return CanWalk(position, corner) ? entry : null;
        }
        return null;
    }

    internal bool Visible(BotPoint from, BotPoint to, double? fromY = null, double? toY = null)
    {
        var length = from.Distance(to);
        if (length < .001) return true;
        var dx = (to.X - from.X) / length;
        var dz = (to.Z - from.Z) / length;
        var start = fromY ?? world.GroundHeight(from.X, from.Z) + 1.21;
        var end = toY ?? world.GroundHeight(to.X, to.Z) + 1.21;
        return world.TracePulse(from.X, start, from.Z, dx, dz, (end - start) / length, length) == null;
    }

    internal BotPoint? CoverNear(BotPoint position, BotPoint opponent, double? enemyY = null, double torsoHeight = 1.21)
    {
        var start = Anchor(position, 0);
        if (start < 0) return null;
        var bounds = Bounds(position, 6, 6);
        BotPoint? closest = null;
        var distance = 6.0;
        for (var r = bounds.Top; r <= bounds.Bottom; r++)
            for (var c = bounds.Left; c <= bounds.Right; c++)
            {
                var id = r * width + c;
                if (!nearCover[id] || component[id] != component[start]) continue;
                var point = Point(id);
                var d = point.Distance(position);
                if (d >= distance || Visible(opponent, point, enemyY, world.GroundHeight(point.X, point.Z) + torsoHeight)) continue;
                closest = point;
                distance = d;
            }
        return closest;
    }
}
