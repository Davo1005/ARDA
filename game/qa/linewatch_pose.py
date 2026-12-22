"""Check the MP7 magazine and support hand at contact, drop and seating."""
import json
from argparse import ArgumentParser
from pathlib import Path
from tempfile import TemporaryDirectory

SAMPLES = [.0299, .22, .31, .44, .62, .9101]


def probe(source):
    # Replay the original transforms on a second canvas. Flattening at the
    # seating angle through getTransform/setTransform can change coverage
    # even if the same source sprite is drawn on both canvases.
    changes = [
        ('[.0299,.0301,.31,.44,.9099,.9101]', json.dumps(SAMPLES)),
        ('const native=ctx.drawImage.bind(ctx);', """const native=ctx.drawImage.bind(ctx);
  const ops=[];
  for(const key of ['translate','rotate']){
    const original=ctx[key].bind(ctx);
    ctx[key]=(...args)=>{ops.push([key,args]);original(...args);};
  }"""),
        ('calls=[];', 'ops.length=0;calls=[];'),
        ('ref.setTransform(matrix);', 'ref.resetTransform();for(const [key,op]of ops)ref[key](...op);')
    ]
    for old,new in changes:
        assert source.count(old)==1
        source=source.replace(old,new)
    return source


def capture(game,receipt):
    from playwright.sync_api import sync_playwright
    from verify_web_package import hashes, environment, local_game
    from roundtrip_series import digest
    import filament_grain
    script = probe(filament_grain.PROBE)
    inventory = game/'SHA256SUMS'
    assert digest(inventory) == receipt['inventorySha256']
    files = {line[66:]: line[:64] for line in inventory.read_text('utf8').splitlines()}
    assert hashes(game) == dict(files,SHA256SUMS=receipt['inventorySha256'])
    records=[]
    with TemporaryDirectory() as root, sync_playwright() as pw:
        tmp=Path(root)
        with local_game(tmp,game,environment(tmp)) as server, pw.chromium.launch(channel='chrome') as browser:
            page=browser.new_page()
            page.goto(f'http://127.0.0.1:{server.port}/health')
            for team in ('cyan','amber'):
                for scale in (512,720):
                    model=dict(slot=28,weapon='mp7',capacity=18,reloadMs=1140)
                    reply=page.evaluate(script,dict(team=team,scale=scale,models=[model]))
                    records.extend(reply['records'])
            version=browser.version
    assert hashes(game) == dict(files,SHA256SUMS=receipt['inventorySha256'])
    return dict(commit=receipt['commit'],archive=receipt['sha256'],chrome=version,rows=records)


def verify(data,receipt,art):
    if not __debug__:
        raise RuntimeError('Enable assertions')
    assert data['commit']==receipt['commit'] and data['archive']==receipt['sha256']
    assert data['chrome']==art['chrome']
    matches=0
    for row,previous in zip(data['rows'],art['layers'],strict=True):
        assert all(row[k]==previous[k] for k in ('team','slot','scale')) and row['slot']==28
        assert [s['t'] for s in row['samples']]==SAMPLES
        known={s['t']:s for s in previous['samples']}
        for sample in row['samples']:
            assert sample['actual']==sample['reference'] and len(bytes.fromhex(sample['actual']))==32
            assert sample['active']>0 and sample['changed']==sample['absolute']==sample['peak']==0
            if sample['t'] in known:
                assert sample==known[sample['t']]
            matches+=1
    assert matches==24
    return matches


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for field in ('game','receipt','art','out'):
        parser.add_argument(field,type=Path)
    args=parser.parse_args()
    if not __debug__ or args.out.exists() or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Use a fresh path outside the installation with assertions enabled.')
    receipt=json.loads(args.receipt.read_bytes())
    result=capture(args.game.resolve(),receipt)
    print(verify(result,receipt,json.loads(args.art.read_bytes())), 'matched poses')
    args.out.write_bytes((json.dumps(result,indent=2)+'\n').encode())
