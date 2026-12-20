import {indexScene} from "./scene_segments.mjs";

// Projected faces are translucent. Give them a separate index to leave
// the opaque scene and its contact counts untouched.
export function projectionIndex(lights){
  const model={id:"projected-survey",vertices:[],faces:[]};
  for(const {points,opacity,color,rivet} of lights){
    if(!Number.isInteger(rivet)||!Array.isArray(color)||color.length!==3||!color.every(Number.isFinite)
        ||!(opacity>0&&opacity<1)||points.length!==4||points.some(p=>p.length!==3||!p.every(Number.isFinite)))
      throw new Error("Invalid projected light");
    const offset=model.vertices.length;
    model.vertices.push(...points);
    model.faces.push({indices:[offset,offset+1,offset+2,offset+3],material:color,rivet});
  }
  const instance={mesh:model.id,position:[0,0,0],scale:[1,1,1],rotationY:0};
  return {model,...indexScene({meshes:[model],instances:[instance]})};
}

// A projected face can sit behind the collision boundary. Retain both
// offsets from the physical entry points. Neither tests pixel visibility.
export function edgeAudit(scene,boxes,cast,tracks,contacts,reference,projection){
  const id="rivetline-trim";
  const covers=[23,25,26,27,28,30];
  const model=scene.meshes.find(v=>v.id===id);
  const placed=scene.instances.filter(v=>v.mesh===id);
  if(!model?.decoration||placed.length!==1||placed[0].position.some(v=>v!==0)
      ||placed[0].rotationY||placed[0].scale.some(v=>v!==1))throw new Error("Expected a single world-space trim");
  const inside=(point,box)=>point.every((v,i)=>v>=box[i][0]-1e-8&&v<=box[i][1]+1e-8);
  function assign(mesh){
    const counts={};
    const owners=mesh.faces.map(({indices},face)=>{
      const owner=covers.filter(i=>indices.every(n=>inside(mesh.vertices[n],boxes[i])));
      if(owner.length!==1)throw new Error("Outside an original cover at "+mesh.id+" face "+face);
      const [block]=owner;
      if(mesh===projection.model&&mesh.faces[face].rivet!==block)throw new Error("Wrong projected cover tag");
      counts[block]=(counts[block]??0)+1;
      return block;
    });
    return {counts,owners};
  }
  const trim=assign(model),lights=assign(projection.model);
  const path=([x,,z,,y])=>[x,y,z];
  const group=new Map(contacts.map(v=>["C"+v.cyan+"/A"+v.amber+" "+v.cyanMark+v.amberMark,v]));
  const result={trimFaces:model.faces.length,trimByCover:trim.counts,
    projectedFaces:projection.model.faces.length,projectedByCover:lights.counts,projectedTriangles:projection.count};
  for(const mode of ["moving","held"]){
    const held=mode==="held",counts={},samples=[];
    for(const [pair,t,[[block,entry,exit]]] of reference[mode]){
      const trial=group.get(pair);
      const point=(key,stop)=>path(tracks[key][held?Math.min(t,stop):t]);
      const p=point("c"+trial.cyan+"-"+trial.cyanMark,trial.cyanDeckTick);
      const q=point("a"+trial.amber+"-"+trial.amberMark,trial.amberDeckTick);
      const opaque=cast(p,q).filter(([mesh,face])=>mesh===id&&trim.owners[face]===block);
      const hits=projection.cast(p,q).filter(([,face])=>lights.owners[face]===block);
      const record=counts[block]??={tested:0,painted:0,projected:0,atEntryCyan:0,atEntryAmber:0,maxInsetMm:0};
      record.tested++;
      const end=(hit,target)=>{
        if(!hit)return null;
        const offset=1e3*Math.hypot(...target.map((v,i)=>v-hit[i+5]));
        const mm=+offset.toFixed(5);
        record.maxInsetMm=Math.max(record.maxInsetMm,mm);
        return [hit[1],mm,...hit.slice(5).map(v=>+v.toFixed(9))];
      };
      const first=end(hits[0],entry),last=end(hits.at(-1),exit);
      if(first)record.projected++;
      if(first?.[1]===0)record.atEntryCyan++;
      if(last?.[1]===0)record.atEntryAmber++;
      if(opaque.length)record.painted++;
      samples.push([pair,t,block,first,last]);
    }
    result[mode]={counts,samples};
  }
  return result;
}
