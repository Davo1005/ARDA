"""Time the Shutterfin frame, each painted face and flat material trial, with identical lighting and camera motion."""
import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright

from quillbend_cost import OPEN, LOAD, TIME, paired, write
from gatefoil_views import VIEWS

CASES = ("full", "flat", "noFrame", "noDining", "noKitchen", "noRail")
LOAD_800 = LOAD.replace("width:640px;height:360px", "width:800px;height:450px").replace(
    "view.art.skyline", "view.art?.skyline")
PREPARE = """async variant=>{
  const r=view.depot, sun=r.sunlight;
  const {extent,light,texture,bake}=sun;
  const count=r.count;
  const rest=view.scene.meshes.map(m=>{
    if(m.id!=='shutterfin-counter')return m;
    const [a,b,c,d]=m.boundaries;
    if(!(0<a && a<b && b<c && c<d && d<m.faces.length))throw Error('Paint boundary mismatch');
    if(variant==='flat')return {...m,faces:m.faces.map(f=>({...f,material:'postBlue'}))};
    const faces=m.faces.filter((_,i)=>{
      const kitchen=i>=a && i<b, dining=i>=c && i<d;
      if(variant==='noRail')return false;
      if(variant==='noFrame')return kitchen || dining;
      if(variant==='noDining')return !dining;
      if(variant==='noKitchen')return !kitchen;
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
    # The inner paint loop visits kitchen (-1) then dining (+1).
    cuts = ("const p=print(m,counter,s);", "if(s===1)dining(p);else kitchen(p);")
    for call in cuts:
        assert src.count(call) == 1
        src = src.replace(call, call + " (m.boundaries??=[]).push(m.faces.length);")
    route.fulfill(response=response, body=src)


def trial(browser, url, reverse):
    pages, info, revisions = {}, {}, set()
    for mode in reversed(CASES) if reverse else CASES:
        page = browser.new_page()
        page.route("**/worlds/tokyo/shutterfin.js*", mark)
        page.goto(url.rstrip("/") + "/health")
        page.evaluate(OPEN)
        revisions.add(page.evaluate(LOAD_800, "tokyo"))
        info[mode] = page.evaluate(PREPARE, mode)
        pages[mode] = page
    assert len(revisions) == 1 and info["full"]["removed"] == 0
    assert info["flat"]["removed"] == 0
    assert sum(info[k]["removed"] for k in CASES[2:5]) == info["noRail"]["removed"] == 1654
    assert all(info[m][k] == info["full"][k] for m in CASES for k in ("light", "extent"))
    views = {}
    # Interleave balanced blocks, then repeat with reversed page creation order.
    for tag in ("soba", "bench", "watch", "rim"):
        x, z, yaw = VIEWS[tag]
        frames = dict(pose=dict(x=x, z=z, y=0, yaw=yaw), tier=1, zoom=1, swing=False)
        for page in pages.values():
            page.evaluate(TIME, dict(frames, first=-8, count=8))
        samples = []
        for i in range(12):
            pivot = i % len(CASES)
            order = CASES[pivot:] + CASES[:pivot]
            if (i >= len(CASES)) != reverse:
                order = order[::-1]
            samples.append({mode: pages[mode].evaluate(TIME, dict(frames, first=i*6, count=6))
                            for mode in order})
        groups = {variant: paired([dict(before=row[variant], after=row["full"]) for row in samples])
                  for variant in CASES[1:]}
        print(reverse, tag, {k: g["pairedBlockMedianDelta"] for k, g in groups.items()}, flush=True)
        views[tag] = dict(camera=frames, groups=groups, samples=samples)
    return dict(revision=revisions.pop(), loadedFirst=next(iter(pages)), info=info, views=views)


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
    for key in ("revision", "info"):
        assert runs["forward"][key] == runs["reverse"][key]
    args.out.parent.mkdir(parents=True, exist_ok=True)
    write(args.out, runs)
