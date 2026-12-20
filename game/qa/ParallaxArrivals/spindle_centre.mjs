// Traverse the dressed, transformed static scene, including both sides of each
// fan triangle. Split by the longest axis so all 128 assignments fit in one run.
const sub=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]];
function indexScene(scene,triangle){
  const shapeByID=new Map(scene.meshes.map(m=>[m.id,m])), all=[];
  for(const {mesh:id,position:[tx,ty,tz],rotationY,scale:[sx,sy,sz]} of scene.instances){
    const m=shapeByID.get(id),c=Math.cos(rotationY),s=Math.sin(rotationY);
    const points=m.vertices.map(([x,y,z])=>[tx+c*x*sx+s*z*sz,ty+sy*y,tz-s*x*sx+c*z*sz]);
    for(const [face,{indices,material}] of m.faces.entries()){
      const a=points[indices[0]];
      for(let j=1;j+1<indices.length;j++){
        const b=points[indices[j]],v=points[indices[j+1]];
        all.push({mesh:id,face,material,test:triangle(a,b,v),lo:[0,1,2].map(i=>Math.min(a[i],b[i],v[i])),
          hi:[0,1,2].map(i=>Math.max(a[i],b[i],v[i]))});
      }
    }
  }
  function tree(rows){
    const lo=[Infinity,Infinity,Infinity],hi=lo.map(n=>-n);
    for(const r of rows)for(let i=0;i<3;i++){
      if(r.lo[i]<lo[i])lo[i]=r.lo[i];
      if(r.hi[i]>hi[i])hi[i]=r.hi[i];
    }
    if(rows.length<=12)return {lo,hi,rows};
    const ext=sub(hi,lo),k=ext.indexOf(Math.max(...ext)),h=Math.floor(rows.length/2);
    rows.sort((a,b)=>a.lo[k]+a.hi[k]-b.lo[k]-b.hi[k]);
    return {lo,hi,left:tree(rows.slice(0,h)),right:tree(rows.slice(h))};
  }
  const root=tree(all);
  function cast(p,q){
    const d=sub(q,p),len=Math.hypot(...d),hits=[];
    function query(node){
      let near=0,far=1;
      for(let i=0;i<3;i++){
        if(d[i]===0){
          if(p[i]<node.lo[i]||p[i]>node.hi[i])return;
          continue;
        }
        const lo=(node.lo[i]-p[i])/d[i],hi=(node.hi[i]-p[i])/d[i];
        near=Math.max(near,Math.min(lo,hi));far=Math.min(far,Math.max(lo,hi));
        if(near>far)return;
      }
      if(!node.rows){query(node.left);query(node.right);return;}
      for(const r of node.rows){
        const t=r.test(p,d);
        if(!t) continue;
        const at=p.map((n,k)=>n+d[k]*t);
        hits.push([r.mesh,r.face,r.material,t*len,(1-t)*len,...at]);
      }
    }
    query(root);
    return hits.sort((a,b)=>a[3]-b[3]||a[1]-b[1]);
  }
  return {cast,count:all.length};
}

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

export function centreCheck(scene,triangle,tracks,contacts,live,held){
  const {cast,count}=indexScene(scene,triangle);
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
