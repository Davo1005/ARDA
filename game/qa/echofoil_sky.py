"""Compare actual sector views at the existing front-line buttons in both renderers."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

from frontline_render_check import OPEN, write
from prismline_art import LOAD

ROOT = Path(__file__).resolve().parents[1]/"verification/arda-worlds/echofoil"

# These are button counts, never alternate camera coordinates.
STOPS = {
    "depot": (2, "Rail collector"),
    "observatory": (1, "Polar interferometer"),
    "harbor": (1, "Tide sampler"),
    "kiln-arcade": (2, "Crucible tender"),
    "rain-gardens": (2, "Orchard eye"),
    "salt-archive": (1, "Record spool"),
    "tideglass-works": (3, "Gate lifter"),
    "reedline-conservatory": (2, "Moth warden"),
    "opal-viaduct": (1, "Span surveyor"),
    "cinder-library": (2, "Index array"),
    "saffron-tideworks": (1, "Quarantine hoist"),
    "cloudbell-conservatory": (1, "Weather bell"),
    "kestrel-cableway": (1, "Snow patrol"),
    "cape-town": (2, "Harbour repeater"),
    "gyumri": (2, "Heat ferry"),
    "lisbon": (2, "Cable jammer"),
    "marrakesh": (1, "Water finder"),
    "melbourne": (2, "Press monitor"),
    "montreal": (1, "Chassis tug"),
    "rio-de-janeiro": (1, "Carrier wave"),
    "seoul": (2, "Shard sorter"),
    "stockholm": (1, "Ice relay"),
    "tokyo": (1, "Parcel scanner"),
    "yerevan": (1, "Salvage crane"),
}

# Canvas can request finishes lazily on the first draw. Wait for the image
# load event after the renderer has had its own onload callback.
TRACK = """() => {
  window.finishes = [];
  const src = Object.getOwnPropertyDescriptor(HTMLImageElement.prototype, "src");
  Object.defineProperty(HTMLImageElement.prototype, "src", {...src, set(url) {
    finishes.push(new Promise((resolve, reject) => {
      this.addEventListener("load", resolve, {once:true});
      this.addEventListener("error", () => reject(Error("Missing finish " + url)), {once:true});
    }));
    src.set.call(this, url);
  }});
}"""

RENDER = """async ([key, stop]) => {
  const {frontlineStops} = await import('/frontline-tour.js');
  const {SoloCamera} = await import('/solo-camera.js');
  const route = frontlineStops(key, view.scene).slice(0, stop);
  const {x, y, z, yaw} = new SoloCamera(view.layout, route.at(-1));
  const pose = {x, y, z, yaw};
  const player = {id: "field-camera", ...pose};
  const canvas = view.canvas;
  for (let pass = 0; pass < 2; pass++) {
    view.movement.reset();
    if (view.depot) view.depot.lastView = null;
    view.render(player, [], yaw, 4500, false);
    await Promise.all(finishes);
    await new Promise(requestAnimationFrame);
  }
  if (canvas.width !== 960 || canvas.height !== 540 || view.depot?.gl.getError())
    throw Error("View unavailable");
  return {pose, route: route.map(s => s.action), site: route.at(-1).name,
          png: canvas.toDataURL().split(",")[1],
          webp: view.depot && canvas.toDataURL("image/webp", .94).split(",")[1]};
}"""


def capture(browser, mode, hosts, output, sectors):
    load = LOAD.replace("640px;height:360px", "960px;height:540px").replace("view.art.skyline", "view.art?.skyline")
    load = load.replace("view.setArena(arena)", "view.setArena(arena,true)")
    if mode == "canvas":
        load = load.replace("!view.depot?.gl", "view.depot").replace("if(world==='depot')", "if(false)")
    errors = []
    tabs = {}
    for tag, host in hosts.items():
        tab = tabs[tag] = browser.new_page(viewport={"width": 960, "height": 540})
        tab.on("pageerror", lambda exc: errors.append(str(exc)))
        tab.goto(host.rstrip("/")+"/health")
        tab.evaluate(TRACK)
        tab.evaluate(OPEN)

    results = {}
    for i, (key, (stop, name)) in enumerate(STOPS.items(), 1):
        sector = sectors[key]
        images, photos, records = [], {}, []
        for tag, tab in tabs.items():
            tab.bring_to_front()
            revision = tab.evaluate(load, key)
            assert revision == sector[tag], (key, revision)
            row = tab.evaluate(RENDER, [key, stop])
            photo = row.pop("webp", None)
            if mode == "webgl":
                path = output/f"{i:02}-{tag}.webp"
                data = b64decode(photo)
                assert data[8:12] == b"WEBP"
                path.write_bytes(data)
                photos[tag] = {"file": path.name, "sha256": sha256(data).hexdigest()}
            images.append(Image.open(BytesIO(b64decode(row.pop("png")))).convert("RGB"))
            records.append(row)
        assert records[0] == records[1] and len(row["route"]) == stop
        # Compare pixels before lossy encoding. Allow the previous V-shaped
        # aircraft to disappear anywhere in the sky. Nothing lower can change.
        delta = ImageChops.difference(*images)
        bounds = delta.getbbox()
        r, g, b = delta.split()
        pixels = 960 * 540 - ImageChops.lighter(r, ImageChops.lighter(g, b)).histogram()[0]
        print(key, mode, bounds, pixels, flush=True)
        assert bounds and bounds[3] <= 185 and pixels > 60, (key, bounds, pixels)
        results[key] = dict(row, craft=name, photos=photos, bounds=bounds, pixels=pixels)
    assert not errors, errors
    return results


def run(before, after, output):
    sectors = json.loads((ROOT/"atlas.json").read_bytes())["sectors"]
    assert len(STOPS) == 24 and STOPS.keys() == sectors.keys()
    output.mkdir(parents=True, exist_ok=True)
    report = {}
    with sync_playwright() as pw:
        for mode, flag in (("webgl", "--enable-unsafe-swiftshader"), ("canvas", "--disable-webgl")):
            with pw.chromium.launch(channel="chrome", args=[flag, "--mute-audio", "--disable-accelerated-2d-canvas"]) as browser:
                report[mode] = capture(browser, mode, dict(before=before, after=after), output, sectors)
    for key in STOPS:
        for field in ("route", "site", "pose", "craft"):
            assert report["webgl"][key][field] == report["canvas"][key][field]
    write(output/"sightings.json", report)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("before")
    parser.add_argument("after")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    run(args.before, args.after, args.output)
