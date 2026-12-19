namespace PrismYard.Server;

internal readonly record struct PulseContact(double Distance, double Y);

internal sealed partial class WorldDefinition
{
    private readonly WalkSurface[] pulseSurfaces;

    internal PulseContact? TracePulse(double x, double y, double z, double dx, double dz,
        double slope, double distance)
    {
        PulseContact? contact = null;
        var legacyCount = Blocks.Count - (Frontline?.Cover.Length ?? 0);
        for (var i = 0; i < legacyCount; i++)
        {
            var block = Blocks[i];
            if (Arena.PulseBlockEntry(x, z, dx, dz, distance, block) is not { } hit) continue;
            distance = hit;
            contact = new(hit, Math.Min(y + hit * slope, block.H));
        }
        if (Frontline is not null)
            foreach (var block in Frontline.Cover)
                CheckSolid(block.X, block.Z, block.W, block.D, block.H, null);
        foreach (var surface in pulseSurfaces)
            CheckSolid(surface.X, surface.Z, surface.Width, surface.Depth, 0, surface);
        return contact;

        void CheckSolid(double cx, double cz, double width, double depth, double height, WalkSurface? ramp)
        {
            var enter = 0d;
            var exit = distance;
            if (!Arena.ClipToAxis(x, dx, cx - width / 2, cx + width / 2, ref enter, ref exit) ||
                !Arena.ClipToAxis(z, dz, cz - depth / 2, cz + depth / 2, ref enter, ref exit) ||
                !Arena.ClipToAxis(y, slope, 0, double.PositiveInfinity, ref enter, ref exit)) return;
            // Inside a rectangular footprint both the ray and the surface top
            // are linear. A ray entering above a slope may hit its face later.
            double Clearance(double t) => y + t * slope - (ramp?.HeightAt(x + t * dx, z + t * dz) ?? height);
            var first = Clearance(enter);
            if (first > 0)
            {
                var last = Clearance(exit);
                if (last > 0) return;
                enter += (exit - enter) * first / (first - last);
            }
            distance = enter;
            contact = new(enter, y + enter * slope);
        }
    }
}
