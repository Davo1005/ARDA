import { readFileSync, writeFileSync } from 'node:fs';
import { resolve,join } from 'node:path';
import { pathToFileURL } from 'node:url';
import { createHash } from 'node:crypto';
const [publication,input,output]=process.argv.slice(2);
const clockFile=join(resolve(publication),'wwwroot','rival-motion.js');
const {RivalMotion}=await import(pathToFileURL(clockFile));
const raw=JSON.parse(readFileSync(input,'utf8'));
const byWalk=Map.groupBy(raw.frames,frame=>frame.side+'/'+frame.posture);
for(const frames of byWalk.values()){
  const motions=new Map();
  for(const frame of frames){
    frame.actors=frame.actors.map(actor=>({...actor,
      walkPhase:actor.horizontalTravelM*Math.PI*2/2.4%(Math.PI*2),walkAmount:Math.min(1,actor.walkSpeedMps/6)}));
    frame.renderActors=frame.actors.map(actor=>{
      if(!motions.has(actor.id))motions.set(actor.id,new RivalMotion());
      const motion=motions.get(actor.id);
      if(frame.tick%3===0)motion.observe(actor,frame.timeMs);
      return motion.sample(frame.timeMs);
    });
    frame.camera=frame.actors.find(actor=>actor.id===frame.sh);
  }
}
raw.clock={rendererModuleSha256:createHash('sha256').update(readFileSync(clockFile)).digest('hex'),schema:'frames ordered by side (left then right), stance (SS/SC/CS/CC), and inclusive native tick 0..30. Each actor id is its original seat. Camera and all actor positions are from before the independent shot.',nativeActors:'Player.Move runs at 60 Hz. actors.walkSpeedMps is measured from the last tick, and walkPhase/walkAmount here are indicative displacement/stride and normalised speed. The native server transmits position, yaw and crouch, not gait phase.',renderActors:'Published RivalMotion.observe every three native ticks (20 Hz ideal network), RivalMotion.sample every native frame before shot; use these x/y/z/yaw/walkPhase/walkAmount for live-style remote actors. Scene clock = 4500 ms + tick/60 s. No jitter, packet loss, view shake or hit reaction.',postures:'First flag is shooter, second is aimed A7. Intervening A3 stays standing. C1 starts standing with authored yaw 0 throughout its left/right strafe. The four controls are fresh rooms fired at the same tick.',controls:'held-c1 leaves C1 at its original spawn; omit-c1 removes only C1; omit-a3 removes only A3; duel retains the original shooter and aimed rival. Every test starts at the original seats before any control removal.'};
writeFileSync(output,JSON.stringify(raw)+'\n');
