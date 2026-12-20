"""Independent silhouette diagnostics for an existing strict Bookcloth failure.

This keeps the original failure in the bundle. A second result compares every
sample's visibility and replays the exact changed masks without the new faces,
with them restored and with the held prop removed in each version.
"""
import argparse
from collections import defaultdict
from pathlib import Path

from playwright.sync_api import sync_playwright
from afterrain_visibility import isolate
from bellcord_visibility import VIEWS
from lampline_check import OPEN, load, probe_path, write
import tideprint_visibility as saffron
import wildleaf_visibility as cinder
from vellum_visibility import VELLUM


DELTA = """async ({poses,world,delta,width})=>{
  const current=view.scene;
  const original={...current,meshes:current.meshes.map(m=>m.id===delta.mesh
    ? {...m,faces:m.faces.slice(0,delta.before)} : m)};
  const read=(q,bare)=>{
    window.omitProp=bare?q.target:null;
    try {return stepSample(q)} finally {window.omitProp=null}
  };
  const run=scene=>{
    view.depot.setScene(scene,world);
    return poses.map(q=>[read(q,false),read(q,true)]);
  };
  const a=run(original),b=run(current);
  const hash=async v=>{
    const h=await crypto.subtle.digest('SHA-256',new Uint32Array(v).buffer);
    return Array.from(new Uint8Array(h),v=>v.toString(16).padStart(2,"0")).join("");
  };
  const unpack=v=>new Map(v.map(p=>[Math.floor(p/256),p%256]));
  const changes=async (x,y)=>{
    const u=unpack(x.v), v=unpack(y.v), f=unpack(x.rgb), g=unpack(y.rgb);
    const diff=[];
    let lost=0,gained=0,loss=0,gain=0,rgb=0;
    for(const i of new Set([...u.keys(),...v.keys()])){
      const l=u.get(i)||0, r=v.get(i)||0;
      if(l!==r){
        diff.push([i%width,Math.floor(i/width),l,r]);
        if(l&&!r)lost++;
        if(!l&&r)gained++;
        if(l>r)loss+=l-r;else gain+=r-l;
      }
      if((f.get(i)||0)!==(g.get(i)||0))rgb++;
    }
    return {beforeHash:await hash(x.v),afterHash:await hash(y.v),
      before:x.v.length,after:y.v.length,colourBefore:x.onBody,colourAfter:y.onBody,
      beforeAlpha:x.alpha,afterAlpha:y.alpha,lost,gained,loss,gain,rgb,alphaPixels:diff};
  };
  return await Promise.all(a.map(async (row,i)=>({
    full:await changes(row[0],b[i][0]),withoutProp:await changes(row[1],b[i][1])
  })));
}"""


def inputs(page, work, family, library):
    if family == "archive":
        return VELLUM.archive()[0]
    if family in ("equipment", "conveyor"):
        walks = load(work / ("after-equipment.json" if family == "equipment" else "after-conveyor-equipment.json"))
        return (cinder.local_views if library else saffron.screen_cases)(page, walks)[0]
    if not library:
        return saffron.race_cases(page, load(work / f"after-{family}.json"), family)[0]
    return cinder.race_views(page, load(work / "after-contact.json"), load(work / "after-parked.json"),
                             family == "parked", VELLUM)[0]


def audit(folder, world, url):
    work = folder / "motion"
    library = world == "cinder"
    edge = load(folder / "sealed/edge-hits.json")
    families = VELLUM.groups if library else saffron.FAMILIES
    modes = {}
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        for mode, (width, height, smooth) in VIEWS.items():
            page = browser.new_page(viewport=dict(width=width,height=height))
            page.route("**/world-renderer.js*", isolate)
            page.goto(url.rstrip("/") + "/health")
            assert page.evaluate(OPEN.replace("gyumri",edge["world"])) == edge["mapRevision"]
            page.evaluate(probe_path().read_text("utf-8-sig"), dict(width=width,height=height,smooth=smooth))
            report = dict(compared=0, masks={}, visibleFlagsChanged=[], windows={}, changes=0)
            paths = defaultdict(list)
            modes[mode] = report
            for family in families:
                files=[work / phase / mode / (family+".json") for phase in ("before","after")]
                if not all(file.is_file() for file in files):
                    raise RuntimeError(f"Missing {mode}/{family}")
                left,right=[load(file) for file in files]
                assert left["labels"]==right["labels"]
                old,new=left["observations"],right["observations"]
                assert old.keys()==new.keys()
                report["compared"] += len(old)
                selected=[]
                for key,row in new.items():
                    report["changes"] += int(old[key]!=row)
                    if row["bodyHash"]!=old[key]["bodyHash"]:
                        selected.append(key)
                    for field in ("unobstructed","body","onBody"):
                        pair=bool(old[key][field]),bool(row[field])
                        if pair[0]!=pair[1]:
                            report["visibleFlagsChanged"].append([key,field,*pair])
                        if family!="archive":
                            route,t=key.rsplit("/",1)
                            paths[(route,field)].append((int(t),*pair))
                if not selected:
                    continue
                queries=inputs(page,work,family,library)
                for start in range(0,len(selected),8):
                    keys=selected[start:start+8]
                    rows=page.evaluate(DELTA,dict(poses=[queries[k] for k in keys],world=edge["world"],
                                                  delta=edge["delta"],width=width))
                    for key,record in zip(keys,rows,strict=True):
                        full=record["full"]
                        for stage,saved in (("before",old[key]),("after",new[key])):
                            assert full[stage+"Hash"]==saved["bodyHash"], (mode,key,stage)
                            assert full[stage]==saved["body"] and full[stage+"Alpha"]==saved["alpha"]
                            assert full["colour"+stage.title()]==saved["onBody"]
                        report["masks"][key]=record
            for (route,field),seq in paths.items():
                def bounds(i):
                    ticks=[t[0] for t in seq if t[i]]
                    return [min(ticks),max(ticks)] if ticks else []
                report["windows"].setdefault(route,{})[field]=[bounds(1),bounds(2)]
            for kind in ("full","withoutProp"):
                rows={key:r[kind] for key,r in report["masks"].items()}
                worst=lambda f:max(((v[f],k) for k,v in rows.items()), default=(0,None))
                report[kind]=dict(changed=sum(bool(v["alphaPixels"]) for v in rows.values()),
                                  lost=sum(v["lost"] for v in rows.values()),
                                  worstLost=worst("lost"),worstAlphaLoss=worst("loss"),
                                  disappeared=[k for k,v in rows.items() if bool(v["before"])!=bool(v["after"])
                                               or bool(v["colourBefore"])!=bool(v["colourAfter"])])
            print(mode,report["full"],report["withoutProp"],flush=True)
            page.close()
    report=dict(mapRevision=edge["mapRevision"],modes=modes,
                strictMaskFailures=sum(len(v["masks"]) for v in modes.values()),
                methods=[
                    "Original strict masks still fail where any pixel alpha differs. Full includes the held prop. WithoutProp repeats changed masks after removing only the attached prop triangles. Joint pose and time are identical.",
                    "Each alphaPixels tuple is x, y, prior and current coverage in the output raster, in 0 to 255 units. Lost counts a nonzero sample that reaches zero. Loss sums all coverage decreases, including partial reductions.",
                    "Each changed full mask must reproduce both original hashes by removing and restoring only the new faces. Windows compare first and last visible ticks among measured samples. Visibility flags are checked at every sample. These measurements do not establish human recognition."
                ])
    write(work / "edge-pixels.json",report)
    assert all(not v["visibleFlagsChanged"] and not v["full"]["disappeared"] and not v["withoutProp"]["disappeared"]
               for v in modes.values()), "Changed complete target visibility"
    assert all(a==b for v in modes.values() for route in v["windows"].values() for a,b in route.values())


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("world",choices=("cinder","saffron"))
    parser.add_argument("url")
    parser.add_argument("work",type=Path)
    args=parser.parse_args()
    audit(args.work.resolve()/args.world,args.world,args.url)
