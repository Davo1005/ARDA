"""Check the reload queue and compare each worker layer with local rendering."""
from argparse import ArgumentParser
from itertools import product
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
from roundtrip_series import digest

PRIOR = '49f80679db2501881589623b16d8251e50a8dd50'
PROBE = """async ([includeFamas,includeGalil,includeMp5,includeUmp,includeMp7]) => {
  const base='/assets/arda/devices/';
  const {getEconomyProp}=await import('/assets/economy/skins.js');
  const {heldFirearm,supportForGrip}=await import(base+'held-firearm.js');
  const {reloadImages}=await import(base+'firearm-studio.js');
  const hash=async bytes=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),
    x=>x.toString(16).padStart(2,'0')).join('');
  const keys=['receiver','support','magazine'];
  const fingerprints=layers=>Promise.all(keys.map(async name=>{
    const {width,height,pixels}=layers[name];
    if(!width||!height||pixels.length!==width*height*4)throw Error('invalid layer');
    return hash(pixels);
  }));
  // The renderer queues at most one replacement while the first job is busy.
  const Native=window.Worker,posts=[],replies=[];
  let notify;
  window.Worker=class extends Native {
    constructor(...args){
      super(...args);
      this.addEventListener('message',e=>{
        replies.push(Boolean(e.data));
        if(!e.data || replies.length===2)notify();
      });
    }
    postMessage(packet){
      posts.push(packet.slot);
      return super.postMessage(packet);
    }
  };
  const sprites=[27,19,33].map(slot=>heldFirearm(getEconomyProp(slot,null),slot,'cyan',512));
  await new Promise((resolve,reject)=>{
    const alarm=setTimeout(()=>reject(Error('reload worker stalled')),12000);
    notify=()=>{clearTimeout(alarm);resolve()};
    for(const s of sprites)s.prepareReload();
  });
  window.Worker=Native;
  // The first and last must still paint correctly if the worker failed.
  for(const i of [0,2]){
    const slot=[27,19,33][i],team='cyan',scale=512,support=supportForGrip(slot);
    const expected=reloadImages(getEconomyProp(slot,null),{slot,team,scale,support});
    const layers=sprites[i].reloadLayers();
    for(const k of keys){
      const c=layers[k],bytes=c.getContext('2d').getImageData(0,0,c.width,c.height).data;
      if(await hash(expected[k].pixels)!==await hash(bytes))throw Error('fallback diverged');
    }
  }
  const worker=new Native(base+'reload-worker.js',{type:'module'});
  const rows=[];
  const guns=[[27,'awp','awpFinishes'],[22,'aug','finishes']];
  if(includeFamas)guns.push([29,'famas','finishes']);
  if(includeGalil)guns.push([30,'galil-ar','finishes']);
  if(includeMp5)guns.push([24,'mp5-sd','mp5SdFinishes']);
  if(includeUmp)guns.push([26,'ump-45','ump45Finishes']);
  if(includeMp7)guns.push([28,'mp7','mp7Finishes']);
  for(const [slot,key,group] of guns){
    const finishes=(await import(base+'finishes/'+key+'/index.js'))[group];
    for(const finish of [null,...finishes])for(const team of ['cyan','amber'])for(const scale of [512,720]){
      const tool=getEconomyProp(slot,finish?.id??null),skinId=tool.mesh.id;
      const row={slot,skinId,team,scale,split:tool.mesh.faces.some(f=>f.magazine)};
      rows.push(row);
      if(!row.split)continue;
      const inputs={slot,skinId,team,scale,support:supportForGrip(slot)};
      const answer=new Promise((resolve,reject)=>{
        const alarm=setTimeout(()=>reject(Error('no reply')),12000);
        worker.onmessage=e=>{clearTimeout(alarm);resolve(e.data)};
        worker.onerror=worker.onmessageerror=reject;
        worker.postMessage(inputs);
      });
      const local=reloadImages(tool,inputs);
      row.expected=await fingerprints(local);
      const result=await answer;
      row.received=result?await fingerprints(result):null;
    }
  }
  worker.terminate();
  return {posts,replies,rows};
}"""


def verify(record, receipt, awp, aug, famas=None, galil=None, mp5=None, ump=None, mp7=None):
    if not __debug__:
        raise RuntimeError('Enable assertions')
    assert record['commit'] == receipt['commit'] and record['archive'] == receipt['sha256']
    prior = record['commit'] == PRIOR
    assert record['posts'] == ([27] if prior else [27, 33])
    assert record['replies'] == ([False] if prior else [True, True])
    guns = [(27, awp), (22, aug)]
    if famas:
        guns.append((29, famas))
    if galil:
        guns.append((30, galil))
    if mp5:
        guns.append((24, mp5))
    if ump:
        guns.append((26, ump))
    if mp7:
        guns.append((28, mp7))
    cases = [(slot, look['id'], team, scale) for slot, art in guns
             for look, team, scale in product(art['looks'], ('cyan', 'amber'), (512, 720))]
    assert len(cases) == 44 * len(guns)
    matched = 0
    for row, case in zip(record['rows'], cases, strict=True):
        assert tuple(row[k] for k in ('slot','skinId','team','scale')) == case
        assert row['split'] == (not prior or row['slot'] == 27)
        if not row['split']:
            assert 'received' not in row and 'expected' not in row
            continue
        expected = row['expected']
        assert len(expected) == 3 and all(re.fullmatch('[0-9a-f]{64}', h) for h in expected)
        if prior:
            assert row['received'] is None
        else:
            assert row['received'] == expected
            matched += len(expected)
    return dict(jobs=len(record['posts']), layersMatched=matched)


def capture(game, receipt, include_famas=False, include_galil=False, include_mp5=False, include_ump=False, include_mp7=False):
    from playwright.sync_api import sync_playwright
    from verify_web_package import environment, hashes, local_game
    inventory = game / 'SHA256SUMS'
    assert digest(inventory) == receipt['inventorySha256']
    expected = {line[66:]: line[:64] for line in inventory.read_text('utf8').splitlines()}
    expected[inventory.name] = digest(inventory)
    assert hashes(game) == expected
    with TemporaryDirectory() as folder, sync_playwright() as pw:
        temp = Path(folder)
        with local_game(temp, game, environment(temp)) as service, pw.chromium.launch(channel='chrome') as browser:
            page = browser.new_page()
            page.goto(f'http://127.0.0.1:{service.port}/health')
            data = page.evaluate(PROBE, [include_famas, include_galil, include_mp5, include_ump, include_mp7])
            data.update(commit=receipt['commit'], archive=receipt['sha256'], chrome=browser.version)
    assert hashes(game) == expected
    return data


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    for arg in ('game','receipt','awp','aug','out'):
        parser.add_argument(arg, type=Path)
    parser.add_argument('--famas', type=Path)
    parser.add_argument('--galil', type=Path)
    parser.add_argument('--mp5', type=Path)
    parser.add_argument('--ump', type=Path)
    parser.add_argument('--mp7', type=Path)
    args = parser.parse_args()
    if not __debug__ or args.out.exists() or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and use a new file outside the game.')
    manifest, awp, aug = (json.loads(f.read_bytes()) for f in (args.receipt, args.awp, args.aug))
    famas = json.loads(args.famas.read_bytes()) if args.famas else None
    galil = json.loads(args.galil.read_bytes()) if args.galil else None
    mp5 = json.loads(args.mp5.read_bytes()) if args.mp5 else None
    ump = json.loads(args.ump.read_bytes()) if args.ump else None
    mp7 = json.loads(args.mp7.read_bytes()) if args.mp7 else None
    result = capture(args.game.resolve(), manifest, bool(famas), bool(galil), bool(mp5), bool(ump), bool(mp7))
    print(verify(result, manifest, awp, aug, famas, galil, mp5, ump, mp7))
    args.out.write_bytes((json.dumps(result, indent=2)+'\n').encode())
