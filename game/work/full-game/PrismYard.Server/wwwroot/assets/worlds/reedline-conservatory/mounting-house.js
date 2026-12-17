import {box, face, mesh, strut} from "../../depot/geometry.js";

const finishes = {
  houseLime:"#c3bda3", houseStone:"#9c9a83", houseBrick:"#a3836b", houseBrickLight:"#ae9379",
  houseSlate:"#788b79", houseFloor:"#bbad8d", houseFlag:"#a9987d", houseGreen:"#3f6154",
  housePine:"#ad9572", houseBronze:"#ad915e", houseGlass:"#b5ccbf", houseCream:"#e6d7ad"
};
export const mountingHouseMaterials = Object.fromEntries(
  Object.entries(finishes).map(([id,color]) => [id,{color}])
);

// A clipped, condensed tile alphabet fits the small enamel plaques over the doors.
const glyphs = {
  A:["010","101","111","101","101"], D:["110","101","101","101","110"],
  E:["111","100","110","100","111"], G:["011","100","101","101","011"],
  H:["101","101","111","101","101"], I:["111","010","010","010","111"], V:["10001","10001","10001","01010","00100"],
  M:["10001","11011","10101","10001","10001"], N:["1001","1101","1011","1001","1001"],
  O:["010","101","101","101","010"], R:["110","101","110","101","101"],
  S:["011","100","010","001","110"], W:["10001","10001","10101","10101","01010"]
};
export function letters(model,word,pitch,point) {
  let u = -(Array.from(word).reduce((n,ch) => n + glyphs[ch][0].length + 1,0) - 1) * pitch / 2;
  for (const ch of word) {
    for (const [row,line] of glyphs[ch].entries()) {
      for (const run of line.matchAll(/1+/g)) {
        const left=u+run.index*pitch, right=left+run[0].length*pitch, top=(2.5-row)*pitch;
        face(model,"houseCream",[[left,top],[right,top],[right,top-pitch],[left,top-pitch]].map(([x,y])=>point(x,y)));
      }
    }
    u+=(glyphs[ch][0].length+1)*pitch;
  }
}

// The same branched seed silhouette is stamped into the fork stones and both doorplates.
function seedStamp(model,point) {
  const mark=points=>face(model,"houseCream",points.map(([u,v])=>point(u,v)));
  mark([[-.030,-.76],[.030,-.74],[.028,.42],[-.027,.42]]);
  for (const side of [-1,1]) {
    mark([[0,-.29],[side*.34,.012],[side*.445,.28],[side*.295,.075]]);
    mark([[side*.32,.055],[side*.323,.27],[side*.452,.50],[side*.472,.32],[side*.42,.17]]);
  }
  mark([[-.085,.45],[-.062,.64],[.009,.79],[.086,.60],[.077,.43],[.009,.31]]);
}

function dressWall(model,wall) {
  const {x,z,w,d,h}=wall, alongX=w>d, length=alongX?w:d, thickness=alongX?d:w;
  const outer = wall.id==="herbarium-west" || wall.id==="herbarium-south" ? -1 : 1;
  const part=(mat,u,y,v,width,height,depth)=>box(model,mat,
    x+(alongX?u:v*outer),y,z+(alongX?v*outer:u),alongX?width:depth,height,alongX?depth:width);
  part("houseLime",0,h/2,0,length,h,thickness);
  part("houseStone",0,.24,0,length+.012,.48,thickness+.02);
  // Two bonded brick courses at grade, with a drip edge clear of the planting and the sheets.
  const count=Math.ceil(length/.69), pitch=length/count;
  for (let row=0;row<2;row++) for (let i=0;i<count+row;i++) {
    const left=Math.max(0,(i-row*.5)*pitch),right=Math.min(length,(i+1-row*.5)*pitch);
    part((i+row)%4===1?"houseBrickLight":"houseBrick",(left+right-length)/2,.115+row*.222,thickness/2+.018,
      right-left-.019,.201,.028);
  }
  part("houseStone",0,.484,0,length+.02,.068,thickness+.085);
  part("housePine",0,h-.11,0,length+.018,.17,thickness+.045);
  part("houseGreen",0,h-.035,0,length+.03,.07,thickness+.068);
}

// A glazed seed emblem marks the door from the original garden path, above the planted margins.
function gardenTile(model,wall) {
  const point=(u,v,offset)=>[wall.x+wall.w/2+offset,1.53+v,wall.z+u];
  function tile(mat,rx,ry,offset) {
    const corners=[[-.69,1],[.69,1],[1,.69],[1,-.69],[.69,-1],[-.69,-1],[-1,-.69],[-1,.69]];
    face(model,mat,corners.map(([u,v])=>point(u*rx,v*ry,offset)));
  }
  tile("houseBrick",.80,.89,.009);
  tile("houseBronze",.765,.855,.013);
  tile("houseGreen",.725,.815,.017);
  seedStamp(model,(u,v)=>point(u*.77,.145+v*.67,.022));
  letters(model,"SEDGE",.042,(u,v)=>point(u,v-.55,.022));
  for(const sign of [-1,1]) for(const height of [-.49,-.57]) {
    const u=sign*.58;
    face(model,"houseBronze",[[u-.045,height+.012],[u+.045,height+.012],[u+.045,height-.012],[u-.045,height-.012]].map(([x,y])=>point(x,y,.022)));
  }
}

function doorway(model,door) {
  const north=door.axis==="x", w=door.width, h=door.height;
  // Both openings face outside toward positive world axes. u reads left to right from the garden.
  const point=(u,y,v)=>north?[door.x-u,y,door.z+v]:[door.x+v,y,door.z+u];
  const part=(mat,u,y,v,width,height,depth)=>box(model,mat,...point(u,y,v),
    north?width:depth,height,north?depth:width);
  part("housePine",0,(h+2.70)/2,0,w,2.70-h,.20);
  for (const side of [-1,1]) {
    const jamb=side*(w/2+.034);
    part("houseGreen",jamb,h/2,0,.068,h,.247);
    part("houseBronze",jamb,.32,.128,.054,.58,.012);
    part("houseBronze",jamb,h-.07,.128,.054,.055,.012);
  }
  part("houseGreen",0,h+.044,0,w+.156,.088,.29);
  for (const side of [-1,1]) {
    const cy=h+.207;
    part("houseGreen",0,cy,.119*side,w+.06,.306,.058);
    part("houseBronze",0,cy+.136,.154*side,w-.02,.016,.016);
    const text=side===1?"SEDGE":north?"MEADOW":"GARDEN";
    letters(model,text,.037,(u,v)=>point(u*side,cy+v,side*.153));
    for (const edge of [-1,1]) seedStamp(model,(u,v)=>point((edge*.92+u*.16)*side,cy+v*.16,side*.154));
  }
}

function vault(model,west,east,south,north,eave) {
  const crown=3.74, panels=16;
  const arc=(i,z,offset=0)=>{
    const angle=i*Math.PI/panels;
    return [(east+west)/2-(east-west+.42)/2*Math.cos(angle),eave+offset+(crown-eave)*Math.sin(angle),z];
  };
  for (let i=0;i<panels;i++) {
    const a=arc(i,south-.19),b=arc(i+1,south-.19),c=arc(i+1,north+.19),d=arc(i,north+.19);
    const glazed=i>=5 && i<11;
    face(model,glazed?"houseGlass":"houseSlate",[a,d,c,b]);
    face(model,glazed?"houseGlass":"houseLime",[a,b,c,d].map(([x,y,z])=>[x,y-.048,z]));
    for (const z of [south,north]) {
      const p=arc(i,z),q=arc(i+1,z),l=[p[0],eave,z],r=[q[0],eave,z];
      const gable=i===0?[p,q,r]:i===panels-1?[l,p,q]:[l,p,q,r];
      face(model,"houseLime",z===north?gable.slice().reverse():gable);
    }
  }
  for (const z of [south+.04,south+1.84,south+3.74,south+5.64,north-.04]) {
    for (let i=0;i<panels;i++) strut(model,"houseGreen",arc(i,z,-.080),arc(i+1,z,-.080),.063);
    // Weather bars sit outside the three rows of clerestory panes.
    for (let i=5;i<11;i++) strut(model,"housePine",arc(i,z,.018),arc(i+1,z,.018),.046);
  }
  for (const i of [0,5,8,11,16]) strut(model,"houseGreen",arc(i,south-.20,.015),arc(i,north+.20,.015),.070);
}

function gardenWalk(model) {
  // The segments butt at the bends so the flags and grout do not overlap.
  function flags(x0,x1,z0,z1,alongX) {
    const dx=x1-x0,dz=z1-z0, count=Math.ceil((alongX?dx:dz)/.72);
    const rect=(mat,l,r,n,f,y)=>face(model,mat,[[l,y,n],[l,y,f],[r,y,f],[r,y,n]]);
    rect("houseStone",x0,x1,z0,z1,-.026);
    for(let i=0;i<count;i++){
      const l=alongX?x0+i*dx/count:x0, r=alongX?x0+(i+1)*dx/count:x1;
      const n=alongX?z0:z0+i*dz/count, f=alongX?z1:z0+(i+1)*dz/count;
      rect(i%3===0?"houseFlag":"houseFloor",l+.012,r-.012,n+.012,f-.012,-.010);
    }
  }
  flags(-27.08,-17.50,15.95,17.45,true);
  flags(-23.45,-21.95,7.18,15.95,false);
  flags(-23.90,-23.45,7.18,8.82,true);
  flags(-27.08,-25.42,12.90,15.95,false);

  function medallion(x,z,dx,dz,radius) {
    const point=(u,v,y)=>[x+(u*dz+v*dx)*radius,y,z+(-u*dx+v*dz)*radius];
    function disc(mat,r,y) {
      const corners=Array.from({length:8},(_,i)=>point(Math.cos(-i*Math.PI/4)*r,Math.sin(-i*Math.PI/4)*r,y));
      face(model,mat,corners);
    }
    disc("houseBronze",1,.000);disc("houseGreen",.88,.003);
    seedStamp(model,(u,v)=>point(u*.66,v*.66-.12,.006));
    for (const sign of [-1,1]) face(model,"houseCream",[[sign*.27,.36],[0,.72],[0,.49]].map(([u,v])=>point(u,v,.007)));
  }
  // Main path fork, both turning points and the last flag before each open door.
  for (const [x,z,dx,dz,r] of [[-16.4,16.70,-1,0,.57],[-20.1,16.70,-1,0,.32],
    [-22.70,16.69,0,-1,.38],[-22.70,11.92,0,-1,.30],[-22.70,8,-1,0,.36],
    [-26.25,16.69,0,-1,.36],[-26.25,14.22,0,-1,.28]]) medallion(x,z,dx,dz,r);
}

export function buildMountingHouse(plan) {
  const model=mesh("reedline-sedge-mounting-house");
  const walls=plan.blocks.filter(b=>b.id.startsWith("herbarium-") && b.kind==="wall");
  const doors=plan.doors.filter(d=>d.id.startsWith("herbarium-"));
  const west=walls.find(b=>b.id==="herbarium-west"), south=walls.find(b=>b.id==="herbarium-south");
  const east=doors.find(d=>d.axis==="z"), north=doors.find(d=>d.axis==="x");
  for (const wall of walls) dressWall(model,wall);
  gardenTile(model,walls.find(b=>b.id==="herbarium-east-north"));
  for (const door of doors) doorway(model,door);
  vault(model,west.x,east.x,south.z,north.z,west.h);
  box(model,"houseFloor",(east.x+west.x)/2,-.018,(south.z+north.z)/2,east.x-west.x,.044,north.z-south.z);
  for (let z=south.z+.48;z<north.z;z+=.69) {
    face(model,"houseFlag",[[west.x+.11,.007,z],[west.x+.11,.007,z+.015],[east.x-.11,.007,z+.015],[east.x-.11,.007,z]]);
  }
  gardenWalk(model);
  return model;
}
