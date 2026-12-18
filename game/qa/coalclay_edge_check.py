"""Check depth at the old empty Coalclay headings and the new crew stop."""
import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright

from frontline_render_check import OPEN, write
from rosevault_fallback_check import DECODE


MEASURE = """async poses=>{
  const arena=await(await fetch('/api/arena?world=gyumri')).json();
  const start=performance.now();
  await view.setArena(arena);
  const prepared=performance.now();
  if(view.depot)throw Error('Expected Canvas');
  const camera={id:'first-approach',...(await import('/assets/sector-profiles.js')).approaches.gyumri};
  const first=performance.now();
  view.render(camera,[],camera.yaw,4500,false);
  const submitted=performance.now();
  view.ctx.getImageData(400,225,1,1);
  const done=performance.now();
  const surfaces=[];
  for(const [name,p] of Object.entries(poses)){
    view.exploreMagnified=true;
    view.render({...p,id:camera.id,y:0,crouching:true},[],p.yaw,4500,false);
    const {depth,w,h}=view.software;
    const pixels=depth.reduce((sum,d)=>sum+(d>0),0);
    surfaces.push({name,pixels,width:w,height:h});
  }
  return {revision:arena.mapRevision,prepareMs:+(prepared-start).toFixed(2),
    firstRenderMs:+(submitted-first).toFixed(2),readbackMs:+(done-submitted).toFixed(2),surfaces};
}"""


def compare(before, after, output, same_depth=False):
    poses = dict(west=dict(x=-25.33, z=-19.032, yaw=4.023461),
                 north=dict(x=-25.33, z=-19.032, yaw=5.603461),
                 yard=dict(x=-24.55, z=-18.39, yaw=4.023461))
    trials = []
    with sync_playwright() as driver, driver.chromium.launch(channel='chrome', args=['--disable-webgl']) as browser:
        for pair in range(4):
            for edition, host in [('before', before), ('after', after)][::1 if pair % 2 == 0 else -1]:
                page = browser.new_page()
                try:
                    page.goto(host.rstrip('/') + '/health')
                    page.evaluate(OPEN)
                    page.evaluate(DECODE)
                    record = page.evaluate(MEASURE, poses)
                    for shot in record['surfaces']:
                        if same_depth or edition == 'after':
                            assert shot['pixels'] > shot['width'] * shot['height'] * .5, shot
                        elif shot['name'] in ('west', 'north'):
                            assert shot['pixels'] == 0, shot
                    trials.append(dict(pair=pair + 1, edition=edition, **record))
                finally:
                    page.close()
        for edition in ('before', 'after'):
            rows = [r for r in trials if r['edition'] == edition]
            assert len({r['revision'] for r in rows}) == 1
            assert all(r['surfaces'] == rows[0]['surfaces'] for r in rows)
            print(edition, rows[0]['surfaces'])
        if same_depth:
            assert trials[0]['surfaces'] == trials[1]['surfaces'], 'Changed depth counts'
        output.parent.mkdir(exist_ok=True, parents=True)
        write(output, dict(browser=browser.version, poses=poses, trials=trials,
                           method='Four alternating pairs with a fresh browser context each time. Prepare includes '
                                  'scene load and image decoding. First render includes software geometry preparation '
                                  'at the van. Count nonzero depth pixels crouched at 2×. Readback is timed separately. '
                                  'The browser process, HTTP server and system caches may be warm.'))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('output', type=Path)
    parser.add_argument('--same-depth', action='store_true',
                        help='Compare two furnished yards. Require identical nonzero coverage counts.')
    options = parser.parse_args()
    compare(options.before, options.after, options.output, options.same_depth)
