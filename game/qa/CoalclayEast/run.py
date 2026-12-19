"""Physically replay both entrances, certify the historical control, and compare releases."""

import argparse
from collections import Counter
import gzip
import hashlib
from itertools import groupby
import json
from pathlib import Path
from statistics import median
import subprocess


HERE = Path(__file__).resolve().parent
ARCHIVE = HERE.parents[1] / "verification/arda-worlds/kilnthread"


def read(path):
    if path.suffix == ".gz":
        with gzip.open(path, "rt", encoding="utf-8") as f:
            return json.load(f)
    return json.loads(path.read_bytes())


def check(works, why):
    if not works:
        raise ValueError(why)


def write(path, obj):
    path.write_text(json.dumps(obj, indent=2, allow_nan=False) + "\n", encoding="utf-8", newline="\n")


def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def distribution(values):
    return {"min": min(values), "median": median(values), "max": max(values)}


def outcomes(values):
    return dict(Counter("earlier" if delta < 0 else "later" if delta > 0 else "same" for delta in values))


def certify(files, prefix, publication):
    data = read(files / f"{prefix}-east.json")
    tracks = read(files / f"{prefix}-east-tracks.json.gz")
    current = read(files / f"{prefix}-east-returns.json")
    archive = read(ARCHIVE / "after-arrival-tracks.json.gz")
    signed_races = read(ARCHIVE / "after-arrivals.json")["officialRace"]
    physical = read(ARCHIVE / "after-arrival-returns.json")
    check(data["serverSha256"] == hashlib.sha256((publication / "PrismYard.Server.dll").read_bytes()).hexdigest(), "assembly")
    check(current["revision"] == data["mapRevision"] == tracks["mapRevision"], "map revision")
    for k in ("summary", "legs", "sides"):
        check(signed_races[k] == data["signedRaces"][k], f"signed race mismatch: {k}")
    sections = ("spawns", "edgeVisits", "trips", "workshopReturns", "seats", "bots")
    for k in sections:
        check(current[k] == physical[k], f"signed physical mismatch: {k}")
    old = {w["name"]: w for w in archive["paths"]}
    paths = {(w["id"], w["mode"]): w for w in data["paths"]}
    check(len(paths) == 64 and len(data["exposure"]) == 512, "incomplete fixture")
    total_samples = 0
    archived_samples = 0
    for w in tracks["paths"]:
        rows = w["samples"]
        total_samples += len(rows)
        key = w["id"]
        sequence = [surface for surface, _ in groupby(row[4] for row in rows)]
        expected_surfaces = (["ground", "west-ramp", "deck"] if w["mode"] == "auto" else
                             ["ground", "east-ramp", "deck", "east-ramp", "ground"])
        check(sequence == expected_surfaces, f"surface sequence {key}/{w['mode']}")
        expected_x = data["deck"]["x"] + (.25 if w["mark"] == "B" else -.25) * data["deck"]["width"]
        mark_row = rows[w["markTick"]]
        check((mark_row[1] - expected_x)**2 + (mark_row[3] - data["deck"]["z"])**2 < .002**2
              and abs(mark_row[2] - data["deck"]["startY"]) < 1e-7, f"physical mark {key}")
        if w["mode"] == "auto":
            signed = old[key]
            check(w["deckTick"] == signed["arrivalTick"], f"deck time {key}")
            for row, expected in zip(rows[:w["deckTick"]+1], signed["samples"], strict=True):
                check(row[:4] == expected[:4] and row[4] == expected[7], f"physical track {key}")
                archived_samples += 1
        else:
            check(abs(rows[-1][1] - 22.8) < .002 and abs(rows[-1][3] + 23) < .002 and rows[-1][2] == 0,
                  f"east ground return {key}")
        for pos, row in enumerate(rows):
            check(row[0] == pos and not row[-1], f"wall/clock {key}")
    compared = []
    by_route = {}
    exposure = {(r["id"], r["opponent"], r["mode"]): r for r in data["exposure"]}
    exposure_deltas = []
    for key in old:
        a, e = paths[key, "auto"], paths[key, "east"]
        score = e["plan"]["east"]["total"] - e["plan"]["west"]["total"]
        delta = e["deckTick"] - a["deckTick"]
        compared.append(dict(id=key, rampTicks=e["rampTick"]-a["rampTick"], deckTicks=delta,
                             markTicks=e["markTick"]-a["markTick"], scoreDelta=score))
        for mode in ("auto", "east"):
            windows = [r for (name, _, m), r in exposure.items() if (name, m) == (key, mode)]
            check(len(windows) == 8, "opposing assignments")
            by_route.setdefault(key, {})[mode] = dict(
                visibleOpponents=sum(r["first"] is not None for r in windows),
                firstOfEightTick=min((r["first"] for r in windows if r["first"] is not None), default=None),
                medianFirstContactTick=median(r["first"] for r in windows if r["first"] is not None),
                summedExposureTicks=sum(r["eitherTicks"] for r in windows))
    for (key, opponent, mode), east in exposure.items():
        if mode != "east":
            continue
        auto = exposure[key, opponent, "auto"]
        check(auto["first"] is not None and east["first"] is not None, "unseen encounter")
        exposure_deltas.append(east["first"] - auto["first"])
        # The official race uses the first contact in either direction. It continues
        # through both arrivals; every contact here happens before the subject's own entry.
        colour, other = key[0], opponent
        cyan, amber = (key, other) if colour == "c" else (other, key)
        matrix = next(v for v in signed_races["legs"] if v["cyanMark"] == cyan[-1])
        check(auto["first"] == matrix["contactTicksByStartingSeat"][int(cyan[1])-1][int(amber[1])-1],
              "archived contact mismatch")
    modes = {}
    for mode in ("auto", "east"):
        routes = [w for w in data["paths"] if w["mode"] == mode]
        views = [v for v in data["exposure"] if v["mode"] == mode]
        modes[mode] = {k: distribution([w[k] for w in routes]) for k in ("rampTick", "deckTick", "markTick")}
        modes[mode].update(
            medianFirstContactTick=median(v["first"] for v in views),
            medianEitherVisibleTicks=median(v["eitherTicks"] for v in views),
            viewCount=len(views),
            stages={stage: {k:distribution([w[stage][k] for w in routes]) for k in (
                "ticks","metres","walls","turns15","stoppedTicks","slowTicks")}
                    for stage in ("approach","ascent","deckToMark")})
        if mode == "east":
            modes[mode]["descentByMark"] = {mark: {
                "markToFirstGroundTicks":distribution([w["groundReturnTick"]-w["markTick"] for w in routes if w["mark"]==mark]),
                "markToFootTicks":distribution([w["returnedFootTick"]-w["markTick"] for w in routes if w["mark"]==mark]),
                "markToFootMetres":distribution([w["descent"]["metres"] for w in routes if w["mark"]==mark])}
                for mark in ("A","B")}
    equal = [r["id"] for r in compared if r["scoreDelta"] == 0]
    summary = dict(release=data["release"], mapRevision=data["mapRevision"], serverSha256=data["serverSha256"],
                   geometrySha256=data["geometrySha256"], tickRate=60, routes=compared,
                   automaticScoreEqualsWest=32, lowerCostWest=32-len(equal), tiedCostSeats=equal,
                   tieOrderCount={k: len(paths[k,"auto"]["plan"]["tieOrders"]["east"]) for k in equal},
                   chartFrames=total_samples, archivedCoordinatesAndSurfaces=archived_samples,
                   modes=modes, eastMinusAutoDeck=distribution([r["deckTicks"] for r in compared]),
                   eastEntryOutcomes=outcomes(r["deckTicks"] for r in compared),
                   eastMinusAutoMark=distribution([r["markTicks"] for r in compared]),
                   eastMarkOutcomes=outcomes(r["markTicks"] for r in compared),
                   eastMinusAutoContact=distribution(exposure_deltas), eastContactOutcomes=outcomes(exposure_deltas),
                   exposureByRoute=by_route, archivedRaces=128, verifiedAutomaticExposureRows=256,
                   signedPhysical={k:len(current[k]) for k in sections}, patrolLegs={b["team"]:len(b["legs"]) for b in current["bots"]},
                   equalityHashes={"nativeWalks":digest(tracks["paths"]), "timingsAndPlanner":digest(data["paths"]),
                                   "exposure":digest(data["exposure"]), "returns":digest({k:current[k] for k in sections})})
    write(files / f"{prefix}-east-summary.json",summary)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("edition", choices=("before","after"))
    parser.add_argument("publication", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("name")
    parser.add_argument("--seal-existing", action="store_true")
    args = parser.parse_args()
    pub, out = args.publication.resolve(), args.output.resolve()
    phase = args.edition
    sealed = out / "sealed"
    sealed.mkdir(exist_ok=True, parents=True)
    if not args.seal_existing:
        binary = out / f"bin-{phase}"
        subprocess.run(["dotnet","build",str(HERE/"East.csproj"),"-c","Release","--artifacts-path",
                        str(out / f"compiler-{phase}"),"-o",str(binary),f"-p:GameDir={pub}","-v:q"],check=True)
        subprocess.run(["dotnet",str(binary/"BotNavigationChecks.dll"),str(pub),str(sealed/phase),args.name],check=True)
    result = certify(sealed,phase,pub)
    check(result["release"] == args.name, "edition")
    if phase == "after":
        before = read(sealed/"before-east-summary.json")
        check(before["equalityHashes"] == result["equalityHashes"], "published behavior differs")
        write(sealed/"comparison.json", {**{k:result[k] for k in ("archivedRaces","modes","eastEntryOutcomes","eastMarkOutcomes","eastMinusAutoMark",
              "eastContactOutcomes","eastMinusAutoContact","eastMinusAutoDeck","tiedCostSeats","tieOrderCount","chartFrames",
              "archivedCoordinatesAndSurfaces","signedPhysical","patrolLegs","equalityHashes")},
              "publications":[{k:r[k] for k in ("release","mapRevision","serverSha256","geometrySha256")} for r in (before,result)]})
    print("PASS",args.name, result["chartFrames"],"recorded frames,",result["archivedCoordinatesAndSurfaces"],"archived positions")


if __name__ == "__main__":
    main()
