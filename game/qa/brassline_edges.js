// Sample the prepared scene and skinned opponent in the same browser as the mask tests.
async () => {
  const {brasslineJoints,longEmitterTip} = await import('/world-renderer.js');
  const sub = (a,b) => [a[0]-b[0],a[1]-b[1],a[2]-b[2]];
  const dot = (a,b) => a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
  const cross = (a,b) => [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
  const sectors = [];
  function append(to, id, vertices, faces) {
    // Skip decals, which don't write occlusion. Split opaque fans in draw order.
    for (const {indices,material,decal} of faces) {
      if (decal) continue;
      const a=vertices[indices[0]];
      for (let i=1;i<indices.length-1;i++) {
        const b=vertices[indices[i]], c=vertices[indices[i+1]];
        const u=sub(b,a), v=sub(c,a), n=cross(u,v);
        if (!dot(n,n)) continue;
        to.push({id,material,a,u,v, x0:Math.min(a[0],b[0],c[0]), x1:Math.max(a[0],b[0],c[0]),
          z0:Math.min(a[2],b[2],c[2]), z1:Math.max(a[2],b[2],c[2])});
      }
    }
  }

  const meshes = new Map(view.scene.meshes.map(m=>[m.id,m]));
  for(const {position:[x,y,z],rotationY,scale:[sx,sy,sz],mesh} of view.scene.instances) {
    const m=meshes.get(mesh), c=Math.cos(rotationY),s=Math.sin(rotationY);
    const verts=m.vertices.map(([u,v,w])=>[x+c*u*sx+s*w*sz, y+v*sy, z-s*u*sx+c*w*sz]);
    append(sectors,mesh,verts,m.faces);
  }

  function first(triangles,origin,ray,limit) {
    const x=origin[0]+ray[0]*limit, z=origin[2]+ray[2]*limit;
    const x0=Math.min(origin[0],x),x1=Math.max(origin[0],x);
    const z0=Math.min(origin[2],z),z1=Math.max(origin[2],z);
    let best=null;
    for(const t of triangles){
      if(t.x1<x0 || t.x0>x1 || t.z1<z0 || t.z0>z1)continue;
      const q=cross(ray,t.v), det=dot(q,t.u);
      if(Math.abs(det)<1e-12)continue;
      const delta=sub(origin,t.a), u=dot(delta,q)/det;
      if(u<0||u>1)continue;
      const w=cross(delta,t.u), v=dot(w,ray)/det;
      if(v<0 || u+v>1)continue;
      const d=dot(t.v,w)/det;
      if(d<0 || d>limit)continue;
      best={id:t.id,material:t.material,d};limit=d;
    }
    return best;
  }

  window.brassline = (r,cfg) => {
    const cam=cfg.camera, eye=cornerEye(cam);
    const opponent={id:'target',...cfg.targets[0],team:cfg.targetTeam,modelId:cfg.model,grounded:true,
      activeSlot:cfg.slot,y:cfg.base,walkAmount:0,walkPhase:0,yaw:cfg.heading};
    const body=[];
    let min=Infinity,max=-Infinity;
    for(const joint of brasslineJoints(opponent,4500,view.floorAt.heightAt)) {
      append(body,joint.id,joint.vertices,joint.faces);
      for(const face of joint.faces)for(const j of face.indices){
        const [x,y,z]=joint.vertices[j];
        const lateral=(x-cam.x)*r.ray[2]-(z-cam.z)*r.ray[0];
        min=Math.min(lateral,min);max=Math.max(lateral,max);
      }
    }
    const origin=[cam.x,eye,cam.z], sight=[r.ray[0],0,r.ray[2]];
    const limit=r.along+2;
    const result={eye,min,max,body:first(body,r.source,r.ray,limit),crosshair:first(body,origin,sight,limit)};
    if (window.brassPart==='full') {
      result.shotMesh=first(sectors,r.source,r.ray,limit);
      result.cameraMesh=first(sectors,origin,sight,limit);
      if (r.source[0]>0) {
        const tip=longEmitterTip({...cam,team:cfg.targetTeam==='cyan'?'amber':'cyan',
          grounded:true,modelId:cfg.model,activeSlot:cfg.slot,walkAmount:0,walkPhase:0},4500,view.floorAt.heightAt);
        result.tip=tip;
        result.tipMesh=first(sectors,tip,sight,limit);
        const delta=sub(tip,origin);
        result.tipPath=first(sectors,origin,delta,1);
      }
    }
    return result;
  };

  // Counterfactual geometric test only. Retain the native jamb's box and
  // ask whether any vertex of the posed opponent gets past it in plan.
  window.brassEnvelope = ({cfg,block}) => {
    const camera=cfg.camera, rival={id:'target',...cfg.targets[0],team:cfg.targetTeam,modelId:cfg.model,
      grounded:true,activeSlot:cfg.slot,y:cfg.base,walkAmount:0,walkPhase:0,yaw:cfg.heading};
    function cut([x,y,z]){
      let start=0,end=1;
      for (const [from,to,middle,half] of [[camera.x,x,block.x,block.w/2],[camera.z,z,block.z,block.d/2]]){
        if(Math.abs(to-from)<1e-12){
          if(Math.abs(from-middle)>half)return false;
        }else{
          const a=(middle-half-from)/(to-from), b=(middle+half-from)/(to-from);
          start=Math.max(start,Math.min(a,b));end=Math.min(end,Math.max(a,b));
        }
      }
      return start<=end;
    }
    const clear = new Set();
    for(const part of brasslineJoints(rival,4500,view.floorAt.heightAt)){
      for(const face of part.faces){
        if(face.indices.some(j=>!cut(part.vertices[j]))) {clear.add(part.id);break;}
      }
    }
    return [...clear].sort();
  };
  window.brassTop=()=>{
    const hit=first(sectors,[48.75,1.75,-7],[0,-1,0],1.75);
    return {...hit,y:1.75-hit.d};
  };
  return sectors.length;
}
