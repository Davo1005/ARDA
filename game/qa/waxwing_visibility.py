"""Check both courier routes at the locker, post and dispatch van in Coil Market.

Run ParallaxArrivals --world coil first on both publications. These are combat
poses. Story actions in Explore are deliberately outside this control.
"""
import argparse
import hashlib
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

from wildleaf_visibility import OPEN, VIEWS, Survey, archived, load, run_build, seal as seal_survey, write


def sample_ticks(assignment, name, first):
    final = len(assignment["samples"]) - 1
    held = {*range(first - 3, min(first + 13, final + 1)), final - 1, final}
    if name.startswith("c2-a2-"):
        for start, end in ((32, 42), (114, 125), (230, 264), (298, 308), (334, 345), (367, 376)):
            held.update(range(start, end + 1))
    moving = set(held)
    for direction in ("cyanWindows", "amberWindows"):
        for start, end in assignment[direction]:
            for edge in (start, end + 1):
                if edge <= final:
                    moving.update(range(max(0, edge - 2), min(final + 1, edge + 3)))
    return sorted(moving), sorted(held)


def photograph(label):
    if not label["assignment"].startswith("c2-a2-"):
        return False
    tick, view = label["tick"], label["site"]
    if tick in (36, 37, 119, 120, 235, 236):
        return view == "aim"
    # At 258 and 340 the held policy changes both pulse decisions.
    # Keep each camera aimed at the target's torso.
    return tick in (258, 340) and view in ("aim", "parked")


def floor_grid(page, revision):
    bounds = [(-9, 9, -23, -12), (-7, 5, -8, 2), (0, 6, 3, 9), (-8, 11, 10, 19)]
    points = [[x, z] for a, b, c, d in bounds
              for x in range(10 * a, 10 * b + 1) for z in range(10 * c, 10 * d + 1)]
    rows = page.evaluate("""points => points.map(([u, v]) => {
        const x = u / 10, z = v / 10;
        return [u, v, view.floorAt(x, z), view.floorAt.heightAt(x, z)];
    })""", points)
    raw = json.dumps(rows, separators=(",", ":"), allow_nan=False).encode()
    return dict(revision=revision, boundsMetres=bounds, positions=len(rows),
                sha256=hashlib.sha256(raw).hexdigest(),
                method="Visit each [xMin, xMax, zMin, zMax] in order. Step x then z in decimetres, "
                       "inclusive. Hash compact JSON rows [x dm, z dm, floorAt, heightAt].")


WAXWING = Survey(
    "tokyo", "coil", "Waxwing", (), sample_ticks, photograph, (3476, 2700, 680),
    "Track all four sides of post 109 in 10 cm bands. Check both faces of the van, lens, locker, "
    "north screen, counter and south post in 25 cm bands. Reverse every walk and test standing and "
    "crouched observers and rivals. Check both cameras of C2/A2 on exchanged marks, moving and holding, "
    "for 32–42, 114–125, 230–264, 298–308, 334–345, 367–376 and the final two ticks. Include five "
    "other pairs in both assignments at the boundaries of their sight windows.",
    floor_grid=floor_grid, changed_holds=2,
)


def courier_checks(work):
    """Distinguish horizontal face matches from blockers at the actual hit height."""
    data = load(work / "after-contact.json")
    parked = load(work / "after-parked.json")
    expected = {
        "ab": [[37, 119], [236, 260], [303, 340], [371, 484]],
        "ba": [[37, 119], [236, 484]],
        "ab-held": [[37, 119], [236, 255], [305, 338], [372, 484]],
        "ba-held": [[37, 119], [236, 256], [304, 338], [372, 484]],
    }
    contacts = {}
    for group, suffix in ((data, ""), (parked, "-held")):
        for assignment in group["assignments"]:
            seq = assignment["samples"]
            if (seq[0]["cyan"]["id"], seq[0]["amber"]["id"]) != ("c2", "a2"):
                continue
            key = (assignment["cyanMark"] + assignment["amberMark"]).lower() + suffix
            openings = expected[key]
            assert assignment["cyanWindows"] == assignment["amberWindows"] == openings
            assert len(seq) == 485
            for seat, direction in (("c2", "cyanToAmber"), ("a2", "amberToCyan")):
                hits = {}
                for t, frame in enumerate(seq):
                    line = frame[direction]
                    clear = any(start <= t <= end for start, end in openings)
                    assert frame["tick"] == t and line["pulseReaches"] == line["torsoSight"] == clear
                    hit = line["centreHit"]
                    if clear:
                        assert hit is None
                        continue
                    faces = [f["index"] for f in hit["faces"]]
                    heights = [f["block"]["h"] for f in hit["faces"]]
                    solid = [i for i, height in zip(faces, heights, strict=True) if height >= hit["y"]]
                    assert solid == ([107] if t < 37 else [109])
                    if seat == "a2" and t == 36:
                        assert faces == [107, 112] and heights == [1.85, .94] and hit["y"] == 1.21
                    else:
                        assert faces == solid
                    if t in (36, 120, 235):
                        hits[t] = dict(faces=faces, heights=heights, blockers=solid,
                                       x=hit["x"], y=hit["y"], z=hit["z"])
                contacts[f"{key}/{seat}"] = hits
    assert len(contacts) == 8
    return dict(windows=expected, impacts=contacts)


# Transform each instance and fan-triangulate just as depot-renderer.js does.
# A torso segment tests static geometry independently of the camera's heading.
TRIANGLES = """rows => {
  const meshes = new Map(view.scene.meshes.map(m => [m.id, m])), triangles = [];
  const sub = (p,q) => [p[0]-q[0], p[1]-q[1], p[2]-q[2]];
  const dot = (p,q) => p[0]*q[0] + p[1]*q[1] + p[2]*q[2];
  const cross = (p,q) => [p[1]*q[2]-p[2]*q[1], p[2]*q[0]-p[0]*q[2], p[0]*q[1]-p[1]*q[0]];
  const ends = rows.flat();
  const lo = [0,1,2].map(i => Math.min(...ends.map(p => p[i])));
  const hi = [0,1,2].map(i => Math.max(...ends.map(p => p[i])));
  for (const {mesh,position,scale,rotationY} of view.scene.instances) {
    const obj = meshes.get(mesh), [X,Y,Z] = position, [sx,sy,sz] = scale;
    const c = Math.cos(rotationY), s = Math.sin(rotationY);
    const vv = obj.vertices.map(([x,y,z]) => [X+c*x*sx+s*z*sz, Y+y*sy, Z-s*x*sx+c*z*sz]);
    for (const [j, face] of obj.faces.entries()) {
      const idx = face.indices;
      if ([0,1,2].some(i => idx.every(k => vv[k][i] < lo[i]) || idx.every(k => vv[k][i] > hi[i])))
        continue;
      const p = vv[idx[0]];
      for (let k=1; k+1<idx.length; k++)
        triangles.push([mesh,j,face.material,p,sub(vv[idx[k]],p),sub(vv[idx[k+1]],p)]);
    }
  }
  return rows.map(([u,v]) => {
    const d = sub(v,u), out = [];
    for (const [mesh,j,mat,p,b,c] of triangles) {
      const h = cross(d,c), det = dot(b,h);
      if (Math.abs(det) < 1e-10) continue;
      const l = sub(u,p), x = dot(l,h)/det;
      if (x < 0 || x > 1) continue;
      const q = cross(l,b), y = dot(d,q)/det;
      if (y < 0 || x+y > 1) continue;
      const t = dot(c,q)/det;
      if (t > 0 && t < 1) out.push([mesh,j,mat,t]);
    }
    return out.sort((x,y) => x[3]-y[3]);
  });
}"""


def courier_rays(work, edition="after"):
    rays, clear = {}, {}
    for name in ("contact", "parked"):
        for a in load(work / f"{edition}-{name}.json")["assignments"]:
            seq = a["samples"]
            if (seq[0]["cyan"]["id"], seq[0]["amber"]["id"]) != ("c2", "a2"):
                continue
            marks = (a["cyanMark"] + a["amberMark"]).lower()
            for s in seq:
                key = f"{marks}/{name}/{s['tick']}"
                rays[key] = [[s[seat][axis] for axis in ("x", "torsoY", "z")] for seat in ("cyan", "amber")]
                clear[key] = s["cyanToAmber"]["torsoSight"]
    return rays, clear


def static_checks(work, urls, report):
    """The paired detector omits player meshes and any action-specific Explore effects."""
    rays, clear = courier_rays(work)
    trials = {}
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        for edition, url in urls.items():
            page = browser.new_page()
            page.goto(url.rstrip("/") + "/health")
            assert page.evaluate(OPEN.replace("gyumri", WAXWING.world)) == report["builds"][edition]["revision"]
            trials[edition] = dict(zip(rays, page.evaluate(TRIANGLES, list(rays.values())), strict=True))
            page.close()
    hits = trials["after"]
    assert len(hits) == 1940 and hits == trials["before"]
    mismatches = [key for key in rays if bool(hits[key]) == clear[key]]
    assert len(mismatches) == 4 and all(k.endswith("/36") and not clear[k] for k in mismatches)
    return dict(segments=len(rays), clear=sum(clear.values()), staticHits=sum(map(bool, hits.values())),
                matchesBetweenBuilds=True, nativeBlockedWithoutTriangle=mismatches,
                intersections=archived(work / "sealed", "courier-rays.json.gz", hits),
                method="For moving and held C2/A2 on each assignment, intersect the native torso segment "
                       "with both sides of every static triangle. Each result lists mesh, face, material, "
                       "and fraction along the segment from Cyan. Only tick 36 misses the model while the "
                       "native locker still blocks. This geometric check excludes actors and Explore actions.")


def seal(work, urls):
    courier = courier_checks(work)
    seal_survey(work, WAXWING)
    path = work / "sealed/waxwing-sight.json"
    report = load(path)
    assert not report["changes"], "Combat readings changed"
    report["staticGeometry"] = static_checks(work, urls, report)
    ticks = [36, 37, 38, 119, 120, 235, 236, *range(255, 262), *range(302, 306),
             *range(338, 342), *range(370, 373)]
    by_mode, exposure = {}, {}
    for mode in VIEWS:
        counts, exposure[mode] = {}, {}
        for name in WAXWING.groups:
            data = load(work / "after" / mode / f"{name}.json")
            rows = data["observations"]
            visible = outside = 0
            for k, label in data["labels"].items():
                if label["pulse"]:
                    if rows[k]["onBody"]:
                        visible += 1
                    else:
                        assert label["site"] == "travel" and rows[k]["unobstructed"] == 0, k
                        outside += 1
            exposure[mode][name] = dict(visible=visible, outsideFrame=outside, hiddenInFrame=0)
            if name == "equipment":
                continue
            for mark in ("ab", "ba"):
                for seat in ("c2", "a2"):
                    for view in (("aim", "native", "travel") if name == "contact" else ("parked",)):
                        key = f"c2-a2-{mark}/{seat}/{view}"
                        counts[key] = [rows[f"{key}/{t}"]["body"] for t in ticks]
        by_mode[mode] = counts
    report.update(courier=courier, ticks=ticks, bodyPixels=by_mode, pulseClearViews=exposure)
    report["methods"][-1] = (
        "No story action is active for this combat control. Require identical complete readings, including "
        "alpha hashes and natural colour. The bodyPixels lists apply to both releases in the listed tick order. "
        "The impact lists retain all horizontal matches. At A2 tick 36, face 112 ends at 0.94 m, below the "
        "1.21 m ray. Only the taller face 107 blocks the shot."
    )
    write(path, report)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("before_url", "after_url"):
        parser.add_argument(name)
    for name in ("before_publication", "after_publication", "contacts", "work"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--stage", choices=("before", "after", "seal", "all"), default="all")
    args = parser.parse_args()
    work = args.work.resolve()
    work.mkdir(parents=True, exist_ok=True)
    for edition in ("before", "after"):
        if args.stage in ("all", edition):
            run_build(getattr(args, edition + "_url"), args.contacts, getattr(args, edition + "_publication"),
                      work, edition, WAXWING)
    if args.stage in ("all", "seal"):
        seal(work, dict(before=args.before_url, after=args.after_url))


if __name__ == "__main__":
    main()
