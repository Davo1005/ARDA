"""Isolate the carried item on two tiny Spindle Quay silhouettes.

Run fender_visibility.py first and provide its working directory, including sealed/.
Only an in-memory QA response is modified. Published assets remain unchanged.
"""
import argparse
import hashlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from playwright.sync_api import sync_playwright

from fender_visibility import (OPEN, SAMPLE, SURVEY, VIEWS, load, local_views, measure,
                               probe_path, race_views, write)

COVER = "channel/south/CS/back/49"
EDGE = "c1-a6-ab/a6/travel/566"


def observe(url, work, edition):
    """Keep all avatar transforms, attachment vertices and vest faces in place."""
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
        assert revision == load(work / "sealed/fender-sight.json")["builds"][edition]["revision"]
        local, labels = local_views(page, equipment)
        moving_views, motion = race_views(page, moving, parked, False, SURVEY)
        assert not labels[COVER]["pulse"] and motion[EDGE]["pulse"]
        queries = {COVER: local[COVER], EDGE: moving_views[EDGE]}
        results = {}
        for mode, (width, height, smooth) in VIEWS.items():
            page.set_viewport_size(dict(width=width, height=height))
            page.evaluate(probe_path().read_text("utf-8-sig"), dict(width=width, height=height, smooth=smooth))
            page.evaluate("src=>{window.readBody=(0,eval)(src)}", SAMPLE)
            rows = measure(page, queries)
            results[mode] = {}
            for k, family in ((COVER, "equipment"), (EDGE, "contact")):
                normal = load(work / edition / mode / f"{family}.json")
                assert normal["revision"] == revision
                x, y = normal["rows"][k], rows[k]
                if k == COVER:
                    assert x["body"] == ({"640-off": 30, "360-off": 12, "360-on": 20}[mode]
                                         if edition == "before" else 0)
                    assert not y["body"] and not y["onBody"]
                else:
                    assert x["body"] == y["body"] == (2 if mode == "640-off" else 0)
                    assert x["bodyHash"] == y["bodyHash"]
                results[mode][k] = dict(withProp=x["body"], withoutProp=y["body"],
                                        withHash=x["bodyHash"], withoutHash=y["bodyHash"])
        return dict(revision=revision, sourceSha256=sources.pop(), modes=results)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before_url")
    parser.add_argument("after_url")
    parser.add_argument("work", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with ThreadPoolExecutor(2) as pool:
        jobs = {e: pool.submit(observe, getattr(args, e + "_url"), args.work, e) for e in ("before", "after")}
        result = {e: job.result() for e, job in jobs.items()}
    assert result["before"]["sourceSha256"] == result["after"]["sourceSha256"]
    write(args.output, dict(**result, pulse={COVER: False, EDGE: True},
                            method="Compare the original Fender QA readings to a replay suppressing only the "
                                   "held item's faces in loadout-model.js. Keep all vertices, vest, posture and "
                                   "animation. Hash the visible body pixel indices and alpha, excluding shadows."))
    print("Both poses verified in all three modes.", args.output)


if __name__ == "__main__":
    main()
