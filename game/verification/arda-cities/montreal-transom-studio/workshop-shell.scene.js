import {box, face, mesh} from "/assets/depot/geometry.js";
import {paintLetters} from "/assets/worlds/lisbon/painted-letters.js";

export const transomShellMaterials = {
  studioPlaster: {color:"#c8bfab"}, studioFloor:{color:"#b79778"},
  studioJoint:{color:"#866e58"}, studioLintel:{color:"#c9b49a"},
  studioWalnut:{color:"#80624b"}, studioEnamel:{color:"#365b59"},
  studioLetter:{color:"#f4deb1"}, studioCopper:{color:"#b58d68"},
  studioRuby:{color:"#b24e38"}, studioHoney:{color:"#d9a147"}
};

// In the study the city still loads its released map. Remove only the original brick
// cuboid. Its slate roof and all three west windows remain on the original garden mesh.
export function openTransomWorkshop(base, study) {
  const {x,z,w,d,h} = study.removedBlock;
  const onEdge = (number,centre,span) => Math.abs(Math.abs(number-centre)-span/2)<.00001;
  const garden = base.meshes.find(m => m.id==="montreal-courtyard");
  const faces = garden.faces.filter(f => !(f.material==="brick" && f.indices.every(i => {
    const [px,py,pz] = garden.vertices[i];
    return onEdge(px,x,w) && onEdge(py,h/2,h) && onEdge(pz,z,d);
  })));
  if (garden.faces.length-faces.length !== 6) throw Error("Expected six faces on the original north workshop.");
  return {...base, meshes:base.meshes.map(m => m===garden ? {...m,faces} : m)};
}

function door(m, opening, envelope) {
  const south = opening.normal[1] === -1;
  const along = (u,y,out) => south ? [opening.x+u,y,opening.z-out] : [opening.x+out,y,opening.z+u];
  const beam = (mat,u,y,out,width,height,depth) => box(m,mat,...along(u,y,out),
    south?width:depth,height,south?depth:width);
  const w = opening.width, h = opening.height;
  beam("brick",0,(h+envelope.h)/2,-.12,w,envelope.h-h,.24);
  beam("studioLintel",0,h+.072,-.115,w+.27,.144,.30);
  beam("studioWalnut",0,h+.167,-.010,w+.36,.048,.18);
  for (const sign of [-1,1]) {
    for (let k=0;k<8;k++) beam(k%3?"ashlar":"studioLintel",sign*(w/2+.063),.149+k*.308,-.113,.126,.286,.283);
  }
  const plaqueCentre=south?-1.77:1.70;
  for(const outside of [true,false]) {
    const out=outside?.035:-.270, front=outside?1:-1;
    beam("studioCopper",plaqueCentre,1.58,out,1.23,.415,.036);
    beam("studioEnamel",plaqueCentre,1.58,out+front*.027,1.184,.368,.018);
    const frontOffset=out+front*.040;
    const readingRight=front;
    const onPanel=(u,y,depth=0)=>along(plaqueCentre+readingRight*u,y,frontOffset+front*depth);
    const leaf=[[-.084,0],[-.130,.067],[-.074,.057],[-.085,.138],[-.035,.111],
                [0,.188],[.039,.109],[.086,.138],[.076,.058],[.132,.067],[.085,0],[.012,-.025]];
    const tip=onPanel(-.383,1.635);
    for(let j=0;j<leaf.length;j++){
      const a=leaf[j],b=leaf[(j+1)%leaf.length];
      face(m,j<6?"studioRuby":"studioHoney",[tip,onPanel(-.383+a[0],1.539+a[1]),onPanel(-.383+b[0],1.539+b[1])]);
    }
    const letters=mesh("sign lettering");
    paintLetters(letters,outside?"ATELIER":south?"RUE":"COUR",.124,1.517,0,.119,"studioLetter");
    for (const f of letters.faces) face(m,f.material,f.indices.map(i=>{
      const [u,y]=letters.vertices[i];return onPanel(u,y,.001);
    }));
  }
  beam("studioLintel",0,.017,.10,w,.016,.55);
}

function northLight(m, study) {
  const {originalFootprintXZ:[west,east],northAperture} = study.shell;
  const [l,r] = northAperture.xRange, [b,t] = northAperture.yRange;
  const [zi,zo] = northAperture.zRange, z=(zi+zo)/2, thick=zo-zi;
  const height = study.removedBlock.h;
  const span=(mat,x0,x1,y0,y1,depth=thick) => box(m,mat,(x0+x1)/2,(y0+y1)/2,z,x1-x0,y1-y0,depth);
  span("brick",west,l,0,height); span("brick",r,east,0,height);
  span("brick",l,r,0,b);span("brick",l,r,t,height);
  for(const x of [l-.043,r+.043]) box(m,"studioLintel",x,(b+t)/2,z,.086,t-b,.284);
  span("sillStone",l-.13,r+.13,b-.072,b,.345);
  span("studioLintel",l-.095,r+.095,t,t+.088,.321);
}

export function buildTransomShell(study) {
  const m=mesh("montreal-transom-studio");
  const {x,z,w,d} = study.removedBlock;
  for(const b of study.addedBlocks.filter(b=>b.kind==="studio-wall" && b.id!=="transom-north-sill")) {
    box(m,"brick",b.x,b.h/2,b.z,b.w,b.h,b.d);
  }
  northLight(m,study);
  // The pale lined room is set into the existing workshop; the loft keeps the roofline.
  const ceiling=study.shell.interiorCeilingUnder, left=x-w/2+.24, right=x+w/2-.24;
  const south=z-d/2+.24,north=z+d/2-.24;
  box(m,"studioPlaster",x,ceiling+.06,z,w-.47,.12,d-.47);
  for(let px=left+.33;px<right;px+=.99)
    box(m,"studioWalnut",px,ceiling-.052,z,.078,.104,d-.48);
  box(m,"studioFloor",x,.009,z,w-.47,.008,d-.47);
  for(let pz=south+.33;pz<north;pz+=.337)
    box(m,"studioJoint",x,.014,pz,w-.48,.002,.010);
  for(let j=0;south+(j+1)*.337<north;j++) {
    for(let px=left+.81+(j%3)*.58;px<right-.03;px+=1.86)
      box(m,"studioJoint",px,.015,south+(j+.5)*.337,.009,.002,.320);
  }
  for(const opening of study.addedDoors) door(m,opening,study.removedBlock);
  // A slim picture rail follows the solid side walls below the old west windows.
  box(m,"studioWalnut",left+.019,2.59,z,.038,.089,north-south);
  box(m,"studioPlaster",left+.006,1.317,z,.012,2.52,north-south);
  return m;
}
