"""Check the occupied Ink Junction sightlines against a fresh --ink-room-damage report."""
import argparse
import json
import math
from pathlib import Path

from playwright.sync_api import sync_playwright

from coil_start_check import LOAD
from frontline_render_check import OPEN, write


# Keep scene and bystander depth. Clear only colour just before drawing the
# victim. The second pass verifies that the actor is present without cover.
SAMPLE = """({camera, target, others, smooth}) => {
  const r=view.depot, gl=r.gl, rig=r.mechanics, draw=rig.draw;
  const ctx=document.createElement("canvas").getContext("2d",{willReadFrequently:true});
  ctx.canvas.width=360;
  ctx.canvas.height=204;
  const rows=[];
  let clearDepth=false, calls;
  r.smoothSmallScreens=smooth;
  try {
    rig.draw=function(input, peers, ...args){
      calls++;
      if(!clearDepth)draw.call(this,input,peers.filter(p=>p.id!==target.id),...args);
      gl.clear(gl.COLOR_BUFFER_BIT | (clearDepth ? gl.DEPTH_BUFFER_BIT : 0));
      return draw.call(this,input,peers.filter(p=>p.id===target.id),...args);
    };
    for(const tier of [1,.5,0]){
      const counts=[];
      for(clearDepth of [false,true]){
        calls=0;
        ctx.clearRect(0,0,360,204);
        r.lastView=null;
        r.environmentDetail=tier;
        if(!r.draw(ctx,camera,[...others,target],camera.yaw,4500,255,
                   boardingEyeHeight(camera),[],view.floorAt.heightAt) || !calls)
          throw Error("No player pass");
        const pixels=ctx.getImageData(0,0,360,204).data;
        let count=0;
        for(let i=3;i<pixels.length;i+=4)if(pixels[i])count++;
        counts.push(count);
      }
      if(!counts[1] || counts[0]>counts[1])throw Error("Invalid depth control");
      rows.push(counts[0]);
    }
  } finally {
    rig.draw=draw;
  }
  if(gl.getError()!==gl.NO_ERROR)throw Error("WebGL failure");
  return rows;
}"""


def poses(report, seats, keys):
    selected = {}
    for row in report['after']['damage']:
        if row['fixture'] != 'uniformWayfinder':
            continue
        pose = row['pose']
        shooter, victim = pose['shooter'], row['victim']
        if victim != pose['target']:
            continue
        stance = ''.join('C' if pose[role + 'Crouched'] else 'S' for role in ('shooter', 'target'))
        for i in row['aimIndices']:
            key = f'{shooter}>{victim}/{stance}/{i}'
            if key not in keys:
                continue
            actors = {tag: dict(**state, id=tag, team=team, modelId='wayfinder', activeSlot=19,
                                y=0, grounded=True, walkPhase=0, walkAmount=0, crouching=False)
                      for team, starts in seats.items() for n, state in enumerate(starts, 1)
                      for tag in [team[0] + str(n)]}
            camera, target = actors.pop(shooter), actors.pop(victim)
            dx, dz = target['x'] - camera['x'], target['z'] - camera['z']
            length = math.hypot(dx, dz)
            aim = report['aims'][i]
            offset = aim['metres']
            turn = (math.asin(offset / length) if aim['sweep'] == 'chord'
                    else math.atan2(offset, length))
            camera.update(crouching=stance[0] == 'C', yaw=math.atan2(dx, dz) + turn)
            target.update(crouching=stance[1] == 'C', id='porter')
            selected[key] = dict(camera=camera, target=target, others=list(actors.values()))
    assert set(selected) == set(keys), set(keys) - set(selected)
    return selected


def check(before, after, damage, output):
    report = json.loads(damage.read_bytes())
    assert report['world'] == 'melbourne' and report['comparison']['passed']
    assert report['before']['damage'] == report['after']['damage']
    archive = Path(__file__).resolve().parents[1] / 'verification/arda-worlds/loomlight/ink-pilot.json'
    # The 2×2 trial lost CC/95 while recovering every historical miss.
    keys = json.loads(archive.read_bytes())['keys'] + ['c5>a5/CS/104', 'c5>a5/CC/95']
    results = {}
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        for stage, url in [('before', before), ('after', after)]:
            page = browser.new_page()
            page.goto(url.rstrip('/') + '/health')
            page.evaluate(OPEN)
            info = page.evaluate(LOAD, 'melbourne')
            assert info['revision'] == report[stage]['mapRevision']
            views = poses(report, info['spawns'], keys)
            results[stage] = {key: page.evaluate(SAMPLE, {**views[key], 'smooth': True}) for key in keys}
            page.close()
    counts = {stage: sum(all(row) for row in views.values()) for stage, views in results.items()}
    write(output, dict(method='Occupied Wayfinder target pixels per High, Balanced and Low tier at '
                             '360 by 204 with smoothing enabled. Compare actual damaging angles.',
                       counts=counts, **results))
    print(counts)
    assert counts['after'] == len(keys) == 25


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('damage', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    check(args.before, args.after, args.damage, args.output)
