"""Repeat a sector’s Canvas timing sample with and without waiting for image decoding."""
import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright

from frontline_render_check import FRAME, OPEN, write


DECODE = """() => {
    const setArena = view.setArena.bind(view);
    view.setArena = async arena => {
        const Native = window.Image, images = [];
        window.Image = class extends Native {
            constructor(...args) { super(...args); images.push(this); }
        };
        try {
            await setArena(arena);
            await Promise.all(images.filter(i => i.src).map(i => i.decode()));
        } finally {
            window.Image = Native;
        }
    };
}"""


def sample(browser, host, pose, world):
    page = browser.new_page()
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    try:
        page.goto(host.rstrip("/") + "/health")
        options = dict(world=world, pose=pose, software=True, updated=True, profile=True)
        page.evaluate(OPEN)
        first = page.evaluate(FRAME, options)
        page.evaluate(OPEN)
        page.evaluate(DECODE)
        ready = page.evaluate(FRAME, options)
        assert not errors, errors
        assert first["revision"] == ready["revision"], "World changed between timings"
        return dict(revision=first["revision"], times=first["times"], colors=first["colors"],
                    phases=first["phases"], decodedPhases=ready["phases"],
                    decodedTimes=ready["times"], decodedColors=ready["colors"])
    finally:
        page.close()


def compare(before, after, output, channel, world="yerevan"):
    with sync_playwright() as driver, driver.chromium.launch(
        channel=channel, args=["--disable-webgl"]
    ) as browser:
        page = browser.new_page()
        page.goto(before.rstrip("/") + "/health")
        pose = page.evaluate("async key => (await import('/assets/sector-profiles.js')).approaches[key]", world)
        if pose is None:
            raise ValueError(f"Unknown sector {world}")
        page.close()
        trials = []
        for pair in range(4):
            editions = [("before", before), ("after", after)]
            if pair % 2:
                editions.reverse()
            for edition, host in editions:
                row = sample(browser, host, pose, world)
                print(pair + 1, edition, row["times"], row["decodedTimes"], row["decodedColors"], flush=True)
                trials.append(dict(pair=pair + 1, edition=edition, **row))
        for edition in ("before", "after"):
            group = [r for r in trials if r["edition"] == edition]
            assert len({r["revision"] for r in group}) == 1, "World changed during sampling"
        output.parent.mkdir(parents=True, exist_ok=True)
        write(output, dict(world=world, browser=browser.version, pose=pose, trials=trials,
                           method="Four alternating pairs, Canvas at 800 x 450. Times include scheduling and "
                                  "a one-pixel readback. Software draw is part of renderMs. The second view on "
                                  "each page waits for image decoding. "
                                  "Browser caches can be warm. Sampled colour counts are diagnostics."))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before")
    parser.add_argument("after")
    parser.add_argument("output", type=Path)
    parser.add_argument("--channel", default="chrome")
    parser.add_argument("--world", default="yerevan")
    args = parser.parse_args()
    compare(args.before, args.after, args.output, args.channel, args.world)
