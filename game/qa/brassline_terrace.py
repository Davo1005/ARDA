"""Profile north-slope detail and jar enamel independently with the original shadow map."""
import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright

from goldfold_scout import VIEWS
from quillbend_cost import OPEN, LOAD, TIME, paired, write

CASES = ("full", "noSlope", "noGlaze")
LOAD_800 = LOAD.replace("width:640px;height:360px", "width:800px;height:450px").replace(
    "view.art.skyline", "view.art?.skyline")
PREPARE = """async variant=>{
  const r=view.depot, sun=r.sunlight;
  const terrace=view.scene.meshes.find(m=>m.id==='claywing-terrace');
  const tile=view.scene.meshes.find(m=>m.id==='claywing-fired');
  if(!terrace?.slopeStart || !tile)throw Error('Missing north yard detail');
  const {extent,light,texture,bake}=sun;
  const count=r.count;
  const target=variant==='noSlope'?terrace:variant==='noGlaze'?tile:null;
  const rest=view.scene.meshes.map(m=>m===target?
    {...m,faces:m.faces.slice(0,m.slopeStart||0)}:m);
  // Rebuild only the draw buffers. Hold the full release's baked shadows fixed.
  sun.bake=()=>{};
  try{r.setScene({...view.scene,meshes:rest},view.world)}
  finally{sun.bake=bake}
  if(texture!==sun.texture || extent!==sun.extent || light!==sun.light)
    throw Error('Lighting changed');
  await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)));
  return {removed:(count-r.count)/3, extent,light, panorama:!!view.scene.drawBackground,
          ridge:view.scene.instances.some(i=>i.mesh==='yerevan-distant-ridge')};
}"""


def mark(route):
    response = route.fetch()
    src = response.text()
    assert src.count("  rooftops(m);") == 1
    route.fulfill(response=response, body=src.replace("  rooftops(m);", "  m.slopeStart=m.faces.length; rooftops(m);"))


def trial(browser, url, fallback, reverse):
    pages, info, revisions = {}, {}, set()
    for mode in reversed(CASES) if reverse else CASES:
        page = browser.new_page()
        page.route("**/north-terrace.js*", mark)
        if fallback:
            page.route("**/yerevan-foothills.webp*", lambda r: r.abort())
        page.goto(url.rstrip("/") + "/health")
        page.evaluate(OPEN)
        revisions.add(page.evaluate(LOAD_800, "yerevan"))
        info[mode] = page.evaluate(PREPARE, mode)
        assert info[mode]["ridge"] == fallback != info[mode]["panorama"]
        pages[mode] = page
    assert len(revisions) == 1 and info["full"]["removed"] == 0
    assert 0 < info["noSlope"]["removed"] < 2822 and info["noGlaze"]["removed"] == 1119
    assert all(info[m][k] == info["full"][k] for m in CASES for k in ("light", "extent"))
    result = {}
    for key in ("north", "yard"):
        x, z, yaw = VIEWS[key]
        frames = dict(pose=dict(x=x, z=z, y=0, yaw=yaw), tier=1, zoom=1, swing=False)
        for page in pages.values():
            page.evaluate(TIME, dict(frames, first=-8, count=8))
        samples = []
        for i in range(12):
            order = CASES[i % 3:] + CASES[:i % 3]
            if (i // 3) % 2:
                order = order[::-1]
            samples.append({mode: pages[mode].evaluate(TIME, dict(frames, first=i*6, count=6))
                            for mode in order})
        # Positive deltas measure the extra time with the detail present.
        groups = {variant: paired([dict(before=row[variant], after=row["full"]) for row in samples])
                  for variant in CASES[1:]}
        print(fallback, key, {k: g["pairedBlockMedianDelta"] for k, g in groups.items()}, flush=True)
        result[key] = dict(camera=frames, groups=groups, samples=samples)
    for page in pages.values():
        page.close()
    return dict(revision=revisions.pop(), loadedFirst=next(iter(pages)), info=info, views=result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url")
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    runs = {}
    with sync_playwright() as pw:
        for repeat in (False, True):
            with pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
                # Reverse both the background sequence and the construction order per background.
                for fallback in (repeat, not repeat):
                    label = "fallback" if fallback else "panorama"
                    run = trial(browser, args.url, fallback, fallback != repeat)
                    if repeat:
                        assert run["info"] == runs[label]["info"]
                        assert run["loadedFirst"] != runs[label]["loadedFirst"]
                        label += "Reverse"
                    runs[label] = run
    assert len({v["revision"] for v in runs.values()}) == 1
    write(args.out, runs)
