"""Measure cold and later uncached weapon draws in a fresh browser page for every lead slot."""
from argparse import ArgumentParser
import json
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright
import verify_web_package as package


SLOTS = (19, 20, 30, 33)
DRAW = """async ({team,width,painted,slots})=>{
  const {HeldDeviceView}=await import('/loadout-view.js');
  const {playableTiles}=await import('/assets/loadout/ui/device-tiles.js');
  const {finishFamily}=await import('/assets/arda/devices/finishes/registry.js');
  const c=document.createElement('canvas');
  c.width=width;c.height=width*9/16;
  const ctx=c.getContext('2d',{willReadFrequently:true}),view=new HeldDeviceView(),rows=[];
  async function sha(canvas){
    const data=canvas.getContext('2d').getImageData(0,0,canvas.width,canvas.height).data;
    const hash=await crypto.subtle.digest('SHA-256',data);
    return Array.from(new Uint8Array(hash),n=>n.toString(16).padStart(2,'0')).join('');
  }
  for(const slot of slots){
    const tile=playableTiles.find(t=>t.slot===slot);
    const skin=painted?finishFamily(tile.key).finishes[0].id:tile.key+'-base';
    const p={id:'C',team,modelId:'fitter',activeSlot:slot,activeSkinId:skin,deviceKey:tile.key,
      spawnSequence:1,pulseSequence:0,lastLongUse:null,x:0,y:0,z:0,grounded:true};
    ctx.clearRect(0,0,c.width,c.height);
    const tick=10+rows.length*1000;
    const start=performance.now();
    const kick=view.observe(p,tick),frame=view.frame(ctx,p,tick,1,kick);
    view.draw(ctx,p,tick,1,kick,frame);
    const elapsed=performance.now()-start;
    // Measure synchronous preparation and submission only. Both the full
    // sprite and the actual displayed hand pose are checked after the timer.
    const {surface,scale,longTip}=frame.sprite;
    if(scale!==(width===1280?720:512)||!ctx.getTransform().isIdentity)throw Error('sprite '+slot);
    rows.push({slot,skin,scale,team,position:rows.length,tip:longTip,ms:+elapsed.toFixed(3),
      sprite:await sha(surface),frame:await sha(c)});
  }
  return rows;
}"""


def capture(browser, url):
    rows = []
    # Each group uses a new browser context, hence no JS module or hand cache.
    # Rotate the order so each item leads once in each team, size and finish.
    for index in range(32):
        width = (1280, 640)[index % 2]
        team = ('cyan', 'amber')[index//2 % 2]
        painted = bool(index//4 % 2)
        offset = (index + index//2 + index//8) % 4
        slots = SLOTS[offset:] + SLOTS[:offset]
        page = browser.new_page(viewport=dict(width=width, height=width*9//16))
        page.goto(url+'/health')
        samples = page.evaluate(DRAW, dict(width=width, team=team, painted=painted, slots=slots))
        page.close()
        assert tuple(r['slot'] for r in samples) == slots
        rows.extend(samples)
        if index % 8 == 7:
            print(index+1, 'pages', len(rows), 'draws', flush=True)
    assert len({(r['scale'], r['team'], r['skin'], r['position']) for r in rows}) == len(rows) == 128
    assert len({r['sprite'] for r in rows}) == 32
    return rows


def summary(rows):
    grouped = {}
    for scale in (512, 720):
        for first in (True, False):
            times = [r['ms'] for r in rows if r['scale'] == scale and (r['position'] == 0) == first]
            assert len(times) == (16 if first else 48)
            group = str(scale) + ('-first' if first else '-later')
            grouped[group] = dict(count=len(times), medianMs=round(median(times), 3), maxMs=max(times))
    return grouped


def run(game, out, compare):
    out.mkdir(parents=True, exist_ok=False)
    web = game/'wwwroot'
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        with package.local_game(root, game, package.environment(root)) as server:
            with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
                rows = capture(browser, f'http://127.0.0.1:{server.port}')
                report = dict(chrome=browser.version, reference=not compare,
                              server=package.sha((game/package.DLL).read_bytes()),
                              client=package.sha((web/'loadout-view.js').read_bytes()),
                              studio=package.sha((web/'assets/arda/devices/studio.js').read_bytes()),
                              summary=summary(rows), rows=rows)
    (out/'results.json').write_bytes((json.dumps(report, indent=2)+'\n').encode())
    print(json.dumps(report['summary'], indent=2))
    if compare:
        previous = json.loads((compare/'results.json').read_bytes())
        assert previous['reference'] and previous['chrome'] == report['chrome']
        for a, b in zip(previous['rows'], rows, strict=True):
            for key in ('position', 'slot', 'skin', 'scale', 'team', 'tip', 'sprite', 'frame'):
                assert a[key] == b[key], (key, b['skin'], b['team'], b['scale'], b['position'])
        print('Matched 128 full sprites, frames and tip coordinates')


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('game', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('--compare', type=Path)
    args = parser.parse_args()
    package.require(__debug__, 'Use Python assertions')
    run(args.game.resolve(), args.out.resolve(), args.compare)
