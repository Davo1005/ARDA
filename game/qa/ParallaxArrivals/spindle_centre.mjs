import {indexScene} from "./scene_segments.mjs";

function include(intervals,t){
  const end=intervals.at(-1);
  if(end&&end[1]===t-1)end[1]=t;
  else intervals.push([t,t]);
}

function checkOpenings(cast,held,tracks,contacts) {
  const torso=([x,,z,,y])=>[x,y,z];
  let tested=0,blocked=0,raised=0,nativeStops=0,unseen=0;
  const byMesh={},byAssignment={};
  for(const row of contacts){
    const c=tracks["c"+row.cyan+"-"+row.cyanMark],a=tracks["a"+row.amber+"-"+row.amberMark];
    const title="C"+row.cyan+"/A"+row.amber+" "+row.cyanMark+row.amberMark;
    const windows=(held?row.stopped:row).cyanToAmber;
    for(let t=0;t<=row.throughTick;t++) {
      const p=torso(c[held?Math.min(t,row.cyanDeckTick):t]);
      const q=torso(a[held?Math.min(t,row.amberDeckTick):t]);
      const hits=cast(p,q);
      if(!windows.some(([lo,hi])=>lo<=t&&t<=hi)){
        nativeStops++;
        if(!hits.length)unseen++;
        continue;
      }
      tested++;
      if(!hits.length)continue;
      blocked++;
      if(p[1]!==1.21||q[1]!==1.21)raised++;
      include(byAssignment[title]??=[],t);
      for(const id of new Set(hits.map(r=>r[0])))byMesh[id]=(byMesh[id]??0)+1;
    }
  }
  return {tested,blocked,raised,byMesh,byAssignment,nativeStops,unseen};
}

export function centreCheck(scene,tracks,contacts,live,held){
  const {cast,count}=indexScene(scene);
  const audit={triangles:count,clearSweeps:{},centreTrials:{},
    crossingFields:["mesh","face","material","fromCyanM","fromAmberM","x","y","z"],
    crossingDetails:[],edges:[]};
  const torso=v=>[v.x,v.torsoY,v.z];
  const round=v=>+v.toFixed(9);
  for(const [policy,packet] of [["moving",live],["held",held]]){
    audit.clearSweeps[policy]=checkOpenings(cast,policy==="held",tracks,contacts);
    for(const trial of packet.assignments){
      const {cyan,amber}=trial.samples[0];
      if(cyan.seat!==5||amber.seat!==5)continue;
      const meshTicks={},blocked=[],unseen=[],obstructions=[],details=[],edges=[];
      const tag=policy+" "+trial.cyanMark+trial.amberMark;
      for(const frame of trial.samples){
        const t=frame.tick,p=torso(frame.cyan),q=torso(frame.amber),hits=cast(p,q);
        const native=frame.cyanToAmber.pulseReaches;
        if(native!==frame.amberToCyan.pulseReaches||native!==trial.cyanWindows.some(([a,b])=>t>=a&&t<=b))
          throw new Error("Nonreciprocal centre shot "+tag+" at "+t);
        if(hits.length)include(blocked,t);
        if(native&&hits.length)include(obstructions,t);
        if(!native&&!hits.length)include(unseen,t);
        for(const mesh of new Set(hits.map(r=>r[0])))include(meshTicks[mesh]??=[],t);
        if(t<92||t>105)continue;
        const limit=shot=>shot.pulseHit?[shot.pulseHit.faces.map(f=>f.index),round(shot.pulseHit.distance)]:null;
        edges.push([t,limit(frame.cyanToAmber),limit(frame.amberToCyan),hits.length]);
        if(t>=97&&hits.length)details.push([t,hits.map(h=>[...h.slice(0,3),...h.slice(3).map(round)])]);
        if(t===97)audit.lineAt97=[p,q];
      }
      if(!audit.edges.length){
        audit.edges=edges;
        audit.crossingDetails=details;
      }else if(JSON.stringify([edges,details])!==JSON.stringify([audit.edges,audit.crossingDetails]))
        throw new Error("Centre edges differ by mark or hold");
      audit.centreTrials[tag]={samples:trial.samples.length,nativeWindows:trial.cyanWindows,
        blocked,meshTicks,obstructions,unseen};
    }
  }
  return audit;
}
