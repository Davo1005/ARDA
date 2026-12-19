using System.Collections.Concurrent;
using System.Diagnostics;
using System.Text.Json;
using PrismYard.Server;

if (args is ["--waybill-damage", var priorStation, var newStation, var stationDamage])
    return WaybillDamage.Write(priorStation, newStation, stationDamage) ? 0 : 1;

if (args is ["--waybill-damage", "--retained", var priorBoard, var newBoard, var boardDamage])
    return WaybillDamage.Write(priorBoard, newBoard, boardDamage, retained: true) ? 0 : 1;

if (args is ["--rosevault-room-damage", var oldRosevault, var newRosevault, var rosevaultDamageReport])
    return RosevaultRoomDamage.Write(oldRosevault, newRosevault, rosevaultDamageReport) ? 0 : 1;

if (args is ["--rosevault-room-damage", "--west-approach", var oldRosevaultWest, var newRosevaultWest, var rosevaultWestReport])
    return RosevaultRoomDamage.Write(oldRosevaultWest, newRosevaultWest, rosevaultWestReport, westApproach: true) ? 0 : 1;

if (args is ["--glaze-west-damage", var westBefore, var westAfter, var westReport])
    return GlazeRoomDamage.WriteWest(westBefore, westAfter, westReport) ? 0 : 1;

if (args is ["--glaze-room-damage", var oldGlaze, var newGlaze, var glazeDamageReport])
    return GlazeRoomDamage.Write(oldGlaze, newGlaze, glazeDamageReport) ? 0 : 1;

if (args is ["--glaze-encounters", var glazeBuildForRooms, var glazeRooms])
{
    await EncounterChecks.Write(glazeBuildForRooms, glazeRooms, "seoul");
    return 0;
}

if (args is ["--switchyard-room-damage", var oldSwitchyard, var newSwitchyard, var switchyardDamageReport])
    return SwitchyardRoomDamage.Write(oldSwitchyard, newSwitchyard, switchyardDamageReport) ? 0 : 1;

if (args is ["--saffron-room-damage", var oldSaffron, var newSaffron, var saffronDamageReport])
    return SaffronRoomDamage.Write(oldSaffron, newSaffron, saffronDamageReport) ? 0 : 1;

if (args is ["--kestrel-room-damage", var oldKestrel, var newKestrel, var kestrelDamageReport])
    return KestrelRoomDamage.Write(oldKestrel, newKestrel, kestrelDamageReport) ? 0 : 1;

if (args is ["--switchyard-timing", var thawPublication, var railPublication, var timingReport])
{
    OpeningRaces.WriteContactTiming("depot", thawPublication, railPublication, timingReport);
    return 0;
}

if (args is ["--coil-timing", var earlierMarket, var revisedMarket, var marketTimingReport])
{
    OpeningRaces.WriteContactTiming("tokyo", earlierMarket, revisedMarket, marketTimingReport);
    return 0;
}

if (args is ["--breakwater-timing", var earlierDock, var revisedDock, var dockTimingReport])
{
    OpeningRaces.WriteContactTiming("harbor", earlierDock, revisedDock, dockTimingReport);
    return 0;
}

if (args is ["--resonance-timing", var earlierRadio, var revisedRadio, var radioTimingReport])
{
    OpeningRaces.WriteContactTiming("rio-de-janeiro", earlierRadio, revisedRadio, radioTimingReport);
    return 0;
}

if (args is ["--opal-timing", var earlierOpal, var revisedOpal, var opalTimingReport])
{
    OpeningRaces.WriteContactTiming("opal-viaduct", earlierOpal, revisedOpal, opalTimingReport);
    return 0;
}

if (args is ["--rime-timing", var earlierRime, var revisedRime, var rimeTimingReport])
{
    OpeningRaces.WriteContactTiming("stockholm", earlierRime, revisedRime, rimeTimingReport);
    return 0;
}

if (args is ["--rosevault-return", var rosevaultBuild, var rosevaultReport])
{
    await RosevaultReturn.Write(rosevaultBuild, rosevaultReport);
    return 0;
}

if (args is ["--rain-room-damage", var priorGarden, var newGarden, var gardenDamage])
    return RainRoomDamage.Write(priorGarden, newGarden, gardenDamage) ? 0 : 1;

if (args is ["--rain-encounters", var gardenRooms, var gardenTimes])
{
    await EncounterChecks.Write(gardenRooms, gardenTimes, "rain-gardens");
    return 0;
}

if (args is ["--ink-room-damage", var priorPress, var newPress, var pressDamage])
    return InkRoomDamage.Write(priorPress, newPress, pressDamage) ? 0 : 1;

if (args is ["--ink-encounters", var pressRooms, var pressTimes])
{
    await EncounterChecks.Write(pressRooms, pressTimes, "melbourne");
    return 0;
}

if (args is ["--rosevault-encounters", var rosevaultRooms, var rosevaultTimes])
{
    await EncounterChecks.Write(rosevaultRooms, rosevaultTimes, "yerevan");
    return 0;
}

if (args is ["--saffron-return", var saffronBuild, var saffronReport])
{
    await SaffronReturn.Write(saffronBuild, saffronReport);
    return 0;
}

if (args is ["--saffron-encounters", var saffronRooms, var saffronTimes])
{
    await EncounterChecks.Write(saffronRooms, saffronTimes, "saffron-tideworks");
    return 0;
}

if (args is ["--reedline-return", var reedBuild, var reedReport])
{
    await ReedlineReturn.Write(reedBuild, reedReport);
    return 0;
}

if (args is ["--winder-damage", var priorMarket, var fittedMarket, var winderDamage])
    return WinderDamage.Write(priorMarket, fittedMarket, winderDamage) ? 0 : 1;

if (args is ["--locker-room-damage", var priorLocker, var newLocker, var lockerDamage])
    return LockerRoomDamage.Write(priorLocker, newLocker, lockerDamage) ? 0 : 1;

if (args is ["--reedline-room-damage", var priorNursery, var newNursery, var nurseryDamage])
    return ReedlineRoomDamage.Write(priorNursery, newNursery, nurseryDamage) ? 0 : 1;

if (args is ["--reedline-encounters", var reedRooms, var reedTimes])
{
    await EncounterChecks.Write(reedRooms, reedTimes, "reedline-conservatory");
    return 0;
}

if (args is ["--tideglass-return", var tideglassBuild, var tideglassReport])
{
    await TideglassReturn.Write(tideglassBuild, tideglassReport);
    return 0;
}

if (args is ["--salt-return", var saltBuild, var saltReport])
{
    await SaltReturn.Write(saltBuild, saltReport);
    return 0;
}

if (args is ["--dyer-return", var dyerBuild, var dyerReport])
{
    await DyerReturn.Write(dyerBuild, dyerReport);
    return 0;
}

if (args is ["--cloudbell-return", var cloudbellBuild, var cloudbellReport])
{
    await CloudbellReturn.Write(cloudbellBuild, cloudbellReport);
    return 0;
}

if (args is ["--rain-return", var rainBuild, var rainReport])
{
    await RainReturn.Write(rainBuild, rainReport);
    return 0;
}

if (args is ["--kiln-return", var kilnBuild, var kilnReport])
{
    await KilnReturn.Write(kilnBuild, kilnReport);
    return 0;
}

if (args is ["--kiln-encounters", var kilnRooms, var kilnTimes])
{
    await EncounterChecks.Write(kilnRooms, kilnTimes, "kiln-arcade");
    return 0;
}

if (args is ["--parallax-return", var parallaxBuild, var parallaxReport])
{
    await ParallaxReturn.Write(parallaxBuild, parallaxReport);
    return 0;
}

if (args is ["--spindle-return", var spindleBuild, var spindleReport])
{
    await SpindleReturn.Write(spindleBuild, spindleReport);
    return 0;
}

if (args is ["--spindle-encounters", var quayBuild, var quayRooms])
{
    await EncounterChecks.Write(quayBuild, quayRooms, "cape-town");
    return 0;
}

if (args is ["--kestrel-return", var kestrelBuild, var kestrelReport])
{
    await KestrelReturn.Write(kestrelBuild, kestrelReport);
    return 0;
}

if (args is ["--cinder-room-damage", var priorLibrary, var newLibrary, var libraryDamage])
    return CinderRoomDamage.Write(priorLibrary, newLibrary, libraryDamage) ? 0 : 1;

if (args is ["--cinder-encounters", var cinderRooms, var cinderTimes])
{
    await EncounterChecks.Write(cinderRooms, cinderTimes, "cinder-library");
    return 0;
}

if (args is ["--cinder-return", var cinderBuild, var cinderReport])
{
    await CinderReturn.Write(cinderBuild, cinderReport);
    return 0;
}

if (args is ["--resonance-encounters", var tunerBuild, var tunerRooms])
{
    await EncounterChecks.Write(tunerBuild, tunerRooms, "rio-de-janeiro");
    return 0;
}

if (args is ["--breakwater-room-damage", var harborBefore, var harborAfter, var harborDamage])
    return BreakwaterRoomDamage.Write(harborBefore, harborAfter, harborDamage) ? 0 : 1;

if (args is ["--breakwater-encounters", var dockBuild, var dockRooms])
{
    await EncounterChecks.Write(dockBuild, dockRooms, "harbor");
    return 0;
}

if (args is ["--coil-encounters", var marketBuild, var marketRooms])
{
    await EncounterChecks.Write(marketBuild, marketRooms, "tokyo");
    return 0;
}

if (args is ["--switchyard-encounters", var yardBuild, var yardRooms])
{
    await EncounterChecks.Write(yardBuild, yardRooms, "depot");
    return 0;
}

if (args is ["--switchyard-sight", var switchSightBuild, var switchSightReport])
{
    await SwitchyardSight.Write(switchSightBuild, switchSightReport);
    return 0;
}

if (args is ["--switchyard-return", "--sheltered", var shelterBuild, var shelterReport])
{
    await SwitchyardReturn.Write(shelterBuild, shelterReport, sheltered: true);
    return 0;
}

if (args is ["--switchyard-return", var switchyardBuild, var switchyardReport])
{
    await SwitchyardReturn.Write(switchyardBuild, switchyardReport);
    return 0;
}

if (args is ["--opal-sight", var opalSightBuild, var opalSightReport])
{
    await SwitchyardSight.WriteOpal(opalSightBuild, opalSightReport);
    return 0;
}

if (args is ["--resonance-sight", var radioSightBuild, var radioSightReport])
{
    await SwitchyardSight.WriteResonance(radioSightBuild, radioSightReport);
    return 0;
}

if (args is ["--breakwater-sight", var breakSightBuild, var breakSightReport])
{
    await SwitchyardSight.WriteBreakwater(breakSightBuild, breakSightReport);
    return 0;
}

if (args is ["--breakwater-return", var breakwaterBuild, var breakwaterReport])
{
    await BreakwaterReturn.Write(breakwaterBuild, breakwaterReport);
    return 0;
}

if (args is ["--coil-sight", var coilSightBuild, var coilSightReport])
{
    await SwitchyardSight.WriteCoil(coilSightBuild, coilSightReport);
    return 0;
}

if (args is ["--coil-return", var coilBuild, var coilReport])
{
    await CoilReturn.Write(coilBuild, coilReport);
    return 0;
}

if (args is ["--glaze-return", var glazeBuild, var glazeReport])
{
    await GlazeReturn.Write(glazeBuild, glazeReport);
    return 0;
}

if (args is ["--cerulean-room-damage", var priorLift, var revisedLift, var liftDamage])
    return CeruleanRoomDamage.Write(priorLift, revisedLift, liftDamage) ? 0 : 1;

if (args is ["--cerulean-encounters", var liftBuild, var liftRooms])
{
    await EncounterChecks.Write(liftBuild, liftRooms, "lisbon");
    return 0;
}

if (args is ["--cerulean-return", var ceruleanBuild, var ceruleanReport])
{
    await CeruleanReturn.Write(ceruleanBuild, ceruleanReport);
    return 0;
}

if (args is ["--dyers-contact", var dyersBuild, var dyersReport])
{
    await DyersContact.Write(dyersBuild, dyersReport);
    return 0;
}

if (args is ["--resonance-return", var resonanceBuild, var resonanceReport])
{
    await ResonanceReturn.Write(resonanceBuild, resonanceReport);
    return 0;
}

if (args is ["--frostwheel-return", var frostwheelBuild, var frostwheelReport])
{
    await FrostwheelReturn.Write(frostwheelBuild, frostwheelReport);
    return 0;
}

if (args is ["--frostwheel-encounters", var frostwheelRooms, var frostwheelTimes])
{
    await EncounterChecks.Write(frostwheelRooms, frostwheelTimes, "montreal");
    return 0;
}

if (args is ["--ink-return", var inkBuild, var inkReport])
{
    await InkReturn.Write(inkBuild, inkReport);
    return 0;
}

if (args is ["--coalclay-approaches", var traceBuild, var traceRaces, var traceReport])
{
    await OpeningRaces.CoalclayApproaches(traceBuild, traceRaces, traceReport);
    return 0;
}

if (args is ["--coalclay-turn", var turnBuild, var turnReport])
{
    await CoalclayTurn.Write(turnBuild, turnReport);
    return 0;
}

if (args is ["--coalclay-encounters", var coalRooms, var coalTimes])
{
    await EncounterChecks.Write(coalRooms, coalTimes, "gyumri");
    return 0;
}

if (args is ["--coalclay-return", var coalclayBuild, var coalclayReport])
{
    await CoalclayReturn.Write(coalclayBuild, coalclayReport);
    return 0;
}

if (args is ["--rime-return", var rimeBuild, var rimeReport])
{
    await FerryReturn.Rime(rimeBuild, rimeReport);
    return 0;
}

if (args is ["--rime-encounters", var rimeRooms, var rimeTimes])
{
    await EncounterChecks.Write(rimeRooms, rimeTimes, "stockholm");
    return 0;
}

if (args is ["--ferry-return", var ferryBuild, var dockFixture, var ferryReport])
{
    await FerryReturn.Write(ferryBuild, dockFixture, ferryReport);
    return 0;
}

if (args is ["--opal-return", var opalBuild, var opalReport])
{
    await OpalReturn.Write(opalBuild, opalReport);
    return 0;
}

if (args is ["--ferry-cover", var web, var capture])
{
    FerryCover.Capture(web, capture);
    return 0;
}

if (args is ["--tideglass-encounters", var tideglassRooms, var tideglassTimes])
{
    await EncounterChecks.Write(tideglassRooms, tideglassTimes, "tideglass-works");
    return 0;
}

if (args is ["--parallax-encounters", var arrayRooms, var arrayTimes])
{
    await EncounterChecks.Write(arrayRooms, arrayTimes, "observatory");
    return 0;
}

if (args is ["--kestrel-encounters", var cableRooms, var cableTimes])
{
    await EncounterChecks.Write(cableRooms, cableTimes, "kestrel-cableway");
    return 0;
}

if (args is ["--opal-encounters", var opalRooms, var opalTimes])
{
    await EncounterChecks.Write(opalRooms, opalTimes, "opal-viaduct");
    return 0;
}

if (args is ["--salt-room-damage", var oldSalt, var newSalt, var saltDamage])
    return SaltRoomDamage.Write(oldSalt, newSalt, saltDamage) ? 0 : 1;

if (args is ["--salt-encounters", var saltRooms, var saltTimes])
{
    await EncounterChecks.Write(saltRooms, saltTimes, "salt-archive");
    return 0;
}

if (args is ["--resonance-room-damage", var previousRadio, var newRadio, var radioDamage])
    return ResonanceRoomDamage.Write(previousRadio, newRadio, radioDamage) ? 0 : 1;

if (args is ["--dyer-room-damage", var priorTerrace, var newTerrace, var terraceDamage])
    return DyerRoomDamage.Write(priorTerrace, newTerrace, terraceDamage) ? 0 : 1;

if (args is ["--dyer-encounters", var dyerRooms, var dyerTimes])
{
    await EncounterChecks.Write(dyerRooms, dyerTimes, "marrakesh");
    return 0;
}

if (args is ["--cloudbell-encounters", var greenhouse, var activityReport])
{
    await EncounterChecks.Write(greenhouse, activityReport, "cloudbell-conservatory");
    return 0;
}

if (args is ["--encounters", var publication, var encounters])
{
    await EncounterChecks.Write(publication, encounters);
    return 0;
}

if (args is ["--boom-sight", var boomBefore, var boomAfter, var boomOutput])
{
    await OpeningRaces.CompareMovingSight("stockholm", boomBefore, boomAfter, boomOutput, OpeningRaces.Starts.Boom);
    return 0;
}

if (args is ["--winch-sight", var winchBefore, var winchAfter, var winchOutput])
{
    await OpeningRaces.CompareMovingSight("opal-viaduct", winchBefore, winchAfter, winchOutput, OpeningRaces.Starts.Winch);
    return 0;
}

if (args is ["--tuner-sight", var tunerBefore, var tunerAfter, var tunerOutput])
{
    await OpeningRaces.CompareMovingSight("rio-de-janeiro", tunerBefore, tunerAfter, tunerOutput, OpeningRaces.Starts.Tuner);
    return 0;
}

if (args is ["--dock-sight", var dockBefore, var dockAfter, var dockOutput])
{
    await OpeningRaces.CompareMovingSight("harbor", dockBefore, dockAfter, dockOutput, OpeningRaces.Starts.Dock);
    return 0;
}

if (args is ["--courier-sight", var courierBefore, var courierAfter, var courierOutput])
{
    await OpeningRaces.CompareMovingSight("tokyo", courierBefore, courierAfter, courierOutput, OpeningRaces.Starts.Courier);
    return 0;
}

if (args is ["--boarding-sight", var boardingBefore, var boardingAfter, var boardingOutput])
{
    await OpeningRaces.CompareMovingSight("depot", boardingBefore, boardingAfter, boardingOutput, OpeningRaces.Starts.Boarding);
    return 0;
}

if (args is ["--moving-sight", var sector, var oldBuild, var newBuild, var reportPath])
{
    await OpeningRaces.CompareMovingSight(sector, oldBuild, newBuild, reportPath);
    return 0;
}

if (args.FirstOrDefault() == "--openings")
{
    var paths = args[1..];
    var suite = "openings";
    if (paths is ["--suite", var name, .. var remaining])
    {
        suite = name;
        paths = remaining;
    }
    if (paths.Length is < 2 or > 4) throw new ArgumentException("Pass the baseline publication, output JSON, optional candidate publication and optional candidate navigation report.");
    OpeningRaces.Write(suite, paths[0], paths[1], paths.ElementAtOrDefault(2), paths.ElementAtOrDefault(3));
    return 0;
}

if (args.Length < 2) throw new ArgumentException("Pass the server wwwroot and output JSON path, optionally a world key.");
var catalog = new WorldCatalog(args[0]);
var pulseGeometry = PulseGeometryCheck.Run(args[0]);
var sectors = FrontlineLayout.LoadAll(args[0]);
var rows = new ConcurrentBag<object>();
var errors = new ConcurrentBag<string>();
var worlds = catalog.Worlds.Where(w => args.Length < 3 || w.Key == args[2]).ToArray();
if (worlds.Length == 0) throw new ArgumentException("The selected world does not exist.");
Parallel.ForEach(worlds, new ParallelOptions {MaxDegreeOfParallelism = 3}, world =>
{
    var watch = Stopwatch.StartNew();
    var mesh = BotNavigationMesh.Load(world).GetAwaiter().GetResult();
    var buildMs = watch.Elapsed.TotalMilliseconds;
    var empty = new HashSet<int>();
    var spawn = world.Spawn("cyan", 0);
    var enemySpawn = world.Spawn("amber", 0);
    var position = new BotPoint(spawn.X, spawn.Z);
    var opposite = new BotPoint(enemySpawn.X, enemySpawn.Z);
    var firstLane = mesh.Plan(position, opposite, empty);
    var otherLane = mesh.Plan(position, opposite, firstLane.ToHashSet());
    var alternateCells = otherLane.Except(firstLane).Count();
    if (alternateCells == 0) errors.Add($"{world.Key}: no alternate lane from cyan spawn.");
    var held = new Player("Recovery visitor", "cyan");
    held.Respawn(world);
    var obstructed = new BotRoute();
    obstructed.Plan(mesh, position, opposite, empty, TimeSpan.Zero);
    for (var i = 0; i <= 70; i++) obstructed.Steer(held, mesh, TimeSpan.FromSeconds(i/60.0), null);
    var recovery = obstructed.NeedsPlan(TimeSpan.FromSeconds(2), opposite);
    if (recovery)
    {
        obstructed.Plan(mesh, position, opposite, firstLane.ToHashSet(), TimeSpan.FromSeconds(2));
        for (var tick = 120; tick < 7200 && !obstructed.Arrived; tick++)
        {
            obstructed.Steer(held, mesh, TimeSpan.FromSeconds(tick / 60.0), null);
            held.Move(1.0/60, world);
        }
        recovery = obstructed.Arrived && BotPoint.At(held).Distance(opposite) < .8;
    }
    if (!recovery) errors.Add($"{world.Key}: did not replan after failing to advance.");
    var probes = world.Rooms.Select(r => (r.Id, new BotPoint(r.X, r.Z))).ToList();
    var covered = false;
    var deckTraces = 0;
    if (sectors.TryGetValue(world.Key, out var sector))
    {
        var deck = sector.WalkSurfaces.Single(s => s.StartY == s.EndY);
        probes.Add(("frontline-deck", new(deck.X, deck.Z)));
        foreach (var direction in new[] {-1,1})
        {
            var dx = deck.Axis == "z" ? direction : 0;
            var dz = deck.Axis == "x" ? direction : 0;
            var halfSpan = (dx == 0 ? deck.Depth : deck.Width) / 2;
            // Isolate the deck faces even beside the original canal collision boundary.
            const double outsideFace = .06;
            var length = (halfSpan + outsideFace) * 2;
            var x = deck.X - dx * length / 2;
            var z = deck.Z - dz * length / 2;
            var face = world.TracePulse(x, deck.StartY - .05, z, dx, dz, 0, length);
            var above = world.TracePulse(x, deck.StartY + .05, z, dx, dz, 0, length);
            if (face is not { } hit || Math.Abs(hit.Distance - outsideFace) > 1e-7 || above is not null)
                errors.Add($"{world.Key}: incorrect actual deck occlusion from direction {direction}.");
            else deckTraces += 2;
        }
        foreach (var block in sector.Cover)
        {
            var origin = new BotPoint(block.X - block.W / 2 - 1, block.Z + block.D / 2 + 1);
            var threat = new BotPoint(block.X + block.W / 2 + 1, block.Z + block.D / 2 + 1);
            if (!world.CanOccupy(origin.X, origin.Z) || !mesh.Visible(origin, threat)) continue;
            if (mesh.CoverNear(origin, threat) is { } cover && !mesh.Visible(cover, threat) &&
                mesh.Plan(origin, cover, empty).Count > 0) covered = true;
        }
        if (!covered) errors.Add($"{world.Key}: no reachable sight-blocking cover from sector probes.");
    }
    if (ZoneCatalog.ForWorld(world.Key) is { } zone) probes.Add(("zone",new(zone.X, zone.Z)));
    if (RelayCatalog.ForWorld(world.Key) is { } relay)
        foreach (var (name, point) in new[] {("beacon", relay.Beacon), ("cyan-target", relay.Targets.Cyan), ("amber-target", relay.Targets.Amber)})
            probes.Add((name, new(point.X, point.Z)));
    var visits = new List<object>();
    var maximumDistance = 0.0;
    foreach (var team in new[] {"cyan", "amber"})
        for (var slot = 0; slot < 8; slot++)
        {
            var opposing = world.Spawn(team == "cyan" ? "amber" : "cyan", slot);
            foreach (var (name, target) in probes.Append(("opposing-spawn", new BotPoint(opposing.X, opposing.Z))))
            {
                var bot = new Player("Navigation visitor", team, slot:slot);
                bot.Respawn(world);
                var route = new BotRoute();
                var replans = 0;
                var stayedOnWalkableFloor = true;
                var tick = 0;
                for (; tick < 7200; tick++)
                {
                    var now = TimeSpan.FromSeconds(tick / 60.0);
                    if (route.NeedsPlan(now, target))
                    {
                        route.Plan(mesh, BotPoint.At(bot), target, empty, now);
                        replans++;
                        if (replans > 5 || route.Cells.Count == 0) break;
                    }
                    route.Steer(bot, mesh, now, null);
                    bot.Move(1.0/60, world);
                    if (!world.CanOccupy(bot.X, bot.Z) || !bot.Grounded)
                    {
                        stayedOnWalkableFloor = false;
                        break;
                    }
                    if (route.Arrived) break;
                }
                var miss = BotPoint.At(bot).Distance(target);
                maximumDistance = Math.Max(maximumDistance, miss);
                if (!route.Arrived || !stayedOnWalkableFloor || miss > .8 ||
                    Math.Abs(bot.Y - world.GroundHeight(target.X, target.Z)) > .35)
                {
                    var message = $"{world.Key} {team}/{slot} -> {name}: arrived={route.Arrived} miss={miss:F2} XZ=({bot.X:F2},{bot.Z:F2}) grounded={bot.Grounded} ticks={tick} plans={replans}";
                    errors.Add(message);
                    Console.Error.WriteLine(message);
                }
                visits.Add(new {team, slot, target=name, arrived=route.Arrived, missMetres=Math.Round(miss,3), ticks=tick, plans=replans});
            }
        }
    Console.WriteLine($"{world.Key}: {visits.Count} visits, max offset {maximumDistance:F2} m, mesh {buildMs:F0} ms");
    rows.Add(new {world=world.Key, geometryRevision=world.MapRevision, meshBuildMs=Math.Round(buildMs,1),
        alternateLaneCells=alternateCells, stalledRouteReplans=recovery, reachableCover=covered, deckTraces, visits});
});
var rooms = new ConcurrentBag<object>();
var games = worlds.Select((world, index) => (world, mode: (index % 3) switch { 0 => "classic", 1 => "casual", _ => "gun-game" })).ToList();
foreach (var world in worlds)
{
    if (ZoneCatalog.ForWorld(world.Key) != null) games.Add((world, "zone-control"));
    if (RelayCatalog.ForWorld(world.Key) != null) games.Add((world, "relay-run"));
}
await Parallel.ForEachAsync(games, new ParallelOptions { MaxDegreeOfParallelism = 6 }, async (game, _) =>
{
    try { rooms.Add(await BotRoomCheck.Run(game.world, game.mode)); }
    catch (Exception e) { errors.Add($"{game.world.Key} {game.mode}: {e.Message}"); }
    if (game.mode is "zone-control" or "relay-run")
        try { rooms.Add(await BotRoomCheck.Run(game.world, game.mode, teamSize:1)); }
        catch (Exception e) { errors.Add($"{game.world.Key} objective scoring: {e.Message}"); }
});
foreach (var world in worlds.Where(w => w.Key == "yerevan"))
{
    try { rooms.Add(await BotRoomCheck.Run(world, "classic", teamSize:8)); }
    catch (Exception e) { errors.Add($"Rosevault full room: {e.Message}"); }
}
var evidence = new {worldCount=worlds.Length, physicsHz=60, teams=2, seatsPerTeam=8, errors=errors.Order().ToArray(), pulseGeometry, results=rows, liveRooms=rooms};
File.WriteAllText(args[1],JsonSerializer.Serialize(evidence,new JsonSerializerOptions{WriteIndented=true}));
foreach (var message in errors.Order().Take(30)) Console.Error.WriteLine(message);
return errors.IsEmpty ? 0 : 1;
