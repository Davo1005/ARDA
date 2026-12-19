"""Compare standing deck entries, native movement and first sight against signed route archives."""
import argparse
import collections
import gzip
import hashlib
import json
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
ARCHIVES = HERE.parents[1] / "verification/arda-worlds"
WORLDS = {
    "parallax": ("Parallax", "highbeam/dispatch-races.json", 4, ((7, 4), (8, 4), (8, 5))),
    "switchyard": ("Switchyard", "sunletter/relay-races.json", 2, ((7, 2), (8, 2), (2, 5))),
    "rime": ("Rime Ferry", "bellcord/races.json", 8, ((7, 8), (7, 5), (3, 1))),
    "kiln": ("Kiln Arcade", "icewire/canopy-races.json", 7, ((8, 5), (4, 3), (7, 7))),
    "ink": ("Ink Junction", "slipmark/signal-races.json", 4, ((1, 6), (5, 4), (6, 4), (7, 4))),
    "saffron": ("Saffron Tideworks", "register/saffron-races.json", 6, ((2, 4), (7, 3), (3, 6), (8, 7), (7, 6))),
    "reedline": ("Reedline Conservatory", "tideprint/exposed-approaches-races.json", 6,
                 ((8, 6), (7, 6), (8, 4), (4, 8))),
    "cinder": ("Cinder Library", "wildleaf/folio-races.json", 8, ((6, 8), (7, 8), (8, 6), (7, 7))),
    "salt": ("Salt Archive", "vellum/sightlines-races.json", 3, ((5, 3), (5, 2), (4, 2), (6, 3), (7, 3))),
    "opal": ("Opal Viaduct", "brinefold/dispatch-races.json", 6, ((8, 1), (8, 3), (8, 8), (6, 7), (7, 6), (4, 6))),
    "rain": ("Rain Gardens", "waypost/canopy-races.json", 7, ((8, 7), (8, 2), (8, 8), (2, 3), (5, 3), (7, 7))),
    "cloudbell": ("Cloudbell Conservatory", "dewmark/canopy-races.json", 6, ((6, 6), (6, 4), (6, 7), (7, 6), (1, 1), (2, 4))),
    "frostwheel": ("Frostwheel", "petal/sightlines-races.json", 2, ((7, 2), (7, 8), (7, 3), (2, 8), (8, 2), (5, 5))),
    "spindle": ("Spindle Quay", "archlight/relay-races.json", 5, ((1, 6), (4, 3), (5, 5), (6, 3), (7, 5), (8, 8))),
}

ARCHIVED_WORLDS = {"kiln", "ink", "saffron", "reedline", "cinder", "salt", "opal", "rain", "cloudbell", "frostwheel", "spindle"}


def read(path):
    return json.loads(path.read_bytes())


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def check(ok, context):
    if not ok:
        raise ValueError("Arrival replay failed: " + context)


def check_frames(frames, row, tracks, stopped):
    windows = row["stopped"] if stopped else row
    check(len(frames) == row["throughTick"] + 1, "focus duration")
    for tick, frame in enumerate(frames):
        check(frame["tick"] == tick, "sample sequence")
        for team in ("cyan", "amber"):
            name = team[0] + str(row[team]) + "-" + row[team + "Mark"]
            step = min(row[team + "DeckTick"], tick) if stopped else tick
            pose = frame[team]
            check([pose[key] for key in ("x", "y", "z", "yaw", "torsoY")] == tracks[name][step],
                  f"{name} pose at tick {tick}")
        for direction in ("cyanToAmber", "amberToCyan"):
            ray = frame[direction]
            exposed = any(lo <= tick <= hi for lo, hi in windows[direction])
            check(exposed == (ray["torsoSight"] and ray["pulseReaches"]),
                  f"{direction} at tick {tick}")


def switchyard_edges(frames, cover):
    """Measure the three boundaries crossed by the early sight window and its return."""
    panel = cover[7]
    barrier = cover[2]
    marks = []
    for tick in (120, 121, 173, 174, 510, 511, 513, 514, 515):
        frame = frames[tick]
        c, a = frame["cyan"], frame["amber"]
        dx = a["x"] - c["x"]
        dz = a["z"] - c["z"]
        if tick in (173, 174):
            edge = "cabinet top at east face"
            east = panel["x"] + panel["w"] / 2
            fraction = (east - c["x"]) / dx
            clearance = c["torsoY"] + fraction * (a["torsoY"] - c["torsoY"]) - panel["h"]
            z = c["z"] + fraction * dz
            check(abs(z - panel["z"]) <= panel["d"] / 2, "centre line outside cabinet face")
        else:
            block = barrier if tick < 173 else panel
            edge = "barrier west edge" if tick < 173 else "cabinet west edge"
            south = block["z"] - block["d"] / 2
            fraction = (south - c["z"]) / dz
            clearance = block["x"] - block["w"] / 2 - (c["x"] + fraction * dx)
        clear = frame["cyanToAmber"]["torsoSight"]
        check(0 <= fraction <= 1 and clear == (clearance > 0), f"wrong contact boundary at {tick}")
        marks.append(dict(tick=tick, edge=edge, clear=clear, clearanceMm=round(clearance * 1000, 4)))
    return marks


def rime_edges(focus, stopped):
    """Measure the plan-view clearance at the legacy channel's south-east corner."""
    marks = []
    for mode, traces in (("moving", focus), ("held", stopped)):
        for mark, frames in traces.items():
            check(all(frame[team]["grounded"] and not frame[team]["crouching"]
                      for frame in frames for team in ("cyan", "amber")), "standing channel poses")
            face, = frames[320]["cyanToAmber"]["centreHit"]["faces"]
            block = face["block"]
            check(face["index"] == 19 and block["h"] == 0.1, "legacy channel")
            south = block["z"] - block["d"] / 2
            east = block["x"] + block["w"] / 2
            for tick in (187, 320, 321, 322):
                frame = frames[tick]
                c, a = frame["cyan"], frame["amber"]
                fraction = (south - c["z"]) / (a["z"] - c["z"])
                gap = c["x"] + fraction * (a["x"] - c["x"]) - east
                height = c["torsoY"] + fraction * (a["torsoY"] - c["torsoY"])
                clear = gap > 0
                check(0 <= fraction <= 1 and height > block["h"], "channel height")
                for direction in ("cyanToAmber", "amberToCyan"):
                    ray = frame[direction]
                    check(ray["torsoSight"] == ray["pulseReaches"] == clear, "channel footprint")
                    if not clear:
                        for path in ("centreHit", "pulseHit"):
                            check(ray[path]["faces"] == [face], "different channel blocker")
                marks.append(dict(mode=mode, cyanMark=mark, tick=tick, clear=clear,
                                  clearanceMm=round(gap * 1000, 4), lineHeightM=round(height, 4)))
    return marks


def channel_effects(openings, probe, stopped):
    """Count only ticks lost to the channel, using the same native poses and clock."""
    def available(row):
        trial = row["stopped"] if stopped else row
        windows = trial["cyanToAmber"]
        check(windows == trial["amberToCyan"] and windows[0][0] == trial["first"], "channel windows")
        return {tick for lo, hi in windows for tick in range(lo, hi + 1)}

    delays, starts, extra, samples = [], set(), 0, 0
    for released, control in zip(openings["contacts"], probe["contacts"], strict=True):
        check(all(released[k] == control[k] for k in ("cyan", "amber", "cyanMark", "amberMark")),
              "channel pairing")
        official, diagnostic = available(released), available(control)
        check(0 not in official and official < diagnostic and max(diagnostic) <= released["throughTick"],
              "channel line availability")
        delays.append(min(official) - min(diagnostic))
        samples += released["throughTick"] + 1
        extra += len(diagnostic - official)
        if 0 in diagnostic:
            starts.add((released["cyan"], released["amber"], released["cyanMark"]))
    check((min(delays), max(delays), len(starts)) == (83, 322, 110), "channel effect on first contact")
    return dict(assignments=len(delays), pairedTicks=samples, blockedOnlyByChannel=extra,
                earlierByTicks=dict(min=min(delays), max=max(delays)),
                probeSpawnLines=len(starts), probeSpawnPairs=len({s[:2] for s in starts}))


def archived_trials(seed, openings, replay, contact, parked):
    """Verify all tracks and both detailed views before checking individual corners."""
    traces, controls = contact["assignments"], parked["assignments"]
    fingerprints = dict(tracks=digest(replay["tracks"]), contacts=digest(openings["contacts"]),
                        movingDetail=digest(traces), heldDetail=digest(controls))
    check(fingerprints == seed["fingerprints"], "archived traces")

    def index(assignment):
        start = assignment["samples"][0]
        return start["cyan"]["seat"], start["amber"]["seat"], assignment["cyanMark"]

    moving, held = ({index(v): v["samples"] for v in group} for group in (traces, controls))
    check(len(moving) == len(held) == len(seed["pairs"]), "archived assignments")
    rows = {(v["cyan"], v["amber"], v["cyanMark"]): v for v in openings["contacts"]}
    for sample in seed["pairs"]:
        key = sample["cyan"], sample["amber"], sample["cyanMark"]
        row = rows[key]
        check(all(sample[k] == row[k] for k in ("amberMark", "cyanDeckTick", "amberDeckTick")),
              "archived entry")
        check(sample["windows"] == row["cyanToAmber"] and sample["heldWindows"] == row["stopped"]["cyanToAmber"],
              "archived sight intervals")
        frames = moving[key]
        check_frames(frames, row, replay["tracks"], False)
        check_frames(held[key], row, replay["tracks"], True)
        for tick, *coordinates in sample["route"]:
            position = [round(frames[tick][side][k], 3) for side in ("cyan", "amber") for k in ("x", "y", "z")]
            check(coordinates == position, "archived route at tick " + str(tick))
        yield sample, frames, held[key]


def kiln_openings(pub, openings, replay, contact, parked):
    seed = read(ARCHIVES / "icewire/kiln-seed.json")
    walls = read(pub / "wwwroot/assets/maps/kiln-arcade.json")["blocks"]
    east = next(wall for wall in walls if wall["id"] == "kiln-east")
    cases = []
    for sample, frames, frozen in archived_trials(seed, openings, replay, contact, parked):
        edges = []
        for archived in sample.get("doorway", []):
            frame = frames[archived["tick"]]
            gaps = {}
            for name, left, right in (("southMm", 0, 1), ("middleMm", 6, 7), ("northMm", 4, 5)):
                w, e = walls[left], walls[right]
                west_limit, east_limit = w["x"] + w["w"] / 2, e["x"] - e["w"] / 2
                xs = [line_x(frame, w["z"] + sign * w["d"] / 2) for sign in (-1, 1)]
                gaps[name] = round(1000 * min(min(xs) - west_limit, east_limit - max(xs)), 4)
            clear = min(gaps.values()) > 0
            hit = frame["cyanToAmber"]["centreHit"]
            faces = [] if hit is None else [walls[face["index"]]["id"] for face in hit["faces"]]
            edge = dict(tick=frame["tick"], clear=clear, **gaps, blockedAt=faces)
            check(edge == archived, "Kiln doorway margins")
            check_rays(frame, clear)
            edges.append(edge)
        cases.append(dict(cyan=sample["cyan"], amber=sample["amber"], cyanMark=sample["cyanMark"],
                          amberMark=sample["amberMark"], windows=sample["windows"],
                          heldWindows=sample["heldWindows"], doorway=edges,
                          eastWall=kiln_corner(frames, sample["windows"], east),
                          heldEastWall=kiln_corner(frozen, sample["heldWindows"], east)))
    return cases


def check_rays(frame, clear):
    for key in ("cyanToAmber", "amberToCyan"):
        ray = frame[key]
        check(ray["torsoSight"] == ray["pulseReaches"] == clear, "torso and centred pulse")


def line_x(frame, z):
    c, a = frame["cyan"], frame["amber"]
    fraction = (z - c["z"]) / (a["z"] - c["z"])
    check(0 <= fraction <= 1, "wall outside sight line")
    return c["x"] + (a["x"] - c["x"]) * fraction


def kiln_corner(frames, windows, wall):
    first = windows[-1][0]
    result = []
    for tick in (first - 1, first):
        frame = frames[tick]
        south = frame["cyan"]["x"] < frame["amber"]["x"]
        z = wall["z"] + (-1 if south else 1) * wall["d"] / 2
        margin = line_x(frame, z) - (wall["x"] + wall["w"] / 2)
        check_rays(frame, margin > 0)
        check((margin > 0) == (tick == first), "Kiln east wall transition")
        result.append(dict(tick=tick, corner="SE" if south else "NE", clearanceMm=round(1000 * margin, 4)))
    return result


def ink_openings(pub, openings, replay, contact, parked):
    """Compare the line through the northeast corner on both sides of each exposure."""
    seed = read(ARCHIVES / "slipmark/ink-seed.json")
    assets = pub / "wwwroot/assets"
    blocks = read(assets / "maps/melbourne.json")["blocks"] + read(assets / "frontlines.json")["melbourne"]["cover"]
    index = seed["blockIndex"]
    cover = blocks[index]
    check(cover == seed["block"], "changed Ink cover")
    east, north = cover["x"] + cover["w"] / 2, cover["z"] + cover["d"] / 2
    cases = []
    for sample, frames, frozen in archived_trials(seed, openings, replay, contact, parked):
        case = {k: v for k, v in sample.items() if k not in ("corner", "route")}
        edges = []
        for mode, trial, windows in (("moving", frames, sample["windows"]), ("held", frozen, sample["heldWindows"])):
            if sample["cyan"] == 6:
                # The lead reversal is a timing control on a different lane.
                continue
            ticks = ([*range(408, 416), *range(450, 456)] if sample["cyan"] == 1
                     else [windows[0][0] - 1, windows[0][0]])
            for tick in ticks:
                frame = trial[tick]
                check(frame["cyan"]["x"] > frame["amber"]["x"], "wrong Ink corner")
                margin = line_x(frame, north) - east
                clear = margin > 0
                check_rays(frame, clear)
                if not clear:
                    for direction in ("cyanToAmber", "amberToCyan"):
                        for hit in ("centreHit", "pulseHit"):
                            faces = frame[direction][hit]["faces"]
                            check(any(f["index"] == index for f in faces), "changed Ink obstruction")
                edges.append(dict(mode=mode, tick=tick, clear=clear, clearanceMm=round(margin * 1000, 4)))
        check(all(edge in edges for edge in sample.get("corner", [])), "Ink archive corner margins")
        case["corner"] = edges
        cases.append(case)
    return cases


def saffron_openings(pub, openings, replay, contact, parked, single):
    """Measure horizontal cover gaps and vertical clearances at the ends of the deck."""
    seed = read(ARCHIVES / "register/saffron-seed.json")
    assets = pub / "wwwroot/assets"
    map_blocks = read(assets / "maps/saffron-tideworks.json")["blocks"]
    layout = read(assets / "frontlines.json")["saffron-tideworks"]
    deck = replay["deck"]
    north = next(r for r in layout["walkSurfaces"]
                 if r["axis"] == "z" and r["startY"] > r["endY"] and r["z"] > deck["z"])
    locker = map_blocks[seed["blockIndex"]]
    winch = layout["cover"][4]
    check((locker, deck) == (seed["block"], seed["deck"]), "Saffron locker or deck geometry")

    def gap(frame, edge):
        c, a = frame["cyan"], frame["amber"]
        if edge in ("locker", "cover"):
            block = locker if edge == "locker" else winch
            z = block["z"] - block["d"] / 2
            return line_x(frame, z) - (block["x"] + block["w"] / 2)
        if edge == "north ramp":
            west = north["x"] - north["width"] / 2
            along = (west - c["x"]) / (a["x"] - c["x"])
            z = c["z"] + along * (a["z"] - c["z"])
            ramp = (z - north["z"] + north["depth"] / 2) / north["depth"]
            check(0 <= along <= 1 and 0 <= ramp <= 1, "outside Saffron ramp")
            height = north["startY"] + ramp * (north["endY"] - north["startY"])
        else:
            check(edge in ("north deck", "south deck"), "unknown Saffron edge")
            z = deck["z"] + (1 if edge == "north deck" else -1) * deck["depth"] / 2
            check(abs(line_x(frame, z) - deck["x"]) <= deck["width"] / 2, "outside Saffron deck")
            height = deck["startY"]
        fraction = (z - c["z"]) / (a["z"] - c["z"])
        return c["torsoY"] + fraction * (a["torsoY"] - c["torsoY"]) - height

    cases = []
    for sample, frames, frozen in archived_trials(seed, openings, replay, contact, parked):
        edges = []
        for prior in sample.get("corner", []):
            tick, edge = prior["tick"], prior["edge"]
            clearance = gap(frames[tick], edge)
            check_rays(frames[tick], clearance > 0)
            check_rays(frozen[tick], clearance > 0)
            check(gap(frozen[tick], edge) == clearance, "contact before the hold")
            measured = dict(tick=tick, edge=edge, clear=clearance > 0, clearanceMm=round(1000 * clearance, 4))
            check(measured == prior, "Saffron edge margin")
            edges.append(measured)
        case = {k: v for k, v in sample.items() if k not in ("route", "corner")}
        case["corner"] = edges
        cases.append(case)

    # Both mark assignments open for one tick between the low cover and the north ramp.
    rows = {v["cyanMark"]: v for v in openings["contacts"] if (v["cyan"], v["amber"]) == (7, 3)}
    check(len(single["assignments"]) == 2 and {v["cyanMark"] for v in single["assignments"]} == {"A", "B"},
          "both Saffron one-tick controls")
    for trial in single["assignments"]:
        row = rows[trial["cyanMark"]]
        frames = trial["samples"]
        check_frames(frames, row, replay["tracks"], False)
        check(row["cyanToAmber"] == row["stopped"]["cyanToAmber"] == [[164, 164], [561, 612]],
              "Saffron one-tick window")
        edges = []
        for tick in (163, 164, 165, 560, 561):
            frame = frames[tick]
            names = ("cover", "north ramp") if tick < 200 else ("south deck",)
            margins = {name: round(1000 * gap(frame, name), 4) for name in names}
            clear = min(margins.values()) > 0
            check_rays(frame, clear)
            edges.append(dict(tick=tick, clear=clear, clearanceMm=margins))
        cases.append(dict(cyan=7, amber=3, cyanMark=row["cyanMark"], amberMark=row["amberMark"],
                          windows=row["cyanToAmber"], heldWindows=row["stopped"]["cyanToAmber"],
                          simultaneousEdges=edges))
    return cases


def reedline_openings(pub, openings, replay, contact, parked):
    """Compare gallery, screen and herbarium corners against both native directions."""
    seed = read(ARCHIVES / "tideprint/reedline-seed.json")
    assets = pub / "wwwroot/assets"
    blocks = (read(assets / "maps/reedline-conservatory.json")["blocks"]
              + read(assets / "frontlines.json")["reedline-conservatory"]["cover"])
    for key, wall in seed["blocks"].items():
        check(wall == blocks[int(key)], "Reedline cover geometry")

    def measure(frame, event):
        c, a = frame["cyan"], frame["amber"]
        gaps = {}
        for key in event["clearanceMm"]:
            wall = blocks[int(key)]
            if key == "32":
                x = line_x(frame, wall["z"] - wall["d"] / 2)
                gap = x - (wall["x"] + wall["w"] / 2)
            else:
                x = wall["x"] - wall["w"] / 2
                check(c["x"] < x < a["x"], "corner outside sight line")
                z = c["z"] + (a["z"] - c["z"]) * (x - c["x"]) / (a["x"] - c["x"])
                gap = z - (wall["z"] + wall["d"] / 2)
            gaps[key] = gap * 1000
        clear = min(gaps.values()) > 0
        check_rays(frame, clear)
        if not clear:
            faces = frame["cyanToAmber"]["centreHit"]["faces"]
            check(any(str(hit["index"]) in gaps for hit in faces), "Reedline corner identity")
        return dict(tick=event["tick"], clear=clear, clearanceMm={k: round(v, 4) for k, v in gaps.items()})

    cases = []
    for sample, frames, frozen in archived_trials(seed, openings, replay, contact, parked):
        case = {k: v for k, v in sample.items() if k not in ("route", "corner")}
        events = sample.get("corner", [])
        if (sample["cyan"], sample["amber"]) == (8, 4):
            start = sample["windows"][0][0]
            events = [dict(tick=t, clearanceMm=("15", "19")) for t in (start - 1, start)]
        if events:
            case["corner"] = [measure(frames[v["tick"]], v) for v in events]
            case["heldCorner"] = [measure(frozen[v["tick"]], v) for v in events]
            if "corner" in sample:
                check(case["corner"] == sample["corner"], "Reedline signed corner margins")
        cases.append(case)
    return cases


def horizontal_gap(frame, block, side):
    """Signed horizontal gap at the limiting end of a rectangular block."""
    check(side in ("east", "west"), "unknown edge")
    sign = 1 if side == "east" else -1
    # A runner can start alongside a long panel. Only measure the part crossed by the ray.
    start, end = sorted((frame["cyan"]["z"], frame["amber"]["z"]))
    lo = max(start, block["z"] - block["d"] / 2)
    hi = min(end, block["z"] + block["d"] / 2)
    check(lo <= hi and start < end, "block outside sight line")
    return min(sign * (line_x(frame, z) - block["x"]) for z in (lo, hi)) - block["w"] / 2


def horizontal_edge(frame, block, index, side, direction="cyanToAmber"):
    gap = horizontal_gap(frame, block, side)
    check_rays(frame, gap > 0)
    if gap <= 0:
        hits = frame[direction]["centreHit"]["faces"]
        check(any(hit["index"] == index for hit in hits), "cover identity")
    return dict(tick=frame["tick"], block=index, side=side, clear=gap > 0, clearanceMm=round(1000 * gap, 4))


def cinder_openings(pub, openings, replay, contact, parked):
    """Check the two book barricades, the north ramp and the deck independently."""
    seed = read(ARCHIVES / "wildleaf/cinder-seed.json")
    assets = pub / "wwwroot/assets"
    layout = read(assets / "frontlines.json")["cinder-library"]
    blocks = read(assets / "maps/cinder-library.json")["blocks"] + layout["cover"]
    for key, wall in seed["blocks"].items():
        check(wall == blocks[int(key)], "Cinder barricade geometry")
    deck = replay["deck"]
    north = next(s for s in layout["walkSurfaces"] if s["axis"] == "z" and s["startY"] > s["endY"])

    def vertical_edge(frame, ramp):
        c, a = frame["cyan"], frame["amber"]
        if ramp:
            west = north["x"] - north["width"] / 2
            along = (west - c["x"]) / (a["x"] - c["x"])
            z = c["z"] + along * (a["z"] - c["z"])
            progress = (z - north["z"]) / north["depth"] + .5
            check(0 <= along <= 1 and 0 <= progress <= 1, "outside Cinder north ramp")
            height = north["startY"] + progress * (north["endY"] - north["startY"])
        else:
            z = deck["z"] + deck["depth"] / 2
            check(abs(line_x(frame, z) - deck["x"]) <= deck["width"] / 2, "outside Cinder deck")
            along = (z - c["z"]) / (a["z"] - c["z"])
            height = deck["endY"]
        gap = c["torsoY"] + along * (a["torsoY"] - c["torsoY"]) - height
        check_rays(frame, gap > 0)
        return dict(tick=frame["tick"], edge="north ramp" if ramp else "north deck",
                    clear=gap > 0, clearanceMm=round(1000 * gap, 4))

    cases = []
    for sample, frames, frozen in archived_trials(seed, openings, replay, contact, parked):
        case = {k: v for k, v in sample.items() if k not in ("route", "corner")}
        for field, trial in (("corner", frames), ("heldCorner", frozen)):
            edges = [horizontal_edge(trial[v["tick"]], blocks[v["block"]], v["block"], v["side"])
                     for v in sample["corner"]]
            check(edges == sample["corner"], "Cinder signed shelf margins")
            case[field] = edges
        # Only probe a ramp if the last interruption follows the sampled shelving.
        if sample["windows"][-1][0] > sample["corner"][-1]["tick"]:
            end, start = sample["windows"][-2][1], sample["windows"][-1][0]
            for field, trial in (("crossing", frames), ("heldCrossing", frozen)):
                case[field] = [vertical_edge(trial[tick], tick <= end + 1)
                               for tick in (end, end + 1, start - 1, start)]
        cases.append(case)
    return cases


def surface_edge(frame, surfaces):
    """Measure the tightest vertical gap along a torso ray over a deck and its two ramps."""
    c, a = frame["cyan"], frame["amber"]
    candidates = []
    for surface in surfaces:
        check(surface["axis"] == "z", "unexpected deck orientation")
        lo, hi = 0.0, 1.0
        for axis, size in (("x", "width"), ("z", "depth")):
            delta = a[axis] - c[axis]
            middle = surface[axis] - c[axis]
            radius = surface[size] / 2
            if delta == 0:
                if abs(middle) > radius:
                    lo, hi = 1, 0
                continue
            enter, leave = sorted(((middle - radius) / delta, (middle + radius) / delta))
            lo, hi = max(lo, enter), min(hi, leave)
        if lo > hi:
            continue
        rise = surface["endY"] - surface["startY"]
        label = "south ramp" if rise > 0 else "north ramp" if rise < 0 else "deck"
        # Both heights are affine over the clipped segment. An endpoint gives the minimum.
        for t in (lo, hi):
            x = c["x"] + t * (a["x"] - c["x"])
            z = c["z"] + t * (a["z"] - c["z"])
            height = surface["startY"] + rise * ((z - surface["z"]) / surface["depth"] + .5)
            torso = c["torsoY"] + t * (a["torsoY"] - c["torsoY"])
            candidates.append((torso - height, label, x, z))
    check(candidates, "crossing outside sight line")
    gap, label, x, z = min(candidates)
    check_rays(frame, gap > 0)
    return dict(tick=frame["tick"], edge=label, x=round(x, 6), z=round(z, 6),
                clear=gap > 0, clearanceMm=round(1000 * gap, 4))


def salt_openings(pub, openings, replay, contact, parked):
    """Check the passage between cover 14 and 18, including separate held edges."""
    seed = read(ARCHIVES / "vellum/salt-seed.json")
    assets = pub / "wwwroot/assets"
    layout = read(assets / "frontlines.json")["salt-archive"]
    blocks = read(assets / "maps/salt-archive.json")["blocks"] + layout["cover"]
    for key, wall in seed["blocks"].items():
        check(wall == blocks[int(key)], "Salt cover geometry")
    surfaces = layout["walkSurfaces"]
    check(len(surfaces) == 3 and replay["deck"] in surfaces, "Salt deck and ramps")
    cases = []
    for sample, frames, frozen in archived_trials(seed, openings, replay, contact, parked):
        case = {k: v for k, v in sample.items() if k not in ("route", "corner", "heldCorner")}
        for field, trial in (("corner", frames), ("heldCorner", frozen)):
            edges = []
            for event in sample[field]:
                index = event["block"]
                # For C5/A2 at tick 11 the two rays stop on different objects.
                from_amber = index == 19 and sample["cyan"] == 5
                direction = "amberToCyan" if from_amber else "cyanToAmber"
                edges.append(horizontal_edge(trial[event["tick"]], blocks[index], index, event["side"], direction))
            check(edges == sample[field], "Salt signed corner margins")
            case[field] = edges

        if sample["windows"] != sample["heldWindows"]:
            # Measure both trials at both reopenings, including the tick just before each.
            ticks = sorted({v[-1][0] + delta for v in (sample["windows"], sample["heldWindows"])
                            for delta in (-1, 0)})
            case["reopening"] = [
                dict(tick=t, moving=horizontal_edge(frames[t], blocks[18], 18, "east"),
                     held=horizontal_edge(frozen[t], blocks[18], 18, "east")) for t in ticks
            ]
        if sample["windows"][-1][0] > sample["corner"][-1]["tick"]:
            end, start = sample["windows"][-2][1], sample["windows"][-1][0]
            for field, trial in (("crossing", frames), ("heldCrossing", frozen)):
                case[field] = [surface_edge(trial[t], surfaces) for t in (end, end + 1, start - 1, start)]
        cases.append(case)
    return cases


def post_trials(pub, openings, replay, contact, parked, world, seed, measure):
    """Verify signed transitions and measure nearby cover for both native timelines."""
    assets = pub / "wwwroot/assets"
    blocks = (read(assets / "maps" / f"{world}.json")["blocks"]
              + read(assets / "frontlines.json")[world]["cover"])
    for key, wall in seed["blocks"].items():
        check(wall == blocks[int(key)], world + " post or wall geometry")

    cases = []
    for sample, frames, frozen in archived_trials(seed, openings, replay, contact, parked):
        case = {k: v for k, v in sample.items() if k not in ("route", "corner", "heldCorner")}
        for field, probe, trial in (("corner", "post", frames), ("heldCorner", "heldPost", frozen)):
            edges = [horizontal_edge(trial[v["tick"]], blocks[v["block"]], v["block"], v["side"])
                     for v in sample[field]]
            check(edges == sample[field], world + " signed corner margins")
            case[field] = edges
            if rows := measure(sample, blocks, trial):
                case[probe] = rows
        cases.append(case)
    return cases


def post_openings(pub, openings, replay, contact, parked, *, world, seed, post_index, probes):
    """Measure each side of the post separately from the rest of the sight line."""
    def post(blocks, frame, side, neighbour):
        gap = horizontal_gap(frame, blocks[post_index], side)
        blocker = post_index if gap <= 0 else None
        if neighbour:
            index, edge = neighbour
            if horizontal_gap(frame, blocks[index], edge) <= 0:
                check(blocker is None, world + " simultaneous blockers")
                blocker = index
        check_rays(frame, blocker is None)
        if blocker is not None:
            for direction in ("cyanToAmber", "amberToCyan"):
                hits = frame[direction]["centreHit"]["faces"]
                check(any(v["index"] == blocker for v in hits), world + " blocking face")
        return dict(tick=frame["tick"], block=post_index, side=side, clearanceMm=round(gap * 1000, 4),
                    postClear=gap > 0, clear=blocker is None, blocker=blocker)

    def measure(case, blocks, trial):
        pair = case["cyan"], case["amber"]
        checks = probes.get((*pair, case["cyanMark"]), probes.get(pair, ()))
        return [post(blocks, trial[tick], side, neighbour) for ticks, side, neighbour in checks for tick in ticks]

    return post_trials(pub, openings, replay, contact, parked, world, seed, measure)


def opal_openings(pub, openings, replay, contact, parked):
    probes = {
        (8, 3): [(range(104, 107), "west", (26, "east")), (range(111, 114), "east", (1, "west"))],
        (8, 8): [(range(42, 45), "west", None)],
        (6, 7): [(range(388, 391), "west", (26, "east"))],
    }
    return post_openings(pub, openings, replay, contact, parked, world="opal-viaduct",
                         seed=read(ARCHIVES / "brinefold/opal-seed.json"), post_index=30, probes=probes)


def rain_openings(pub, openings, replay, contact, parked):
    probes = {
        (8, 7, "A"): [(range(423, 429), "west", None), (range(441, 444), "west", None),
                      (range(466, 469), "west", None), (range(561, 564), "west", None)],
        (8, 7, "B"): [(range(269, 272), "west", None)],
        (2, 3): [(range(213, 216), "east", (16, "west"))],
        (5, 3, "B"): [(range(489, 492), "east", None)],
    }
    return post_openings(pub, openings, replay, contact, parked, world="rain-gardens",
                         seed=read(ARCHIVES / "waypost/rain-seed.json"), post_index=17, probes=probes)


def cloudbell_openings(pub, openings, replay, contact, parked):
    """Measure both ends of the early gap and the west end of the deck wall."""
    seed = read(ARCHIVES / "dewmark/cloudbell-seed.json")

    def pressure(blocks, frame):
        early = frame["tick"] < 300
        index = 18 if early else 5
        gap = horizontal_gap(frame, blocks[index], "west")
        other = horizontal_gap(frame, blocks[3], "east") if early else None
        clear = gap > 0 and (not early or other > 0)
        check_rays(frame, clear)
        # At the joined walls Cyan can hit 1 first or tie 1 and 5. Amber hits 5.
        faces = [[v["index"] for v in (frame[d]["centreHit"] or {}).get("faces", [])]
                 for d in ("cyanToAmber", "amberToCyan")]
        cyan, amber = faces
        if clear:
            check(not any(faces), "Cloudbell clear sight")
        elif early:
            check(cyan == amber == [18 if gap <= 0 else 3], "Cloudbell screen gap")
        else:
            check(amber == [5] and cyan in ([1], [1, 5], [5]), "Cloudbell joined walls")
        row = dict(tick=frame["tick"], block=index, side="west", clearanceMm=round(1000 * gap, 4),
                   postClear=gap > 0, clear=clear, blocker=cyan[0] if cyan else None,
                   cyanFaces=cyan, amberFaces=amber)
        if early:
            row.update(otherBlock=3, otherSide="east", otherClearanceMm=round(1000 * other, 4))
        return row

    def measure(case, blocks, trial):
        if case["cyan"] != 6:
            return []
        ticks = [*range(279, 287), *range(1005, 1008)] if case["amber"] == 7 else range(940, 956)
        return [pressure(blocks, trial[t]) for t in ticks]

    return post_trials(pub, openings, replay, contact, parked, "cloudbell-conservatory", seed, measure)


def frostwheel_openings(pub, openings, replay, contact, parked):
    """Compare the east corner and the raised deck at the same ticks in both assignments."""
    seed = read(ARCHIVES / "petal/frostwheel-seed.json")
    assets = pub / "wwwroot/assets"
    world = contact["world"]
    layout = read(assets / "frontlines.json")[world]
    blocks = read(assets / "maps" / f"{world}.json")["blocks"] + layout["cover"]
    surfaces = layout["walkSurfaces"]
    check(surfaces == seed["surfaces"] and replay["deck"] in surfaces, "Frostwheel deck geometry")
    check(all(v == blocks[int(k)] for k, v in seed["blocks"].items()), "Frostwheel wall geometry")

    times = {(7, 2): (341, 342, 381, 382, 435, 436, 510, 511, 535, 536, 604, 605),
             (5, 5): (512, 513, 514), (8, 2): (493, 494, 495)}

    def wall(frame, index):
        other = 27 if index == 29 else 29
        edge = horizontal_edge(frame, blocks[index], index, "east")
        gap = horizontal_gap(frame, blocks[other], "east")
        faces = [[v["index"] for v in (frame[d]["centreHit"] or {}).get("faces", [])]
                 for d in ("cyanToAmber", "amberToCyan")]
        check(not edge["clear"] or (gap > 0 and not any(faces)), "both market walls cleared")
        return dict(**edge, otherBlock=other, otherSide="east", otherClearanceMm=round(1000 * gap, 4),
                    cyanFaces=faces[0], amberFaces=faces[1])

    cases = []
    for sample, frames, frozen in archived_trials(seed, openings, replay, contact, parked):
        case = {k: v for k, v in sample.items() if k != "route"}
        pair = sample["cyan"], sample["amber"]
        for corner, crossing, probe, trial in (("corner", "crossing", "post", frames),
                                               ("heldCorner", "heldCrossing", "heldPost", frozen)):
            corners = [wall(trial[v["tick"]], v["block"]) for v in sample[corner]]
            deck = [surface_edge(trial[v["tick"]], surfaces) for v in sample[crossing]]
            check(corners == sample[corner] and deck == sample[crossing], "Frostwheel signed transitions")
            if pair in times:
                # Each route rounds the market before its own first deck interruption.
                switch = deck[0]["tick"]
                check(switch < deck[1]["tick"], "Frostwheel crossing order")
                case[probe] = [dict(axis="horizontal", **wall(trial[t], corners[0]["block"])) if t < switch
                               else dict(axis="vertical", **surface_edge(trial[t], surfaces)) for t in times[pair]]
        cases.append(case)
    return cases


def spindle_openings(pub, openings, replay, contact, parked):
    """Check both assignments through the relay corners and the short interruption."""
    seed = read(ARCHIVES / "spokeline/spindle-seed.json")
    probes = {
        (1, 6): [(range(345, 351), 6, "east"), (range(557, 570), 84, "west")],
        (6, 3): [(range(546, 553), 84, "east")],
        (5, 5): [(range(94, 101), 5, "east"), (range(368, 374), 84, "west"), (range(395, 401), 84, "east")],
    }

    def measure(case, blocks, trial):
        checks = probes.get((case["cyan"], case["amber"]), ())
        return [dict(axis="horizontal", **horizontal_edge(trial[tick], blocks[index], index, side))
                for ticks, index, side in checks for tick in ticks]

    return post_trials(pub, openings, replay, contact, parked, contact["world"], seed, measure)


def certify(pub, folder, phase, label, world):
    title, archive_name, amber_focus, cases = WORLDS[world]
    prefix = phase + "-" + world
    openings = read(folder / (prefix + "-openings.json"))
    visits = read(folder / (prefix + "-returns.json"))
    contact = read(folder / (prefix + "-contact.json"))
    parked = read(folder / (prefix + "-parked.json"))
    replay = json.loads(gzip.decompress((folder / (prefix + "-tracks.json.gz")).read_bytes()))
    server = hashlib.sha256((pub / "PrismYard.Server.dll").read_bytes()).hexdigest()
    revision = visits["revision"]
    packets = [openings, contact, parked, replay]
    if world == "frostwheel":
        seats = read(folder / (prefix + "-seats.json"))
        check(seats["serverSha256"] == server and seats["world"] == visits["world"], "Frostwheel seats")
        packets.append(seats)
        visits.update({k: seats[k] for k in ("protections", "doorReturns", "eastLane")})
    for packet in packets:
        check((packet["release"], packet["mapRevision"], packet["tickRate"]) == (label, revision, 60),
              "mixed publication or clock")
    check(all(x["serverSha256"] == server for x in (openings, visits, replay)), "server assembly")
    archive = next(v for v in read(ARCHIVES / archive_name)["candidate"]["sectors"] if v["name"] == title)
    check(all(openings["race"][key] == archive[key] for key in ("name", "summary", "legs", "sides")),
          "standing historical openings")
    tracks = replay["tracks"]
    check(len(tracks) == 32, "32 full movement tracks")
    details = visits["district"] if world == "rime" else visits
    check(len(visits["trips"]) == 4 and len(details["bots"]) == 2, "circuits or patrols")
    if world == "rime":
        check(len(details["circuits"]) == 4 and len(details["seats"]) == 32, "district circuits and seats")
        check(len(visits["handRelease"]) == 4 and all(
            not v["wallContacts"] for v in visits["handRelease"]
        ), "hand release")
        check(all(len(v["doors"]) == 7 and not v["sightings"] and not v["hits"]
                  for v in details["seats"]), "screened starts and door returns")
        check(all(len(v["legs"]) == 38 for v in details["bots"]), "bank patrols")
        sections = ("trips", "handRelease", "district")
    elif world == "switchyard":
        check(len(visits["rails"]) == 68 and len(visits["safetyPanels"]) == 2, "rail protection")
        check(not visits["races"]["visibleStarts"] and all(
            leg["spawnContacts"] == 0 for leg in visits["races"]["legs"]
        ), "screened rail starts")
        sections = ("rails", "safetyPanels", "trips", "bots")
    else:
        check(len(visits["doorReturns"]) == 32, "door returns")
        protections = visits["protections"]
        check(len(protections) == 2, "standing and crouched starts")
        if world == "ink":
            check(all(len(v["doors"]) == 10 for v in visits["doorReturns"]), "Ink door returns")
            check(all(len(v["turns"]) == 31 for v in details["bots"]), "Ink patrols")
            check(all(len(v["directed"]) == 128 and not any(d["visible"] or d["pulse"] for d in v["directed"])
                      for v in protections), "screened Ink starts")
            check(all(len(v["routes"]) == len(v["crossings"]) == 4 and len(v["visits"]) == 7
                      for v in visits["trips"]), "Ink circuits")
        elif world == "kiln":
            check(all(len(v["doors"]) == 5 for v in visits["doorReturns"]), "Kiln door returns")
            check(all(len(v["turns"]) == 41 for v in details["bots"]), "Kiln patrols")
            check(all(len(v["directed"]) == 128 and v["directPairs"] == v["pulsePairs"] == 0
                      for v in protections), "screened Kiln starts")
        else:
            check(all(not any(m["lines"] + m["pulses"]) for v in protections for m in v["matrices"]),
                  "screened starts")
        sections = ("doorReturns", "trips", "protections", "bots")
    if world == "spindle":
        check(all(len(d["doors"]) == 7 for d in visits["doorReturns"]), "Spindle door returns")
        check(all(len(t["routes"]) == 34 and len(t["crossings"]) == 10 and len(t["rooms"]) == 6
                  and len(t["visits"]) == 5 and len(t["sight"]) == 10 and len(t["horizon"]) == 3
                  and len(t["views"]) == 4 for t in visits["trips"]), "Spindle return circuits")
        check(all(len(v["turns"]) == 35 for v in visits["bots"]), "Spindle patrols")
    if world == "frostwheel":
        check(all(len(t["routes"]) == 28 and len(t["crossings"]) == 4 and len(t["rooms"]) == 5
                  and len(t["sight"]) == 2 and len(t["visits"]) == 5 and len(t["views"]) == 4
                  for t in visits["trips"]), "Frostwheel circuits")
        check(all(len(bot["turns"]) == 11 for bot in visits["bots"]), "Frostwheel patrols")
        check(all(len(d["doors"]) == 8 and len(d["shelterReturns"]) == 3
                  for d in visits["doorReturns"]), "Frostwheel door and aid returns")
        check(len(visits["eastLane"]) == 4 and all(
            abs(v[tag]["x"] - 17.475) <= .003 and abs(v[tag]["z"] - z) <= .003
            for v in visits["eastLane"] for tag, z in (("start", -8), ("end", -18), ("back", -8))
        ), "Frostwheel east lane")
        sections += ("eastLane",)
    if world == "cinder":
        check(all(len(d["doors"]) == 4 for d in visits["doorReturns"]), "Cinder door returns")
        check(all(len(v["turns"]) == 17 for v in visits["bots"]), "Cinder patrols")
        check(all(len(t["routes"]) == 32 and len(t["crossings"]) == 6 and len(t["rooms"]) == 4
                  and len(t["sight"]) == 10 and len(t["views"]) == 4 for t in visits["trips"]),
              "Cinder circuits, crossings and sight")
    if world in ("saffron", "reedline", "salt", "opal", "rain", "cloudbell"):
        doors, routes, crossings, rooms, turns = {
            "saffron": (4, 22, 8, 4, 41), "reedline": (9, 42, 6, 5, 53), "salt": (5, 26, 6, 3, 49),
            "opal": (6, 28, 6, 3, 45), "rain": (5, 28, 6, 3, 39), "cloudbell": (4, 32, 6, 3, 41)
        }[world]
        check(all(len(d["doors"]) == doors and len(d["shelterReturns"]) == 3
                  for d in visits["doorReturns"]), title + " doors and shelters")
        check(all(len(t["routes"]) == routes and len(t["crossings"]) == crossings and len(t["rooms"]) == rooms
                  for t in visits["trips"]), title + " routes and crossings")
        check(all(len(v["turns"]) == turns for v in visits["bots"]), title + " patrols")
        if world not in ("rain", "cloudbell"):
            check(len(visits["views"]) == 4, title + " view checks")
        if world == "opal":
            check(len(visits["lanes"]) == len(visits["crossings"]) == 8
                  and all(len(c["legs"]) == 2 for c in visits["crossings"]), "Opal return and cabinet legs")
            check(len(visits["vanApproaches"]) == 2 and all(
                len(v["stops"]) == 2 and len(v["cameraSight"]) == 12 for v in visits["views"]
            ), "Opal van and viewpoints")
            check(all(len(t["sight"]) == 58 and len(t["zoneMarks"]) == 10 for t in visits["trips"]),
                  "Opal route sight and marks")
            sections += ("lanes", "crossings", "vanApproaches")
        elif world == "cloudbell":
            check(all(len(t["sight"]) == 34 and len(t["views"]) == 5
                      and len(t["detailSight"]) == 4 and len(t["fernBends"]) == 2 for t in visits["trips"]),
                  "Cloudbell pressure and fern approaches")
        elif world == "rain":
            check(all(len(t["sight"]) == 44 and len(t["views"]) == 5
                      and len(t["gaugeSight"]) == len(t["traySight"]) == 2 for t in visits["trips"]),
                  "Rain gauge and tray approaches")
        elif world == "salt":
            check(all(len(t["closedShoulders"]) == 7 and len(t["sight"]) == 52 for t in visits["trips"]),
                  "Salt shoulders and sight")
            check(all(len(v["views"]) == 4 and len(v["targetSight"]) == 6 for v in visits["views"]),
                  "Salt view returns")
        else:
            check(len(visits["contacts"]) == 4, title + " contact checks")
            sections += ("contacts",)
        if world not in ("rain", "cloudbell"):
            sections += ("views",)
    if world in ARCHIVED_WORLDS:
        if world == "saffron":
            single = read(folder / (prefix + "-single.json"))
            check(all(single[k] == contact[k] for k in ("release", "world", "mapRevision", "tickRate")),
                  "mixed Saffron single-tick recording")
            cases_by_mark = saffron_openings(pub, openings, replay, contact, parked, single)
        else:
            inspect = {"ink": ink_openings, "kiln": kiln_openings, "reedline": reedline_openings,
                       "cinder": cinder_openings, "salt": salt_openings, "opal": opal_openings,
                       "rain": rain_openings, "cloudbell": cloudbell_openings, "frostwheel": frostwheel_openings,
                       "spindle": spindle_openings}[world]
            cases_by_mark = inspect(pub, openings, replay, contact, parked)
        focus, stopped = contact["assignments"], parked["assignments"]
    else:
        if world == "parallax":
            stopped = {"B": parked["samples"]}
        else:
            stopped = {a["cyanMark"]: a["samples"] for a in parked["assignments"]}
            check(set(stopped) == {"A", "B"}, "both held marks")
        check(len(contact["assignments"]) == 2, "both focus assignments")
        focus = {a["cyanMark"]: a["samples"] for a in contact["assignments"]}
        check(set(focus) == {"A", "B"}, "focus marks")
    delays = []
    effects = []
    keys = set()
    examples = []
    for row in openings["contacts"]:
        cyan, amber = row["cyan"], row["amber"]
        mark = row["cyanMark"]
        other = "B" if mark == "A" else "A"
        check(row["amberMark"] == other, "opposing marks")
        keys.add((cyan, amber, mark))
        matrix = next(leg for leg in archive["legs"] if leg["cyanMark"] == mark)
        first = row["first"]
        check(first == matrix["contactTicksByStartingSeat"][cyan - 1][amber - 1], "signed sight")
        for side, n, letter in ((0, cyan, mark), (1, amber, other)):
            seat = archive["sides"][side]["seats"][n - 1]
            check(row[("cyan", "amber")[side] + "DeckTick"] == seat["mark" + letter + "DeckTicks"],
                  "signed entry")
        leader, finish = sorted((row["cyanDeckTick"], row["amberDeckTick"]))
        check(row["throughTick"] == finish, "stop at second arrival")
        for key in ("c" + str(cyan) + "-" + mark, "a" + str(amber) + "-" + other):
            check(len(tracks[key]) > finish, "post-entry sample missing")
        for trial in (row, row["stopped"]):
            entries = trial["cyanToAmber"]
            check(entries and entries[0][0] == trial["first"] and entries == trial["amberToCyan"],
                  "reciprocal window")
            last = -2
            for lo, hi in entries:
                check(last + 1 < lo <= hi <= finish, "window endpoint")
                last = hi
        if world not in ARCHIVED_WORLDS and (cyan, amber) == (7, amber_focus):
            check_frames(focus[mark], row, tracks, False)
            if mark in stopped:
                check_frames(stopped[mark], row, tracks, True)
        delta = first - leader
        shift = row["stopped"]["first"] - first
        delays.append(delta)
        effects.append(shift)
        if (cyan, amber) in cases:
            examples.append(dict(cyan=cyan, amber=amber, cyanMark=mark, firstEntry=leader,
                                 firstSight=first, stoppedSight=first + shift, delayTicks=delta))
    check(len(keys) == len(delays) == 128, "128 unique pairings")
    expected = {"parallax": (60, 469), "switchyard": (36, 404), "rime": (26, 134), "kiln": (13, 218),
                "ink": (10, 146), "saffron": (0, 0), "reedline": (0, 0), "cinder": (0, 0), "salt": (0, 0), "opal": (0, 0),
                "rain": (0, 0), "cloudbell": (4, 65), "frostwheel": (0, 0), "spindle": (0, 0)}[world]
    check((sum(t > 0 for t in delays), max(0, max(delays))) == expected, "late sight distribution")
    fingerprints = dict(positions=digest(tracks), openings=digest(openings["contacts"]),
                        focus=digest(focus), stopped=digest(stopped if world != "parallax" else stopped["B"]),
                        visits=digest({k: visits[k] for k in sections}))
    legs = "legs" if world == "rime" else "turns"
    result = dict(release=label, mapRevision=revision, serverSha256=server, tickRate=60,
                  paths=len(tracks), samples=sum(map(len, tracks.values())),
                  arrivalFirsts=archive["summary"], beforeEntry=sum(t < 0 for t in delays),
                  atEntry=delays.count(0), afterEntry=sum(t > 0 for t in delays),
                  stoppedDelayTicks=dict(sorted(collections.Counter(effects).items())),
                  examples=examples, patrolLegs={v["team"]: len(v[legs]) for v in details["bots"]},
                  fingerprints=fingerprints)
    if world in ARCHIVED_WORLDS:
        result["windowEdges"] = cases_by_mark
        result["splitWindows"] = sum(len(v["cyanToAmber"]) > 1 for v in openings["contacts"])
        result["oneTickOpenings"] = sum(v["cyanToAmber"][0][1] == v["first"] for v in openings["contacts"])
        windows = {"kiln": (32, 3), "ink": (72, 0), "saffron": (100, 2), "reedline": (103, 4),
                   "cinder": (95, 4), "salt": (109, 6), "opal": (64, 2), "rain": (86, 2), "cloudbell": (42, 0),
                   "frostwheel": (109, 0), "spindle": (106, 0)}[world]
        check((result["splitWindows"], result["oneTickOpenings"]) == windows, "split window distribution")
        if world == "spindle":
            rows = {(x["cyan"], x["amber"], x["cyanMark"]): x for x in openings["contacts"]}
            check(all(rows[c, a, "A"]["first"] == rows[c, a, "B"]["first"]
                      for c in range(1, 9) for a in range(1, 9)), "Spindle mark swap")
            counts = collections.Counter(len(r["cyanToAmber"]) for r in rows.values())
            check(counts == {1: 22, 2: 104, 3: 2}, "Spindle opening counts")
            check(all(rows[5, 7, mark]["cyanToAmber"] == [[303, 460], [473, 498], [642, 900]]
                      for mark in "AB"), "Spindle third window")
            result["windowCounts"] = dict(sorted(counts.items()))
        if world == "saffron":
            fingerprints["single"] = digest(single["assignments"])
        if world in ("saffron", "reedline", "cinder", "salt", "opal", "rain", "cloudbell", "frostwheel", "spindle"):
            result["oneTickWindows"] = [
                dict(cyan=v["cyan"], amber=v["amber"], cyanMark=v["cyanMark"], tick=lo)
                for v in openings["contacts"] for lo, hi in v["cyanToAmber"] if lo == hi
            ]
            result["changedWhenHeld"] = [
                dict(cyan=v["cyan"], amber=v["amber"], cyanMark=v["cyanMark"],
                     windows=v["cyanToAmber"], heldWindows=v["stopped"]["cyanToAmber"])
                for v in openings["contacts"] if v["cyanToAmber"] != v["stopped"]["cyanToAmber"]
            ]
            expected_counts = {"saffron": (8, 5), "reedline": (4, 7), "cinder": (6, 0), "salt": (6, 4),
                               "opal": (6, 0), "rain": (3, 0), "cloudbell": (0, 4), "frostwheel": (0, 0),
                               "spindle": (0, 0)}[world]
            check((len(result["oneTickWindows"]), len(result["changedWhenHeld"])) == expected_counts,
                  title + " held and single tick windows")
            if world == "cloudbell":
                check(collections.Counter(effects) == {0: 124, 1: 2, 4: 1, 13: 1}
                      and sorted(x for x in delays if x >= 0) == [3, 3, 56, 65], "Cloudbell delayed openings")
            else:
                check(not any(effects) and max(delays) < 0, title + " timing controls")
    elif world == "rime":
        probe = read(folder / (prefix + "-channel.json"))
        check(all(openings[k] == probe[k] for k in ("release", "mapRevision", "tickRate", "serverSha256")),
              "channel publication")
        result["channelProbe"] = dict(moving=channel_effects(openings, probe, False),
                                      held=channel_effects(openings, probe, True))
        fingerprints["channel"] = digest(probe["contacts"])
        result["windowEdges"] = rime_edges(focus, stopped)
        check(collections.Counter(effects) == {0: 106, 1: 16, 2: 2, 3: 4}, "held arrival distribution")
    elif world == "switchyard":
        cover = read(pub / "wwwroot/assets/frontlines.json")["depot"]["cover"]
        result["windowEdges"] = switchyard_edges(focus["B"], cover)
        check(max(effects) == 394 and effects.count(0) == 106, "held arrival distribution")
    (folder / (prefix + ".json")).write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    if phase == "after":
        before = read(folder / ("before-" + world + ".json"))
        check(before["fingerprints"] == fingerprints, "changed native traces, exposure, rays or routes")
        report = dict(publications=[{k: r[k] for k in ("release", "mapRevision", "serverSha256")}
                                    for r in (before, result)],
                      **{k: v for k, v in result.items() if k not in ("release", "mapRevision", "serverSha256")})
        (folder / "comparison.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print("PASS", label, result["samples"], "samples, 128 assignments, four circuits")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("before", "after"))
    parser.add_argument("publication", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("name")
    parser.add_argument("--world", choices=WORLDS, default="parallax")
    parser.add_argument("--seal-existing", action="store_true")
    args = parser.parse_args()
    pub, out = args.publication.resolve(), args.output.resolve()
    folder = out / "sealed"
    folder.mkdir(exist_ok=True, parents=True)
    if not args.seal_existing:
        binary = out / ("bin-" + args.phase)
        subprocess.run(["dotnet", "build", str(HERE / "Parallax.csproj"), "-c", "Release",
                        "--artifacts-path", str(out / ("compiler-" + args.phase)), "-o", str(binary),
                        f"-p:GameDir={pub}", "-v:q"], check=True)
        subprocess.run(["dotnet", str(binary / "BotNavigationChecks.dll"), str(pub),
                        str(folder / args.phase), args.name, args.world], check=True)
    certify(pub, folder, args.phase, args.name, args.world)


if __name__ == "__main__":
    main()
