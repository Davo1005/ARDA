namespace PrismYard.Server;

internal sealed class MovementPhysics
{
    internal const double WalkSpeed = 6;
    internal const double Acceleration = 30;
    internal const double Braking = 60;
    internal const double AirAcceleration = 9;
    internal const double AirBraking = 2.4;
    private const double MaxAirStep = 1.0 / 120;
    private const double JumpSpeed = 3;
    private const double Gravity = 12;
    private double velocityX;
    private double velocityZ;
    private double verticalSpeed;
    private bool touchingWall;
    private double launchScale = 1;

    internal (double X, double Z) WalkVelocity => (velocityX, velocityZ);
    public double Y { get; private set; }
    public bool Grounded { get; private set; } = true;
    public int LandingSequence { get; private set; }
    public int WallContactSequence { get; private set; }

    internal void StopWalking() => velocityX = velocityZ = 0;

    public void ResetOnSpawn(WorldDefinition world, double x, double z)
    {
        StopWalking();
        verticalSpeed = 0;
        Y = world.GroundHeight(x, z);
        Grounded = true;
        touchingWall = Arena.TouchesWall(x, z, world, feetY: Y);
    }

    public bool TryJump(double moveScale)
    {
        if (!Grounded)
        {
            return false;
        }
        Grounded = false;
        verticalSpeed = JumpSpeed;
        launchScale = moveScale;
        return true;
    }

    // Split the interval at touchdown so the rest of the tick uses ground braking.
    // Short air steps also let the swept feet clear the top of a ledge mid-jump.
    internal double StepDuration(double remaining, double floor)
    {
        if (Grounded)
        {
            return remaining;
        }
        var step = Math.Min(remaining, MaxAirStep);
        var discriminant = verticalSpeed * verticalSpeed + 2 * Gravity * (Y - floor);
        if (discriminant >= 0)
        {
            var touchdown = (verticalSpeed + Math.Sqrt(discriminant)) / Gravity;
            if (touchdown > 1e-8 && touchdown < step)
            {
                return touchdown;
            }
        }
        return step;
    }

    private void FollowGround(double ground, bool crossedDrop, double seconds)
    {
        if (Grounded)
        {
            if (!crossedDrop || ground >= Y)
            {
                Y = ground;
                return;
            }
            Grounded = false;
            verticalSpeed = 0;
        }
        // Integrate in world coordinates so an airborne player retains their launch height.
        Y += seconds * (verticalSpeed - Gravity * seconds / 2);
        verticalSpeed -= Gravity * seconds;
        if (Y < ground || (verticalSpeed <= 0 && Y <= ground + 1e-12))
        {
            Y = ground;
            verticalSpeed = 0;
            Grounded = true;
            LandingSequence++;
        }
    }

    public (double X, double Z) Advance(Player player, WorldDefinition world, double forward, double strafe,
        double seconds, (double X, double Z) push)
    {
        var (sin, cos) = Math.SinCos(player.Yaw);
        var speed = WalkSpeed * player.StanceSpeedScale / Math.Max(1, double.Hypot(forward, strafe));
        var idle = forward == 0 && strafe == 0;
        var rate = Grounded ? (idle ? Braking : Acceleration) : (idle ? AirBraking : AirAcceleration);
        var walk = Integrate((forward * sin + strafe * cos) * speed, (forward * cos - strafe * sin) * speed, rate, seconds);
        // Equipping a lighter item mid-jump cannot multiply the takeoff velocity.
        var scale = Grounded ? player.Loadout.MoveScale : launchScale;
        var desiredX = player.X + walk.X * scale + push.X;
        var desiredZ = player.Z + walk.Z * scale + push.Z;
        var wallLimitedX = Arena.SweepPlayerAxis(player.X, desiredX, player.Z, alongX: true, world, Y);
        var nextX = world.SweepToEdge(player.X, wallLimitedX, player.Z, true, Y, out var dropX);
        var wallLimitedZ = Arena.SweepPlayerAxis(player.Z, desiredZ, nextX, alongX: false, world, Y);
        var nextZ = world.SweepToEdge(player.Z, wallLimitedZ, nextX, false, Y, out var dropZ);
        var drop = double.IsFinite(dropX) || double.IsFinite(dropZ);
        if (Grounded && drop)
        {
            // Only the portion beyond the support edge contributes to free fall.
            var fraction = Math.Min(EdgeFraction(dropX, desiredX - player.X),
                EdgeFraction(dropZ, desiredZ - player.Z));
            seconds *= 1 - fraction;
        }
        if (Grounded)
        {
            launchScale = scale;
        }
        FollowTravel(world, player.X, player.Z, nextX, nextZ, drop, seconds);
        // At a tangent, floating-point noise must not retrigger contact on the same wall.
        var atWall = nextX != wallLimitedX || nextZ != wallLimitedZ
            || Arena.TouchesWall(nextX, nextZ, world, touchingWall ? 1e-9 : 0, Y);
        if (atWall && !touchingWall)
        {
            WallContactSequence++;
        }
        touchingWall = atWall;
        if (nextX != desiredX && Math.Sign(velocityX) == Math.Sign(desiredX - nextX))
        {
            velocityX = 0;
        }
        if (nextZ != desiredZ && Math.Sign(velocityZ) == Math.Sign(desiredZ - nextZ))
        {
            velocityZ = 0;
        }
        return (nextX, nextZ);
    }

    private static double EdgeFraction(double distance, double travel) =>
        travel == 0 ? 1 : Math.Min(1, distance / Math.Abs(travel));

    public bool TryDeviceStep(WorldDefinition world, double x, double z, double nextX, double nextZ)
    {
        var feet = world.WalkSurfaces.Count == 0 ? double.NegativeInfinity : Y;
        if (!Arena.CanOccupy(nextX, nextZ, world.HalfSize, world.Blocks, feet)
            || world.SweepGround(x, nextX, z, true, Y, out var dropX) != nextX
            || world.SweepGround(z, nextZ, nextX, false, Y, out var dropZ) != nextZ)
        {
            return false;
        }
        FollowTravel(world, x, z, nextX, nextZ, dropX || dropZ, 0);
        return true;
    }

    private void FollowTravel(WorldDefinition world, double x, double z, double nextX, double nextZ,
        bool crossedDrop, double seconds)
    {
        var ground = world.GroundHeight(nextX, nextZ);
        if (world.WalkSurfaces.Count > 0)
        {
            // A low block can lie below a gallery. Its top still supports a player landing on it.
            foreach (var block in world.Blocks)
            {
                if (Y >= block.H && block.H > ground && Arena.OverlapsFootprint(block, nextX, nextZ))
                {
                    ground = block.H;
                }
            }
            crossedDrop |= Grounded && Y > world.GroundHeight(x, z) + 1e-8;
        }
        FollowGround(ground, crossedDrop, seconds);
    }

    private (double X, double Z) Integrate(double targetX, double targetZ, double rate, double seconds)
    {
        var deltaX = targetX - velocityX;
        var deltaZ = targetZ - velocityZ;
        var timeToTarget = double.Hypot(deltaX, deltaZ) / rate;
        var previousX = velocityX;
        var previousZ = velocityZ;
        var rampTime = Math.Min(timeToTarget, seconds);
        if (rampTime == timeToTarget)
        {
            velocityX = targetX;
            velocityZ = targetZ;
        }
        else
        {
            velocityX += deltaX * (rampTime / timeToTarget);
            velocityZ += deltaZ * (rampTime / timeToTarget);
        }

        // Integrate the ramp and the rest of the tick separately when full speed is reached mid-tick.
        var cruiseTime = seconds - rampTime;
        return ((previousX + velocityX) * rampTime / 2 + velocityX * cruiseTime,
                (previousZ + velocityZ) * rampTime / 2 + velocityZ * cruiseTime);
    }
}
