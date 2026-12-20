"""Reconstruct the marked Opal views from the signed camera and encounter files."""
import argparse
import json
from pathlib import Path

from prismline_visibility import controls, frozen, open_game, sync_playwright
from wildleaf_visibility import local_views, race_views
from waypost_visibility import WAYPOST


def capture(url, output):
    root = Path("game/verification/arda-worlds")
    ref = json.loads((root / 'prismline/motion/prismline-sight.json').read_bytes())
    edge = ref['canvas']['canvas640/active']['all']['missedWebGLAfter']
    prior = ref['prior']['all']['missedWebGLAfter']
    checks = ["c6-a7-ab/c6/389", "c3-a6-ab/a6/235"]
    assert len(edge) == 1 and len(prior) == 10
    data = controls()
    inputs = frozen('rivetline-sight.json', 'inputs')
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        page, revision = open_game(browser, url)
        assert revision == ref['builds']['after']['revision']
        poses, labels = local_views(page, inputs)
        extra, marks = race_views(page, inputs, {"assignments": inputs["parked"]}, False, WAYPOST)
        poses.update(extra)
        labels.update(marks)
    for k in edge + checks:
        poses[k], labels[k] = data['poses'][k], data['labels'][k]
    keys = edge + prior + checks
    assert all(labels[k]["pulse"] == (k in checks) for k in keys)
    out = dict(revision=revision, poses={k: poses[k] for k in keys},
               labels={k: labels[k] for k in keys}, edge=edge, prior=prior, controls=checks)
    output.write_text(json.dumps(out, indent=2, ensure_ascii=False)+'\n', encoding='utf-8')
    for k in keys:
        print(k, labels[k].get("pulse"), poses[k].get("target"), len(poses[k].get("actors", [])))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    capture(args.url, args.output)
