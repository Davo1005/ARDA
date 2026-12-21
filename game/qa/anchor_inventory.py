"""Reconcile the current finish modules and historical loadout references with both ZIPs."""
from argparse import ArgumentParser
from contextlib import ExitStack
from hashlib import sha256
import json
from pathlib import Path
import re
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[2]
SERVER=ROOT/'game/work/full-game/PrismYard.Server'
ART=SERVER/'wwwroot/assets/arda/devices'
BOARD=ROOT/'tasks/engineering/loadout.md'
LIST=SERVER/'Economy/AuthoredFinishes.cs'
PROOF=ROOT/'game/verification/arda-worlds/anchor'
MARKDOWN=ROOT/'legal/evidence/arda-finish-source-inventory.md'


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def inventory():
    files=sorted((ART/'finishes').rglob('*.js'))
    assert len(files)==242
    by_path={f:f.read_text('utf8') for f in files}
    catalog=re.findall(r'Direct\((\d+), "([^"]+)", "([^"]+)"',LIST.read_text('utf8'))
    assert len(catalog)==len({entry[1] for entry in catalog})==210
    board={}
    for lineno,line in enumerate(BOARD.read_text('utf8').splitlines(),1):
        if not line.startswith('|') or 'finishes/source.json' not in line:
            continue
        ledger=re.search(r'game/verification/arda-art/[^) `]+/finishes/source.json',line)[0]
        slot=int(re.search(r'market-210/dev-5312/slot-(\d+)/manifest.json',line)[1])
        owner=line.strip().split('|')[-2].strip()
        assert slot not in board and re.fullmatch(r'UX/UI 0[1-7]',owner)
        board[slot]=dict(owner=owner,line=lineno,ledger=ledger,ledgerPresent=(ROOT/ledger).is_file())
    assert set(board)==set(range(18,39))
    rows=[]
    for raw_slot,key,name in catalog:
        slot=int(raw_slot)
        source,=[f for f,s in by_path.items() if key in s]
        family=source.parent.name
        assert family in board[slot]['ledger'].split('/') and name in by_path[source]
        assert source.stem+'.js' in by_path[source.parent/'index.js']
        rows.append(dict(slot=slot,family=family,id=key,name=name,source=source.relative_to(ART).as_posix()))
    assert len({r['source'] for r in rows})==210
    for slot in board:
        assert sum(r['slot']==slot for r in rows)==10
    paths=files+sorted((ART/'bases').glob('*.js'))+[ART/'catalog.js']
    paths.extend(SERVER/'wwwroot/assets/loadout/ui'/(key+'.png') for key in sorted({r['family'] for r in rows}))
    report=dict(commit=read(PROOF/'player.json')['commit'],boardSha256=digest(BOARD),catalogSha256=digest(LIST),
                sources={p.relative_to(SERVER).as_posix():digest(p) for p in paths},
                references={str(k):v for k,v in board.items()},finishes=rows)
    return report


def verify_archives(folder,data):
    with ExitStack() as stack:
        zips=[]
        for kind in ['player','internal-server']:
            proof=read(PROOF/(kind+'.json'))
            archive=folder/kind/proof['archive']
            assert proof['commit']==data['commit'] and digest(archive)==proof['sha256']
            zips.append(stack.enter_context(ZipFile(archive)))
        for path,expected in data['sources'].items():
            for package in zips:
                assert sha256(package.read(path)).hexdigest()==expected,path
        print('Compared',len(data['sources']),'source files in both archives.')


def markdown(data):
    web='../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/'
    base='../../game/verification/arda-worlds/anchor/'
    lines=['# ARDA · Finish source inventory','',
           'Reconstructed on 21 December 2026 for the private build `'+data['commit']+'`. '
           'The [historical review](../../tasks/company/GAME-LEGAL-03.md#arda-ten-worlds) describes an earlier inventory. '
           'Its original file, source ledgers and preview hashes remain unverified. This reconstruction records the modules present in Git and the two local packages. '
           'Public distribution approval remains open.','',
           'The [loadout board](../../tasks/engineering/loadout.md#arda-base-models) lists the responsible UX/UI group in the last column. '
           'The common ux06 folder in the legacy links is a storage location. '
           'The [server list](../../game/work/full-game/PrismYard.Server/Economy/AuthoredFinishes.cs) provides the slot, ID and title. '
           'The [current digests]('+base+'inventory.json) cover editable sources, base meshes, helpers and portraits. '
           'The [render checks]('+base+'skins.json) cover both teams and two sizes.','',
           '| Slot | Family | Board assignment | Ledger in Git | Current drawings |',
           '| --- | --- | --- | --- | --- |']
    details=[]
    for slot,ref in data['references'].items():
        items=[item for item in data['finishes'] if item['slot']==int(slot)]
        family=items[0]['family']
        label='Present' if ref['ledgerPresent'] else 'Missing'
        lines.append(f"| {slot} | [{family}]({web}bases/{family}.js) | {ref['owner']} | {label} | [10](#slot-{slot}) |")
        details.extend(['',f'## Slot {slot}','','Board reference from line '+str(ref['line'])+' · `'+ref['ledger']+'`','',
                        '| Current module | Finish ID | SHA-256 of module |','| --- | --- | --- |'])
        for row in items:
            path=row['source']
            value=data['sources']['wwwroot/assets/arda/devices/'+path]
            details.append(f"| [{row['name']}]({web}{path}) | `{row['id']}` | `{value}` |")
    lines+=['','For each family, recover the original ledger and individual previews. Compare their hashes to the historical review and obtain the missing grant records before public delivery. '
            'Keep the current module digests separate from historical evidence.']
    return ('\n'.join(lines+details)+'\n').encode()


def check():
    data=inventory()
    assert data==read(PROOF/'inventory.json') and markdown(data)==MARKDOWN.read_bytes()
    observed=read(PROOF/'skins.json')['finishes']
    assert sorted((p['slot'],p['id']) for p in observed)==sorted((p['slot'],p['id']) for p in data['finishes'])
    print('Matched 210 finish IDs to source, loadout references and both-team render results.')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--archives',type=Path,help='Directory containing verified player and internal-server archives')
    p.add_argument('--write',action='store_true')
    args=p.parse_args()
    if not __debug__ or args.write and not args.archives:
        p.error('Use assertions and supply both packages to write the inventory')
    data=inventory()
    if args.archives:
        verify_archives(args.archives,data)
    if args.write:
        MARKDOWN.parent.mkdir(parents=True,exist_ok=True)
        MARKDOWN.write_bytes(markdown(data))
        (PROOF/'inventory.json').write_bytes((json.dumps(data,ensure_ascii=False,indent=2)+'\n').encode())
    else:
        check()
