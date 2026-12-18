// Most Rosevault trim is set into solid masonry. Remove an entire face only
// when all its vertices are strictly inside another closed axis-aligned box.
const cubeFaces=[[0,3,2,1],[4,5,6,7],[0,4,7,3],[1,2,6,5],[0,1,5,4],[3,7,6,2]];
function hasBoxFaces(faces,start,first){
  for(let j=0;j<6;j++){
    const ring=faces[start+j].indices;
    if(ring.length!==4)return false;
    for(let k=0;k<4;k++)if(ring[k]!==first+cubeFaces[j][k])return false;
  }
  return true;
}

function solidBounds(model){
  const bounds=[];
  for(let i=0;i+5<model.faces.length;i++){
    const indices=model.faces[i].indices,first=indices[0];
    if(indices.length!==4 || indices[1]!==first+3 || indices[2]!==first+2 || indices[3]!==first+1)continue;
    if(!hasBoxFaces(model.faces,i,first))continue;
    const p=model.vertices.slice(first,first+8),lo=p[0],hi=p[6];
    if(hi.every((value,k)=>value>lo[k]) && p.every(([x,y,z],j)=>
      x===(cubeFaces[2].includes(j)?lo[0]:hi[0]) && y===(cubeFaces[4].includes(j)?lo[1]:hi[1]) &&
      z===(j<4?lo[2]:hi[2])))bounds.push({lo,hi});
    i+=5;
  }
  return bounds;
}

function indexSolids(model){
  // A buried face must have its first corner inside the enclosing box.
  // Only visit boxes that touch that corner's one-metre floor cell. Use
  // floor on both sides so negative coordinates and cell edges agree.
  const cells=new Map();
  for(const box of solidBounds(model)){
    const {lo,hi}=box;
    for(let x=Math.floor(lo[0]);x<=Math.floor(hi[0]);x++){
      let column=cells.get(x);
      if(!column){column=new Map();cells.set(x,column);}
      for(let z=Math.floor(lo[2]);z<=Math.floor(hi[2]);z++){
        let cell=column.get(z);
        if(!cell){cell=[];column.set(z,cell);}
        cell.push(box);
      }
    }
  }
  return cells;
}

function omitInteriors(model){
  const cells=indexSolids(model);
  const faces=model.faces.filter(face=>{
    const [x,y,z]=model.vertices[face.indices[0]];
    const nearby=cells.get(Math.floor(x))?.get(Math.floor(z));
    if(!nearby)return true;
    for(const {lo,hi} of nearby){
      if(x<=lo[0] || x>=hi[0] || y<=lo[1] || y>=hi[1] || z<=lo[2] || z>=hi[2])continue;
      if(face.indices.every(i=>model.vertices[i].every((v,k)=>v>lo[k]+.00003 && v<hi[k]-.00003)))return false;
    }
    return true;
  });
  return {...model,faces};
}

// Facing strips are baked one strip at a time and run the length of the
// train. Keep nearby strips in the same GPU ranges as the adjacent windows.
function carriageBays(model){
  const bays=new Map();
  for(const face of model.faces){
    let near=Infinity,far=-Infinity;
    for(const i of face.indices){
      const z=model.vertices[i][2];
      near=Math.min(near,z);far=Math.max(far,z);
    }
    const first=Math.floor((near-.01)/4),last=Math.floor((far+.01)/4);
    const span={face,bays:[]};
    for(let key=first;key<=last;key++){
      if(!bays.has(key))bays.set(key,{next:0,faces:[]});
      const bay=bays.get(key);bay.faces.push(span);span.bays.push(bay);
    }
  }
  const ordered=[...bays].sort((a,b)=>a[0]-b[0]).map(([,bay])=>bay);
  const faces=[];
  // Every shared bay preserves its original ordering, including coplanar
  // trim and overlapping strips. The earliest remaining face is always ready.
  while(faces.length<model.faces.length){
    for(const bay of ordered){
      const candidate=bay.faces[bay.next];
      if(!candidate || !candidate.bays.every(b=>b.faces[b.next]===candidate))continue;
      for(const b of candidate.bays)b.next++;
      faces.push(candidate.face);
      break;
    }
  }
  return {...model,faces};
}

export function finishStationMesh(model){
  switch(model.id){
    case "station-platform":
      // The backs of the paving slabs lie inside the continuous mortar bed.
      return {...model,faces:model.faces.filter(f=>!((f.material.startsWith("pavement-") || f.material.startsWith("slabWarm-")) &&
        f.indices.every(i=>model.vertices[i][1]===-.024)))};
    case "shut-carriage-and-passengers": return carriageBays(omitInteriors(model));
    case "yerevan-station-material-details":
    case "yerevan-tuff-arcade":
    case "yerevan-market-frontages":
    case "yerevan-clockmakers-room":
    case "yerevan-station-waiting-room": return omitInteriors(model);
    default: return model;
  }
}
