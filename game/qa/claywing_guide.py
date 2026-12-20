"""Extract the Explore trace and nearby wall footprints for the offline route guide."""
import gzip
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ALBUM = ROOT / "verification/arda-worlds/claywing"
LAYOUT = ROOT / "work/full-game/PrismYard.Server/wwwroot/assets/maps/yerevan.json"


def data():
    record = json.loads(gzip.decompress((ALBUM / "routes/camera.json.gz").read_bytes()))
    route = record["path"]
    walls = []
    cover = json.loads((LAYOUT.parents[1] / "frontlines.json").read_bytes())["yerevan"]["cover"]
    for block in json.loads(LAYOUT.read_bytes())["blocks"] + cover:
        x, z, w, d = (block[k] for k in ("x", "z", "w", "d"))
        if x + w/2 > -49 and x - w/2 < 6 and z + d/2 > 9 and z - d/2 < 64:
            walls.append([round(x - w/2, 4), round(-z - d/2, 4), w, d])
    trace = [{"x": route[0][0], "z": route[0][1], "t": 0}]
    run = next(r for r in record["runs"] if not r["reverse"] and not r["crouch"])
    elapsed = 0
    stops = [0]
    for idx, x, y, z, _, dt in run["frames"]:
        elapsed += dt
        assert y == 0
        trace.append({"x": round(x, 4), "z": round(z, 4), "t": round(elapsed, 5)})
        if abs(route[idx][0]-x) < .0001 and abs(route[idx][1]-z) < .0001:
            stops.append(len(trace)-1)
    assert len(stops) == len(route) == 25
    return dict(walls=walls, trace=trace, path=route, stops=stops)


def source():
    return "const guide = " + json.dumps(data(), separators=(",", ":")) + ";\n"


if __name__ == "__main__":
    (ALBUM / "guide.js").write_bytes(source().encode())
