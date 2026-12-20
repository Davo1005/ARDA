"""Resolve the two Canvas colour changes with an independent screen-space projection."""
import argparse
import json
import math
import subprocess
from pathlib import Path

from brassline_edges import QA, read, write

MODULE = QA.parent / "work/full-game/PrismYard.Server/wwwroot/assets/worlds/tokyo/lantern-seal.js"
POSE = "approach/1/12"


def projection(mesh, camera, x, y, multiple):
    # At this zoom the 640 x 360 software projection has a focal length of
    # 450 px and a 0.95 m crouched eye. Both samples lie outside its 2x focus.
    sine, cosine = math.sin(camera["yaw"]), math.cos(camera["yaw"])

    def project(index):
        u, v, w = mesh["vertices"][index]
        base = 52.010 - .0014
        dx = base + (u - base) * multiple - camera["x"]
        dz = w - camera["z"]
        f = 450 / (dx * sine + dz * cosine)
        return 320 + f * (dx * cosine - dz * sine), 180 - f * (v - .95)

    edges = {}
    for index, face in enumerate(mesh["faces"]):
        if face["material"] not in ("wagasaPaper", "wagasaRim"):
            continue
        points = list(map(project, face["indices"]))
        ds = [((x - u) * (b - v) - (y - v) * (a - u)) / math.hypot(b - v, a - u)
              for (u, v), (a, b) in zip(points, points[1:] + points[:1])]
        # Each piece of the canopy is convex. Positive distances mean inside.
        margin = max(min(ds), -max(ds))
        if margin >= -1 and index in (19, 20, 21):
            edges[str(index)] = dict(material=face["material"], marginPx=round(margin, 6))
    return edges


def check(data):
    camera = data["poses"][POSE]
    assert camera["crouch"] and camera["zoom"] == 1
    assert data["checks"]["canvas"]["comparison"][POSE]["interior"] == 2
    command = f'import {{lanternSeal}} from "{MODULE.resolve().as_uri()}";' + """
      const sign = lanternSeal().find(s => s.id === "goldfold-lantern");
      console.log(JSON.stringify(sign));"""
    mesh = json.loads(subprocess.check_output(["node", "--input-type=module", "-e", command]))
    rows = []
    for point in data["checks"]["canvas"]["comparison"][POSE]["points"]:
        x, y = point["x"], point["y"]
        assert point["normal"] == [162, 60, 42] and point["raised"] == [89, 38, 36]
        thin, raised = [projection(mesh, camera, x + .5, y + .5, mult) for mult in (1, 4)]
        for view in (thin, raised):
            assert view["19"]["material"] == view["21"]["material"] == "wagasaRim"
            assert view["20"]["material"] == "wagasaPaper"
            assert view["20"]["marginPx"] > 1 and view["21"]["marginPx"] < 0
        assert -.03 < thin["19"]["marginPx"] < 0 < raised["19"]["marginPx"] < .10
        rows.append(dict(x=x, y=y, normal=thin, raised=raised))
    return dict(revision=data["revision"], camera=POSE, pixels=rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("motion", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    write(args.output, check(read(args.motion)))
