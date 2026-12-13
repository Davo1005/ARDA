import {box, face, instance, mesh, strut} from "../depot/geometry.js";

// The walkable shell comes from the server's map. Each scene adds its own
// finishes, landmarks and roof above this exact footprint.
export function interiorScene(plan, style, authoredArt, dress) {
  const shell = mesh(plan.key + "-walls-and-openings");
  const rooms = mesh(plan.key + "-room-finishes");
  const yard = mesh(plan.key + "-grounds");
  const half = plan.halfSize;
  const {width, depth, divide, height} = style;
  const halfX = width / 2, halfZ = depth / 2;
  const part = (x,z) => (divide === "x" ? x : z) < 0 ? "firstWall" : "secondWall";
  for (const block of plan.blocks) {
    const {x,z,w,d,h} = block;
    // A continuous side wall may span both rooms. Split just its finish at
    // the partition while preserving the authoritative outer faces.
    const splitX = divide === "x" && w > width * .6;
    const splitZ = divide === "z" && d > depth * .6;
    if (splitX || splitZ) {
      for (const side of [-1,1]) {
        const cx = x + (splitX ? side*w/4 : 0), cz = z + (splitZ ? side*d/4 : 0);
        box(shell,part(cx,cz),cx,h/2,cz,splitX?w/2:w,h,splitZ?d/2:d);
      }
    } else {
      box(shell,part(x,z),x,h/2,z,w,h,d);
    }
  }
  const portals = plan.doors.map((door,index) => {
    const alongX = door.axis === "x";
    const sideThickness = plan.blocks.find(b=>alongX
      ? Math.abs(b.z-door.z)<.001 && b.w>b.d
      : Math.abs(b.x-door.x)<.001 && b.d>b.w);
    const thickness = alongX ? sideThickness.d : sideThickness.w;
    const point = (u,y,v=0) => alongX ? [door.x+u,y,door.z+v] : [door.x+v,y,door.z+u];
    const beam = (mat,u,y,v,w,h,d) => box(rooms,mat,...point(u,y,v),alongX?w:d,h,alongX?d:w);
    beam(part(door.x,door.z),0,(height+door.height)/2,0,door.width,height-door.height,thickness);
    for (const side of [-1,1]) {
      beam(index===1?"partitionTrim":"trim",side*(door.width/2+.09),door.height/2,0,.18,door.height,thickness+.08);
    }
    beam(index===1?"partitionTrim":"trim",0,door.height+.10,0,door.width+.36,.20,thickness+.11);
    return {...door,point,beam};
  });
  for(const side of [-1,1]) {
    const x = divide === "x" ? side*width/4 : 0, z = divide === "z" ? side*depth/4 : 0;
    box(rooms,side<0?"firstFloor":"secondFloor",x,-.04,z,divide==="x"?halfX:width,.08,divide==="z"?halfZ:depth);
  }
  face(yard,"earth",[[-half,-.075,-half],[-half,-.075,half],[half,-.075,half],[half,-.075,-half]]);
  for (const side of [-1,1]) {
    box(yard,"trim",side*(half+.2),.11,0,.4,.22,half*2);
    box(yard,"trim",0,.11,side*(half+.2),half*2+.8,.22,.4);
  }
  dress({rooms,yard,portals,halfX,halfZ,height,half});
  const meshes = [shell,rooms,yard];
  // Keep the artist's mesh/material references intact when combining the
  // prefixed fit-out palette with the map builder's architectural finishes.
  const finishName = id => plan.key + "-" + id;
  for (const mesh of meshes) {
    for (const face of mesh.faces) face.material=finishName(face.material);
  }
  return {
    materials:{
      ...Object.fromEntries(Object.entries(style.colors).map(([id,color])=>[finishName(id),{color}])),
      ...authoredArt.materials
    },
    meshes:[...meshes,...authoredArt.meshes],
    instances:[...meshes.map(m=>instance(m.id,0,0,0)),...authoredArt.instances],
    lighting:style.lighting
  };
}

// Horizontal flush patches and upper-wall detailing never add a threshold.
export function paving(model, material, x,z,w,d, y=-.04) {
  face(model,material,[[x-w/2,y,z-d/2],[x-w/2,y,z+d/2],[x+w/2,y,z+d/2],[x+w/2,y,z-d/2]]);
}

export function arch(model, material, point, width, rise, footY, offset, thickness) {
  const divisions=12;
  let previous=point(-width/2,footY,offset);
  for(let i=1;i<=divisions;i++) {
    const angle=Math.PI*(1-i/divisions);
    const next=point(Math.cos(angle)*width/2,footY+Math.sin(angle)*rise,offset);
    strut(model,material,previous,next,thickness);
    previous=next;
  }
}
