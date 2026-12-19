"""Relate the two accepted native aim tests to the cabinet and parked C1's collision disk."""

import math
from receipts import base


def cabinet_edge(shooter, target, box):
    dx, dz = target["x"] - shooter["x"], target["z"] - shooter["z"]
    west = box["x"] - box["w"] / 2
    zs = [box["z"] - box["d"]/2, box["z"] + box["d"]/2]
    xs = [shooter["x"] + (z-shooter["z"])*dx/dz for z in zs]
    nearest = xs.index(max(xs))
    clearance = west - xs[nearest]
    return dict(westClearanceMm=1000*clearance,
                perpendicularClearanceMm=1000*clearance*abs(dz)/math.hypot(dx,dz),
                lineAtLimitingFace=dict(x=xs[nearest], z=zs[nearest]), westX=west)


def angular_aperture(shooter, target, box, radius):
    """Fraction of the horizontal disk angle unoccluded by this one box at torso height."""
    dx, dz = target["x"] - shooter["x"], target["z"] - shooter["z"]
    yaw = math.atan2(dx,dz)
    base.check(shooter["torsoY"] == target["torsoY"] and 0 < shooter["torsoY"] < box["h"],
               "horizontal torso slice must intersect the cabinet height")
    half = math.asin(radius / math.hypot(dx,dz))
    corners = []
    for sign_x in (-1,1):
        for sign_z in (-1,1):
            x = box["x"] + sign_x*box["w"]/2 - shooter["x"]
            z = box["z"] + sign_z*box["d"]/2 - shooter["z"]
            along = (x*dx+z*dz)/math.hypot(dx,dz)
            base.check(0 < along < math.hypot(dx,dz)-radius, "cabinet must precede target disk")
            corners.append(math.remainder(math.atan2(x,z)-yaw, 2*math.pi))
    overlap = max(0, min(max(corners),half)-max(min(corners),-half))
    width = max(0,2*half-overlap)
    return dict(clearDeg=math.degrees(width),totalDeg=math.degrees(2*half),
                clearFraction=width/(2*half))


def contact_point(shooter, aim, chord):
    if not chord["intersects"]:
        return None
    dx, dz = aim["x"] - shooter["x"], aim["z"] - shooter["z"]
    entry = chord["centreAlongM"] - math.sqrt(max(0,chord["radius"]**2-chord["signedOffsetM"]**2))
    base.check(abs(entry-chord["entryM"]) < 1e-8, "analytic and released disk entry")
    scale = entry/math.hypot(dx,dz)
    return dict(x=shooter["x"]+dx*scale, z=shooter["z"]+dz*scale, distanceM=entry)


def seal_interception(sealed, phase, legacy=False):
    raw_file = sealed/f"{phase}-breakwater-interception.json"
    if legacy and not raw_file.exists():
        return
    native = base.read(raw_file)
    focus = base.read(sealed/f"{phase}-breakwater-contact.json")
    cabinet, parked = native["cabinet"], native["parked"]
    base.check(native["mapRevision"] == focus["mapRevision"] and parked == focus["rosterAtSpawn"]["c1"],
               "independent room provenance")
    base.check(cabinet == focus["pairScreens"]["c2-a3"]["block"], "physical cabinet")
    signed = {c["cyanMark"]:c["samples"] for c in focus["assignments"] if c["pair"]=="c2-a3"}
    base.check([c["cyanMark"] for c in native["cases"]] == ["A","B"], "both mark assignments")
    cases = []
    for case in native["cases"]:
        frames = case["samples"]
        base.check([f["tick"] for f in frames] == list(range(61)), "every native tick")
        rows = []
        for f in frames:
            t = f["tick"]
            recorded = signed[case["cyanMark"]][t]
            c,a = f["cyan"],f["amber"]
            base.check(c == recorded["cyan"] and a == recorded["amber"], "matched native walking poses")
            intended = cabinet_edge(a,c,cabinet)
            direct = cabinet_edge(a,parked,cabinet)
            shot = f["directToParkedC1"]
            base.check(abs(intended["westClearanceMm"]/1000-recorded["clearanceM"])<1e-10, "signed cabinet margin")
            base.check((direct["westClearanceMm"]>0) == shot["torsoSight"] == shot["pulseReaches"] ==
                       (f["directRecipient"]=="c1") == (t>=12), "direct-centre shot, edge and torso trace")
            if not shot["torsoSight"]:
                base.check(f["directRecipient"] is None and shot["centreHit"]["faces"][0]["index"] == 23,
                           "direct aim must reach native cabinet first")
            amber,cyan = f["onAmberAim"], f["onCyanAim"]
            base.check(not amber["sameTeam"] and cyan["sameTeam"] and not cyan["reachableEnemy"], "team filter")
            base.check(amber["reachableEnemy"] == (recorded["occupied"]["amberRecipient"]=="c1"), "interceptor eligibility")
            ray = recorded["amberToCyan"]
            samples = {key:dict(toC2=rec["amberRecipient"],toA3=rec["cyanRecipient"])
                       for key,rec in (("occupied",recorded["occupied"]),("duel",recorded["duel"]),
                                       ("withoutC1",recorded["omittedSeats"]["c1"]))}
            rows.append(dict(tick=t, recipients=samples, directToC1=f["directRecipient"], signedEdge=intended,
                             directEdge=direct, c1CabinetOnlyAperture=angular_aperture(a,parked,cabinet,amber["radius"]),
                             radiusMinusAbsOffsetMm=amber["radiusMinusAbsOffsetM"]*1000,
                             c1DiskEntryFromAmber=contact_point(a,c,amber),
                             c1DiskEntryFromCyan=contact_point(c,a,cyan),
                             c2DiskEntryFromAmberM=ray["cylinderEntryM"],
                             signedBlockerM=amber["blockerM"]))
        cases.append(dict(cyanMark=case["cyanMark"],samples=rows))
    report=dict(world=native["world"],mapRevision=native["mapRevision"],blockIndex=23,frontlineCoverIndex=6,
                renderMesh="frontline-screen-4",cabinet=cabinet,parked=parked,acceptedSupplementalDirectShots=122,
                directToC1Hit=[12,60],directToC1Miss=[0,11],
                scope="Standing Fitter at native torso height. Edge distances use the box west X face and a perpendicular to the signed line. Angular aperture is only the horizontal angle of C1's 0.45 m collision disk visible around this cabinet; it describes neither pixels nor body surface area.",
                cases=cases, nativeSha256=base.digest(native["cases"]), measurementsSha256=base.digest(cases))
    base.write(sealed/f"{phase}-breakwater-cabinet.json",report)
    if phase == "after":
        prior=base.read(sealed/"before-breakwater-cabinet.json")
        for key in ("nativeSha256","measurementsSha256","parked","cabinet"):
            base.check(report[key] == prior[key], f"changed interception {key}")
        comparison=base.read(sealed/"comparison.json")
        comparison["interception"]=dict(acceptedAdditionalPerEdition=122, bothMarks=True, sameGeometryAndRecipients=True,
            directHitBothMarks=[12,60],nativeSha256=report["nativeSha256"],measurementsSha256=report["measurementsSha256"],
            before="before-breakwater-cabinet.json",after="after-breakwater-cabinet.json")
        base.write(sealed/"comparison.json",comparison)
    print(f"PASS {phase}: 122 additional accepted direct shots, cabinet edge and both parked-disk chords")
