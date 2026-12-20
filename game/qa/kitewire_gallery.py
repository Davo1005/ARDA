"""Render native Opal crossings, alternate recipients and the Kitewire Explore stops.

Images are arena screenshots without the first-person overlay. Comparisons use
matching cameras and times. Magnification uses the in-game Explore setting;
the optional 4x central crops instead enlarge existing pixels after rendering.
"""
import argparse
import base64
import hashlib
import math
from pathlib import Path

from playwright.sync_api import sync_playwright

from lampline_check import GAIT, OPEN, SAMPLE, actor, load, probe_path, query, write
from waypost_check import views
from wildleaf_visibility import VIEWS, measure

WORLD = "opal-viaduct"
STORY_KEYS = ("station", "single", "twin", "dial", "lookout", "stall", "soar", "soar", "safe")
STAGES = (None, None, None, None, "launch", "stall", "soar", "soar", "safe")


def recipients(page, nav, edition, revision):
    """Isolate a parked recipient and the moving target, at the same aim as in a duel."""
    source = load(nav / f"{edition}-opal-contact.json")
    other = load(nav / f"{edition}-opal-recipients.json")
    assert source["mapRevision"] == other["mapRevision"] == revision
    assert source["world"] == WORLD and source["tickRate"] == 60

    def key(row):
        opening = row["samples"][0]
        return opening["cyan"]["id"], opening["amber"]["id"], row["cyanMark"], row["amberMark"]

    controls = {key(a): a["samples"] for a in source["assignments"]}
    questions, photos, details = {}, {}, {}
    for entry in other["assignments"]:
        c, a, mark, opposite = key(entry)
        assert c == "c8" and a in ("a8", "a3")
        code = (mark + opposite).lower()
        frames = entry["samples"]
        duel = controls[key(entry)]
        if a == "a8":
            seat, rival, ray, by = "cyan", "amber", "cyanToAmber", "a1"
            ticks, show = range(3, 23), (8, 9)
        else:
            seat, rival, ray, by = "amber", "cyan", "amberToCyan", "c3"
            ticks, show = range(111, 114), (112,)
        histories = [dict(tick=i, actor=actor(f[rival])) for i, f in enumerate(frames)]
        motion = page.evaluate(GAIT, histories)
        for t in ticks:
            f = frames[t]
            assert f["tick"] == t
            for team in ("cyan", "amber"):
                assert all(value == duel[t][team][field] for field, value in f[team].items()
                           if field != "spawnSequence")
            cam = actor(f[seat])
            line = duel[t][ray]
            cam["yaw"] = line["aimYaw"]
            parked = dict(actor(f["bystander"]), walkAmount=0, walkPhase=0)
            assert parked["id"] == by and not parked["isMoving"]
            recipient = f["occupied"][seat + "Recipient"]
            intercept = 4 <= t <= 21 if by == "a1" else t == 112
            assert (recipient == by) == intercept
            stem = f"{code}-{cam['id']}-{by}-{t}"
            q = query(cam, motion[t], t)
            q2 = dict(q, actors=[*q["actors"], parked])
            questions[stem + "/duel"] = q
            questions[stem + "/intended"] = q2
            questions[stem + "/parked"] = dict(q2, target=by)
            if t in show:
                photos[stem] = q2
                details[stem] = dict(tick=t, recipient=recipient, seat=cam["id"], assignment=code,
                                     intended=motion[t]["id"], duelPulse=line["pulseReaches"])
    assert len(photos) == 6 and len(questions) == 138
    return questions, photos, details


def masks(page, questions):
    result = {}
    for mode, (width, height, smooth) in VIEWS.items():
        page.evaluate(probe_path().read_text("utf-8-sig"), dict(width=width, height=height, smooth=smooth))
        page.evaluate("s=>{window.readBody=(0,eval)(s)}", SAMPLE)
        result[mode] = measure(page, questions)
    return result


def bench_checks(page, photos, station):
    """Wall-side controls, staged at the 45 cm player radius plus 2 cm."""
    models = photos["ab-c8-a1-8"]
    observers = [models["camera"], models["actors"][0]]
    x, z = station["camera"]["x"], station["camera"]["z"]
    cases = {}
    for moving, waiting in (observers, observers[::-1]):
        sign = 1 if moving["team"] == "cyan" else -1
        for i in range(-4, 5):
            at = z + sign * i * .4
            for observer, rival in ("SS", "SC", "CS", "CC"):
                camera = dict(waiting, x=x, y=0, z=z, yaw=math.atan2(-5.33-x, at-z),
                              isMoving=False, crouching=observer == "C")
                pose = dict(moving, x=-5.33, y=0, z=at, yaw=0 if sign > 0 else math.pi,
                            isMoving=False, walkAmount=0, walkPhase=0, crouching=rival == "C")
                cases[f"{pose['id']}/{observer}{rival}/{i}"] = query(camera, pose, 0)
    assert page.evaluate("""poses=>poses.every(({camera,actors})=>[camera,...actors].every(p=>
        Math.abs(view.floorAt.heightAt.supportAt(p.x,p.z) ?? 0)<.001 &&
        !view.layout.blocks.some(b=>Math.abs(p.x-b.x)<.45+b.w/2&&Math.abs(p.z-b.z)<.45+b.d/2)
    ))""", list(cases.values()))
    return cases


def stops(page):
    story = page.evaluate("async()=> (await import('/frontline-tour.js')).kitewireStory().views")
    poses, details = {}, {}
    for i, (key, stage, pose) in enumerate(zip(STORY_KEYS, STAGES, story, strict=True)):
        assert pose["kite"] == stage and pose["y"] == 0
        name = key + "-2x"
        camera = dict(id="opal-camera", x=pose["x"], y=pose["detailHeight"], z=pose["z"],
                      yaw=pose["yaw"], magnify=True)
        if stage:
            camera["kite"] = dict(stage=stage, still=True, elapsed=5000)
        q = dict(camera=camera, actors=[], timeMs=5000)
        if name in poses and poses[name] != q:
            raise ValueError(f"Story camera {key} changed between visits")
        poses[name] = q
        details.setdefault(name, dict(stop=pose["name"], stage=stage, steps=[]))["steps"].append(i)
    return poses, details


PREPARE = """poses=>{
  const {depot:gpu,layout,canvas,scene}=view;
  canvas.style.cssText='width:1280px;height:720px;display:block';
  for(const [key,{actors,camera:p}] of Object.entries(poses)){
    if(actors.length)continue;
    if(!(Math.abs(view.floorAt.heightAt.supportAt(p.x,p.z) ?? 0)<.001) ||
       layout.blocks.some(b=>Math.abs(p.x-b.x)<.45+b.w/2&&Math.abs(p.z-b.z)<.45+b.d/2))
      throw Error('Invalid camera footing: '+key);
  }
  window.setMode=webgl=>{
    view.depot=webgl?gpu:null;
    view.software=null;
    view.environmentDetail=1;
  };
  window.capture=({camera,actors,timeMs})=>{
    view.exploreMagnified=!!camera.magnify;
    gpu.lastView=null;
    view.render(camera,actors,camera.yaw,timeMs,false);
    if(canvas.width!==1280 || canvas.height!==720 || (view.depot && gpu.gl.getError()))
      throw Error('Unexpected viewport or WebGL failure');
    return canvas;
  };
  const count=id=>scene.meshes.find(m=>m.id===id)?.faces.length ?? 0;
  return {waypost:count('waypost-cues'),station:count('kitewire-station')};
}"""

COMPARE = """async ({prior,q,title,crop})=>{
  const old=new Image();
  old.src=prior;
  await old.decode();
  const now=capture(q);
  const out=document.createElement("canvas");
  out.width=1282;out.height=400;
  const ctx=out.getContext("2d");
  function paint(zoom) {
    ctx.fillStyle="#101c23";
    ctx.fillRect(0,0,1282,400);
    ctx.imageSmoothingEnabled=!zoom;
    ctx.imageSmoothingQuality="high";
    for (const [i,frame] of [old,now].entries()){
      const x=i*642;
      if(zoom)ctx.drawImage(frame,480,270,320,180,x,40,640,360);
      else ctx.drawImage(frame,x,40,640,360);
      ctx.font="600 17px system-ui";
      ctx.fillStyle=i?"#91ffd6":"#ccdadf";
      ctx.fillText(i?"AFTER":"BEFORE",x+16,27);
      ctx.fillStyle="#f6f9fa";
      ctx.fillText(title+(zoom?" · 4× crop":""),x+111,27,515);
    }
    return out.toDataURL("image/jpeg",zoom ? .95 : .87).split(",")[1];
  }
  return crop?[paint(false),paint(true)]:[paint(false)];
}"""


def flag_delta(page, story):
    """At the same time and zoom, the final stop must add distinct flag pixels."""
    changed = page.evaluate("""poses=>{
        const [a,b]=poses.map(q=>capture(q).getContext('2d').getImageData(0,0,1280,720).data);
        let n=0;
        for(let i=0;i<a.length;i+=4){
            if(Math.max(Math.abs(a[i]-b[i]),Math.abs(a[i+1]-b[i+1]),Math.abs(a[i+2]-b[i+2]))>=32)n++;
        }
        return n;
    }""", [story["soar-2x"], story["safe-2x"]])
    assert changed > 0, "The final flags did not change the still frame"
    return changed


def alternate_checks(browser, urls, nav, builds, station):
    rows, photos, details = [], None, None
    for edition, url in urls.items():
        page = browser.new_page(viewport=dict(width=1280, height=720))
        page.goto(url.rstrip("/") + "/health")
        assert page.evaluate(OPEN.replace("gyumri", WORLD)) == builds[edition]
        questions, poses, labels = recipients(page, nav, edition, builds[edition])
        questions.update({"bench/" + k: q for k, q in bench_checks(page, poses, station).items()})
        if photos is None:
            photos, details, original = poses, labels, questions
        assert photos == poses and details == labels and original == questions
        rows.append(masks(page, questions))
        page.close()
    comparisons = {}
    for mode in VIEWS:
        comparisons[mode] = {}
        for key in original:
            a, b = [r[mode][key] for r in rows]
            if key.startswith("bench/"):
                assert a["body"] and b["body"] and a["onBody"] and b["onBody"]
            assert (a["bodyHash"], a["unobstructed"], bool(a["onBody"])) == (
                b["bodyHash"], b["unobstructed"], bool(b["onBody"])), (mode, key, a, b)
            comparisons[mode][key] = dict(mask=a["bodyHash"], pixels=a["body"], full=a["unobstructed"],
                                          beforeColour=a["onBody"], afterColour=b["onBody"])
    return photos, details, comparisons


def compare(before, after, nav, output):
    output.mkdir(exist_ok=True, parents=True)
    urls = {"before": before, "after": after}
    builds, pages, photos, geometry, flags = {}, {}, {}, {}, {}
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        for edition, url in urls.items():
            page = pages[edition] = browser.new_page(viewport=dict(width=1280, height=720))
            page.goto(url.rstrip("/") + "/health")
            revision = builds[edition] = page.evaluate(OPEN.replace("gyumri", WORLD))
            samples = views(page, nav, edition, revision)
            if edition == "before":
                poses, details = samples
            else:
                assert samples == (poses, details)
        old, new = pages.values()
        story, names = stops(new)
        extra, labels, comparison = alternate_checks(browser, urls, nav, builds, story["station-2x"])
        print(sum(map(len, comparison.values())), "interception and bench comparisons passed", flush=True)
        poses.update(story | extra)
        details.update(names | labels)
        for edition, page in pages.items():
            geometry[edition] = page.evaluate(PREPARE, poses)
        assert geometry["before"]["station"] == 0 < geometry["after"]["station"]
        assert all(m["waypost"] for m in geometry.values())
        for mode in ("WebGL", "Canvas"):
            for page in pages.values():
                page.evaluate("webgl=>setMode(webgl)", mode == "WebGL")
            flags[mode] = flag_delta(new, story)
            for key, q in poses.items():
                info = details[key]
                title = f"{mode} · {key.upper().replace('-', ' ')}"
                if "pulse" in info:
                    title += " · clear" if info["pulse"] else " · blocked"
                if key in extra:
                    title += " · hit " + info["recipient"].upper()
                prior = old.evaluate("q=>capture(q).toDataURL('image/png')", q)
                crop = key in extra or info.get("pair") == "c8a8"
                frames = new.evaluate(COMPARE, dict(q=q, prior=prior, title=title, crop=crop))
                for i, data in enumerate(frames):
                    filename = ("crop-" if i else "") + f"{mode.lower()}-{key}.jpg"
                    image = base64.b64decode(data, validate=True)
                    (output / filename).write_bytes(image)
                    photos[filename] = hashlib.sha256(image).hexdigest()
            print(mode, len(poses), "camera comparisons", flush=True)
    write(output / "kitewire-gallery.json", dict(
        world=WORLD, builds=builds, geometry=geometry, details=details, poses=poses,
        photos=list(photos), sha256=photos, alternateMasks=comparison, soarToSafePixels=flags,
        methods=[
            "Native 60 Hz aiming, rivals presented from 20 Hz observations. Each half of the "
            "1282 by 400 comparison shows a 1280 by 720 game render scaled to 640 by 360. "
            "Crops show the central 320 by 180 pixels instead. First-person equipment omitted.",
            "Explore stops use the exported camera and 2x setting with motion reduced at 5000 ms.",
            "The final flag comparison counts full-resolution pixels changing by at least 32 "
            "in one RGB channel between the soar and safe stops.",
            "The A1 and C3 controls render the intended rival and parked recipient only. "
            "Native occupied shots identify the recipient. WebGL masks measure the intended "
            "rival alone, the rival alongside the parked actor, and that actor alongside the rival. "
            "Mask SHA-256, unobstructed counts and on-body colour presence must match both builds.",
            "Bench controls place the observer at the ground stop and the rival at x -5.33, "
            "in nine 40 cm steps centred on the bench, both teams and all stance pairs. "
            "These are staged poses on free ground, separate from the native walking samples."]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before")
    parser.add_argument("after")
    parser.add_argument("output", type=Path)
    parser.add_argument("--nav", type=Path, required=True)
    args = parser.parse_args()
    compare(args.before, args.after, args.nav, args.output)
