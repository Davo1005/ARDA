"""Profile only the gate panel, alternating draw order in four local variants."""
import argparse
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
from wellmark_film import OPEN, LOAD, write
from wellmark_timings import TIME, paired

ROOT = Path(__file__).resolve().parents[1]
PHOTO = ROOT / "verification/arda-worlds/fifthnote/views/comparison.json"
GATE = "/assets/worlds/rio-de-janeiro/rest-right.js"


def variants(source):
    yield "original", source
    yield "empty", source.replace("  return m;", "  m.faces=[];return m;")
    yield "front", source.replace("  return m;", "  m.faces.sort((a,b)=>m.vertices[b.indices[0]][0]-m.vertices[a.indices[0]][0]);return m;")
    start, end = source.index("  const cut="), source.index("  // Morning")
    ring = """  const rim=(p,t)=>[[p+t,p],[380-p-t,p],[380-p,p+t],[380-p,220-p-t],
    [380-p-t,220-p],[p+t,220-p],[p,220-p-t],[p,p+t]];
  const outer=rim(0,14),brass=rim(3,12),centre=rim(5,11);
  for(let i=0;i<8;i++){
    const j=(i+1)%8;
    shape(night,0,outer[i],outer[j],brass[j],brass[i]);
    shape(amber,1,brass[i],brass[j],centre[j],centre[i]);
  }
  shape(sea,2,...centre);
"""
    yield "rings", source[:start]+ring+source[end:]


def run(browser, url):
    ref = json.loads(PHOTO.read_bytes())["editions"]["after"]
    load = LOAD.replace("width:640px;height:360px", "width:800px;height:450px").replace("view.art.skyline","view.art?.skyline")
    source = browser.new_page().request.get(url.rstrip("/") + GATE).text()
    assert source.count("  return m;") == 1
    pages = {}
    def handler(text):
        return lambda route: route.fulfill(body=text, content_type='text/javascript')
    for name, body in variants(source):
        page = browser.new_page()
        page.route("**/rest-right.js*", handler(body))
        page.goto(url.rstrip("/") + "/health")
        page.evaluate(OPEN)
        assert page.evaluate(load, "rio-de-janeiro") == ref["mapRevision"]
        faces = page.evaluate("view.scene.meshes.find(m=>m.id==='resonance-rest-right').faces.length")
        print(name, faces, flush=True)
        pages[name] = page
    pose = ref["shots"]["gate"]
    samples = []
    for zoom in (1,2):
        for tier in (1,.5,0):
            args = dict(pose=pose, tier=tier, zoom=zoom, swing=False)
            for page in pages.values():
                page.evaluate(TIME, dict(args, first=-4, count=4))
            for block in range(6):
                order = list(pages)
                rotation = (block//2 + zoom) % len(order)
                order = order[rotation:] + order[:rotation]
                if block%2:
                    order.reverse()
                row = dict(zoom=zoom,tier=tier,order=order)
                for name in order:
                    row[name] = pages[name].evaluate(TIME,dict(args,first=6*block,count=6))
                samples.append(row)
    groups = {name: paired([dict(before=r["original"],after=r[name]) for r in samples]) for name in pages if name!="original"}
    for name, value in groups.items():
        print(name, value["before"]["finish"],value["after"]["finish"],value["pairedBlockMedianDelta"])
    return dict(browser=browser.version, revision=ref["mapRevision"], groups=groups, samples=samples)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url")
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome",args=["--mute-audio"]) as browser:
        write(args.output,run(browser,args.url))
