"""Hide only the carried item on remote actors for Breakline QA.

Run breakline_visibility.py first. Published JavaScript files are never modified.
"""
import argparse
import hashlib
from pathlib import Path

from playwright.sync_api import sync_playwright

from breakline_visibility import (OPEN, SAMPLE, SURVEY, VIEWS, load, local_views, measure, original,
                                  probe_path, race_views, shoulder, view_pair, write)


def risk_walks():
    """The four approach paths most sensitive to the depth of the panels and rim."""
    for face in ("north", "south"):
        for way in ("out", "back"):
            for tick in (38, 88, 93):
                yield f"channel/{face}/CC/{way}/{tick}"
            for tick in ((22, 24, 49, 52) if way == "out" else (24, 27, 49)):
                yield f"channel/{face}/CS/{way}/{tick}"
    for face in ("east", "west"):
        for way in ("out", "back"):
            for tick in ((31, 34, 115, 118) if way == "out" else (28, 31, 115, 118)):
                yield f"receiver/{face}/CC/{way}/{tick}"
    yield "receiver/east/CS/out/27"
    yield "receiver/east/CS/back/63"


PHOTOS = ("receiver/east/CS/out/27", "channel/north/CS/out/22", "channel/south/CS/out/22",
          "receiver/west/CC/back/28")


def capture(url, work, edition):
    equipment, moving, parked = [load(work / f"{edition}-{g}.json") for g in SURVEY.groups]
    sources = set()

    def suppress_prop(route):
        response = route.fetch()
        source = response.text()
        sources.add(hashlib.sha256(response.body()).hexdigest())
        expr = "base.faces.concat(faces)"
        assert source.count(expr) == 1
        route.fulfill(response=response, body=source.replace(expr, "item === prop ? base.faces : " + expr))

    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        page = browser.new_page(viewport={"width": 640, "height": 360})
        page.route("**/loadout-model.js*", suppress_prop)
        page.goto(url.rstrip("/") + "/health")
        revision = page.evaluate(OPEN.replace("gyumri", SURVEY.world))
        assert len(sources) == 1 and revision == equipment["revision"] == moving["mapRevision"]
        walks, labels = local_views(page, equipment)
        inputs = {k: walks[k] for k in risk_walks()}
        assert len(inputs) == 44 and not any(labels[k]["pulse"] for k in inputs)
        families = {k: "equipment" for k in inputs}
        race, contact = race_views(page, moving, parked, False, SURVEY)
        traverse, extra = shoulder(page, work, edition, revision)
        for key, label in contact.items():
            if key.startswith("c1-a6-") and ((label["site"] == "aim" and 560 <= label["tick"] <= 566) or
                                             key.endswith("/a6/travel/566")):
                inputs[key] = race[key]
                families[key] = "contact"
        for key, label in extra.items():
            if key.startswith("c2-a8-") and label["site"] in ("aim", "crouched") and label["tick"] in (
                    399, 423, 448, 540, 541):
                inputs[key] = traverse[key]
                families[key] = "edge"
        assert len(inputs) == 106
        results = {}
        for mode, (width, height, smooth) in VIEWS.items():
            page.set_viewport_size(dict(width=width, height=height))
            page.evaluate(probe_path().read_text("utf-8-sig"), dict(width=width, height=height, smooth=smooth))
            page.evaluate("src=>{window.readBody=(0,eval)(src)}", SAMPLE)
            results[mode] = measure(page, inputs)
            if mode == "640-off":
                for k in PHOTOS:
                    name = k.replace("/", "-") + ".png"
                    original(page, inputs[k]).save(work / edition / mode / name)
        write(work / f"{edition}-no-prop.json", dict(revision=revision, sourceSha256=sources.pop(),
                                                     families=families, modes=results))


def seal(work):
    before, after = [load(work / f"{e}-no-prop.json") for e in ("before", "after")]
    assert before["sourceSha256"] == after["sourceSha256"] and before["families"] == after["families"]
    out = work / "sealed"
    builds = load(out / "breakline-sight.json")["builds"]
    results, photos, lost = {}, [], []
    for edition, data in (("before", before), ("after", after)):
        assert data["revision"] == builds[edition]["revision"]
        results[edition] = {}
        for mode, probes in data["modes"].items():
            normal = {name: load(work / edition / mode / f"{name}.json") for name in set(data["families"].values())}
            records = {}
            for k, measure_direct in probes.items():
                reference = normal[data["families"][k]]
                assert reference["revision"] == data["revision"]
                x = reference["rows"][k]
                records[k] = dict(withProp=x["body"], withoutProp=measure_direct["body"],
                                  withHash=x["bodyHash"], withoutHash=measure_direct["bodyHash"])
                if edition == "after" and before["modes"][mode][k]["onBody"] and not measure_direct["onBody"]:
                    lost.append(dict(mode=mode, key=k, pulse=reference["labels"][k]["pulse"]))
                if k.endswith("/a6/travel/566"):
                    assert x["body"] == measure_direct["body"] == (2 if mode == "640-off" else 0)
            results[edition][mode] = records
    for k in PHOTOS:
        image = view_pair(out, work, "640-off", k, k.replace("/", "-") + ".png",
                          dict(after=after["modes"]["640-off"][k]), True)
        photos.append(image)
    write(out / "prop.json", dict(builds=builds, sourceSha256=before["sourceSha256"], measurements=results,
                                  photos=photos, lostWithoutProp=lost, comparisons=318,
                                  method="Suppress only carried-item faces for both publications. Preserve the "
                                         "vertices, model transform, vest and gait. Repeat four 640 views without "
                                         "the item. A frame can still show body pixels above an obstructed shot."))
    print("318 comparisons without held-item faces. Lost", lost)
    assert not any(item["pulse"] for item in lost)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("before_url")
    p.add_argument("after_url")
    p.add_argument("work", type=Path)
    p.add_argument("--stage", choices=("capture", "seal", "all"), default="all")
    args = p.parse_args()
    if args.stage != "seal":
        for edition in ("before", "after"):
            capture(getattr(args, edition + "_url"), args.work, edition)
    if args.stage != "capture":
        seal(args.work)


if __name__ == "__main__":
    main()
