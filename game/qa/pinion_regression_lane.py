"""Check both ways around the market corner on the Rosevault walk."""
import math
from pathlib import Path
from sys import argv

from playwright.sync_api import sync_playwright

from frontline_render_check import OPEN, write
from switchyard_cover_check import ACTORS

# Preserve the original WebGL depth test. Fingerprint each resolved actor's alpha
# plane as well as counting covered samples, including the clear-depth control.
MASKS = ACTORS.replace('config =>', 'async config =>').replace(
    "let count=0;", """
    const alpha=new Uint8Array(data.length/4);
    for (let j=0;j<alpha.length;j++) alpha[j]=data[4*j+3];
    const digest=await crypto.subtle.digest("SHA-256",alpha);
    sample[clearDepth?'fullHash':'visibleHash']=Array.from(new Uint8Array(digest),
        v=>v.toString(16).padStart(2,'0')).join('');
    let count=0;
""").replace("team:'cyan'", "team:config.targetTeam").replace(
    "337.5,1.33", "337.5,window.cornerEye(camera)")

SETUP = """async points=>{
  window.cornerEye=(await import('/movement-stance.js')).eyeHeight;
  const map=await (await fetch('/api/arena?world=yerevan')).json();
  await view.setArena(map);
  const floor=points.map(([x,z])=>{
    const gap=Math.min(map.halfSize-Math.max(Math.abs(x),Math.abs(z)),...map.blocks.map(b=>
        Math.max(Math.abs(x-b.x)-b.w/2,Math.abs(z-b.z)-b.d/2)));
    const y=view.floorAt.heightAt(x,z);
    if(gap<=.45||!(Math.abs(y)<.04)) throw Error('bad pose '+[x,z,gap,y]);
    return {x,y,z,gap,material:view.floorAt(x,z)};
  });
  return {revision:map.mapRevision,floor};
}"""


def corner(url, destination):
    pairs = [((-37.45, z), (-42, 37.25)) for z in
             (33.95, 34.35, 34.60, 34.70, 34.75, 34.80, 34.85, 34.90, 35, 35.2, 35.85)]
    pairs.extend([((-37.45, 33.95), (-37.45, 39)), ((-37.45, 38.7), (-39.43, 35.86)),
                  ((-37.45, 35.85), (-44, 35.85)), ((-39.43, 37.90), (-39.43, 29.30))])
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as chrome:
        page = chrome.new_page()
        page.goto(url.rstrip('/')+'/health')
        page.evaluate(OPEN)
        info = page.evaluate(SETUP, sorted({p for ab in pairs for p in ab}))
        floor = {(p['x'], p['z']): p['y'] for p in info['floor']}
        results = []
        for source, target in pairs:
            for team, (x, z), (u, v) in [('amber', source, target), ('cyan', target, source)]:
                pose = dict(id='observer', x=x, y=floor[(x,z)], z=z, yaw=math.atan2(u-x, v-z))
                for stance in (False, True):
                    config = dict(camera=dict(**pose, crouching=stance), targetTeam=team,
                                  targets=[dict(x=u, z=v, crouching=low) for low in (False, True)])
                    row = page.evaluate(MASKS, config)
                    assert all(s['fullHash'] and s['visibleHash'] and
                               s['silhouette'] >= s['visible'] >= 0 and s['silhouette'] > 0
                               for s in row['samples'])
                    results.append(dict(**row, targetTeam=team))
    assert all(standing['samples'][0]['fullHash'] != low['samples'][0]['fullHash']
               for standing, low in zip(results[::2], results[1::2], strict=True))
    samples = [s for row in results for s in row['samples']]
    empty = sum(s['visible'] == 0 for s in samples)
    clear = sum(s['visible'] == s['silhouette'] for s in samples)
    assert empty > 0 and clear > 0 and clear + empty < len(samples)
    print('Market corner', len(samples), 'occluded', empty, 'full', clear, 'partial', len(samples)-empty-clear)
    write(destination, dict(**info, results=results))


if __name__ == '__main__':
    corner(argv[1], Path(argv[2]))
