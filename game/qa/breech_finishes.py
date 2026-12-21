"""Exercise the animated handoff, cancellation and reduced motion on every M4A4 and AK-47 finish."""
from argparse import ArgumentParser
from base64 import b64decode
from pathlib import Path
from tempfile import TemporaryDirectory
import json

from playwright.sync_api import sync_playwright
import verify_web_package as package


PROBE = """async () => {
  const {HeldDeviceView}=await import('/loadout-view.js');
  const {playableTiles}=await import('/assets/loadout/ui/device-tiles.js');
  const {finishFamily}=await import('/assets/arda/devices/finishes/registry.js');
  const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
  const c=document.createElement('canvas');
  c.width=960; c.height=540;
  const ctx=c.getContext('2d',{willReadFrequently:true}), paint=ctx.drawImage.bind(ctx);
  const rows=[], view=new HeldDeviceView();
  const sheet=document.createElement('canvas'), art=sheet.getContext('2d');
  sheet.width=1356; sheet.height=622;
  art.fillStyle='#101c24'; art.fillRect(0,0,sheet.width,sheet.height);
  const labels=['Ready','Grasp','Remove','Return'];
  const phases=[-1,.22,.31,.62];
  let draws=[];
  ctx.drawImage=(...args)=>{draws.push(args);paint(...args)};
  for(const [index,slot] of [19,33].entries()){
    const tile=playableTiles.find(t=>t.slot===slot);
    const finishes=finishFamily(tile.key).finishes;
    const check=(ok,what)=>{if(!ok)throw Error(tile.name+' '+what)};
    const seen=new Set();
    for(const finish of [null,...finishes]){
      const id=finish?.id??tile.key+'-base';
      const player={id:'A',modelId:'fitter',team:index?'amber':'cyan',activeSlot:slot,
        deviceKey:tile.key,activeSkinId:id,spawnSequence:1,pulseSequence:0,lastLongUse:null,
        x:0,y:0,z:0,grounded:true};
      view.observe(null,0);
      let time=0, layers;
      function render(phase,duration=1000){
        time+=2200;
        const p={...player,longAmmo:{capacity:12,loaded:8,reserve:9,reloading:phase>=0,
          reloadDurationMs:duration,reloadRemainingMs:phase<0?0:Math.round(duration*(1-phase))}};
        const kick=view.observe(p,time), frame=view.frame(ctx,p,time,1,kick);
        ctx.clearRect(0,0,c.width,c.height);
        draws=[];
        view.draw(ctx,p,time,1,kick,frame);
        const split=!reduced&&phase>0&&phase<.91;
        check(draws.length===(split?3:1)&&ctx.getTransform().isIdentity,'layer count '+id);
        if(split){
          const next=frame.sprite.reloadLayers();
          check(!layers||layers===next,'rasterized twice '+id);
          layers=next;
          check(draws.every(([source],i)=>source===[next.magazine,next.receiver,next.support][i]),'order');
        }else check(draws[0][0]===frame.sprite.surface,'residue');
        const rgba=ctx.getImageData(368,135,592,405).data;
        let hash=2166136261;
        for(const n of rgba) hash=Math.imul(hash^n,16777619);
        return hash>>>0;
      }
      const hashes=phases.map((phase,i)=>{
        const value=render(phase);
        if(!finish&&!reduced){
          const x=12+336*i, y=12+304*index;
          art.fillStyle='#65747b';art.fillRect(x,y+38,324,251);
          art.drawImage(c,516,196,444,344,x,y+38,324,251);
          art.fillStyle='#e5edea';art.font='600 17px Segoe UI';
          art.fillText(tile.name+'   /   '+labels[i],x+4,y+25);
        }
        return value;
      });
      check(new Set(hashes).size===(reduced?1:4),'motion '+id);
      check(!seen.has(hashes[0]),'duplicate finish '+id);
      seen.add(hashes[0]);
      check(render(.31,1600)===hashes[2],'duration '+id);
      check(render(-1)===hashes[0],'cancel '+id);
      check(render(1)===hashes[0],'settle '+id);
      rows.push({slot,id,hashes});
    }
    check(seen.size===11,'finish count');
  }
  return {rows,sheet:reduced?null:sheet.toDataURL('image/webp',.96)};
}"""


def run(game, out):
    out.mkdir(exist_ok=False, parents=True)
    data = {'client': package.sha((game / 'wwwroot/loadout-view.js').read_bytes())}
    with TemporaryDirectory() as temp:
        work = Path(temp)
        with package.local_game(work, game, package.environment(work)) as server:
            with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
                for key in ('no-preference', 'reduce'):
                    page = browser.new_page(reduced_motion=key)
                    page.goto(f'http://127.0.0.1:{server.port}/health')
                    result = page.evaluate(PROBE)
                    data[key] = result['rows']
                    if result['sheet']:
                        content = b64decode(result['sheet'].split(',')[1])
                        (out / 'handoff.webp').write_bytes(content)
                        data['capture'] = package.sha(content)
                    page.close()
    assert [r['hashes'][0] for r in data['no-preference']] == [r['hashes'][0] for r in data['reduce']]
    (out / 'results.json').write_bytes((json.dumps(data, indent=2)+'\n').encode())
    print('PASS both base rifles, 20 finishes, cached layers, timed returns and interrupted reloads.')


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('game', type=Path)
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    package.require(__debug__, 'Enable assertions')
    run(args.game.resolve(), args.out.resolve())
