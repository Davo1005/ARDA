"""Replay fixed MP5-SD and UMP-45 snapshots through the deployed first-person renderer."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
import verify_web_package as package

PHASES = {'start': 0, 'early': 18, 'lift': 31, 'peak': 44, 'mid': 62, 'late': 78,
          'finish': 100, 'interrupted': None}
MODELS = {24: 'mp5-sd', 26: 'ump-45'}
TEAMS = ('cyan', 'amber')
SCALES = (720, 512)

# The server controls firing and ammunition. Only the inputs to the public hand
# renderer are sampled here. Observe which worker buffers become sprite canvases
# and check their identity at the final draw, including after a cancellation.
PROBE = """async ({mode,team,scale,phases,full})=>{
  const check=(ok,msg)=>{if(!ok)throw Error(msg)};
  const tracked=new WeakSet(), workers=new WeakSet();
  const put=CanvasRenderingContext2D.prototype.putImageData;
  let sent=0, received=0, writes=0;
  if(mode==='sync')window.Worker=undefined;
  else window.Worker=class extends Worker{
    constructor(...args){
      super(...args);
      check(new URL(args[0],location.href).pathname.endsWith('/reload-worker.js'),'unexpected worker');
      this.addEventListener('message',({data})=>{
        for(const layer of ['magazine','receiver','support'])tracked.add(data[layer].pixels.buffer);
        received++;
      });
    }
    postMessage(...args){sent++;return super.postMessage(...args)}
  };
  CanvasRenderingContext2D.prototype.putImageData=function(im,...args){
    if(tracked.has(im.data.buffer)){workers.add(this.canvas);writes++}
    return put.call(this,im,...args);
  };
  const {HeldDeviceView}=await import('/loadout-view.js');
  const {playableTiles}=await import('/assets/loadout/ui/device-tiles.js');
  const {finishFamily}=await import('/assets/arda/devices/finishes/registry.js');
  const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
  check(reduced===(mode==='reduced'),'motion preference');
  const w=scale===720?1280:640,h=w*9/16;
  function canvas(width,height){
    const c=document.createElement('canvas'); c.width=width;c.height=height;
    return c.getContext('2d',{willReadFrequently:true});
  }
  const ctx=canvas(w,h), missing=canvas(w,h);
  const capture=mode!=='sync'&&scale===720;
  const sheet=capture?canvas(1600,1280):null;
  if(capture){
    sheet.fillStyle='#111d27';sheet.fillRect(0,0,1600,1280);
    sheet.font='600 16px Segoe UI';
  }
  let layers;
  const draw=ctx.drawImage.bind(ctx);
  ctx.drawImage=(...args)=>{layers.push({matrix:ctx.getTransform(),args});draw(...args)};
  const rows=[];
  const round=v=>+v.toFixed(2);
  const hex=buf=>Array.from(new Uint8Array(buf),v=>v.toString(16).padStart(2,'0')).join('');
  const digest=async rgba=>hex(await crypto.subtle.digest('SHA-256',rgba));
  function measure(rgba,bounds){
    let clear=Infinity,count=0,visible=0;
    let x0=w,y0=h,x1=0,y1=0;
    // Count magazine pixels which actually survive the glove and receiver,
    // rather than every texel in the off-screen magazine surface.
    let removed;
    if(layers.length===3){
      missing.clearRect(0,0,w,h);
      for(const {matrix,args} of layers.slice(1)){
        missing.setTransform(matrix);missing.drawImage(...args);
      }
      missing.resetTransform();
      removed=missing.getImageData(0,0,w,h).data;
    }
    for(let a=3;a<rgba.length;a+=4){
      if(rgba[a]<96)continue;
      const i=a>>2;
      const x=i%w,y=Math.floor(i/w);
      x0=Math.min(x0,x);y0=Math.min(y0,y);x1=Math.max(x1,x+1);y1=Math.max(y1,y+1);
      clear=Math.min(clear,(x-w/2)**2+(y-h/2)**2);
      count++;
      if(removed&&Math.abs(rgba[a]-removed[a])>64)visible++;
    }
    bounds.push(x0,y0,x1,y1);
    return [count,round(Math.sqrt(clear)),visible];
  }
  for(const [n,slot] of [24,26].entries()){
    const tile=playableTiles.find(t=>t.slot===slot),duration=n?1160:1100,capacity=n?16:18;
    const designs=full?finishFamily(tile.key).finishes:[];
    for(const design of [null,...designs]){
      const id=design?.id??tile.key+'-base';
      const player={id:'C',team,modelId:'fitter',activeSlot:slot,deviceKey:tile.key,activeSkinId:id,
        spawnSequence:1,pulseSequence:0,lastLongUse:null,x:0,y:0,z:0,grounded:true};
      const view=new HeldDeviceView();
      let surfaces,first,job=sent;
      function render(time,remaining,seq,done){
        const longAmmo=Object.freeze({capacity,loaded:done?capacity:4,reserve:done?capacity+4:2*capacity,
          reloading:remaining>0,reloadDurationMs:duration,reloadRemainingMs:remaining,
          reloadStartedSequence:seq,reloadCompletedSequence:done,emptySequence:0});
        const p={...player,longAmmo},k=view.observe(p,time),f=view.frame(ctx,p,time,1,k);
        ctx.clearRect(0,0,w,h);layers=[];
        view.draw(ctx,p,time,1,k,f);
        check(ctx.getTransform().isIdentity&&f.sprite.scale===scale,'transform or scale');
        if(!first)first=f.sprite;
        check(first===f.sprite,'lost cached sprite');
        if(layers.length===3){
          const bundle=f.sprite.reloadLayers();
          check(!surfaces||surfaces===bundle,'rebuilt layers');
          surfaces=bundle;
          for(const [i,name] of ['magazine','receiver','support'].entries()){
            const src=layers[i].args[0];
            check(src===bundle[name]&&workers.has(src)===(mode==='worker'),'layer '+id+' '+name);
          }
        }else check(layers.length===1&&layers[0].args[0]===f.sprite.surface,'stale surface');
        return f;
      }
      render(0,0,0,0);
      if(sent!==job){
        const end=performance.now()+8000;
        while(received<sent&&performance.now()<end)await new Promise(r=>setTimeout(r,5));
        check(received===sent&&writes===sent*3,'worker receipt');
      }
      const hashes=[],counts=[],metrics=[],exposed=[],bounds=[];
      const entries=Object.entries(phases);
      const order=entries.map((_,i)=>i);
      // Exercise a cancellation before the fresh sequence completes. Keep sheet order.
      order.unshift(order.pop());
      for(const i of order){
        const [tag,progress]=entries[i];
        if(progress===null){
          // An initial reload is canceled on the very next frame at peak drop.
          render(100,Math.round(.56*duration),1,0);
          render(116,0,1,0);
        }else{
          const elapsed=Math.round(duration*progress/100);
          render(200+elapsed,duration-elapsed,2,Number(progress===100));
        }
        const rgba=ctx.getImageData(0,0,w,h).data;
        hashes[i]=await digest(rgba);
        counts[i]=layers.length;
        if(!design||tag==='lift'||tag==='peak')metrics[i]=measure(rgba,bounds[i]=[]);
        if(tag==='lift'||tag==='peak')exposed.push(metrics[i][2]);
        if(!design){
          if(capture){
            const x=(i%4)*400+6,y=320*(n*2+Math.floor(i/4));
            sheet.fillStyle='#83939a';sheet.fillRect(x,y+36,388,274);
            sheet.drawImage(ctx.canvas,600,240,680,480,x,y+36,388,274);
            sheet.fillStyle=team==='cyan'?'#b8e6f0':'#f4cc91';
            sheet.fillText(tile.name+'   /   '+team+'   /   '+tag+(progress===null?'':'  '+progress+'%'),x+4,y+24);
          }
        }
      }
      rows.push({slot,id,hashes,counts,exposed,...(!design?{metrics,bounds}:{})});
    }
  }
  return {rows,worker:[sent,received,writes],sheet:sheet?.canvas.toDataURL('image/webp',.96)};
}"""


def probe(browser, url, mode, team, scale, full=True):
    motion = 'reduce' if mode == 'reduced' else 'no-preference'
    with browser.new_page(reduced_motion=motion) as page:
        page.goto(url+'/health')
        return page.evaluate(PROBE, dict(mode=mode, team=team, scale=scale, phases=PHASES, full=full))


def compare_row(old, new):
    assert old['id'] == new['id'] and old['slot'] == new['slot']
    for i, tag in enumerate(PHASES):
        if tag in ('start', 'finish', 'interrupted'):
            # The extended cuff changes the sprite's raster height, which can
            # affect subpixel sampling even at rest. Compare its footprint here.
            if 'metrics' in new:
                assert old['metrics'][i] == new['metrics'][i], (tag, new['id'])
                assert old['bounds'][i] == new['bounds'][i], (tag, new['id'])
        else:
            assert old['hashes'][i] != new['hashes'][i], (tag, new['id'])


def capture(game, out, receipt, previous):
    from playwright.sync_api import sync_playwright

    record = json.loads(receipt.read_bytes())
    assert package.sha((game/'SHA256SUMS').read_bytes()) == record['inventorySha256']
    expected = {line[66:]:line[:64] for line in (game/'SHA256SUMS').read_text('utf8').splitlines()}
    expected['SHA256SUMS'] = record['inventorySha256']
    assert package.hashes(game) == expected and expected[package.DLL] == record['serverSha256']
    reference = previous is None
    report = dict(commit=record['commit'], archiveSha256=record['sha256'], reference=reference,
                  phases=PHASES, images={}, groups=[])
    out.mkdir(parents=True, exist_ok=False)
    with TemporaryDirectory() as tmp, sync_playwright() as pw:
        work = Path(tmp)
        with package.local_game(work, game, package.environment(work)) as server, pw.chromium.launch(
                channel='chrome', args=['--mute-audio', '--disable-background-networking']) as browser:
            report['chrome'] = browser.version
            url = 'http://127.0.0.1:'+str(server.port)
            for scale in SCALES:
                for team in TEAMS:
                    results = {}
                    for mode in ('worker', 'reduced') if reference else ('worker', 'reduced', 'sync'):
                        row = probe(browser, url, mode, team, scale)
                        if image := row.pop('sheet', None):
                            name = f'{team}-{mode}.webp'
                            raw = b64decode(image.split(',')[1])
                            (out/name).write_bytes(raw)
                            report['images'][name] = package.sha(raw)
                        results[mode] = row
                    normal = results['worker']['rows']
                    if not reference:
                        assert results['sync']['rows'] == normal, (team,scale,'CPU/worker mismatch')
                    for animated, still in zip(normal, results['reduced']['rows'], strict=True):
                        assert animated['id'] == still['id']
                        assert [animated['hashes'][0]]*len(PHASES) == still['hashes']
                        assert still['counts'] == [1]*len(PHASES)
                    group = dict(team=team, scale=scale, workers={k:r['worker'] for k,r in results.items()},
                                 rows=normal, static=len(normal)*len(PHASES),
                                 parity=0 if reference else len(normal)*len(PHASES))
                    report['groups'].append(group)
                    print(team,scale,'checked',len(normal),'appearances.',flush=True)
    assert package.hashes(game) == expected
    verify(report, previous)
    (out/'summary.json').write_bytes((json.dumps(report, indent=2)+'\n').encode())


def verify(report, previous=None):
    """Check the public summary, optionally against a previous build, without Chrome."""
    assert report['phases'] == PHASES
    assert re.fullmatch('[0-9a-f]{40}', report['commit'])
    assert re.fullmatch('[0-9a-f]{64}', report['archiveSha256'])
    reference = report['reference']
    if previous:
        verify(previous)
        assert previous['reference'] and not reference and previous['chrome'] == report['chrome']
    assert set(report['images']) == {f'{t}-{m}.webp' for t in TEAMS for m in ('worker','reduced')}
    assert all(re.fullmatch('[a-f0-9]{64}', digest) for digest in report['images'].values())
    order = [(scale, team) for scale in SCALES for team in TEAMS]
    ids = []
    for index, ((scale, team), group) in enumerate(zip(order, report['groups'], strict=True)):
        assert (group['scale'], group['team']) == (scale, team)
        assert group['static'] == 22*len(PHASES)
        assert group['parity'] == (0 if reference else group['static'])
        zero = [0, 0, 0]
        assert group['workers'] == (dict(worker=zero, reduced=zero) if reference else
                                    dict(worker=[22,22,66], reduced=zero, sync=zero))
        rows = group['rows']
        assert len(rows) == len({row['hashes'][0] for row in rows}) == 22
        if not ids:
            ids = [row['id'] for row in rows]
        assert [row['id'] for row in rows] == ids and len(set(ids)) == 22
        for n, row in enumerate(rows):
            slot = row['slot']
            assert slot == (24 if n < 11 else 26)
            assert row['counts'] == ([1]*8 if reference else [1,3,3,3,3,3,1,1])
            values = row['hashes']
            assert len(values) == len(PHASES) and values[0] == values[6] == values[7]
            assert all(re.fullmatch('[0-9a-f]{64}', v) for v in values)
            assert len(set(values)) == (5 if reference else 6)
            lift, peak = row['exposed']
            assert peak == 0 and (lift == 0 if reference else lift > 100)
            if n%11 == 0:
                assert row['id'] == MODELS[slot]+'-base'
                metrics = row['metrics']
                assert len(metrics) == 8 and metrics[0] == metrics[6] == metrics[7]
                assert row['exposed'] == [metrics[2][2], metrics[3][2]]
                assert all(area > 10000 and clear >= 12 for area, clear, _ in metrics)
                w, h = (1280, 720) if scale == 720 else (640, 360)
                bounds = row['bounds']
                assert len(bounds) == 8 and bounds[0] == bounds[6] == bounds[7]
                assert all(0 < x0 < x1 <= w and 0 < y0 < y1 <= h for x0, y0, x1, y1 in bounds)
            if previous:
                compare_row(previous['groups'][index]['rows'][n], row)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('game', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('--receipt', type=Path, required=True)
    parser.add_argument('--compare', type=Path, help='Earlier summary.json for a split reload comparison')
    parser.add_argument('--offline', action='store_true')
    args = parser.parse_args()
    if not __debug__:
        parser.error('Enable Python assertions.')
    before = json.loads(args.compare.read_bytes()) if args.compare else None
    if args.offline:
        receipt = json.loads(args.receipt.read_bytes())
        report = json.loads((args.out/'summary.json').read_bytes())
        assert report['commit'] == receipt['commit'] and report['archiveSha256'] == receipt['sha256']
        verify(report, before)
        for name, digest in report['images'].items():
            assert sha256((args.out/name).read_bytes()).hexdigest() == digest
    else:
        capture(args.game.resolve(), args.out, args.receipt, before)
    print('Verified 88 appearances, eight poses each, and reduced motion.')
