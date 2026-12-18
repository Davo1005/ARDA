"""Compare ordered catalog release geometry across two running ARDA publications."""
import argparse
import hashlib
import json
from pathlib import Path

from playwright.sync_api import sync_playwright


LOAD = """async () => {
  const [{catalogReleaseFaces},{deviceTiles},{finishFamily},{supportHandForSlot}] = await Promise.all([
    import('/world-renderer.js'), import('/assets/loadout/ui/device-tiles.js'),
    import('/assets/arda/devices/finishes/registry.js'), import('/long-hand-pose.js')
  ]);
  window.releaseFaces=catalogReleaseFaces;
  return [{slot:0,key:null,skins:[],longGrip:false},...deviceTiles.map(tile=>({
    slot:tile.slot,key:tile.key,longGrip:!!supportHandForSlot(tile.slot),
    skins:finishFamily(tile.key)?.finishes.map(f=>f.id) ?? (tile.supportsLegacyFinishes?['ember','tide','aurora']:[])
  }))];
}"""

PROBE = """async ({model,team,group,devices,reduced,mixed,diagnose})=>{
  const now=8420, out=[], clock=Date.now;
  let clockStep=0;
  Date.now=()=>172800000+240*clockStep;
  const bed=(x,z)=>-.043+.023*x+.011*z;
  const slope=(x,z)=>1.11+.09*x-.037*z;
  const graded=Object.assign((x,z)=>slope(x,z),{supportAt:slope});
  const edge=Object.assign((x,z)=>x>0?1.15:.32,{supportAt:(x,z)=>x>0?1.15:undefined});
  const grounds=[['none',undefined],['old-floor',bed],['ramp',graded],['step',edge]];
  const stances=[
    ['standing',{}],['walk',{walkAmount:.73}],['sprint',{walkAmount:1,sprinting:true}],
    ['crouch',{crouching:true}],['crouch-walk',{crouching:true,walkAmount:.61}],
    ['airborne',{grounded:false,y:2.72,walkAmount:.82}],['rising',{y:2.1,walkAmount:.4}]
  ];
  const digest=async bytes=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),
    n=>n.toString(16).padStart(2,'0')).join('');
  function record(values,peers,time,floor){
    const actual=releaseFaces(peers,time,floor),active=peers.filter(p=>p.catalogUsePulse>0&&!p.radioInHand);
    if(actual.length!==active.length*12)throw Error('Wrong ring count '+actual.length);
    values.push(actual.length);
    for(let i=0;i<actual.length;i++){
      const f=actual[i],p=active[Math.floor(i/12)],c=p.team==='amber'?[255,203,137]:[156,248,234];
      if(Object.keys(f).sort().join()!=='color,opacity,points'||f.opacity!==p.catalogUsePulse||
        f.color.length!==3||f.color.some((n,j)=>n!==c[j])||f.points.length!==4)throw Error('Invalid release face '+i);
      values.push(...f.color,f.opacity);
      for(const point of f.points){
        if(point.length!==3||!point.every(Number.isFinite))throw Error('Invalid vertex '+i);
        values.push(...point);
      }
    }
    return actual.length;
  }
  function deviceStates(slot){
    if(slot===9)return Array.from({length:12},(_,i)=>({echoMarked:i>=6,step:i%6}));
    if(slot===10)return [0,1,2,3].map(chimeBeat=>({chimeBeat}));
    if(slot===11||slot===12)return [0,1,2].map(catalogEffectPose=>({catalogEffectPose}));
    if(slot===13)return [0,1,2].map(chorusPose=>({chorusPose}));
    if(slot===14)return [null,'moving','still'].map(lanternHitType=>({lanternHitType}));
    if((slot>=15&&slot<=17)||slot>=35)return [0,.15,.31,.76,.999,1].map(expansionActionProgress=>({expansionActionProgress}));
    return [];
  }
  for(const dev of devices){
    const {slot,key,skins}=dev;
    let values=[],cases=0,faces=0;
    const detail=[];
    const check=async (name,peers,time,ground)=>{
      const start=values.length;
      faces+=record(values,peers,time,ground);
      if(diagnose)detail.push([name,await digest(new Float64Array(values.slice(start)))]);
      cases++;
    };
    const base={id:'first',x:.035,z:-2.33,yaw:-.73,modelId:model,team,activeSlot:slot,
      deviceKey:key,catalogUsePulse:.375,walkPhase:1.23};
    if(mixed){
      // Alternate crews and appearances within one call and revisit prior entries
      // after another slot has populated the same native cache.
      const group=Array.from({length:16},(_,i)=>({...base,id:'r'+i,x:i*.75-3,z:1-i*.23,
        modelId:['fitter','signal','wayfinder'][i%3],team:['amber',null,'cyan'][Math.floor(i/3)%3],
        yaw:i*1.03,walkPhase:i*.64,walkAmount:(i%3)/2,crouching:i%3===1,grounded:i%4!==3,
        echoTarget:i%2===0,radioInHand:i%7===2,catalogUsePulse:[1,.42,0,.017][i%4],
        activeSlot:i%4===1?1:slot}));
      await check('room',group,now,graded);
      await check('reverse',group.reverse(),now+91,edge);
      await check('empty',[],now,undefined);
    }else{
      for(const [index,[stance,state]] of stances.entries())for(const [ground,floor] of grounds){
        const x=index%2?-.035:.035,z=base.z,yaw=-1.87+index*.71;
        const peer={...base,x,z,yaw,walkPhase:.39+index*.82,longHitStrength:index%2?.82:0,...state};
        if(floor?.supportAt && peer.y===undefined && index%3!==0)peer.y=floor.supportAt(x,z);
        const faded={...peer,id:'second',x:x+.079,yaw:yaw+.35,catalogUsePulse:.00001};
        // A radio may occupy the hand during a positive pulse. Idle, absent
        // and expired pulses also leave no geometry in the output sequence.
        const skipped=[{...peer,radioInHand:true},{...peer,catalogUsePulse:0},
          {...peer,catalogUsePulse:undefined},{...peer,catalogUsePulse:-.01}];
        await check(stance+'/'+ground,[{...peer,catalogUsePulse:1},...skipped,peer,faded],now+index*83,floor);
      }
      const variants=deviceStates(slot);
      for(const [i,change] of variants.entries()){
        clockStep=change.step??0;
        await check('mode/'+i,[{...base,...change,catalogUsePulse:.83,echoTarget:true,
          expansionActionProgress:change.expansionActionProgress,walkAmount:.67,longHitStrength:.83}],now+i*149,graded);
      }
      clockStep=0;
      // Finishes can replace the held mesh and its grip, even on the same slot.
      if(!reduced && slot%9===group)for(const [i,skin] of skins.entries()){
        const painted=i%2?{activeSkinId:skin}:{equippedSkinId:skin};
        await check('finish/'+skin,[{...base,...painted,echoTarget:i%2===0,crouching:i%2===1,
          walkAmount:.6,catalogUsePulse:.49}],now+73,bed);
      }
      if(slot===0){
        const {modelId,activeSlot,...legacy}=base;
        await check('model-alias',[{...legacy,model:modelId},legacy],now,graded);
      }
    }
    out.push({slot,cases,faces,hash:await digest(new Float64Array(values)),detail});
  }
  Date.now=clock;
  return out;
}"""


def open_build(context, origin):
    page = context.new_page()
    page.goto(origin.rstrip("/") + "/health")
    devices = page.evaluate(LOAD)
    return page, devices


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("baseline")
    ap.add_argument("candidate")
    ap.add_argument("--output", type=Path)
    args = ap.parse_args()
    total_cases = total_faces = 0
    sources = {}
    summary = hashlib.sha256()
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome") as browser:
        context = browser.new_context()
        # Reclaim the old build's full equipment meshes between appearances.
        # The mixed-room pass independently catches cache aliasing across outfits.
        profiles = [(model, team) for model in ("fitter", "signal", "wayfinder") for team in ("cyan", "amber", None)]
        for group, (model, team) in enumerate([*profiles, ("mixed", None)]):
            old, devices = open_build(context, args.baseline)
            new, other = open_build(context, args.candidate)
            if group == 0:
                for name, page in (("baseline", old), ("candidate", new)):
                    source = page.evaluate("async()=>await (await fetch('/world-renderer.js')).text()")
                    sources[name] = hashlib.sha256(source.encode()).hexdigest()
                if sources["baseline"] == sources["candidate"]:
                    raise AssertionError("Both origins serve the same world-renderer.js")
            if devices != other:
                raise AssertionError("Equipment or finish manifest differs between publications")
            mixed = group == len(profiles)
            for reduced in (False, True):
                for page in (old, new):
                    page.emulate_media(reduced_motion="reduce" if reduced else "no-preference")
                # Mixed-room tests use a one-hand, two-hand and expansion release
                # after the cache has been seeded by neighboring crews.
                covered = [d for d in devices if d["slot"] in (2, 19, 16, 35)] if mixed else devices
                opts = dict(model=model, team=team, group=group, reduced=reduced, devices=covered, mixed=mixed)
                a, b = (page.evaluate(PROBE, opts) for page in (old, new))
                for first, second in zip(a, b, strict=True):
                    if first != second:
                        slot = first["slot"]
                        detail = dict(opts, devices=[d for d in covered if d["slot"] == slot], diagnose=True)
                        l, r = (p.evaluate(PROBE, detail)[0]["detail"] for p in (old, new))
                        labels = [x[0] for x, y in zip(l, r, strict=True) if x != y]
                        raise AssertionError(f"Release mismatch for {model}/{team}, slot {slot}, "
                                             f"reduced motion={reduced}, rows={labels}")
                    total_cases += first["cases"]
                    total_faces += first["faces"]
                    summary.update(bytes.fromhex(first["hash"]))
            old.close()
            new.close()
            print(f"Matched {model}/{team}", flush=True)
        result = dict(cases=total_cases, faces=total_faces, orderedVertices=total_faces*4,
                      devices=len(devices)-1, longGripSlots=[d["slot"] for d in devices if d["longGrip"]],
                      paintedFinishes=sum(len(d["skins"]) for d in devices), crews=[p[0] for p in profiles[::3]],
                      teamAppearances=["cyan", "amber", None], reducedMotion=[False, True],
                      sha256=summary.hexdigest(), rendererSha256=sources, engine=browser.version)
    if args.output:
        args.output.write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8")
    print(json.dumps(result), flush=True)


if __name__ == "__main__":
    main()
