"""Verify worker queueing and synchronous recovery when a new finish module is unavailable."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0,str(Path(__file__).resolve().parent))
from verify_web_package import environment,local_game

SETUP="""async order=>{
  const {heldFirearm}=await import('/assets/arda/devices/held-firearm.js');
  const {getEconomyProp}=await import('/assets/economy/skins.js');
  const {finishFamily}=await import('/assets/arda/devices/finishes/registry.js');
  const {playableTiles}=await import('/assets/loadout/ui/device-tiles.js');
  window.ledger={writes:[],replies:[],stops:0};
  const native=Worker;
  window.Worker=class extends native{
    constructor(...args){
      super(...args);
      this.addEventListener("message",e=>ledger.replies.push(Boolean(e.data)));
    }
    postMessage(data){ledger.writes.push(data.slot);super.postMessage(data)}
    terminate(){ledger.stops++;super.terminate()}
  };
  window.sprites=order.map((slot,i)=>{
    const {key}=playableTiles.find(t=>t.slot===slot);
    const id=finishFamily(key).finishes[i+1].id;
    const model=getEconomyProp(slot,id);
    if(model.mesh.id!==id)throw Error("Missing selected finish");
    return heldFirearm(model,slot,i%2?'amber':'cyan',512);
  });
}"""
DRAW="""async ()=>{
  const digests=[];
  for(const sprite of sprites){
    const layers=sprite.reloadLayers();
    if(layers!==sprite.reloadLayers())throw Error('Unstable reload surface');
    const group=[];
    for(const key of ['receiver','support','magazine']){
      const c=layers[key],ctx=c.getContext('2d');
      const pixels=ctx.getImageData(0,0,c.width,c.height).data;
      if(!pixels.some(x=>x!==0))throw Error('Empty surface');
      const bits=await crypto.subtle.digest("SHA-256",pixels);
      group.push(Array.from(new Uint8Array(bits),b=>b.toString(16).padStart(2,'0')).join(''));
    }
    digests.push(group);
  }
  return {...ledger,digests};
}"""


def order_for(slot):
    if slot in (25,30):
        return [slot,19,24,26,33,55-slot]
    return [slot,19,33,50-slot]


def trial(browser,url,slot,blocked):
    page=browser.new_page()
    errors=[]
    page.on("pageerror",lambda _:errors.append('page'))
    page.goto(url+'/health')
    order=order_for(slot)
    page.evaluate(SETUP,order)
    failed=[]
    if blocked:
        key={24:'mp5-sd',26:'ump-45',25:'tec-9',30:'galil-ar'}[slot]
        def unavailable(route):
            failed.append(True)
            route.abort()
        page.route('**/finishes/'+key+'/index.js',unavailable)
    page.evaluate("sprites.forEach(s=>s.prepareReload())")
    page.wait_for_function("ledger.replies.length===2||ledger.stops===1",timeout=12000)
    report=page.evaluate(DRAW)
    page.close()
    assert not errors and bool(failed)==blocked
    return dict(report,unavailable=len(failed),slot=slot,blocked=blocked)


def verify(report,*,pendulum=False):
    for slot,group in zip((25,30) if pendulum else (24,26),report['groups'],strict=True):
        order=order_for(slot)
        normal,offline=group
        assert normal['slot']==offline['slot']==slot
        assert not normal['blocked'] and not normal['unavailable']
        assert normal['writes']==[slot,order[-1]] and normal['replies']==[True,True] and not normal['stops']
        assert offline['blocked'] and offline['unavailable']==1
        assert offline['writes']==[slot] and offline['replies']==[False] and offline['stops']==1
        assert normal['digests']==offline['digests']
        assert len(normal['digests'])==len(order)
        assert all(len(row)==3 and all(len(h)==64 for h in row) for row in normal['digests'])
        assert len({row[0] for row in normal['digests']})==len({row[2] for row in normal['digests']})==len(order)


def run(game,receipt,*,pendulum=False):
    from playwright.sync_api import sync_playwright
    manifest=game/'SHA256SUMS'
    assert sha256(manifest.read_bytes()).hexdigest()==receipt['inventorySha256']
    for line in manifest.read_text('utf8').splitlines():
        stamp,name=line.split('  ',1)
        assert (game/name).resolve().is_relative_to(game) and sha256((game/name).read_bytes()).hexdigest()==stamp
    with TemporaryDirectory() as temp,sync_playwright() as pw:
        work=Path(temp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(channel='chrome') as browser:
            url=f'http://127.0.0.1:{server.port}'
            groups=[[trial(browser,url,slot,blocked) for blocked in (False,True)] for slot in ((25,30) if pendulum else (24,26))]
            return dict(commit=receipt['commit'],archiveSha256=receipt['sha256'],chrome=browser.version,groups=groups)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('game',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--receipt',required=True,type=Path)
    parser.add_argument('--pendulum',action='store_true',help='Exercise both new imports and all six reloads')
    args=parser.parse_args()
    if not __debug__ or args.out.exists() or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Use assertions and a fresh file outside the game.')
    report=run(args.game.resolve(),json.loads(args.receipt.read_bytes()),pendulum=args.pendulum)
    verify(report,pendulum=args.pendulum)
    args.out.parent.mkdir(exist_ok=True,parents=True)
    with args.out.open('x',encoding='utf8',newline='\n') as stream:
        json.dump(report,stream,indent=2)
        stream.write('\n')
    print('Queue and failed module recovery matched for both new reloads.')
