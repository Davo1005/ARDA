"""Check the Five-SeveN and P250 sleeves, paint, shot origin and reload in verified local builds."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bridle_pose import SCALES, TEAMS
import verify_web_package as package

PHASES = ['idle', 'shot', 'kick', 'rest', 'cancel', 'sprint', 'sprint40', 'sprint44', 'sprintCancel',
          'start', 'early', 'lift',
          'hold', 'peak', 'seat', 'late', 'finish']
SAMPLES = [0, 18, 31, 40, 44, 62, 78, 100]
PAINTS = ['five-seven-base', 'five-seven-pomegranate', 'p250-base', 'p250-soda-siphon']
COLUMNS = ['idle', 'lift', 'sprint44', 'seat']
PROBE = """async ({team,scale,reduced,phases,samples,paints,columns})=>{
  const check=(ok,msg)=>{if(!ok)throw Error(msg)};
  const {HeldDeviceView}=await import('/loadout-view.js');
  const {playableTiles}=await import('/assets/loadout/ui/device-tiles.js');
  const {finishFamily}=await import('/assets/arda/devices/finishes/registry.js');
  check(matchMedia('(prefers-reduced-motion: reduce)').matches===reduced,'motion preference');
  const w=scale===720?1280:640,h=w*9/16;
  function canvas(width,height){
    const c=document.createElement('canvas');
    c.width=width;c.height=height;
    return c.getContext('2d',{willReadFrequently:true});
  }
  const ctx=canvas(w,h), sheet=!reduced&&scale===720?canvas(2048,1536):null;
  const hash=async data=>{
    const bytes=new Uint8Array(await crypto.subtle.digest('SHA-256',data));
    return Array.from(bytes,v=>v.toString(16).padStart(2,'0')).join('');
  };
  const draw=ctx.drawImage.bind(ctx);
  let calls=[];
  ctx.drawImage=(...args)=>{calls.push([ctx.getTransform(),...args]);draw(...args)};
  // Trace every opaque lower and right source edge texel through the actual hand transform.
  function edges(surface){
    const a=surface.getContext('2d'),{width,height}=surface;
    const bottom=a.getImageData(0,height-1,width,1).data,right=a.getImageData(width-1,0,1,height).data;
    const ends=[];
    for(let x=0;x<width;x++)if(bottom[4*x+3]>=96)ends.push([x+.5,height]);
    for(let y=0;y<height;y++)if(right[4*y+3]>=96)ends.push([width,y+.5]);
    return ends;
  }
  function exposure(ends,[matrix,src,x,y,width,height]){
    let count=0,depth=0;
    for(const [u,v] of ends){
      const p=matrix.transformPoint({x:x+u*width/src.width,y:y+v*height/src.height});
      if(p.x>=0&&p.x<w&&p.y>=0&&p.y<h){
        count++;
        depth=Math.max(depth,Math.min(w-p.x,h-p.y));
      }
    }
    return [count,Math.round(depth*100)/100];
  }
  function chart(id,tag){
    if(!sheet)return;
    const row=paints.indexOf(id),column=columns.indexOf(tag);
    if(row<0||column<0)return;
    const x=512*column,y=384*row;
    const bg=sheet.createLinearGradient(x,y,x+512,y+384);
    bg.addColorStop(0,'#afbec6');bg.addColorStop(1,'#697e8a');
    sheet.fillStyle=bg;sheet.fillRect(x,y,512,384);
    // Fit the old overhanging cuff as well as the new pose into each comparison tile.
    sheet.imageSmoothingQuality='high';
    sheet.drawImage(ctx.canvas,612,288,576,432,x,y,512,384);
  }
  const rows=[];
  for(const [slot,capacity,duration] of [[18,10,950],[31,11,920]]){
    const tile=playableTiles.find(t=>t.slot===slot);
    for(const design of [null,...finishFamily(tile.key).finishes]){
      const id=design?.id??tile.key+'-base',view=new HeldDeviceView();
      const player={id:'C',team,modelId:'fitter',activeSlot:slot,deviceKey:tile.key,activeSkinId:id,
        spawnSequence:1,pulseSequence:0,lastLongUse:null,x:0,y:0,z:0,grounded:true};
      let sprite,ends;
      const hashes=[],masks=[],clipping=[],area=[],clearance=[],bounds=[];
      let origin;
      async function sample(time,remaining,seq,done=false,save=true){
        const longAmmo={capacity,loaded:done?capacity:5-player.pulseSequence,reserve:done?capacity+4:capacity*2,
          reloading:remaining>0,reloadDurationMs:duration,reloadRemainingMs:remaining,
          reloadStartedSequence:seq,reloadCompletedSequence:Number(done),emptySequence:0};
        const p={...player,longAmmo},k=view.observe(p,time),f=view.frame(ctx,p,time,1,k);
        ctx.clearRect(0,0,w,h);calls=[];
        view.draw(ctx,p,time,1,k,f);
        if(!sprite){
          sprite=f.sprite;
          check(!sprite.reloadLayers&&sprite.scale===scale,'unexpected reload surface');
          ends=edges(sprite.surface);
        }
        check(ctx.getTransform().isIdentity&&sprite===f.sprite&&calls.length===1&&calls[0][1]===sprite.surface,
          'wrong settled layer '+id);
        const take=()=>view.takeCarrierOrigin(ctx,f,{x:0,z:0},0,1.6,w*.8);
        const event=take();
        if(time===40){
          check(event?.sourceId===player.id&&event.pulseSequence===1&&take()===null,'single launch');
          origin=event.from;
        }else check(event===null,'extra launch');
        if(!save)return;
        const tag=phases[hashes.length];
        chart(id,tag);
        clipping.push(exposure(ends,calls[0]));
        const pix=ctx.getImageData(0,0,w,h).data,alpha=new Uint8Array(w*h);
        let count=0,d=Infinity,x0=w,y0=h,x1=0,y1=0;
        for(let i=0;i<alpha.length;i++){
          alpha[i]=pix[4*i+3];
          if(alpha[i]<96)continue;
          const x=i%w,y=(i/w)|0;
          d=Math.min(d,(x-w/2)**2+(y-h/2)**2);
          x0=Math.min(x0,x);x1=Math.max(x1,x+1);y0=Math.min(y0,y);y1=Math.max(y1,y+1);
          count++;
        }
        area.push(count);clearance.push(Math.floor(Math.sqrt(d)));bounds.push([x0,y0,x1,y1]);
        hashes.push(await hash(pix));masks.push(await hash(alpha));
      }
      await sample(0,0,0);
      player.pulseSequence=1;
      player.lastLongUse={sourceId:player.id,slot,pulseSequence:1,outcome:'miss'};
      await sample(40,0,0);
      await sample(80,0,0);
      await sample(250,0,0);
      await sample(300,Math.round(.56*duration),1,false,false);
      await sample(316,0,1);
      // Hit the top of the stride at 40%. Keep stance and gait active through cancellation.
      const hold=Math.round(.40*duration),peak=Math.round(.44*duration);
      player.sprinting=true;
      await sample(500,0,1,false,false);
      player.x+=.15;
      await sample(800+hold-428,0,1);
      for(let dt=0;dt<hold;dt+=40){
        player.x+=.15;
        await sample(800+dt,duration-dt,2,false,false);
      }
      for(const dt of [hold,peak]){
        player.x+=.15;
        await sample(800+dt,duration-dt,2);
      }
      await sample(816+peak,0,2);
      player.sprinting=false;
      await sample(1400,0,2,false,false);
      for(const percent of samples){
        const dt=Math.round(duration*percent/100);
        await sample(1750+dt,duration-dt,3,dt===duration);
      }
      rows.push({slot,id,origin,tip:sprite.longTip,hashes,masks,area,clearance,bounds,clipping});
    }
  }
  return {rows,sheet:sheet?.canvas.toDataURL('image/webp',.985)};
}"""


def capture(game, out, receipt):
    from playwright.sync_api import sync_playwright

    inventory = {line[66:]:line[:64] for line in (game/'SHA256SUMS').read_text('utf8').splitlines()}
    inventory['SHA256SUMS'] = receipt['inventorySha256']
    assert package.hashes(game) == inventory and inventory[package.DLL] == receipt['serverSha256']
    report = dict(commit=receipt['commit'], archiveSha256=receipt['sha256'], phases=PHASES, samples=SAMPLES,
                  columns=COLUMNS, paints=PAINTS, images={}, groups=[])
    out.mkdir(parents=True, exist_ok=False)
    with TemporaryDirectory() as tmp, sync_playwright() as pw:
        root = Path(tmp)
        with package.local_game(root, game, package.environment(root)) as server, pw.chromium.launch(
                channel='chrome', args=['--mute-audio', '--disable-background-networking']) as browser:
            report['chrome'] = browser.version
            for scale in SCALES:
                for team in TEAMS:
                    group = dict(team=team, scale=scale, rows=[])
                    for reduced in (False,True):
                        with browser.new_page(reduced_motion='reduce' if reduced else 'no-preference') as page:
                            page.goto('http://127.0.0.1:'+str(server.port)+'/health')
                            result = page.evaluate(PROBE, dict(team=team, scale=scale, reduced=reduced,
                                phases=PHASES, samples=SAMPLES, paints=PAINTS, columns=COLUMNS))
                        if sheet := result.pop('sheet', None):
                            name = team+'.webp'
                            raw = b64decode(sheet.split(',')[1])
                            (out/name).write_bytes(raw)
                            report['images'][name] = sha256(raw).hexdigest()
                        if not reduced:
                            group['rows'] = result['rows']
                        else:
                            for row, still in zip(group['rows'], result['rows'], strict=True):
                                assert still['id'] == row['id'] and still['tip'] == row['tip']
                                for key in ('hashes','masks','area','bounds','clearance','clipping'):
                                    assert still[key] == [row[key][0]]*len(PHASES), (row['id'],key)
                                row['staticOrigin'] = still['origin']
                            group['static'] = len(result['rows'])*len(PHASES)
                    report['groups'].append(group)
                    print(team, scale, len(group['rows']), flush=True)
    assert package.hashes(game) == inventory
    return report


def verify(report, previous=None):
    """Check a Filament baseline, or a Selvedge report paired with its earlier baseline."""
    if previous is not None:
        verify(previous)
        assert report['chrome'] == previous['chrome']
        assert all(report[k] != previous[k] for k in ('commit', 'archiveSha256'))
    digest = re.compile('[0-9a-f]{64}').fullmatch
    assert re.fullmatch('[0-9a-f]{40}', report['commit']) and digest(report['archiveSha256'])
    assert report['phases'] == PHASES and report['samples'] == SAMPLES
    assert report['paints'] == PAINTS and report['columns'] == COLUMNS
    assert set(report['images']) == {team+'.webp' for team in TEAMS}
    assert all(digest(h) for h in report['images'].values())
    groups = report['groups']
    assert [(g['scale'], g['team']) for g in groups] == [(s,t) for s in SCALES for t in TEAMS]
    ids = [r['id'] for r in groups[0]['rows']]
    assert len(ids) == len(set(ids)) == 22 and set(PAINTS).issubset(ids)
    families = {}
    moving = {'sprint40', 'sprint44', 'early', 'lift', 'hold', 'peak', 'seat', 'late'}
    for index, group in enumerate(groups):
        scale = group['scale']
        rows = group['rows']
        assert [r['slot'] for r in rows] == [18]*11+[31]*11
        assert [r['id'] for r in rows] == ids and group['static'] == len(rows)*len(PHASES)
        width, height = (1280,720) if scale == 720 else (640,360)
        for phase in range(len(PHASES)):
            assert len({r['hashes'][phase] for r in rows}) == 22
        for n, row in enumerate(rows):
            slot = row['slot']
            assert row['id'].startswith('five-seven-' if slot == 18 else 'p250-')
            assert len(row['tip']) == 2 and all(0 < n < scale for n in row['tip'])
            for k in ('origin', 'staticOrigin'):
                x,y,z = row[k]
                assert 0 < x < .2 and 1.4 < y < 1.6 and z == .75
            assert row['origin'] != row['staticOrigin']
            family = [row[k] for k in ('masks', 'tip', 'origin', 'staticOrigin', 'clipping')]
            assert families.setdefault((scale, slot), family) == family
            for key in ('hashes', 'masks'):
                values = row[key]
                assert len(values) == len(PHASES) and all(digest(h) for h in values)
                # Recoil settles, cancellation restores the idle pose and the turn plateaus at 31–44%.
                assert [values.index(v) for v in values] == [0,1,2,0,0,5,6,7,8,0,10,11,11,11,14,15,0]
            for phase, bounds, area, clear, clip in zip(PHASES, row['bounds'], row['area'],
                                                       row['clearance'], row['clipping'], strict=True):
                x0,y0,x1,y1 = bounds
                assert 0 < x0 < x1 <= width and 0 < y0 < y1 == height
                assert 9000 < area <= (x1-x0)*(y1-y0) and clear >= 60
                if scale == 720 and phase in COLUMNS:
                    assert 612 < x0 < x1 < 1188 and y0 > 288
                if previous is None and phase in ('sprint40', 'sprint44'):
                    assert clip[0] > 0 and clip[1] > 0, (row['id'], phase, 'baseline did not reproduce')
                else:
                    assert clip == [0,0], (row['id'], phase, clip)
            if previous is not None:
                old = previous['groups'][index]['rows'][n]
                assert all(old[k] == row[k] for k in ('slot','id','tip','origin','staticOrigin'))
                for j, phase in enumerate(PHASES):
                    for key in ('hashes', 'masks'):
                        changed = old[key][j] != row[key][j]
                        assert changed == (phase in moving), (scale, row['id'], phase, key)


def sheets(report, directory):
    for name, digest in report['images'].items():
        assert sha256((directory/name).read_bytes()).hexdigest() == digest


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('game', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('--receipt', type=Path, required=True)
    parser.add_argument('--compare', type=Path, help='Path to the Filament baseline summary.json for Selvedge')
    parser.add_argument('--offline', action='store_true')
    args = parser.parse_args()
    if not __debug__ or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and keep evidence separate from the extracted game.')
    receipt = json.loads(args.receipt.read_bytes())
    old = json.loads(args.compare.read_bytes()) if args.compare else None
    path = args.out/'summary.json'
    if args.offline:
        report = json.loads(path.read_bytes())
    else:
        report = capture(args.game.resolve(), args.out, receipt)
        path.write_bytes((json.dumps(report, separators=(',', ':'))+'\n').encode())
    assert report['commit'] == receipt['commit'] and report['archiveSha256'] == receipt['sha256']
    verify(report, old)
    sheets(report, args.out)
    if old is not None:
        sheets(old, args.compare.parent)
    print('Verified 88 pistol loadouts, 17 poses each under both motion preferences.')
