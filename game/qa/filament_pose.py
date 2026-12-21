"""Check every split reload under both motion preferences on a verified local ARDA package."""
from argparse import ArgumentParser
from base64 import b64decode
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import re
from statistics import median
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bridle_pose import PROBE, SCALES, TEAMS
import verify_web_package as package

MODELS = {19:'m4a4', 24:'mp5-sd', 25:'tec-9', 26:'ump-45', 30:'galil-ar', 33:'ak-47'}
DURATIONS = [1200, 1100, 1030, 1160, 1350, 1350]
PHASES = ['idle','cancelled','start','before','first','lift','peak','seat','last','after','finish']
MODES = ('worker', 'sync', 'reduced')
# Which sampled split frames expose magazine pixels beyond the receiver and glove?
# The UMP disappears behind the supporting hand and the Tec-9 stays in shot at peak.
EXPOSED = {slot: ['first', 'lift', 'seat', 'last'] for slot in MODELS}
EXPOSED[25] = ['lift', 'peak', 'seat', 'last']
EXPOSED[26] = ['lift']


def probe():
    # Share Bridle's actual Worker -> ImageData -> drawn canvas identity assertions.
    head, separator, rest = PROBE.partition('  const capture=')
    assert separator and rest.count('    const designs=') == rest.count('      render(0,0,0,0);') == 1
    render = rest[rest.index('    const designs='):rest.index('      render(0,0,0,0);')]
    return head + """  const {firearmHandPose}=await import('/long-emitter-view.js');
  const exposed=""" + json.dumps(EXPOSED) + """;
  const chart=mode==='worker'&&scale===720 ? canvas(2040,1440) : null;
  if(chart){chart.fillStyle='#809198';chart.fillRect(0,0,2040,1440)}
  const hex=b=>Array.from(new Uint8Array(b),v=>v.toString(16).padStart(2,'0')).join('');
  const hash=async a=>hex(await crypto.subtle.digest('SHA-256',a));
  const jsonHash=obj=>hash(new TextEncoder().encode(JSON.stringify(obj)));
  let layers;
  const draw=ctx.drawImage.bind(ctx);
  ctx.drawImage=(...args)=>{layers.push({matrix:ctx.getTransform(),args});draw(...args)};
  const rows=[],timing=[];
  const profiles=[[19,1200,12],[24,1100,18],[25,1030,15],[26,1160,16],[30,1350,16],[33,1350,12]];
  for(const [n,[slot,duration,capacity]] of profiles.entries()){
    const tile=playableTiles.find(t=>t.slot===slot);
    const split=ms=>firearmHandPose(slot,{reloading:true,reloadDurationMs:duration,
      reloadRemainingMs:duration-ms},0,Infinity,Infinity).reach>0;
    let begin=0,end=duration;
    while(begin<duration&&!split(begin))begin++;
    while(end>0&&!split(end))end--;
    check(begin>0&&end>begin,'missing split window');
    const ages=[null,null,0,begin-1,begin,Math.round(duration*.31),Math.round(duration*.44),
      Math.round(duration*.62),end,end+1,duration];
""" + render + """
      const init=performance.now();
      const hashes=[],masks=[],poses=[],counts=[],times=[];
      let prep;
      for(const [i,ms] of ages.entries()){
        const t=performance.now();
        let f;
        if(i===0)f=render(0,0,0,0);
        else if(i===1){
          const t2=performance.now();
          render(100,Math.round(.56*duration),1,0);
          times.push(performance.now()-t2);
          check(layers.length===(reduced?1:3),'missing split before cancellation');
          f=render(116,0,1,0);
        }else f=render(200+ms,duration-ms,2,Number(ms===duration));
        if(i===0){
          const drawn=performance.now();
          while(received<sent&&performance.now()<drawn+8000)await new Promise(r=>setTimeout(r,4));
          check(sent===job+Number(mode==='worker')&&received===sent&&writes===sent*3,'missing reply');
          prep=[drawn-init,performance.now()-drawn];
        }else if(i>=4&&i<=8)times.push(performance.now()-t);
        counts.push(layers.length);
        check(f.sprite.longTip?.every(Number.isFinite),'invalid aim');
        poses.push([f.sprite.longTip,f.pivotX,f.pivotY,f.carryAngle,f.x,f.y,f.unit,
          layers.map(({matrix,args:[src,...args]})=>[src.width,src.height,...args,...matrix.toFloat64Array()])]);
        const rgba=ctx.getImageData(0,0,w,h).data;
        if(!design&&layers.length===3){
          // Replay the two foreground surfaces at identical transforms, omitting the magazine.
          missing.clearRect(0,0,w,h);
          for(const {matrix,args} of layers.slice(1)){
            missing.setTransform(matrix);missing.drawImage(...args);
          }
          missing.resetTransform();
          const clipped=new Uint32Array(missing.getImageData(0,0,w,h).data.buffer);
          const actual=new Uint32Array(rgba.buffer);
          const visible=actual.some((px,j)=>px!==clipped[j]);
          check(visible===exposed[slot].includes(phases[i]),'magazine visibility '+id+' '+phases[i]);
        }
        const alpha=new Uint8Array(w*h);
        for(let a=0;a<alpha.length;a++)alpha[a]=rgba[a*4+3];
        [hashes[i],masks[i]]=await Promise.all([hash(rgba),hash(alpha)]);
        const col=[0,4,5,6,7,8].indexOf(i);
        if(chart&&!design&&col>=0)chart.drawImage(ctx.canvas,600,240,680,480,col*340,n*240,340,240);
      }
      // Cold equip, pending worker wait, first split, five warm splits. No readback in timing.
      timing.push([...prep,...times].map(x=>Math.round(1000*x)));
      rows.push({slot,id,ages,hashes,masks,counts,geometry:await jsonHash(poses),tip:poses[0][0]});
    }
  }
  return {rows,timing,worker:[sent,received,writes],sheet:chart?.canvas.toDataURL('image/webp',.97)};
}"""


def run_team(url, team, out):
    from playwright.sync_api import sync_playwright

    groups = []
    with sync_playwright() as pw, pw.chromium.launch(
            channel='chrome', args=['--mute-audio','--disable-background-networking']) as browser:
        for scale in SCALES:
            group = dict(team=team, scale=scale, workers={}, timingsUs={})
            for mode in MODES:
                motion = 'reduce' if mode == 'reduced' else 'no-preference'
                with browser.new_page(reduced_motion=motion) as page:
                    page.goto(url)
                    result = page.evaluate(probe(), dict(mode=mode, team=team, scale=scale, full=True, phases=PHASES))
                if sheet := result.pop('sheet', None):
                    raw = b64decode(sheet.split(',')[1])
                    (out/(team+'.webp')).write_bytes(raw)
                    group['sheet'] = sha256(raw).hexdigest()
                group['workers'][mode] = result['worker']
                group['timingsUs'][mode] = result['timing']
                rows = result['rows']
                if mode == 'worker':
                    group['rows'] = rows
                elif mode == 'sync':
                    assert rows == group['rows'], (team, scale, 'foreground')
                    group['parity'] = len(rows)*len(PHASES)
                else:
                    for still, normal in zip(rows, group['rows'], strict=True):
                        assert still['id'] == normal['id'] and still['counts'] == [1]*len(PHASES)
                        for field in ('hashes', 'masks'):
                            assert still[field] == [normal[field][0]]*len(PHASES)
                        assert still['tip'] == normal['tip']
                    group['static'] = len(rows)*len(PHASES)
                print(team, scale, mode, len(rows), flush=True)
            groups.append(group)
    return browser.version, groups


def capture(game, out, receipt):
    inventory = {line[66:]:line[:64] for line in (game/'SHA256SUMS').read_text('utf8').splitlines()}
    inventory['SHA256SUMS'] = receipt['inventorySha256']
    assert package.hashes(game) == inventory and inventory[package.DLL] == receipt['serverSha256']
    report = dict(commit=receipt['commit'], archiveSha256=receipt['sha256'], phases=PHASES, groups=[])
    out.mkdir(parents=True, exist_ok=False)
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        with package.local_game(root, game, package.environment(root)) as server, ThreadPoolExecutor(2) as pool:
            url = 'http://127.0.0.1:'+str(server.port)+'/health'
            tasks = [pool.submit(run_team, url, team, out) for team in TEAMS]
            for task in tasks:
                chrome, groups = task.result()
                assert chrome == report.setdefault('chrome', chrome)
                report['groups'].extend(groups)
    assert package.hashes(game) == inventory
    return report


def verify(report, previous=None):
    """Check evidence without Chrome or a running server. Compare only deterministic fields."""
    if previous is not None:
        verify(previous)
        assert previous['chrome'] == report['chrome']
        assert previous['commit'] != report['commit'] and previous['archiveSha256'] != report['archiveSha256']
    digest = re.compile('[0-9a-f]{64}').fullmatch
    assert digest(report['archiveSha256']) and re.fullmatch('[0-9a-f]{40}', report['commit'])
    assert report['phases'] == PHASES and report['chrome']
    groups = report['groups']
    assert [(g['team'], g['scale']) for g in groups] == [(t, s) for t in TEAMS for s in SCALES]
    schedule = [1]*4 + [3]*5 + [1]*2
    families = {}
    ids = [r['id'] for r in groups[0]['rows']]
    assert len(ids) == len(set(ids)) == 66
    for index, group in enumerate(groups):
        scale = group['scale']
        if scale == 720:
            assert digest(group['sheet'])
        assert group['workers'] == dict(worker=[66,66,198], sync=[0]*3, reduced=[0]*3)
        assert group['static'] == group['parity'] == 66*len(PHASES)
        assert set(group['timingsUs']) == set(MODES)
        for timings in group['timingsUs'].values():
            assert len(timings) == 66
            assert all(len(v) == 8 and all(type(x) is int and x >= 0 for x in v) for v in timings)
        rows = group['rows']
        assert [r['id'] for r in rows] == ids
        assert [r['slot'] for r in rows] == [s for s in MODELS for _ in range(11)]
        assert len({r['hashes'][0] for r in rows}) == 66
        for n, row in enumerate(rows):
            slot = row['slot']
            assert ids[n].startswith(MODELS[slot]+'-')
            if not n%11:
                assert ids[n] == MODELS[slot]+'-base'
            assert row['counts'] == schedule and len(row['tip']) == 2 and digest(row['geometry'])
            assert all(0 < component < scale*2 for component in row['tip'])
            # The first and last split are adjacent to the unsplit samples, one millisecond apart.
            ms = DURATIONS[n//11]
            start, end = row['ages'][4], row['ages'][8]
            assert abs(start-.03*ms) <= 1 and abs(end-.91*ms) <= 1
            assert row['ages'] == [None,None,0,start-1,start,*(int(ms*p+.5) for p in (.31,.44,.62)),
                                   end,end+1,ms]
            family = [row[k] for k in ('masks', 'tip', 'geometry', 'ages')]
            assert families.setdefault((slot, scale), family) == family
            for key in ('hashes', 'masks'):
                values = row[key]
                assert len(values) == len(schedule) and all(digest(h) for h in values)
                assert values[0] == values[1] == values[2] == values[-1] and len(set(values)) == 8
            if previous is not None:
                old = previous['groups'][index]['rows'][n]
                for k in ('slot','id','counts','ages','tip','geometry','masks'):
                    assert old[k] == row[k], (group['team'], scale, ids[n], k)
                for phase, count, before, now in zip(PHASES, schedule, old['hashes'], row['hashes'], strict=True):
                    # The Tec-9 also crops its receiver and support canvases. All other
                    # models crop only the magazine, so hidden magazines leave RGBA unchanged.
                    changed = count == 3 and (slot == 25 or phase in EXPOSED[slot])
                    assert (before != now) == changed, (group['team'], scale, ids[n], phase)


def medians(report):
    """In milliseconds. Two Chrome sessions run concurrently. Readback excluded. Wait polls every 4 ms."""
    result = {}
    for scale in SCALES:
        groups = [g for g in report['groups'] if g['scale'] == scale]
        def sample(mode, column):
            return median(row[column] for g in groups for row in g['timingsUs'][mode])/1000
        result[str(scale)] = dict(workerWait=sample('worker', 1), workerReadyFirstSplit=sample('worker', 2),
                                  foregroundFirstSplit=sample('sync', 2))
    return result


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('game', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('--receipt', type=Path, required=True)
    parser.add_argument('--compare', type=Path, help='Path to the Pendulum summary.json')
    parser.add_argument('--offline', action='store_true')
    args = parser.parse_args()
    if not __debug__ or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and use a separate directory for evidence.')
    receipt = json.loads(args.receipt.read_bytes())
    previous = json.loads(args.compare.read_bytes()) if args.compare else None
    path = args.out/'summary.json'
    if args.offline:
        report = json.loads(path.read_bytes())
    else:
        report = capture(args.game.resolve(), args.out, receipt)
        path.write_bytes((json.dumps(report, separators=(',', ':'))+'\n').encode())
    assert report['commit'] == receipt['commit'] and report['archiveSha256'] == receipt['sha256']
    verify(report, previous)
    for group in report['groups']:
        if 'sheet' in group:
            assert sha256((args.out/(group['team']+'.webp')).read_bytes()).hexdigest() == group['sheet']
    print('Verified 2,904 worker/main pose pairs and 2,904 reduced frames. Median times in ms', medians(report))
