using System.Reflection;
using PrismYard.Server;

// Read the published cardinal graph. Restrict only the final ramp-to-deck entrance;
// preserve the original costs, even on cells adjacent to the rejected entrance.
internal sealed class Choice(BotNavigationMesh mesh, WalkSurface deck)
{
    private readonly byte[] edges = Read<byte[]>(mesh, "edges");
    private readonly byte[] narrow = Read<byte[]>(mesh, "narrow");
    private readonly int[] offsets = Read<int[]>(mesh, "offsets");
    private readonly int width = Read<int>(mesh, "width");

    private static T Read<T>(BotNavigationMesh mesh, string key) => (T)typeof(BotNavigationMesh).GetField(
        key, BindingFlags.Instance | BindingFlags.NonPublic)!.GetValue(mesh)!;

    private int Weight(int current, int next, int dir) =>
        10 + (edges[next] == 15 ? 0 : 3) + ((narrow[current] & (1 << dir)) == 0 ? 0 : 26);

    internal (int Total, int Edges, int Restricted, int Narrow) Score(List<int> path)
    {
        int total = 0, restricted = 0, margins = 0;
        for (int i = 1; i < path.Count; i++)
        {
            int a = path[i - 1], b = path[i], dir = Array.IndexOf(offsets, b - a);
            if (dir < 0 || (edges[a] & (1 << dir)) == 0) throw new InvalidDataException("Not a native edge");
            total += Weight(a, b, dir);
            if (edges[b] != 15) restricted++;
            if ((narrow[a] & (1 << dir)) != 0) margins++;
        }
        return (total, path.Count - 1, restricted, margins);
    }

    internal List<int> Through(int start, int goal, bool? east, int[]? order = null)
    {
        var distance = new int[edges.Length];
        var parent = new int[edges.Length];
        Array.Fill(distance, int.MaxValue);
        distance[start] = 0;
        var open = new PriorityQueue<int, int>();
        open.Enqueue(start, 0);
        order ??= [0, 1, 2, 3];
        while (open.TryDequeue(out int a, out _))
        {
            if (a == goal)
            {
                var path = new List<int> { a };
                while (a != start) { a = parent[a]; path.Add(a); }
                path.Reverse();
                return path;
            }
            var from = mesh.Point(a);
            foreach (int dir in order)
            {
                if ((edges[a] & (1 << dir)) == 0) continue;
                int b = a + offsets[dir];
                var to = mesh.Point(b);
                if (east.HasValue && !deck.Contains(from.X, from.Z) && deck.Contains(to.X, to.Z)
                    && (from.X > deck.X) != east.Value) continue;
                int nextCost = distance[a] + Weight(a, b, dir);
                if (nextCost >= distance[b]) continue;
                distance[b] = nextCost;
                parent[b] = a;
                int manhattan = Math.Abs(b % width - goal % width) + Math.Abs(b / width - goal / width);
                open.Enqueue(b, nextCost + 10 * manhattan);
            }
        }
        throw new InvalidDataException("Disconnected entrance");
    }

    internal object? TieOrders(List<int> native, List<int> east, List<int> west)
    {
        if (!native.SequenceEqual(Through(native[0], native[^1], null)))
            throw new InvalidDataException("Reconstructed graph search differs from the published path.");
        int original = Score(native).Total;
        if (Score(east).Total != Score(west).Total) return null;
        var eastOrders = new List<string>();
        foreach (int a in Enumerable.Range(0,4))
        foreach (int b in Enumerable.Range(0,4).Where(v=>v!=a))
        foreach (int c in Enumerable.Range(0,4).Where(v=>v!=a && v!=b))
        {
            int d = 6-a-b-c;
            int[] order = [a,b,c,d];
            var path = Through(native[0],native[^1],null,order);
            if (Score(path).Total != original) throw new InvalidDataException("Tie order changed minimum cost.");
            var before = mesh.Point(path.TakeWhile(cell => !deck.Contains(mesh.Point(cell).X, mesh.Point(cell).Z)).Last());
            if (before.X > deck.X) eastOrders.Add(string.Concat(order));
        }
        return new { tested = 24, east = eastOrders, westCount = 24-eastOrders.Count };
    }
}
