"""Measure Opal's fallback renderer on archived gameplay poses, alternating build order."""
import argparse
import hashlib
import json
import math
import statistics
from pathlib import Path

from prismline_visibility import controls, open_game, sync_playwright

PREPARE = """({width,height,poses})=>{
  view.canvas.style.cssText='width:'+width+'px;height:'+height+'px;display:block';
  view.depot=null;
  view.environmentDetail=1;
  view.smoothSmallScreens=false;
  window.bench=function(count, parked) {
    const times=[];
    for(let i=0;i<count;i++){
      const q=poses[parked?1:i%poses.length];
      view.movement.reset();
      const start=performance.now();
      view.render(q.camera,q.actors,q.camera.yaw,q.timeMs,true,[],[],[],null);
      times.push(performance.now()-start);
    }
    return times;
  };
  bench(12,false);
  const sw=view.software;
  if(sw.w!==width || sw.h!==height)throw Error('Unexpected software resolution');
  return {width,height,focus:sw.focus||null,depthSamples:sw.depth.length};
}"""

AUDIT = """async ({poses,focus})=>{
  // Compare the central rays before and after, then verify every colour channel
  // outside the extra sampling area. Repeat each render with a warm static cache.
  const sw=view.software;
  const hash=async a=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',a)),
    n=>n.toString(16).padStart(2,'0')).join('');
  const checks=[];
  for(const q of poses){
    const render=()=>{
      view.movement.reset();
      view.render(q.camera,q.actors,q.camera.yaw,q.timeMs,true,[],[],[],null);
    };
    sw.cameraKey=null;
    render();
    const cold=await hash(sw.pixels);
    render();
    if(await hash(sw.pixels)!==cold)throw Error('Camera cache changed pixels');
    const n=sw.w*sw.h;
    const outside=sw.pixels.slice(0,n);
    for(let y=focus.top;y<focus.bottom;y++)outside.fill(0,y*sw.w+focus.left,y*sw.w+focus.right);
    checks.push({centreDepth:await hash(sw.depth.subarray(0,n)),outside:await hash(outside)});
  }
  return checks;
}"""


def profile(samples):
    return dict(frames=len(samples), median=round(statistics.median(samples), 3),
                p95=round(sorted(samples)[math.ceil(len(samples)*.95)-1], 3),
                ms=[round(t, 3) for t in samples])


def measure(browser, urls, poses, size, rounds):
    pages = {}
    reports = {}
    keys = ('before', 'after')
    for name in keys:
        page, rev = open_game(browser, urls[name])
        response = page.request.get(urls[name].rstrip('/')+'/world-renderer.js')
        assert response.ok
        reports[name] = dict(revision=rev, sha256=hashlib.sha256(response.body()).hexdigest(),
                             **page.evaluate(PREPARE, dict(width=size[0], height=size[1], poses=poses)))
        pages[name] = page
    a, b = reports.values()
    assert a['revision'] == b['revision'] and a['sha256'] != b['sha256']
    focus = b['focus']
    assert not a['focus'] and b['depthSamples'] == a['depthSamples'] + 2 * focus['width']**2
    checks = [page.evaluate(AUDIT, dict(poses=poses, focus=focus)) for page in pages.values()]
    assert checks[0] == checks[1], 'Original depth or peripheral colour changed'
    for mode, parked in [('moving', False), ('parked', True)]:
        times = {name: [] for name in keys}
        for i in range(rounds):
            for name in (keys if i % 2 == 0 else keys[::-1]):
                page = pages[name]
                page.bring_to_front()
                page.evaluate('parked=>bench(4,parked)', parked)
                times[name].extend(page.evaluate('parked=>bench(24,parked)', parked))
        for name in keys:
            reports[name][mode] = profile(times[name])
        print(size, mode, [(t[mode]['median'], t[mode]['p95']) for t in reports.values()], flush=True)
    for page in pages.values():
        page.close()
    return dict(builds=reports, matchingPrimaryRays=checks[0])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before")
    parser.add_argument("after")
    parser.add_argument("output", type=Path)
    parser.add_argument("--rounds", type=int, default=6)
    args = parser.parse_args()
    assert args.rounds >= 2 and args.rounds % 2 == 0
    poses = controls()['poses']
    keys = [f"c6-a7-ab/{seat}/{tick}" for seat in ("c6", "a7") for tick in (388, 389, 390)]
    keys += ['c3-a6-ab/a6/235', 'c3-a6-ab/c3/235']
    urls = dict(before=args.before, after=args.after)
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome", args=["--mute-audio"]) as browser:
        report = dict(browser=browser.version, keys=keys, parked=keys[1], rounds=args.rounds,
                      units="ms of synchronous ArenaView.render, excludes display presentation",
                      sizes=[measure(browser, urls, [poses[k] for k in keys], size, args.rounds)
                             for size in ((640, 360), (360, 204))])
    args.output.write_text(json.dumps(report, indent=2) + '\n', encoding="utf-8")


if __name__ == "__main__":
    main()
