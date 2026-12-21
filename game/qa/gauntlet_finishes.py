"""Verify every blade finish, fast switches and the full foreground cache on an extracted player."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright
import verify_web_package as package
from stride_handling import measure


PROBE = """async before=>{
  const {HeldDeviceView}=await import('/loadout-view.js');
  const {playableTiles}=await import('/assets/loadout/ui/device-tiles.js');
  const {finishFamily}=await import('/assets/arda/devices/finishes/registry.js');
  const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
  const check=(yes,msg)=>{if(!yes)throw Error(msg)};
  const knives=playableTiles.filter(t=>t.slot>=35);
  const guns=playableTiles.filter(t=>t.slot<35);
  const view=new HeldDeviceView();
  const c=document.createElement('canvas'), ctx=c.getContext('2d',{willReadFrequently:true});
  c.width=960; c.height=540;
  const samples=[];
  const stats={pairs:0,phantom:0,swings:0,cache:0};
  const player=(tile,team)=>({id:'A',modelId:'signal',team,activeSlot:tile.slot,deviceKey:tile.key,
    activeSkinId:tile.key+'-base',pulseSequence:0,spawnSequence:3,x:1,y:0,z:0,
    lastLongUse:null,grounded:true,longAmmo:null,pulseColor:'#ffefcb'});
  function draw(p,ms){
    const kick=view.observe(p,ms);
    const f=view.frame(ctx,p,ms,1,kick);
    ctx.clearRect(0,0,c.width,c.height);
    view.draw(ctx,p,ms,1,kick,f);
    return f.sprite;
  }
  function ring(){
    return ctx.getImageData(463,253,34,34).data.some((x,i)=>i%4===3&&x>0);
  }
  for(const team of ['cyan','amber']){
    for(const blade of knives)for(const gun of guns)for(const outcome of ['hit','miss']){
      view.observe(null,0);
      const p=player(gun,team), next=player(blade,team);
      view.observe(p,0);
      const lastLongUse={slot:gun.slot,weaponId:p.deviceKey,skinId:p.activeSkinId,pulseSequence:1,
        sourceId:p.id,outcome,targetId:outcome==='hit'?'B':null,x:0,y:1,z:8};
      const received={...next,pulseSequence:1,lastLongUse};
      draw(received,50);
      draw(received,115);
      const extra=ring();
      check(extra===before,'misattributed shot '+gun.slot+'-'+blade.slot);
      stats.pairs++;
      if(extra)stats.phantom++;
      const swing={...received,pulseSequence:2,expansionActionProgress:.5};
      draw(swing,300);
      draw(swing,365);
      check(ring(),'new blade action was lost');
      stats.swings++;
      draw({...swing,expansionActionProgress:undefined},710);
      check(!ring(),'stale strike');
    }
  }
  if(before)return stats;
  const art=document.createElement('canvas'),a=art.getContext('2d');
  art.width=1216; art.height=4*220+54;
  a.fillStyle='#0f1c23';a.fillRect(0,0,art.width,art.height);
  a.font='bold 21px Segoe UI';a.fillStyle='#bee5da';
  a.fillText('ARDA   /   CHROMA     ·     40 finishes',22,34);
  for(const [i,tile] of knives.entries()){
    const finishes=finishFamily(tile.key).finishes;
    check(finishes.length===10,'finish count');
    a.fillStyle='#ebe6dc';a.font='bold 17px Segoe UI';a.fillText(tile.name,22,77+220*i);
    const hashes=new Set();
    for(const [j,item] of [null,...finishes].entries()){
      const p=player(tile,i%2?'amber':'cyan');
      if(item)p.activeSkinId=item.id;
      view.observe(null,0);
      const sprite=draw(p,0);
      check(sprite.blade && !ring(),'blade sprite');
      const rgba=ctx.getImageData(490,215,300,240).data;
      let hash=2166136261;
      for(const n of rgba)hash=Math.imul(hash^n,16777619);
      check(!hashes.has(hash),'repeated finish '+p.activeSkinId);
      hashes.add(hash);
      samples.push([p.activeSkinId,hash>>>0]);
      if(item){
        const x=12+(j-1)%5*239,y=84+i*220+(j>5?1:0)*94;
        a.fillStyle='#42515a'; a.fillRect(x,y,235,90);
        a.drawImage(c,493,229,440,303,x,y,131,90);
        a.fillStyle='#f8f3e9'; a.font='600 12px Segoe UI';
        a.fillText(item.name,x+103,y+27,127);
      }
    }
  }
  for(const size of [[960,540],[640,360]]){
    [c.width,c.height]=size;
    const cycle=()=>playableTiles.map(tile=>{
      view.observe(null,0);
      return draw(player(tile,'cyan'),0);
    });
    const first=cycle(), second=cycle();
    check(first.length===21&&first.every((s,i)=>s===second[i]),'full rotation evicted equipment');
    stats.cache+=second.length;
  }
  if(!reduced)stats.sheet=art.toDataURL('image/webp',.96);
  stats.samples=samples;
  return stats;
}"""


def run(game,out,before):
    out.mkdir(parents=True,exist_ok=False)
    data={'server':package.sha((game/package.DLL).read_bytes()),'client':package.sha((game/'wwwroot/loadout-view.js').read_bytes())}
    with TemporaryDirectory() as tmp:
        work=Path(tmp)
        with package.local_game(work,game,package.environment(work)) as server:
            with sync_playwright() as pw,pw.chromium.launch(channel='chrome') as browser:
                raw=measure(browser,'http://127.0.0.1:'+str(server.port))
                assert raw['promotionTrace']
                data['rest']={str(row['slot']):row['rest'] for row in raw['rows']}
                for key in ('no-preference','reduce'):
                    page=browser.new_page(reduced_motion=key)
                    page.goto('http://127.0.0.1:'+str(server.port)+'/health')
                    result=page.evaluate(PROBE,before)
                    page.close()
                    assert result['pairs']==result['swings']==272
                    if 'sheet' in result:
                        sheet=b64decode(result.pop('sheet').split(',',1)[1])
                        (out/'finishes.webp').write_bytes(sheet)
                        data['sheet']=sha256(sheet).hexdigest()
                    data[key]=result
    if not before:
        assert data['reduce']['samples']==data['no-preference']['samples']
    (out/'results.json').write_bytes((json.dumps(data,indent=2)+'\n').encode())
    print('Verified 544 quick changes, 544 follow-up strikes. Phantom pulses:',sum(data[k]['phantom'] for k in ('reduce','no-preference')))


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('game',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--before',action='store_true')
    args=parser.parse_args()
    package.require(__debug__,'Keep assertions enabled')
    run(args.game.resolve(),args.out,args.before)
