"""Compare 21 first appearances against their cached swaps and prior RGBA images."""
from argparse import ArgumentParser
import json
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright
import verify_web_package as package


PROBE = """async ({width,team,painted,prepared,priority})=>{
  const {HeldDeviceView}=await import('/loadout-view.js');
  const {playableTiles}=await import('/assets/loadout/ui/device-tiles.js');
  const {finishFamily}=await import('/assets/arda/devices/finishes/registry.js');
  const check=(ok,why)=>{if(!ok)throw Error(why)};
  const view=new HeldDeviceView(), canvas=document.createElement('canvas');
  document.body.replaceChildren(canvas);
  const scale=width===1280?720:512, height=width*9/16;
  canvas.width=width; canvas.height=height;
  const ctx=canvas.getContext('2d',{willReadFrequently:true});
  const players=playableTiles.map(tile=>({
    id:'C',team,modelId:'fitter',activeSlot:tile.slot,deviceKey:tile.key,
    activeSkinId:painted?finishFamily(tile.key).finishes[0].id:tile.key+'-base',
    spawnSequence:1,pulseSequence:0,lastLongUse:null,x:0,y:0,z:0,grounded:true
  }));
  check(players.length===21,'roster');
  // Rotate the leading slot across pages so JIT startup is not tied to one weapon.
  const n=(team==='amber'?6:0)+(painted?12:0)+(scale===512?2:0);
  players.push(...players.splice(0,n));
  const frame=()=>new Promise(accept=>requestAnimationFrame(()=>accept(performance.now())));
  const surfaces=new Set(), preload={}, requests=[];
  if(prepared){
    // Follow the real worker's transferred arrays into the exact surfaces
    // used by the first swap. Remove both probes before measuring draws.
    const Original=window.Worker, proto=CanvasRenderingContext2D.prototype;
    const put=proto.putImageData, buffers=new WeakSet();
    let start,completed;
    window.Worker=class extends Original {
      postMessage(data,...args){
        if(this.equip)requests.push(data.slot);
        return super.postMessage(data,...args);
      }
      constructor(...args){
        super(...args);
        this.equip=new URL(args[0],location.href).pathname.endsWith('/equip-worker.js');
        if(this.equip)
          this.addEventListener('message',({data})=>{
            if(data?.image?.pixels)buffers.add(data.image.pixels.buffer);
          });
      }
    };
    proto.putImageData=function(image,...args){
      const result=put.call(this,image,...args);
      if(buffers.has(image.data.buffer)){
        surfaces.add(this.canvas);
        completed=performance.now();
      }
      return result;
    };
    try{
      const equippedSkinIdsBySlot=Object.fromEntries(players.map(p=>[p.activeSlot,p.activeSkinId]));
      const waiting={...players.find(p=>p.activeSlot===19),equippedSkinIdsBySlot};
      start=performance.now();
      view.prepareLoadout(waiting,canvas,false);
      preload.scheduleMs=+(performance.now()-start).toFixed(2);
      while(surfaces.size<priority.length&&performance.now()-start<10000)await frame();
      check(surfaces.size===priority.length,'missing equip images '+surfaces.size);
      preload.completedMs=+(completed-start).toFixed(2);
      if(priority.length===18){
        check(requests.join(',')===priority.join(','),'equip request order');
        preload.requests=requests;
        preload.rgbaBytes=[...surfaces].reduce((n,s)=>n+s.width*s.height*4,0);
      }
    }finally{
      proto.putImageData=put;
      window.Worker=Original;
    }
  }
  async function sample(p,now){
    ctx.clearRect(0,0,width,height);
    const start=await frame();
    const kick=view.observe(p,now), f=view.frame(ctx,p,now,1,kick);
    const prepared=performance.now();
    view.draw(ctx,p,now,1,kick,f);
    const end=performance.now();
    const next=await frame();
    check(f.sprite.scale===scale&&ctx.getTransform().isIdentity,'sprite '+p.activeSlot);
    // Read back only after both the draw timer and next-frame timer have stopped.
    const pixels=ctx.getImageData(0,0,width,height).data;
    const digest=await crypto.subtle.digest('SHA-256',pixels);
    const hash=Array.from(new Uint8Array(digest),v=>v.toString(16).padStart(2,'0')).join('');
    let count=0,minX=width,minY=height,maxX=0,maxY=0,clear=Infinity;
    for(let i=3;i<pixels.length;i+=4)if(pixels[i]>=96){
      const k=i>>2, x=k%width, y=Math.floor(k/width);
      count++;minX=Math.min(x,minX);minY=Math.min(y,minY);
      maxX=Math.max(x,maxX);maxY=Math.max(y,maxY);
      clear=Math.min(clear,(x-width/2)**2+(y-height/2)**2);
    }
    const visible={hash,area:count,box:[minX,minY,maxX+1,maxY+1],clear:+Math.sqrt(clear).toFixed(2)};
    check(count>width*height*.004&&clear>=100,'visibility '+p.activeSlot+' '+JSON.stringify(visible));
    const ms=n=>Math.round(n*100)/100;
    const time={prepareMs:ms(prepared-start),drawMs:ms(end-prepared),totalMs:ms(end-start),gapMs:ms(next-start)};
    return {visible,time,sprite:f.sprite};
  }
  const cache=[],rows=[];
  view.observe(players.at(-1),0);
  let now=0;
  for(const p of players){
    const first=await sample(p,now+=500);
    check(surfaces.has(first.sprite.surface)===(prepared&&priority.includes(p.activeSlot)),
      'wrong preparation '+p.activeSkinId);
    cache.push(first.sprite);
    rows.push({slot:p.activeSlot,id:p.activeSkinId,first:first.time,draw:first.visible});
  }
  for(const [i,p] of players.entries()){
    const again=await sample(p,now+=500);
    const settled=await sample(p,now+=300);
    const row=rows[i];
    check(again.sprite===cache[i]&&settled.sprite===cache[i],'eviction '+row.id);
    check(again.visible.hash===row.draw.hash,'cached pixels '+row.id);
    check(settled.visible.hash!==row.draw.hash,'missing draw transition '+row.id);
    row.warm=again.time;
    row.idle=settled.visible;
  }
  return {width,height,team,painted,scale,rows,...(prepared?{preload}:{})};
}"""


def summary(cases, slots=None):
    result = {}
    for scale in (720,512):
        entries = [r for case in cases if case['scale']==scale for r in case['rows']
                   if slots is None or r['slot'] in slots]
        stats = dict(samples=len(entries))
        for kind in ('first','warm'):
            samples = [r[kind] for r in entries]
            stats[kind] = {k:round(median(s[k] for s in samples),3) for k in samples[0]}
            stats[kind]['maxMs'] = max(s['totalMs'] for s in samples)
        stats['slowest'] = max(entries,key=lambda r:r['first']['totalMs'])['id']
        stats['minArea'] = min(r[pose]['area'] for r in entries for pose in ('draw','idle'))
        stats['minClear'] = min(r[pose]['clear'] for r in entries for pose in ('draw','idle'))
        result[str(scale)] = stats
    return result


# Compare the entire unscaled foreground buffer, including normally offscreen
# regions that movement can expose, along with the default inventory portrait.
FINISHES = """async slot=>{
  const {heldFirearm}=await import('/assets/arda/devices/held-firearm.js');
  const {heldBlade}=await import('/assets/arda/devices/held-blade.js');
  const {selectedProp}=await import('/loadout-model.js');
  const {playableTiles}=await import('/assets/loadout/ui/device-tiles.js');
  const {finishFamily}=await import('/assets/arda/devices/finishes/registry.js');
  const {devicePortrait}=await import('/assets/loadout/ui/device-portrait.js');
  const tile=playableTiles.find(t=>t.slot===slot);
  async function hash(pixels){
    const bytes=await crypto.subtle.digest('SHA-256',pixels);
    return Array.from(new Uint8Array(bytes),v=>v.toString(16).padStart(2,'0')).join('');
  }
  const rows=[];
  for(const {id} of finishFamily(tile.key).finishes){
    const art=selectedProp(slot,id,0);
    if(art.mesh.id!==id)throw Error('missing finish '+id);
    const row={slot,id,portrait:await hash(devicePortrait(art).pixels)};
    for(const scale of [720,512])for(const team of ['cyan','amber']){
      const {surface}=slot<35?heldFirearm(art,slot,team,scale):heldBlade(art,slot,team,scale);
      const ctx=surface.getContext('2d');
      row[team+scale]=await hash(ctx.getImageData(0,0,surface.width,surface.height).data);
      surface.width=0;
    }
    rows.push(row);
  }
  return rows;
}"""


def finishes(browser,url,report,out,compare):
    data = []
    page = browser.new_page()
    page.goto(url+'/health')
    for slot in range(18,39):
        data.extend(page.evaluate(FINISHES,slot))
        print('Finish coverage',slot,len(data),flush=True)
    page.close()
    assert len(data)==len({r['id'] for r in data})==210
    for field in ('portrait','cyan512','amber512','cyan720','amber720'):
        assert len({r[field] for r in data})==210,field
    report['finishes'] = data
    report.pop('cases')
    (out/'results.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
    if compare:
        old = json.loads((compare/'results.json').read_bytes())
        assert old['reference']
        for a,b in zip(old['finishes'],data,strict=True):
            assert a==b,(b['id'],[k for k in b if a[k]!=b[k]])


def run(game, out, compare, all_finishes, prepared, expanded=False, all_firearms=False):
    priority=[19,35,18,33,27]+([24,26,30,25] if expanded or all_firearms else [])
    if all_firearms:
        priority.extend(s for s in range(18,35) if s not in priority)
    out.mkdir(exist_ok=False,parents=True)
    web = game/'wwwroot'
    report = dict(server=package.sha((game/package.DLL).read_bytes()), reference=not compare,
                  client=package.sha((web/'loadout-view.js').read_bytes()),
                  studio=package.sha((web/'assets/arda/devices/studio.js').read_bytes()),cases=[])
    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        with package.local_game(work,game,package.environment(work)) as server:
            with sync_playwright() as pw,pw.chromium.launch(channel='chrome') as browser:
                report['chrome'] = browser.version
                if all_finishes:
                    return finishes(browser,f'http://127.0.0.1:{server.port}',report,out,compare)
                for painted in (False,True):
                    for team in ('cyan','amber'):
                        for width in (1280,640):
                            page = browser.new_page(viewport=dict(width=width,height=width*9//16))
                            page.goto(f'http://127.0.0.1:{server.port}/health')
                            case = page.evaluate(PROBE,dict(width=width,team=team,painted=painted,prepared=prepared,priority=priority))
                            page.close()
                            rows = case['rows']
                            assert sorted(r['slot'] for r in rows)==list(range(18,39))
                            report['cases'].append(case)
                            print(width, team, 'finish' if painted else 'base',
                                  median(r['first']['totalMs'] for r in rows),flush=True)
    report['median'] = summary(report['cases'])
    if prepared:
        report['preloaded'] = summary(report['cases'],set(priority))
        print('Preloaded',report['preloaded'])
    for width in (640,1280):
        for team in ('cyan','amber'):
            rows = [row for c in report['cases'] if c['width']==width and c['team']==team for row in c['rows']]
            for pose in ('draw','idle'):
                assert len({r[pose]['hash'] for r in rows})==42,(width,team,pose)
                assert all(r[pose]['box'][3]==width*9//16 for r in rows)
    # Preserve the trial when a later comparison finds a mismatch. This lets
    # us identify affected slot/finish pairs without repeating the timing.
    (out/'results.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
    if compare:
        previous = json.loads((compare/'results.json').read_bytes())
        assert previous['reference']
        for old,new in zip(previous['cases'],report['cases'],strict=True):
            assert all(old[k]==new[k] for k in ('width','height','team','painted','scale'))
            for a,b in zip(old['rows'],new['rows'],strict=True):
                assert all(a[k]==b[k] for k in ('slot','id','draw','idle')), (new['width'],new['team'],b['id'])
    print(json.dumps(report['median'],indent=2))


if __name__=='__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('game',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--compare',type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--finishes',action='store_true',help='Compare 210 painted portraits and 840 full hand buffers')
    mode.add_argument('--prepared',action='store_true',help='Complete the waiting-room preload before measuring')
    parser.add_argument('--expanded',action='store_true',help='Expect the four extra Escapement slots')
    parser.add_argument('--all-firearms',action='store_true',help='Check all 17 firearms and the primary knife')
    args = parser.parse_args()
    package.require(__debug__,'Use Python assertions')
    package.require(not args.prepared or args.compare,'Compare prepared draws against an unprepared reference')
    run(args.game.resolve(),args.out.resolve(),args.compare,args.finishes,args.prepared,args.expanded,args.all_firearms)
