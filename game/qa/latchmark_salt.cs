using PrismYard.Server;
using System.Reflection;
using System.Runtime.CompilerServices;

// Re-evaluate prefixes of the same native movement interval. No substep is
// fed back into either player or used to decide whether to issue a command.
internal sealed class Separation
{
    private const double Diameter = 2 * Arena.PlayerRadius;
    private static readonly Func<object, object> Copy = typeof(object)
        .GetMethod("MemberwiseClone", BindingFlags.Instance | BindingFlags.NonPublic)!
        .CreateDelegate<Func<object, object>>();
    [UnsafeAccessor(UnsafeAccessorKind.Field, Name="movement")]
    private static extern ref MovementPhysics Motion(Player p);
    [UnsafeAccessor(UnsafeAccessorKind.Field, Name="forward")]
    private static extern ref double Forward(Player p);
    [UnsafeAccessor(UnsafeAccessorKind.Field, Name="strafe")]
    private static extern ref double Strafe(Player p);

    private readonly record struct State(BotPoint Feet, (double X,double Z) Speed, int Hits, double Y);
    private static State Actual(Player p) => new(BotPoint.At(p), p.WalkVelocity, p.WallContactSequence, p.Y);
    private static State Sample(Player p, WorldDefinition world, double seconds)
    {
        var copy = (MovementPhysics)Copy(Motion(p));
        var (x,z) = copy.Advance(p, world, Forward(p), Strafe(p), seconds, (0,0));
        return new(new(x,z), copy.WalkVelocity, copy.WallContactSequence, copy.Y);
    }

    private State endA, endB;
    // The matched minimum at step ends is an upper bound on closest
    // approach over all prefixes. A separate pass supplies that cutoff.
    internal double Ceiling { get; set; }
    public List<object> Windows { get; } = [];
    public List<double[]> Track { get; } = [];
    public int EndChecks { get; private set; }

    internal void Observe(Player a, Player b, WorldDefinition world, int step, int elapsed, int dt, bool trace)
    {
        var seconds = dt / 3000d;
        endA = Sample(a, world, seconds);
        endB = Sample(b, world, seconds);
        var startA = Actual(a);
        var startB = Actual(b);
        var startDistance = startA.Feet.Distance(startB.Feet);
        // There is no push, sprint, device or speed bonus. Even if both
        // players close at full speed they cannot traverse this gap in dt.
        foreach (var p in new[] { a,b })
        {
            var v = p.WalkVelocity;
            if (double.Hypot(v.X,v.Z)>MovementPhysics.WalkSpeed+1e-9 ||
                p.StanceSpeedScale > 1 || p.Loadout.MoveScale > 1 || p.Y != 0)
                throw new InvalidDataException("Unexpected motion envelope");
        }
        bool record = trace && elapsed >= 6000 && elapsed < 10800;
        double bound = elapsed < 8400 ? Diameter : Math.Max(Diameter, Ceiling);
        if (!record && startDistance > bound + 2*MovementPhysics.WalkSpeed*seconds + 1e-9) return;
        int n = 16*((dt+2)/3);
        var counts = new int[3];
        double min = startDistance, at = 0;
        double first = startDistance < Diameter ? 0 : -1;
        var spans = new List<double[]>();
        bool previous = startDistance < Diameter;
        double time = 0;
        for (int j = 0; j <= n; j++)
        {
            double t = j == n ? seconds : seconds * j / n;
            var pa = j == 0 ? startA : j == n ? endA : Sample(a,world,t);
            var pb = j == 0 ? startB : j == n ? endB : Sample(b,world,t);
            double distance = pa.Feet.Distance(pb.Feet);
            if (distance < min) { min = distance; at = t; }
            if (record && j%16 == 0 && (j > 0 || Track.Count == 0))
                Track.Add([step,elapsed/3d+t*1000,pa.Feet.X,pa.Feet.Z,pb.Feet.X,pb.Feet.Z]);
            bool near = distance < Diameter;
            if (near)
            {
                // Twice the trapezoidal integral of the occupancy indicator,
                // in grid cells. Keep three resolutions for comparison.
                int weight = j==0 || j==n ? 1 : 2;
                if (j%16==0) counts[0]+=weight;
                if (j%4==0) counts[1]+=weight;
                counts[2]+=weight;
            }
            if (near != previous)
            {
                double left = time, right = t;
                for (int k = 0; k < 20; ++k)
                {
                    double mid = (left+right)/2;
                    double gap = Sample(a,world,mid).Feet.Distance(Sample(b,world,mid).Feet);
                    if ((gap < Diameter)==previous) left = mid;
                    else right = mid;
                }
                double boundary = (left+right)/2;
                if (near) first = boundary;
                else spans.Add([first*1000,boundary*1000]);
            }
            previous = near;
            time = t;
        }
        if (previous) spans.Add([first*1000,seconds*1000]);
        Windows.Add(new { step, elapsed, dt, n, counts, min, atMs=at*1000, spans });
    }

    internal void Confirm(Player a, Player b)
    {
        if (endA != Actual(a) || endB != Actual(b))
            throw new InvalidDataException("Native prefix endpoint differs from Player.Move");
        EndChecks++;
    }
}
