"""Record the shipped hand renderer into seekable offline proof sheets."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import verify_web_package as package

# Frame indices 20 and 28 correspond to the extraction and peak poses.
PERCENT=[i*100/64 for i in range(65)]
for i,pct in [(12,18),(20,31),(28,44),(40,62),(50,78)]:
    PERCENT[i]=pct
assert PERCENT==sorted(set(PERCENT))
DRAW="""async ({slot,team,duration,capacity,steps})=>{
  const {HeldDeviceView}=await import('/loadout-view.js');
  const {playableTiles}=await import('/assets/loadout/ui/device-tiles.js');
  const {key}=playableTiles.find(t=>t.slot===slot);
  const make=(width,height)=>{
    const c=document.createElement('canvas');
    c.width=width;c.height=height;
    return c.getContext('2d',{willReadFrequently:true});
  };
  const view=new HeldDeviceView(),ctx=make(1280,720),atlas=make(510*9,360*8);
  const player={id:'C',team,modelId:'fitter',activeSlot:slot,deviceKey:key,activeSkinId:key+'-base',
    spawnSequence:1,pulseSequence:0,lastLongUse:null,x:0,y:0,z:0,grounded:true};
  function draw(time,remaining,seq,done){
    const longAmmo={capacity,loaded:done?capacity:4,reserve:done?capacity+4:2*capacity,
      reloading:remaining>0,reloadDurationMs:duration,reloadRemainingMs:remaining,
      reloadStartedSequence:seq,reloadCompletedSequence:done,emptySequence:0};
    const p={...player,longAmmo},k=view.observe(p,time),f=view.frame(ctx,p,time,1,k);
    ctx.clearRect(0,0,1280,720);
    view.draw(ctx,p,time,1,k,f);
    if(f.sprite.scale!==720||!ctx.getTransform().isIdentity)throw Error('frame');
  }
  draw(0,0,0,0);
  draw(100,Math.round(.56*duration),1,0);
  draw(116,0,1,0);
  const probes=[],indices=[0,12,20,28,40,50,64];
  for(let i=0;i<steps.length;i++){
    const elapsed=Math.round(steps[i]*.01*duration);
    draw(200+elapsed,duration-elapsed,2,Number(elapsed===duration));
    if(indices.includes(i)){
      const bits=await crypto.subtle.digest('SHA-256',ctx.getImageData(0,0,1280,720).data);
      probes.push(Array.from(new Uint8Array(bits),b=>b.toString(16).padStart(2,'0')).join(''));
    }
    atlas.drawImage(ctx.canvas,600,240,680,480,(i%9)*510,Math.floor(i/9)*360,510,360);
  }
  return {probes,encoded:atlas.canvas.toDataURL('image/webp',.96).split(',')[1]};
}"""


def targets(poses):
    for group in poses['groups']:
        if group['scale']==720:
            for r in group['rows']:
                if r['id'].endswith('-base'):
                    yield group['team'],r['slot'],r['hashes'][:7]


def verify(data,poses,out):
    assert data['commit']==poses['commit'] and data['archiveSha256']==poses['archiveSha256']
    assert data['steps']==PERCENT and len(data['sheets'])==4
    for team,slot,anchors in targets(poses):
        name=f'{team}-{slot}.webp'
        row=data['sheets'][name]
        assert row['anchors']==anchors
        raw=(out/name).read_bytes()
        assert raw[:4]==b'RIFF' and raw[8:12]==b'WEBP' and sha256(raw).hexdigest()==row['digest']


def run(game,receipt,poses,out):
    from playwright.sync_api import sync_playwright
    inventory=game/'SHA256SUMS'
    assert sha256(inventory.read_bytes()).hexdigest()==receipt['inventorySha256']
    expected={s[66:]:s[:64] for s in inventory.read_text('utf8').splitlines()}
    assert package.hashes(game)==dict(expected,SHA256SUMS=receipt['inventorySha256'])
    data=dict(commit=receipt['commit'],archiveSha256=receipt['sha256'],steps=PERCENT,sheets={})
    out.mkdir(exist_ok=False,parents=True)
    with TemporaryDirectory() as folder,sync_playwright() as pw:
        work=Path(folder)
        with package.local_game(work,game,package.environment(work)) as server,pw.chromium.launch(channel='chrome') as browser:
            for team,slot,anchors in targets(poses):
                with browser.new_page(reduced_motion='no-preference') as page:
                    page.goto(f'http://127.0.0.1:{server.port}/health')
                    duration,capacity={30:(1350,16),25:(1030,15)}[slot]
                    result=page.evaluate(DRAW,dict(slot=slot,team=team,duration=duration,capacity=capacity,steps=PERCENT))
                assert result['probes']==anchors,(team,slot,[x==y for x,y in zip(result['probes'],anchors)])
                raw=b64decode(result['encoded'])
                name=f'{team}-{slot}.webp'
                (out/name).write_bytes(raw)
                data['sheets'][name]=dict(digest=sha256(raw).hexdigest(),anchors=anchors)
                print(name,len(raw))
    verify(data,poses,out)
    (out/'summary.json').write_bytes((json.dumps(data,indent=2)+'\n').encode())


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for arg in ('game','receipt','poses','out'):
        parser.add_argument(arg,type=Path)
    args=parser.parse_args()
    if not __debug__ or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Use assertions and a fresh directory outside the game.')
    run(args.game.resolve(),json.loads(args.receipt.read_bytes()),json.loads(args.poses.read_bytes()),args.out)
