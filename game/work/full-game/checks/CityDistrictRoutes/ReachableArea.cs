internal static class ReachableArea
{
    internal static object Measure(ServerPhysics physics, Position spawn, IEnumerable<Stop> probes)
    {
        const double step = .25;
        var size = (int)Math.Ceiling(2 * physics.HalfSize / step);
        int Index(double coordinate) => (int)Math.Floor((coordinate + physics.HalfSize) / step);
        double Center(int index) => -physics.HalfSize + (index + .5) * step;
        var pending = new Queue<(int Col, int Row)>();
        var visited = new bool[size, size];
        var col = Index(spawn.X);
        var row = Index(spawn.Z);
        var x0 = Center(col);
        var z0 = Center(row);
        if (!physics.CanOccupy(x0, z0) || !physics.CanWalkEdge(spawn.X, spawn.Z, x0, true)
            || !physics.CanWalkEdge(x0, spawn.Z, z0, false))
        {
            throw new InvalidDataException($"Cannot walk from spawn {spawn} to its grid centre ({x0}, {z0}).");
        }
        pending.Enqueue((col, row));
        visited[col, row] = true;
        var cells = 0;
        while (pending.TryDequeue(out var cell))
        {
            cells++;
            var x = Center(cell.Col);
            var z = Center(cell.Row);
            Visit(cell.Col + 1, cell.Row, true);
            Visit(cell.Col - 1, cell.Row, true);
            Visit(cell.Col, cell.Row + 1, false);
            Visit(cell.Col, cell.Row - 1, false);

            void Visit(int nextCol, int nextRow, bool alongX)
            {
                if (nextCol < 0 || nextRow < 0 || nextCol >= size || nextRow >= size || visited[nextCol, nextRow])
                {
                    return;
                }
                var nextX = Center(nextCol);
                var nextZ = Center(nextRow);
                if (physics.CanOccupy(nextX, nextZ) && physics.CanWalkEdge(x, z, alongX ? nextX : nextZ, alongX))
                {
                    visited[nextCol, nextRow] = true;
                    pending.Enqueue((nextCol, nextRow));
                }
            }
        }
        var positions = probes.Distinct().Select(stop =>
        {
            var c = Index(stop.X);
            var r = Index(stop.Z);
            var reachable = c >= 0 && c < size && r >= 0 && r < size && visited[c, r]
                && physics.CanOccupy(stop.X, stop.Z) && physics.CanWalkEdge(Center(c), Center(r), stop.X, true)
                && physics.CanWalkEdge(stop.X, Center(r), stop.Z, false);
            return new { stop.Name, stop.X, stop.Z, groundY = reachable ? (double?)physics.GroundHeight(stop.X, stop.Z) : null, reachable };
        }).ToArray();
        return new { spawn, radiusMetres = physics.Radius, gridStepMetres = step, cells, horizontalSquareMetres = cells * step * step, positions };
    }
}
