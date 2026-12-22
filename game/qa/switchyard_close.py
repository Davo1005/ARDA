"""Check intentional closes and recoverable empty closes against the other player's room state."""
from argparse import ArgumentParser
import json
from pathlib import Path
from secrets import token_hex
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0,str(Path(__file__).resolve().parent))
from changeover_retry import DEFAULT, SETTINGS, stamp
from respite_expiry import page, join


OBSERVE="""()=>{
  window.departures=[];
  let active=false;
  qa.socket.addEventListener('message',e=>{
    const m=JSON.parse(e.data);
    if(m.type!=='state')return;
    if(m.activeCount===2)active=true;
    if(active&&m.activeCount===1){
      departures.push([m.heldCount,m.phase]);
      active=false;
    }
  });
}"""

# Keep the private credential in this temporary page. Only a direct observation
# of a held seat in the peer's state allows the next attempt to use it.
CONNECT="""room=>{
  const url=new URL('/ws/'+room+'?world=harbor&size=1&name=Copper',location.origin);
  url.protocol='ws:';
  let claim;
  window.depart=([ms,leave,resume])=>new Promise((resolve,reject)=>{
    const ws=resume?new WebSocket(url,'py-return.v1.'+claim):new WebSocket(url);
    let paired=false,returned=false;
    ws.onmessage=e=>{
      const p=JSON.parse(e.data);
      if(p.type==='welcome'){
        claim=p.returnProof;
        returned=!!p.returned;
      }
      if(p.type==='state'&&!paired&&p.activeCount===2){
        paired=true;
        setTimeout(()=>ws.close(1000,leave?'Left room.':''),ms);
      }
    };
    ws.onclose=e=>paired?resolve([returned,e.code]):reject(Error('Room closed before admission'));
  });
}"""


def run(game,receipt,out):
    from playwright.sync_api import sync_playwright
    from verify_web_package import local_game,environment,hashes
    manifest=game/'SHA256SUMS'
    assert stamp(manifest)==receipt['inventorySha256']
    assert hashes(game)==dict({s[66:]:s[:64] for s in manifest.read_text('utf8').splitlines()},
                              SHA256SUMS=receipt['inventorySha256'])
    out.mkdir(exist_ok=False,parents=True)
    with TemporaryDirectory() as temp,sync_playwright() as pw:
        work=Path(temp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(
                channel='chrome',args=['--mute-audio']) as browser:
            origin=f'http://127.0.0.1:{server.port}'
            errors=[]
            host,guest=(page(browser,origin,k,errors) for k in ['Cloud','Copper'])
            room='SW-'+token_hex(4)
            join(host,room)
            host.locator('#inspect-waiting').wait_for(state='visible')
            host.evaluate(OBSERVE)
            guest.evaluate(CONNECT,room)
            rows=[]
            held=0
            for i in range(96):
                offset,leave=(i*11)%54,i%16!=1
                returned,code=guest.evaluate('depart',[offset,leave,bool(held)])
                host.wait_for_function('n=>departures.length>n',arg=i,timeout=6000)
                held,phase=host.evaluate('departures.at(-1)')
                rows.append([offset,leave,returned,code,held,phase])
            assert not errors
            assert host.evaluate('qa.first.revision')==receipt['worlds']['harbor']
            for p in [host,guest]:
                assert p.evaluate(SETTINGS)==DEFAULT
                p.context.close()
            return dict(commit=receipt['commit'],archiveSha256=receipt['sha256'],
                        serverSha256=receipt['serverSha256'],chrome=browser.version,sound=DEFAULT,
                        world='harbor',worldRevision=receipt['worlds']['harbor'],rows=rows,
                        fields=['delayMs','leave','returned','code','held','phase'])


def verify(data,folder):
    assert data['world']=='harbor' and data['sound']==DEFAULT
    assert data['fields']==['delayMs','leave','returned','code','held','phase']
    assert len(data['rows'])==96
    for i,row in enumerate(data['rows']):
        deliberate=i%16!=1
        assert row==[(i*11)%54,deliberate,i%16==2,1000,int(not deliberate),
                     'waiting' if deliberate else 'playing'],(i,row)
    return dict(leaves=90,held=6,recovered=6)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for name in ('game','receipt','out'):
        parser.add_argument(name,type=Path)
    args=parser.parse_args()
    if not __debug__ or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Use a fresh output path and enable assertions.')
    data=run(args.game.resolve(),json.loads(args.receipt.read_bytes()),args.out.resolve())
    print(verify(data,args.out))
    (args.out/'summary.json').write_bytes((json.dumps(data,indent=2)+'\n').encode())
