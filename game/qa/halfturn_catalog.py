"""Check the two extracted local games against their catalogues and file inventories."""
import json
from argparse import ArgumentParser
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlopen

FILES=['arena.js','assets/arda/devices/held-firearm.js','depot-renderer.js','loadout-view.js','world-renderer.js']


def verify(data, before, after, pins):
    assert data['changed']==FILES
    a,b=data['catalogs']
    for entry,receipt in [(a,before),(b,after)]:
        assert entry['zip']==receipt['sha256'] and entry['inventory']==receipt['inventorySha256']
        assert len(entry['worlds'])==24
        assert {w['key']:w['mapRevision'] for w in entry['worlds']}==receipt['worlds']
    assert set(before['worlds'].values()).isdisjoint(after['worlds'].values())
    for old,new in zip(a['worlds'],b['worlds'],strict=True):
        assert old==dict(new,mapRevision=old['mapRevision'])
    assert data['surfaces']=={f:pins[f] for f in FILES}
    assert len(data['axes'])==81
    expected=[(x,y) for x in (320,640,1280) for y in (320,640,1280)]
    for (a,b),row in zip(((a,b) for a in expected for b in expected),data['axes'],strict=True):
        assert row['start']==list(a) and row['target']==list(b) and row['final']==list(b)
        assert len(row['writes'])==sum(i!=j for i,j in zip(a,b))
        width,height=a
        for axis,n in row['writes']:
            assert axis in ('width','height')
            if axis=='width':
                assert n!=width
                width=n
            else:
                assert n!=height
                height=n
            assert width*height<=max(a[0]*a[1],b[0]*b[1])
        assert (width,height)==b


PROBE="""async()=>{
  const {resizeSurface}=await import('/world-renderer.js');
  const dims=[320,640,1280];
  const sizes=dims.flatMap(x=>dims.map(y=>[x,y]));
  return sizes.flatMap(start=>sizes.map(target=>{
    const writes=[],c={width:start[0],height:start[1]};
    const proxy=new Proxy(c,{set(obj,key,n){writes.push([key,n]);obj[key]=n;return true;}});
    resizeSurface(proxy,...target);
    return {start,target,writes,final:[c.width,c.height]};
  }));
}"""


def record(games, receipts, pins):
    from playwright.sync_api import sync_playwright
    import verify_web_package as package
    result={'catalogs':[]}
    raw=[]
    for i,(path,receipt) in enumerate(zip(games,receipts,strict=True)):
        items=package.hashes(path)
        inventory=items.pop('SHA256SUMS')
        assert inventory==receipt['inventorySha256']
        assert items=={line[66:]:line[:64] for line in (path/'SHA256SUMS').read_text().splitlines()}
        raw.append({k[8:]:v for k,v in items.items() if k.startswith('wwwroot/') and not k.endswith(('.br','.gz'))})
        with TemporaryDirectory() as temp:
            work=Path(temp)
            with package.local_game(work,path,package.environment(work)) as server:
                base=f'http://127.0.0.1:{server.port}'
                with urlopen(base+'/api/worlds') as response:
                    worlds=json.load(response)['worlds']
                result['catalogs'].append(dict(inventory=inventory,zip=receipt['sha256'],worlds=worlds))
                if i:
                    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
                        page=browser.new_page()
                        page.goto(base+'/health')
                        result['axes']=page.evaluate(PROBE)
    old,new=raw
    assert old.keys()==new.keys()
    result['changed']=sorted(k for k in old if old[k]!=new[k])
    result['surfaces']={k:new[k] for k in result['changed']}
    verify(result,*receipts,pins)
    return result


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for key in ('before','after','out'):
        parser.add_argument(key,type=Path)
    args=parser.parse_args()
    if not __debug__ or args.out.exists():
        parser.error('Enable assertions and use a new output file.')
    root=Path(__file__).resolve().parents[1]/'verification/arda-worlds'
    receipts=[json.loads((root/k/'player.json').read_bytes()) for k in ('pivot','halfturn')]
    pins=json.loads((root/'halfturn/release.json').read_bytes())['changedFiles']
    results=record([args.before.resolve(),args.after.resolve()],receipts,pins)
    args.out.write_bytes((json.dumps(results,indent=2,ensure_ascii=False)+'\n').encode())
    print('Verified 24 catalogue entries, five changed client files and 81 ordered resizes.')
