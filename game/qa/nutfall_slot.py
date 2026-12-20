"""Replay fixed Coil Market angles with temporary trim edits in isolated browser pages."""
import argparse
import gzip
import json
from collections import Counter
from pathlib import Path

from brassline_edges import ARCHIVE, COIL, QA, OPEN, read, sha, sync_playwright, write
from prismline_art import LOAD

ROOT = ARCHIVE / "nutfall" / "checks"
TRIALS = {
    "rim": ("lantern-seal.js", '"lantern",51.998,.45', '"lantern",52.010,.45'),
    "paint": ("lantern-seal.js", "const depth=.0014+d*.00036;", "const depth=.0014+d*(gate?.00009:.00036);"),
    "slats": ("lantern-court.js", "z,b.w+.024,b.h,.037", 'z,b.w+(id==="east-south"?.002:.024),b.h,.037'),
    "lip": ("lantern-court.js", 'counter.x,1.012,counter.z,counter.w+.16',
            'counter.x-.035,1.012,counter.z,counter.w+.09'),
}

# Reuse the same transformed triangle stream, opacity rule and first hit as the actor tests.
GEOMETRY = (QA / "brassline_edges.js").read_text(encoding="utf-8").split("  window.brassline = ", 1)[0]
SCAN = GEOMETRY.replace("async () =>", "async rows =>") + """
  const result = {};
  for(const [key, r] of Object.entries(rows)){
    const mesh = first(sectors, r.source, r.ray, r.along + 2);
    if(mesh && mesh.d < r.entry)result[key] = mesh;
  }
  return result;
}"""


def replay(browser, url, revision, rows, changes):
    page = browser.new_page()
    applied = set()

    def intercept(route):
        response = route.fetch()
        assert response.ok
        text = response.text()
        for tag in changes:
            filename, original, proposed = TRIALS[tag]
            if route.request.url.split("?")[0].endswith("/" + filename):
                assert text.count(original) == 1
                text = text.replace(original, proposed)
                applied.add(tag)
        route.fulfill(response=response, body=text)

    for filename in {TRIALS[t][0] for t in changes}:
        page.route("**/worlds/tokyo/" + filename + "*", intercept)
    page.goto(url.rstrip("/") + "/health")
    page.evaluate(OPEN)
    assert page.evaluate(LOAD, COIL) == revision
    assert applied == set(changes)
    collisions = page.evaluate(SCAN, rows)
    page.close()
    return collisions


def main(url, out):
    control = read(ROOT / "regression.json")["coil"]
    path = ROOT / "coil.json.gz"
    assert sha(path) == control["traceSha256"]
    traces = json.loads(gzip.decompress(path.read_bytes()))["traces"]
    rows = {k: t["native"] for k, t in traces.items() if t["group"] in ("direct", "gapOffset")}
    assert len(rows) == 508 and all(v["recipient"] == v["target"] for v in rows.values())
    reference = {}
    for key, row in rows.items():
        first = traces[key]["full"]["shotMesh"]
        if first and first["d"] < row["entry"]:
            reference[key] = first
    assert len(reference) == 46
    result = dict(revision=control["revision"], archive=control["traceSha256"], trials={})
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        for tag, changes in [("control", []), ("rim", ["rim"]), ("slats", ["slats"]), ("lip", ["lip"]),
                             ("fit", ["rim", "slats", "lip"]), ("combined", list(TRIALS))]:
            hits = replay(browser, url, control["revision"], rows, changes)
            if tag == "control":
                assert hits == reference
            counts = Counter(hit["material"] for hit in hits.values())
            added = sorted(set(hits) - set(reference))
            result["trials"][tag] = dict(changes=changes, beforeEntry=counts, new=added, contacts=hits)
            print(tag, len(hits), counts, "new", len(added), flush=True)
    out.parent.mkdir(exist_ok=True, parents=True)
    write(out, result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    main(args.url, args.output)
