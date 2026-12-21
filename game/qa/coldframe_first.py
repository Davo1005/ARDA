"""Replay first foreground draws with cold sprite keys in a packaged player.

A fresh page per viewport and motion setting shares the actual caches between
team swaps. Measure observe, frame and draw submission only, excluding module
downloads, browser presentation, pixel readback and the uncached reference.
"""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from statistics import median
import sys
from tempfile import TemporaryDirectory


SIZES = ((960, 540), (320, 568))
TEAMS = ('cyan', 'amber')
KEYS = ('five-seven', 'm4a4', 'r8-revolver', 'xm1014', 'aug', 'desert-eagle',
        'mp5-sd', 'tec-9', 'ump-45', 'awp', 'mp7', 'famas', 'galil-ar', 'p250',
        'p90', 'ak-47', 'mac-10')
PHASES = ('first', 'swap', 'refinish', 'respawn')


PROBE = """async ({profiles,teams,phases})=>{
  const {HeldDeviceView}=await import('/loadout-view.js');
  const {selectedProp}=await import('/loadout-model.js');
  const {playableTiles,isFirearm}=await import('/assets/loadout/ui/device-tiles.js');
  const {finishFamily}=await import('/assets/arda/devices/finishes/registry.js');
  const {supportForGrip}=await import('/assets/arda/devices/held-firearm.js');
  const {firearmCamera}=await import('/assets/arda/devices/firearm-studio.js');
  const {gloveRig}=await import('/assets/arda/devices/gloves.js');
  const width=innerWidth,height=innerHeight,reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
  const hash=async data=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',data)),
      b=>b.toString(16).padStart(2,'0')).join('');
  const canvas=document.createElement('canvas');
  canvas.width=width;
  canvas.height=height;
  document.body.replaceChildren(canvas);
  const ctx=canvas.getContext('2d',{willReadFrequently:true});
  const guns=playableTiles.filter(tile=>isFirearm(tile.slot));
  const rows=[],images={};
  // Each team/slot/finish tuple is new until respawn. Alternate teams in one
  // realm to expose hand caches keyed by grip or weapon alone.
  for (const gun of guns) for (const team of teams) {
    const next=guns[(guns.indexOf(gun)+1)%guns.length],view=new HeldDeviceView();
    const record={width,height,reduced,team,slot:gun.slot,frames:[]};
    rows.push(record);
    let initial;
    for(const [i,phase] of phases.entries()){
      const {slot,key}=i===1 ? next : gun;
      const skin=i===0||i===3 ? key+'-base' : finishFamily(key).finishes[i-1].id;
      const [capacity,reloadDurationMs]=profiles[slot-18];
      const p={id:'C',team,modelId:'fitter',activeSlot:slot,deviceKey:key,activeSkinId:skin,
        spawnSequence:i===3?2:1,equipSequence:i,pulseSequence:0,lastLongUse:null,
        x:0,y:0,z:0,yaw:0,grounded:true,landingSequence:0,weaponReady:true,
        longAmmo:{loaded:capacity,capacity,reloadDurationMs,reloading:false,emptySequence:0}};
      ctx.clearRect(0,0,width,height);
      const now=1000+i*200,start=performance.now();
      const motion=view.observe(p,now),frame=view.frame(ctx,p,now,1,motion);
      view.draw(ctx,p,now,1,motion,frame);
      const micros=Math.round((performance.now()-start)*1000);
      if(!frame?.sprite.gun || !ctx.getTransform().isIdentity) throw Error(key+' draw');
      const {surface,scale}=frame.sprite;
      if(i===0) initial=surface;
      if((i===3)!==(i>0 && surface===initial)) throw Error(key+' cache');
      const shown=ctx.getImageData(0,0,width,height).data;
      let area=0,clearance=Infinity;
      for(let j=0;j<width*height;j++) if(shown[j*4+3]>=96){
        area++;
        const x=j%width-width/2,y=Math.floor(j/width)-height/2;
        clearance=Math.min(clearance,x*x+y*y);
      }
      // Render a fresh rig without either hand cache, outside the timed path.
      const tool=selectedProp(slot,skin),grip=supportForGrip(slot);
      const camera=firearmCamera(!!grip,tool.mesh.faces.some(f=>f.magazine),scale);
      const expected=camera.render([tool,gloveRig(grip,team)]);
      const actual=surface.getContext('2d').getImageData(0,0,surface.width,surface.height);
      const sprite=await hash(actual.data),reference=await hash(expected.pixels);
      if(sprite!==reference || !area) throw Error([key,skin,team,phase,area,sprite,reference].join(' '));
      record.frames.push({phase,slot,key,skin,model:tool.mesh.id,scale,micros,area,
        clearance:Math.floor(Math.sqrt(clearance)),sprite,reference,display:await hash(shown)});
      if((i===0||i===2) && gun.slot===(team==='cyan'?33:27) && reduced===(width===320)){
        images[team+'-'+gun.slot+'-'+width+'-'+phase+'.webp']=canvas.toDataURL('image/webp',.94).split(',')[1];
      }
    }
  }
  return {rows,images};
}"""


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def run(game, receipt, out):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from playwright.sync_api import sync_playwright
    from verify_web_package import environment, local_game, hashes
    from filament_edges import PROFILES
    inventory = game/'SHA256SUMS'
    assert digest(inventory) == receipt['inventorySha256']
    assert hashes(game) == dict({s[66:]: s[:64] for s in inventory.read_text('utf8').splitlines()},
                                SHA256SUMS=receipt['inventorySha256'])
    out.mkdir(exist_ok=False, parents=True)
    rows, images, errors = [], {}, []
    with TemporaryDirectory() as tmp, sync_playwright() as pw:
        work = Path(tmp)
        with local_game(work, game, environment(work)) as server, pw.chromium.launch(channel='chrome') as browser:
            for (width, height), reduced in product(SIZES, (False, True)):
                page = browser.new_page(viewport=dict(width=width, height=height),
                                        reduced_motion='reduce' if reduced else 'no-preference')
                page.on('pageerror', lambda error: errors.append(str(error)))
                page.goto(f'http://127.0.0.1:{server.port}/health')
                result = page.evaluate(PROBE, dict(profiles=PROFILES, teams=TEAMS, phases=PHASES))
                rows.extend(result['rows'])
                for name, encoded in result['images'].items():
                    assert Path(name).name == name and name not in images
                    (out/name).write_bytes(b64decode(encoded, validate=True))
                    images[name] = digest(out/name)
                page.close()
                assert not errors, errors
            return dict(commit=receipt['commit'], archiveSha256=receipt['sha256'],
                        serverSha256=receipt['serverSha256'], chrome=browser.version,
                        loopbackOnly=True, rows=rows, images=images)


def verify(data, folder):
    expected = set(product(SIZES, (False, True), TEAMS, range(18, 35)))
    timings = {phase: [] for phase in PHASES}
    sprites, finishes = {}, {}
    for row in data['rows']:
        width, height, team, slot = (row[k] for k in ('width', 'height', 'team', 'slot'))
        expected.remove(((width, height), row['reduced'], team, slot))
        frames = row['frames']
        assert tuple(f['phase'] for f in frames) == PHASES
        for i, f in enumerate(frames):
            target = 18 + (slot-17) % 17 if i == 1 else slot
            key = KEYS[target-18]
            assert (f['slot'], f['key']) == (target, key)
            assert f['scale'] == (512 if width == 320 else 720)
            if i in (0, 3):
                assert f['skin'] == key+'-base' and f['model'] == key
            else:
                assert f['skin'] == f['model'] and f['skin'].startswith(key+'-') and f['skin'] != key+'-base'
            assert f['sprite'] == f['reference'] and len(f['sprite']) == len(f['display']) == 64
            assert f['area'] > width*height*.004 and f['clearance'] >= 4, f
            assert f['micros'] >= 0
            timings[f['phase']].append(f['micros'])
            assert finishes.setdefault((target, i), f['skin']) == f['skin']
            identity = (width, team, target, f['skin'])
            assert sprites.setdefault(identity, f['sprite']) == f['sprite']
        for field in ('display', 'sprite'):
            assert frames[0][field] == frames[3][field] and len({f[field] for f in frames}) == 3
    assert not expected and len(sprites) == len(set(sprites.values())) == 204
    names = {f'{team}-{slot}-{width}-{phase}.webp' for team, slot in zip(TEAMS, (33, 27))
             for width, _ in SIZES for phase in ('first', 'refinish')}
    assert set(data['images']) == names
    for name in names:
        assert digest(Path(folder)/name) == data['images'][name]
    return dict(first=len(data['rows']), frames=sum(map(len, timings.values())),
                minArea=min(f['area'] for row in data['rows'] for f in row['frames']),
                minClearance=min(f['clearance'] for row in data['rows'] for f in row['frames']),
                medianUs={k: median(v) for k, v in timings.items()},
                p95Us={k: sorted(v)[(len(v)*95-1)//100] for k, v in timings.items()})


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    for arg in ('game', 'receipt', 'out'):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    if not __debug__ or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and use an unused output directory.')
    report = run(args.game.resolve(), json.loads(args.receipt.read_bytes()), args.out.resolve())
    result = verify(report, args.out)
    (args.out/'summary.json').write_text(json.dumps(report, separators=(',', ':'))+'\n', 'utf8')
    print(result)
