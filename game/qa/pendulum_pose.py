"""Compare Galil AR and Tec-9 magazine motion and all catalogue portraits on two local ZIPs."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bridle_pose import PHASES, PROBE, SCALES, TEAMS
import verify_web_package as package

MODELS = {30: 'galil-ar', 25: 'tec-9'}
PORTRAITS = """async ()=>{
  const {finishFamily}=await import('/assets/arda/devices/finishes/registry.js');
  const {getEconomyProp}=await import('/assets/economy/skins.js');
  const {playableTiles,isFirearm}=await import('/assets/loadout/ui/device-tiles.js');
  const {devicePortrait}=await import('/assets/loadout/ui/device-portrait.js');
  const {frontFaceCenter}=await import('/long-hand-pose.js');
  const rows=[];
  for(const {slot,key} of playableTiles.filter(t=>isFirearm(t.slot))){
    const base=getEconomyProp(slot);
    const tip=frontFaceCenter(base.mesh.vertices);
    const images={};
    for(const design of [null,...finishFamily(key).finishes]){
      const id=design?.id??key+'-base';
      const tool=getEconomyProp(slot,design?.id);
      if(tool.mesh.id!==(design?.id??key)||!frontFaceCenter(tool.mesh.vertices).every((n,i)=>n===tip[i]))
        throw Error('unexpected model or muzzle '+id);
      const {pixels}=devicePortrait(tool,288,162);
      const raw=await crypto.subtle.digest('SHA-256',pixels);
      images[id]=Array.from(new Uint8Array(raw),v=>v.toString(16).padStart(2,'0')).join('');
    }
    rows.push({slot,key,tip,images,faces:base.mesh.faces.length});
  }
  return rows;
}"""


def hand_probe():
    # Keep the original Bridle capture and its buffer identity checks intact.
    # Specialize its two model profiles, and retain bounds for painted variants too.
    script = PROBE
    for old, new in (
        ('[24,26].entries()', '[30,25].entries()'),
        ('duration=n?1160:1100,capacity=n?16:18', 'duration=n?1030:1350,capacity=n?15:16'),
        ("if(!design||tag==='lift'||tag==='peak')metrics[i]", 'metrics[i]'),
        ('...(!design?{metrics,bounds}:{})', 'metrics,bounds'),
    ):
        assert script.count(old) == 1, 'Recheck the Bridle probe interface'
        script = script.replace(old, new)
    return script


def capture(game, out, receipt, reference):
    from playwright.sync_api import sync_playwright

    assert package.sha((game/'SHA256SUMS').read_bytes()) == receipt['inventorySha256']
    inventory = {line[66:]: line[:64] for line in (game/'SHA256SUMS').read_text('utf8').splitlines()}
    inventory['SHA256SUMS'] = receipt['inventorySha256']
    assert package.hashes(game) == inventory and inventory[package.DLL] == receipt['serverSha256']
    report = dict(commit=receipt['commit'], archiveSha256=receipt['sha256'], reference=reference,
                  phases=PHASES, images={}, groups=[])
    out.mkdir(parents=True, exist_ok=False)
    with TemporaryDirectory() as tmp, sync_playwright() as pw:
        root = Path(tmp)
        with package.local_game(root, game, package.environment(root)) as server, pw.chromium.launch(
                channel='chrome', args=['--mute-audio', '--disable-background-networking']) as browser:
            report['chrome'] = browser.version
            url = 'http://127.0.0.1:'+str(server.port)+'/health'
            with browser.new_page() as page:
                page.goto(url)
                report['portraits'] = page.evaluate(PORTRAITS)
                print('Rendered', len(report['portraits']), 'firearm portrait families.', flush=True)
            for scale in SCALES:
                for team in TEAMS:
                    results = {}
                    for mode in ('worker', 'reduced') if reference else ('worker', 'reduced', 'sync'):
                        motion = 'reduce' if mode == 'reduced' else 'no-preference'
                        with browser.new_page(reduced_motion=motion) as page:
                            page.goto(url)
                            result = page.evaluate(hand_probe(), dict(mode=mode, team=team, scale=scale,
                                                                     phases=PHASES, full=True))
                        if image := result.pop('sheet', None):
                            name = f'{team}-{mode}.webp'
                            raw = b64decode(image.split(',')[1])
                            (out/name).write_bytes(raw)
                            report['images'][name] = package.sha(raw)
                        results[mode] = result
                    normal = results['worker']['rows']
                    if not reference:
                        assert results['sync']['rows'] == normal, (team, scale, 'foreground differs')
                    for moving, still in zip(normal, results['reduced']['rows'], strict=True):
                        assert moving['id'] == still['id'] and still['counts'] == [1]*len(PHASES)
                        for field in ('hashes', 'bounds', 'metrics'):
                            assert still[field] == [moving[field][0]]*len(PHASES)
                    checked = len(normal)*len(PHASES)
                    report['groups'].append(dict(team=team, scale=scale, rows=normal, static=checked,
                        parity=0 if reference else checked, workers={k:r['worker'] for k,r in results.items()}))
                    print(team, scale, 'checked', len(normal), 'appearances.', flush=True)
    assert package.hashes(game) == inventory
    return report


def compare_pose(old, new, scale):
    assert (old['id'], old['slot']) == (new['id'], new['slot'])
    for i, tag in enumerate(PHASES):
        if tag not in ('start', 'finish', 'interrupted'):
            assert old['hashes'][i] != new['hashes'][i], (new['id'], tag)
            continue
        assert old['bounds'][i] == new['bounds'][i], (new['id'], tag, 'resting bounds')
        was, now = old['metrics'][i], new['metrics'][i]
        assert was[1:] == now[1:]
        # An extended off-screen rifle cuff can shift one edge sample across
        # the alpha threshold at 720. The short Tec-9 camera stays unchanged.
        tolerance = int(new['slot'] == 30 and scale == 720)
        assert abs(was[0]-now[0]) <= tolerance, (new['id'], was, now)
        if new['slot'] == 25:
            assert old['hashes'][i] == new['hashes'][i], (new['id'], 'Tec-9 idle')


def verify(report, previous=None):
    """Verify both sets of images and their poses without importing browser tools."""
    assert report['phases'] == PHASES
    assert re.fullmatch('[0-9a-f]{40}', report['commit'])
    assert re.fullmatch('[0-9a-f]{64}', report['archiveSha256'])
    reference = report['reference']
    if previous is not None:
        verify(previous)
        assert previous['reference'] and not reference and previous['chrome'] == report['chrome']
    assert set(report['images']) == {f'{team}-{mode}.webp' for team in TEAMS for mode in ('worker','reduced')}
    assert all(re.fullmatch('[0-9a-f]{64}', v) for v in report['images'].values())
    portraits = report['portraits']
    assert [p['slot'] for p in portraits] == list(range(18, 35))
    for i, item in enumerate(portraits):
        assert 0 < item['faces'] <= 1400 and len(item['tip']) == 3
        images = item['images']
        assert len(images) == len(set(images.values())) == 11 and item['key']+'-base' in images
        assert all(re.fullmatch('[0-9a-f]{64}', v) for v in images.values())
        if previous is not None:
            old = previous['portraits'][i]
            extra = 4 if item['slot'] in MODELS else 0
            assert item == dict(old, faces=old['faces']+extra), ('portrait or tip',item['key'])
    order = [(scale, team) for scale in SCALES for team in TEAMS]
    slots = [slot for slot in MODELS for _ in range(11)]
    zero = [0, 0, 0]
    for index, ((scale, team), group) in enumerate(zip(order, report['groups'], strict=True)):
        assert (group['scale'], group['team']) == (scale, team)
        assert group['static'] == 22*len(PHASES)
        assert group['parity'] == (0 if reference else group['static'])
        assert group['workers'] == (dict(worker=zero, reduced=zero) if reference else
                                    dict(worker=[22,22,66], reduced=zero, sync=zero))
        rows = group['rows']
        assert [row['slot'] for row in rows] == slots
        assert len({row['hashes'][0] for row in rows}) == len({row['id'] for row in rows}) == 22
        width, height = (1280,720) if scale == 720 else (640,360)
        for n, row in enumerate(rows):
            slot = row['slot']
            assert row['id'] in portraits[slot-18]['images']
            if not n%11:
                assert row['id'] == MODELS[slot]+'-base'
            assert row['counts'] == ([1]*8 if reference else [1,3,3,3,3,3,1,1])
            for field in ('hashes', 'bounds', 'metrics'):
                values = row[field]
                assert len(values) == len(PHASES) and values[0] == values[6] == values[7]
            assert all(re.fullmatch('[0-9a-f]{64}', v) for v in row['hashes'])
            assert len(set(row['hashes'])) == (5 if reference else 6)
            for (area, clear, visible), (x0,y0,x1,y1) in zip(row['metrics'], row['bounds'], strict=True):
                assert 0 < x0 < x1 <= width and 0 < y0 < y1 <= height
                assert 10000 < area <= (x1-x0)*(y1-y0) and clear >= 12 and 0 <= visible <= area
            lift, peak = row['exposed']
            assert [lift, peak] == [row['metrics'][i][2] for i in (2,3)]
            # At maximum travel the long rifle's magazine clears the frame.
            # The short camera deliberately keeps the Tec-9 handoff visible.
            if reference:
                assert lift == peak == 0
            elif slot == 30:
                assert lift > 100 and peak == 0
            else:
                assert peak > 100, (row['id'], lift, peak)
            if previous is not None:
                compare_pose(previous['groups'][index]['rows'][n], row, scale)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('game', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('--receipt', type=Path, required=True)
    parser.add_argument('--compare', type=Path, help='Escapement summary.json for the Pendulum run')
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
        report = capture(args.game.resolve(), args.out, receipt, old is None)
        path.write_bytes((json.dumps(report, indent=2)+'\n').encode())
    assert report['commit'] == receipt['commit'] and report['archiveSha256'] == receipt['sha256']
    assert report['reference'] == (old is None)
    verify(report, old)
    for name, digest in report['images'].items():
        assert sha256((args.out/name).read_bytes()).hexdigest() == digest
    print('Verified 187 portraits and 88 loadouts in eight poses with both motion preferences.')
