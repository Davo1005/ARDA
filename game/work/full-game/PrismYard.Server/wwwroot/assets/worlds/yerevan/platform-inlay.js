import {mesh} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

const ink="flRubber", pine="clock-deepgreen", gold="ffBrass",
  white="ffIvory", red="clock-lacquer", copper="flCopper", lamp="flLamp";

// The porters' eight-point compass repeats at both ends of the shelter.
// Work in millimetres, then lay the finished panel flat on the paving.
function rose(p,y,size,depth){
  const at=(a,r)=>[Math.sin(a)*r*size,y+Math.cos(a)*r*size];
  p.disk(ink,0,y,depth,size,32);
  p.disk(gold,0,y,depth+1,size*.94,32);
  p.disk(pine,0,y,depth+2,size*.84,32);
  for(let i=0;i<8;i++){
    const a=i*Math.PI/4;
    const tip=at(a,i%2?.58:.80), heart=at(a,0);
    for(const s of [-1,1]){
      p.patch(s<0?white:gold,[heart,tip,at(a+s*Math.PI/8,.30)]
        .map(([u,v])=>[u,v,depth+3]));
    }
  }
  p.disk(red,0,y,depth+4,size*.19,12);
  p.disk(lamp,0,y,depth+5,size*.09,8);
}

function walk(p){
  p.rect(ink,0,0,0,430,8000);
  p.rect(gold,0,0,1,396,7970);
  p.rect(pine,0,0,2,350,7940);
  for(const s of [-1,1]){
    p.rect(copper,145*s,0,3,10,7800);
    for(let i=-7;i<=7;i++){
      const z=i*500;
      p.rect(ink,s*183,z,3,64,39);
      p.rect(gold,s*183,z,4,29,17);
    }
    for(const end of [-1,1]){
      for(let j=0;j<5;j++){
        const z=end*(400+j*520);
        p.brace(gold,0,z,s*103,z-143*end,35,4);
        p.brace(white,0,z+83*end,s*76,z-19*end,18,4);
      }
      p.rect(gold,58*s,end*3730,3,92,30);
    }
    rose(p,s*3070,340,5);
  }
  rose(p,0,240,5);
}

export function platformInlay(points){
  const m=mesh("brassline-platform");
  m.decoration=true;
  walk(panel(m,v=>v,-1));
  // The line passes 915 mm west of the metal case, leaving 465 mm
  // beyond the player radius. Keep the existing stone foot surface.
  const west=points.x-points.w/2;
  m.vertices=m.vertices.map(([u,v])=>[west-.915+u*.001,.002,points.z+v*.001]);

  // Matching enamel above the family badge. Both arrows point away
  // from the machine relay, towards the two ends of the same walkway.
  const p=panel(m,v=>v,-1);
  const first=m.vertices.length;
  for(const [mat,h,d] of [[ink,149,0],[gold,141,1],[pine,132,2]]){
    const w=h+64;
    p.patch(mat,[[-w,-h+36,d],[-w+36,-h,d],[w-36,-h,d],[w,-h+36,d],
      [w,h-36,d],[w-36,h,d],[-w+36,h,d],[-w,h-36,d]]);
  }
  rose(p,0,110,3);
  for(const s of [-1,1])for(const j of [-1,1]){
    p.brace(gold,s*130,j*54,s*176,0,17,4);
    p.disk(copper,s*161,j*103,4,9,8);
  }
  // Print both panels in layer order, with no contribution to actor depth.
  const layer=face=>m.vertices[face.indices[0]][2];
  const sign=m.faces.splice(m.faces.findIndex(face=>face.indices[0]>=first));
  m.faces.push(...sign.sort((a,b)=>layer(a)-layer(b)));
  for(const face of m.faces)face.decal=true;
  for(let i=first;i<m.vertices.length;i++){
    const [u,v]=m.vertices[i];
    m.vertices[i]=[west+points.w*.00575,1.45+v*.001,points.z-u*.001];
  }
  return m;
}
