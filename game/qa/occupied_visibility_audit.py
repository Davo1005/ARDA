"""Check recorded hits against full-room recipient pixels for matching map revisions."""
import argparse
from itertools import groupby
import json
from pathlib import Path


def read(path):
    return json.loads(path.read_bytes())


def spans(ticks):
    # Store consecutive frames once. An isolated frame has equal endpoints.
    for _, group in groupby(enumerate(sorted(ticks)), lambda pair: pair[1] - pair[0]):
        run = [tick for _, tick in group]
        yield [run[0], run[-1]]


def audit(rows):
    events, cases = set(), []
    for key, row in sorted(rows.items()):
        pair, observer, roster, target = key.split("/")
        if roster != "occupied":
            continue
        hits = row["confirmedHits"]
        for tick in hits:
            event = (pair, observer, tick)
            if event in events:
                raise ValueError(f"Two recipients recorded for {event}")
            events.add(event)
        hidden = [tick for tick in hits if row["pixels"][str(tick)] == 0]
        if sorted(hidden) != sorted(row["hiddenWhenHit"]):
            raise ValueError(f"Recipient count mismatch in {key}")
        if hidden:
            cases.append(dict(pair=pair, observer=observer, recipient=target,
                              zeroColour=list(spans(hidden)),
                              zeroAlpha=list(spans(t for t in hidden if not row["alphaPixels"][str(t)]))))
    count = sum(end - start + 1 for case in cases for start, end in case["zeroColour"])
    return events, dict(hits=len(events), zeroColour=count, cases=cases)


def compare(folder, sources=None):
    revisions = {w["key"]: w for w in read(folder / "crossings.json")["sectors"]}
    result = []
    for path in sorted(folder.parent.glob("*/*-sight.json")):
        if sources is not None and path.relative_to(folder.parent).as_posix() not in sources:
            continue
        receipt = read(path)
        if not receipt.get("occupiedVisibility"):
            continue
        world = revisions.get(receipt["world"])
        if not world or world["revision"] != receipt["revisions"]["after"]:
            continue
        # Keep distinct recordings separate even if two share a map revision.
        checks = {}
        events = None
        for mode in ("360-on", "360-off", "800-off"):
            observed, checks[mode] = audit(receipt["occupiedVisibility"][mode])
            if not observed or (events is not None and events != observed):
                raise ValueError(f"Different hit samples at {path} in {mode}")
            events = observed
        result.append(dict(world=world["name"], revision=world["revision"],
                           report=path.relative_to(folder.parent).as_posix(), modes=checks))
    return dict(scope="Recorded full-room first-second hits only. Ranges include both endpoints. "
                      "Each hit is observed on three displays. A roster with a seat removed is excluded.",
                recordings=result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("release", type=Path, help="Evidence directory containing crossings.json")
    parser.add_argument("--check", action="store_true", help="Compare against saved results")
    args = parser.parse_args()
    output = args.release / "occupied-cases.json"
    # Later releases can add matching maps. Recheck only the original recordings.
    saved = read(output) if args.check else None
    sources = {row["report"] for row in saved["recordings"]} if args.check else None
    report = compare(args.release, sources)
    if not report["recordings"]:
        parser.error("No compatible occupied-room recordings")
    if args.check:
        if report != saved:
            parser.error("Recorded visibility differs from the saved results")
    else:
        output.write_bytes((json.dumps(report, ensure_ascii=False, indent=2) + "\n").encode())
    for item in report["recordings"]:
        print(item["world"], {k: (v["zeroColour"], v["hits"]) for k, v in item["modes"].items()})
