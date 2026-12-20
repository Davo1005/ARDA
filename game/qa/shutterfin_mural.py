"""Time the Goldfold repair wall alone, with identical lighting and camera motion."""
import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright

from quillbend_cost import OPEN, LOAD, TIME, paired, write
from shutterfin_views import VIEWS

CASES = ("full", "noSigns", "noEmblems", "noSkyline", "noFigures", "noMural")
LOAD_800 = LOAD.replace("width:640px;height:360px", "width:800px;height:450px").replace(
    "view.art.skyline", "view.art?.skyline")
PREPARE = """async variant=>{
  const r=view.depot, sun=r.sunlight;
  const {extent,light,texture,bake}=sun;
  const count=r.count;
  const rest=view.scene.meshes.map(m=>{
    if(variant==='noSigns'&&['goldfold-counter','goldfold-lantern'].includes(m.id))
      return {...m,faces:[]};
    if(m.id!=='goldfold-shelter')return m;
    const [sky,stamps,figures,letter]=m.boundaries;
    const faces=m.faces.filter((_,i)=>{
      if(variant==='noMural')return false;
      if(variant==='noSkyline')return i>=sky;
      const emblem=(i>=sky&&i<stamps)||(i>=figures&&i<letter);
      if(variant==='noEmblems')return !emblem;
      if(variant==='noFigures')return i<sky||emblem;
      return true;
    });
    return {...m,faces};
  });
  // Rebuild only the draw buffers. Hold the full release's baked shadows fixed.
  sun.bake=()=>{};
  try{r.setScene({...view.scene,meshes:rest},view.world)}
  finally{sun.bake=bake}
  if(texture!==sun.texture || extent!==sun.extent || light!==sun.light)
    throw Error('Lighting changed');
  await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)));
  return {removed:(count-r.count)/3,extent,light};
}"""


def mark(route):
    response = route.fetch()
    src = response.text()
    # Mark ranges in an otherwise unchanged copy of the mural module.
    cuts = ("skyline(kit);", "wings(kit,180,66,27);", "courier(kit);", "envelope(kit,-3,20,34);")
    for call in cuts:
        assert src.count(call) == 1
        src = src.replace(call, call + " (m.boundaries??=[]).push(m.faces.length);")
    route.fulfill(response=response, body=src)


def trial(browser, url, reverse):
    pages, info, revisions = {}, {}, set()
    for mode in reversed(CASES) if reverse else CASES:
        page = browser.new_page()
        page.route("**/worlds/tokyo/shelter.js*", mark)
        page.goto(url.rstrip("/") + "/health")
        page.evaluate(OPEN)
        revisions.add(page.evaluate(LOAD_800, "tokyo"))
        info[mode] = page.evaluate(PREPARE, mode)
        pages[mode] = page
    assert len(revisions) == 1 and info["full"]["removed"] == 0
    assert info["noSigns"]["removed"] == 289
    assert sum(info[k]["removed"] for k in CASES[2:5]) == info["noMural"]["removed"] == 679
    assert all(info[m][k] == info["full"][k] for m in CASES for k in ("light", "extent"))
    x, z, yaw = VIEWS["shelter"]
    frames = dict(pose=dict(x=x, z=z, y=0, yaw=yaw), tier=1, zoom=1, swing=False)
    for page in pages.values():
        page.evaluate(TIME, dict(frames, first=-8, count=8))
    samples = []
    # Each of the six cases leads twice, once in each direction.
    for i in range(12):
        pivot = i % len(CASES)
        order = CASES[pivot:] + CASES[:pivot]
        if (i >= len(CASES)) != reverse:
            order = order[::-1]
        samples.append({mode: pages[mode].evaluate(TIME, dict(frames, first=i*6, count=6))
                        for mode in order})
    groups = {variant: paired([dict(before=row[variant], after=row["full"]) for row in samples])
              for variant in CASES[1:]}
    print(reverse, {k: g["pairedBlockMedianDelta"] for k, g in groups.items()}, flush=True)
    return dict(revision=revisions.pop(), loadedFirst=next(iter(pages)), info=info,
                camera=frames, groups=groups, samples=samples)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url")
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    runs = {}
    with sync_playwright() as pw:
        for reverse in (False, True):
            with pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
                runs["reverse" if reverse else "forward"] = trial(browser, args.url, reverse)
    for key in ("revision", "info", "camera"):
        assert runs["forward"][key] == runs["reverse"][key]
    args.out.parent.mkdir(parents=True, exist_ok=True)
    write(args.out, runs)
