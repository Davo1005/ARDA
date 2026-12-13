// Closed rolling stock, frost and seated figures, drawn at platform level.
import {box, face, mesh, strut} from "../../depot/geometry.js";

const metal = color => ({color, surface:{kind:"brushed-metal",metres:1.45,strength:.22,roughness:.51,specular:.31}});
const glass = color => ({color, surface:{kind:"glass",metres:2.3,strength:.24,roughness:.36,specular:.34}});
export const carriageMaterials = {
  coach:metal("#47706c"), coachDark:metal("#365352"), coachLip:metal("#85a296"),
  lining:metal("#e7d4ad"), stripe:metal("#c5a16a"), rubber:{color:"#303e41"},
  wheels:metal("#454a4b"), roof:metal("#869391"), cabin:{color:"#34373d"},
  seat:{color:"#78594e"}, windowA:glass("#9cafa9"), windowB:glass("#afbab2"),
  fog:glass("#cbd3c8"), fogMiddle:glass("#a9bbb5"), fogRim:glass("#90a59f"),
  drip:{color:"#c2d0c7"}, coat:{color:"#99746d"}, coatBlue:{color:"#728187"},
  coatOchre:{color:"#9c896d"}, hair:{color:"#4a4140"}, skin:{color:"#d9ac90"},
  skinShadow:{color:"#b68471"}, shirt:{color:"#c5b8a7"}
};

function sheet(model, material, x, coords) {
  face(model, material, coords.map(([z,y])=>[x,y,z]));
}

// A faceted ellipsoid gives a depth cue as the player changes position beside the glass.
function oval(model, material, x, y, z, rx, ry, rz) {
  const levels = 7, segments = 14;
  function point(row, col) {
    const a = row * Math.PI / levels - Math.PI/2, b = col * 2*Math.PI/segments;
    return [x+rx*Math.cos(a)*Math.cos(b), y+ry*Math.sin(a), z+rz*Math.cos(a)*Math.sin(b)];
  }
  for (let r = 0; r < levels; r++) for (let c = 0; c < segments; c++) {
    const p=[point(r,c),point(r+1,c),point(r+1,c+1),point(r,c+1)];
    if(r===0) p.pop();
    if(r===levels-1) p.splice(2,1);
    face(model,material,p);
  }
}

function seated(model, x, y, z, fabric) {
  box(model,"seat",x+.26,y-.44,z,.47,.86,.53);
  oval(model,fabric,x,y-.38,z,.23,.48,.32);
  oval(model,"hair",x,y+.12,z,.18,.24,.18);
  oval(model,"skinShadow",x-.102,y+.11,z,.109,.151,.132);
}

function windowGroup(model, z, width) {
  const centerY=1.88, halfH=.70, halfW=width/2;
  box(model,"rubber",6.302,centerY-halfH-.043,z,.13,.086,width+.18);
  box(model,"rubber",6.302,centerY+halfH+.043,z,.13,.086,width+.18);
  for(const side of [-1,1]) box(model,"rubber",6.302,centerY,z+side*(halfW+.04),.13,halfH*2,.08);
  if (z!==7) {
    box(model, z<0?"windowA":"windowB",6.35,centerY,z,.055,halfH*2,width);
    sheet(model,"fogMiddle",6.316,[[z-halfW,2.57],[z+halfW*.32,2.57],
      [z-halfW*.47,1.19],[z-halfW,1.19]]);
    box(model,"coachLip",6.299,2.23,z,.033,.043,width);
    return;
  }
  box(model,"lining",9.46,2.68,z,.04,.065,3.8);
  seated(model,8.38,1.69,z-.79,"coatBlue");
  seated(model,8.93,1.78,z+.94,"coatOchre");
  // The foreground woman is supplied by scene.js through the character artist's animated rig.
}

export function paintedWindow(z=7, width=2.78) {
  const model=mesh("yerevan-painted-window");
  const centerY=1.88, halfH=.70, halfW=width/2;
  // Four corners are sampled exactly. Only the wiped opening exposes the passengers.
  const angles=[];
  for(let i=0;i<52;i++)angles.push(i*2*Math.PI/52);
  for(const u of [-halfW,halfW])for(const v of [-halfH,halfH])angles.push((Math.atan2(v,u)+2*Math.PI)%(2*Math.PI));
  angles.sort((a,b)=>a-b);
  function rings(a) {
    const c=Math.cos(a), s=Math.sin(a);
    const edge=Math.min(halfW/Math.max(.0001,Math.abs(c)),halfH/Math.max(.0001,Math.abs(s)));
    const uneven=1+.034*Math.sin(3*a+.9)+.024*Math.cos(7*a);
    const zi=z+.99*c*uneven, yi=centerY+.52*s*uneven+.09*c;
    const zo=z+c*edge, yo=centerY+s*edge;
    return [0,.18,.54,1].map(t=>[zi+(zo-zi)*t, yi+(yo-yi)*t]);
  }
  for(let i=0;i<angles.length;i++) {
    const a=rings(angles[i]), b=rings(angles[(i+1)%angles.length]);
    for(let j=0;j<3;j++)sheet(model,["fogRim","fogMiddle","fog"][j],6.322,[a[j],b[j],b[j+1],a[j+1]]);
  }
  for(let i=0;i<29;i++) {
    const offset=(i/28-.5)*width*.97, len=.034+.085*(.5+.5*Math.sin(i*9.5));
    sheet(model,"drip",6.318,[[z+offset,2.57],[z+offset+.011,2.57],
      [z+offset+.013,2.57-len],[z+offset+.006,2.56-len]]);
  }
  return model;
}

const bays=[
  [-15.65,2.4],[-12.35,2.4],[-9.05,2.4],[-5.75,2.4],[-2.58,2.12],
  [4.06,1.54],[7,2.78],[10.35,2.44],[13.06,1.68],[18.42,1.52]
];
function closedDoor(model,z) {
  box(model,"rubber",6.277,1.46,z,.20,2.67,2.08);
  for (const side of [-1,1]) {
    const pos=z+side*.507;
    box(model,"coachDark",6.206,1.46,pos,.099,2.58,.986);
    box(model,"lining",6.146,2.28,pos,.036,.84,.65);
    box(model,"windowA",6.118,2.28,pos,.024,.73,.54);
    box(model,"brass",6.131,1.32,pos-side*.25,.075,.19,.042);
  }
  box(model,"stripe",6.14,.22,z,.24,.09,2.1);
}

export function carriage() {
  const model=mesh("shut-carriage-and-passengers");
  box(model,"cabin",9.48,1.64,1,.12,3.22,38);
  box(model,"coachDark",7.9,.38,1,3.25,1.4,38);
  for(const z of [-18,20])box(model,"coach",7.9,1.42,z,3.29,3.56,.17);
  box(model,"coach",6.40,2.93,1,.3,.53,38);
  box(model,"coach",6.40,.96,1,.3,.32,38);
  box(model,"stripe",6.235,.96,1,.036,.089,38);
  let end=-18;
  for(const [z,w] of bays){
    const near=z-w/2-.08, far=z+w/2+.08;
    box(model,"lining",6.40,1.89,(near+end)/2,.30,1.60,near-end);
    windowGroup(model,z,w);
    end=far;
  }
  box(model,"lining",6.40,1.89,(end+20)/2,.30,1.60,20-end);
  for(const z of [1,16]) closedDoor(model,z);
  for(let i=0;i<5;i++)box(model,"coachLip",6.245,.12+i*.14,1,.041,.026,37.70);
  // Low, cambered roof and raised seam caps are visible from the far approach.
  const section=[[6.23,3.17],[6.40,3.38],[6.79,3.55],[7.32,3.62],[8.49,3.62],[9.17,3.51],[9.56,3.21]];
  for(let i=1;i<section.length;i++){
    const [x0,y0]=section[i-1], [x1,y1]=section[i];
    face(model,"roof",[[x0,y0,-18.09],[x0,y0,20.1],[x1,y1,20.1],[x1,y1,-18.09]]);
  }
  for(let z=-16;z<20;z+=3.75)for(let i=1;i<section.length;i++){
    strut(model,"postEdge",[section[i-1][0],section[i-1][1]+.015,z],
      [section[i][0],section[i][1]+.015,z],.033);
  }
  return model;
}
