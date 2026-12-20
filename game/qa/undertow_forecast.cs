using PrismYard.Server;

// A private, one-update input experiment at the first replan after a redirected order.
// Predict free motion. The two mesh sweeps check accessibility independently.
internal static class Forecast
{
    internal static int Step;
    internal static string Mode = "observe";
    internal static object? Result;
    internal static bool Responded;

    internal static void Test(Player player, BotNavigationMesh mesh, BotPoint aim,
        ref double yaw, ref double input, int cursor, int firstRun, bool alongX)
    {
        Responded = false;
        if (Step == 0) return;
        var origin = BotPoint.At(player);
        var (vx, vz) = player.WalkVelocity;
        var scale = player.Loadout.MoveScale;
        var wish = input * MovementPhysics.WalkSpeed * player.StanceSpeedScale;
        var (sin, cos) = Math.SinCos(yaw);
        var dx = sin * wish - vx;
        var dz = cos * wish - vz;
        var ramp = double.Hypot(dx, dz) / (input == 0 ? MovementPhysics.Braking : MovementPhysics.Acceleration);
        const double duration = .1;
        // Both axes reach the target vector together. After the ramp, coast at target speed.
        var weight = ramp <= duration ? duration - ramp / 2 : duration * duration / (2 * ramp);
        var forecast = new BotPoint(origin.X + (vx * duration + dx * weight) * scale,
                                    origin.Z + (vz * duration + dz * weight) * scale);
        var clear = mesh.CanWalk(origin, aim);
        var approach = mesh.CanWalk(origin, forecast);
        var exit = mesh.CanWalk(forecast, aim);
        var reversing = (aim.X - origin.X) * vx + (aim.Z - origin.Z) * vz < 0;
        var danger = player.Grounded && reversing && firstRun > 1 && cursor == firstRun
                     && input > 0 && clear && approach && !exit;
        Result = new { Step, origin, vx, vz, scale, wish, aim, cursor, firstRun, clear,
                       forecast, approach, exit, reversing, danger };
        if (!danger || Mode == "observe") return;
        if (Mode == "brake")
        {
            Responded = true;
            input = 0;
            return;
        }
        // One update countering transverse drift. Only the movement input changes.
        var offset = Math.CopySign(TrialRoute.ArrivalRadius / 2, alongX ? -vz : -vx);
        var side = alongX ? origin with { Z = aim.Z + offset } : origin with { X = aim.X + offset };
        if (!mesh.CanWalk(origin, side) || !mesh.CanWalk(side, aim)) return;
        yaw = Math.Atan2(side.X - origin.X, side.Z - origin.Z);
        Responded = true;
        input = .15;
    }
}
