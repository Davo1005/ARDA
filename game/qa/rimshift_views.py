"""Photograph a +74 mm retarget in both native releases with matched WebGL frames."""
import argparse
import gzip
import json
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

from wheeltrack_views import OPEN, LOAD, RENDER, GAIT, VALID, camera, measure, save, sha


VIEWS = {
    39: camera(17.49, -6.82, 17.29, -11.0, True),
    60: camera(16.25, -6.06, 17.29, -10.20, True),
    90: camera(15.40, -4.62, 17.27, -9.20, True),
    126: camera(17.24, -3.74, 17.49, -9.06, True),
    145: camera(15.21, -3.41, 17.50, -8.34, True),
}


def frames(browser, url, path, out):
    content = path.read_bytes()
    if path.suffix == ".gz":
        content = gzip.decompress(content)
    case = json.loads(content)
    assert (case["axis"], case["hz"], case["mm"], case["impulse"], case["mode"]) == ("z", 60, 74, 1, "retarget")
    trace = case["trace"]
    page = browser.new_page()
    page.goto(url.rstrip("/") + "/health")
    page.evaluate(OPEN)
    revision = page.evaluate(LOAD.replace("view.art.skyline", "view.art?.skyline"), "montreal")
    for tick, p in enumerate(trace):
        assert tick == p["tick"] and p["isReplayHold"] == (tick > case["finalTick"])
        p["moving"] = tick == 0 or any(trace[tick - 1][k] != p[k] for k in ("x", "z"))
    gait = page.evaluate(GAIT.replace("x,y,z,yaw})", "x,y,z,yaw,moving})").replace("isMoving:true", "isMoving:moving"), trace)
    out.mkdir(exist_ok=True, parents=True)
    shots = {}
    for tick, eye in VIEWS.items():
        assert page.evaluate(VALID, eye), tick
        actor, pose = gait[tick]["actor"], trace[tick]
        assert all(actor[k] == pose[k] for k in ("x", "y", "z", "yaw"))
        q = dict(camera=eye, actors=[actor], active=False, timeMs=gait[tick]["timeMs"])
        frame = page.evaluate(RENDER, dict(q=q, gpu=True))
        support = frame["support"]
        xs, ys = [p % 640 for p in support], [p // 640 for p in support]
        rect = [min(xs), min(ys), max(xs) + 1, max(ys) + 1]
        print(out.name, tick, rect, len(frame["salient"]), flush=True)
        assert len(frame["salient"]) > 450 and 0 < rect[0] < rect[2] < 640
        assert 0 < rect[1] < rect[3] < 360
        rec = dict(actor=actor, contacts=pose["contacts"], cursor=pose["cursor"],
                   held=pose["isReplayHold"], pixels=len(support), strong=len(frame["salient"]),
                   boundsLTRB=rect, background=frame["background"])
        save(out, str(tick), frame["pixels"], rec)
        shots[str(tick)] = rec
    page.close()
    return dict(server=case["server"], mapRevision=revision, traceSha256=sha(content),
                goal=case["goal"], finalTick=case["finalTick"], arrived=trace[-1]["arrived"]), shots


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before")
    parser.add_argument("after")
    parser.add_argument("routes", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    editions, shots, rows = {}, {}, {}
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        for side in ("before", "after"):
            path = args.routes / f"{side}-trace.json.gz"
            if not path.exists():
                path = path.with_suffix("")
            editions[side], shots[side] = frames(browser, getattr(args, side), path, args.out / side)
    a, b = editions["before"], editions["after"]
    assert a["server"] != b["server"] and a["mapRevision"] == b["mapRevision"] and a["goal"] == b["goal"]
    assert not a["arrived"] and b["arrived"] and (a["finalTick"], b["finalTick"]) == (126, 145)
    for tick, eye in VIEWS.items():
        key = str(tick)
        before, after = (shots[name][key] for name in ("before", "after"))
        assert before["background"] == after["background"]
        pictures = []
        for side, record in (("before", before), ("after", after)):
            path = args.out / side / (key + ".webp")
            assert sha(path.read_bytes()) == record["sha256"]
            with Image.open(path) as image:
                pictures.append(image.convert("RGB"))
        r, g, blue = ImageChops.difference(*pictures).split()
        delta = measure(ImageChops.lighter(r, ImageChops.lighter(g, blue)))
        assert delta["strong"] > 500
        rows[key] = dict(tick=tick, camera=eye, difference=delta, before=before, after=after)
    report = dict(hz=60, changeAt=30, editions=editions, rows=rows)
    (args.out / "comparison.json").write_bytes((json.dumps(report, indent=2) + "\n").encode())


if __name__ == "__main__":
    main()
