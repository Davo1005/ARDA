import {box, face, mesh, strut} from "./geometry.js";

const stones=["tuffRose","tuffPeach","tuffDusk","tuffGrey","tuffLight","tuffRose"];

// Panels face local -Z. The joints are real gaps over mortar. Openings have
// through-depth reveals; the glazing sits behind the exterior wall surface.
function stonePanel(m,x1,x2,y1,y2,seed=0) {
  box(m,"mortar",(x1+x2)/2,(y1+y2)/2,0,x2-x1,y2-y1,.42);
  const rows=Math.max(1,Math.round((y2-y1)/.42)),rise=(y2-y1)/rows;
  for(let row=0;row<rows;row++) {
    let x=x1,col=0;
    while(x<x2-.02) {
      const width=col===0 && row%2 ? .49 : 1.02 + .14*Math.sin(seed+col*11+row*6);
      const end=Math.min(x+width,x2),l=x+.011,r=end-.011;
      const b=y1+row*rise+.009,t=y1+(row+1)*rise-.009;
      const z=-.216-((row+col+seed)%3)*.002;
      if(r>l)face(m,stones[(row*7+col*11+seed)%stones.length],[[l,b,z],[l,t,z],[r,t,z],[r,b,z]]);
      x=end;col++;
    }
  }
}

function plinth(m,x,z,width) {
  box(m,"basaltDark",x,.32,z,width,.64,.59);
  box(m,"basaltLight",x,.67,z-.03,width+.06,.09,.65);
  const stones=Math.max(1,Math.round(width/.91));
  for(let j=0;j<stones;j++) {
    const l=x-width/2+j*width/stones+.015,r=x-width/2+(j+1)*width/stones-.015;
    face(m,j%3?"basalt":"basaltLight",[[l,.035,z-.302],[l,.60,z-.302],[r,.60,z-.302],[r,.035,z-.302]]);
  }
}

function windowFrame(m,cx,bottom,width,height,columns,rows) {
  const left=cx-width/2, right=cx+width/2;
  const rail=.066, z=.10;
  box(m,"lattice",cx,bottom+height/2,z+.03,width,height,.10);
  for(let row=0;row<rows;row++)for(let col=0;col<columns;col++){
    const x=left+col*width/columns+rail/2, X=left+(col+1)*width/columns-rail/2;
    const y=bottom+row*height/rows+rail/2, Y=bottom+(row+1)*height/rows-rail/2;
    const mat=row===rows-1?"glassSky":(col+row)%3?"glass":"glassDark";
    face(m,mat,[[x,y,z-.028],[x,Y,z-.028],[X,Y,z-.028],[X,y,z-.028]]);
  }
  for(const x of [left,right])box(m,"steel",x,bottom+height/2,z-.036,.093,height+.12,.15);
  for(const y of [bottom,bottom+height])box(m,"steel",cx,y,z-.036,width+.12,.09,.15);
  box(m,"basaltLight",cx,bottom-.064,-.065,width+.31,.12,.64);
  box(m,"tuffLight",cx,bottom+height+.102,-.065,width+.31,.19,.53);
}

export function makeWindowBay(){
  const w=mesh("clerestory-bay"),b=1.37,t=4.48;
  stonePanel(w,-2.4,2.4,.66,b,1);stonePanel(w,-2.4,-1.89,b,t,5);
  stonePanel(w,1.89,2.4,b,t,3);stonePanel(w,-2.4,2.4,t,5.35,4);
  plinth(w,0,0,4.80);windowFrame(w,0,b,3.78,t-b,6,4);
  box(w,"basaltLight",0,5.38,0,4.80,.10,.54);
  box(w,"zinc",0,5.48,-.06,4.84,.075,.68);
  return w;
}

export function makeDoorBay(){
  const m=mesh("fitters-door");
  stonePanel(m,-2.4,-1.51,.66,5.35,2);
  stonePanel(m,-.34,2.4,.66,2.62,5);stonePanel(m,-.34,2.4,4.29,5.35,3);
  stonePanel(m,-.34,.045,2.62,4.29,1);stonePanel(m,1.875,2.4,2.62,4.29,4);
  stonePanel(m,-1.51,-.34,2.26,5.35);
  plinth(m,-1.955,0,.89);plinth(m,1.03,0,2.74);
  box(m,"millScale",-.925,1.11,.07,1.17,2.22,.14);
  box(m,"pine",-.925,1.08,-.010,1.02,2.10,.11);
  box(m,"glassDark",-.925,1.65,-.079,.67,.58,.03);
  for(const x of [-1.29,-.56])box(m,"steel",x,1.65,-.093,.045,.63,.046);
  box(m,"brass",-.57,.98,-.12,.16,.045,.084);
  box(m,"basaltLight",-.925,2.34,-.09,1.49,.16,.61);
  box(m,"basaltLight",-.925,.038,-.28,1.40,.076,.64);
  windowFrame(m,.96,2.62,1.83,1.67,3,2);
  box(m,"zinc",0,5.48,-.06,4.84,.075,.68);
  return m;
}

export function makeShedFront(){
  const g=mesh("repair-shed-gable");
  // Clear workshop opening, brick pilasters and a steel roller shutter set back inside.
  stonePanel(g,-4.0,-2.65,.66,5.86,1);stonePanel(g,2.65,4.0,.66,5.86,2);
  stonePanel(g,-2.65,2.65,4.62,4.91,3);
  stonePanel(g,-2.65,-1.94,4.91,5.62,3);stonePanel(g,1.94,2.65,4.91,5.62,4);
  stonePanel(g,-2.65,2.65,5.62,5.86,3);
  windowFrame(g,0,4.91,3.88,.71,7,2);
  plinth(g,-3.325,0,1.35);plinth(g,3.325,0,1.35);
  box(g,"lattice",0,4.55,-.10,5.54,.21,.56);
  box(g,"zinc",0,4.61,-.41,5.69,.07,.065);
  for(const x of [-2.60,2.60]){
    box(g,"millScale",x,2.18,.12,.14,4.40,.26);
    for(const y of [.49,1.35])box(g,"tramIvory",x,y,-.25,.185,.22,.07);
  }
  box(g,"steel",0,2.2,2.75,5.4,4.4,.18);
  // Reveal, soffit and rear room enclose the door from oblique views.
  for(const x of [-2.70,2.70])box(g,"basalt",x,2.30,1.39,.16,4.60,2.82);
  box(g,"steel",0,4.52,1.38,5.46,.17,2.82);
  for(const x of [-3.91,3.91])box(g,"tuffDusk",x,2.91,2.49,.24,5.82,4.98);
  box(g,"mortar",0,2.89,4.95,8,5.78,.20);
  for(let i=0;i<13;i++)box(g,"lattice",0,.18+i*.32,2.63,5.28,.035,.048);
  const apex=7.49;
  face(g,"tuffDusk",[[-4,5.84,-.22],[0,apex,-.22],[4,5.84,-.22]]);
  for(const s of [-1,1]){
    const roof=[[0,apex+.07,-.32],[0,apex+.07,5.12],[s*4.17,5.90,5.12],[s*4.17,5.90,-.32]];
    face(g,"zinc",s===1?roof:roof.reverse());
    for(const z of [.65,2.01,3.37,4.73])strut(g,"steel",[0,apex+.075,z],[s*4.17,5.91,z],.037);
  }
  strut(g,"zinc",[-4.16,5.85,-.24],[0,apex+.08,-.24],.14,.21);
  strut(g,"zinc",[0,apex+.08,-.24],[4.16,5.85,-.24],.14,.21);
  box(g,"basalt",0,6.57,-.242,.84,.40,.056);
  for(let i=0;i<4;i++)box(g,"zinc",0,6.43+i*.088,-.286,.75,.025,.064);
  for(const side of [-1,1]){
    const x=side*3.42;
    strut(g,"steel",[x,3.93,-.18],[x,4.14,-.64],.050);
    box(g,"millScale",x,4.10,-.69,.43,.11,.32);
    box(g,"lamp",x,4.022,-.69,.31,.05,.23);
  }
  return g;
}

export function makeRoofTruss(){
  const t=mesh("riveted-fink-truss"),span=14.4,rise=2.24;
  strut(t,"steel",[-span/2,0,0],[span/2,0,0],.14,.17);
  strut(t,"steel",[-span/2,0,0],[0,rise,0],.17,.19);
  strut(t,"steel",[0,rise,0],[span/2,0,0],.17,.19);
  for(let i=1;i<8;i++){
    const x=-span/2+i*span/8,y=rise*(1-Math.abs(2*x/span));
    strut(t,"lattice",[x,.05,0],[x,y,0],.064,.077);
    if(i<7)strut(t,"lattice",[x,y,0],[x+span/8,.05,0],.066,.077);
    box(t,"steel",x,.025,-.036,.18,.18,.12);
  }
  return t;
}

export function makeHoist(){
  const m=mesh("bench-gantry");
  for(const x of [-.83,.83]){
    box(m,"basaltLight",x,.12,0,.34,.24,2.82);
    for(const z of [-1.30,1.30]){
      box(m,"steel",x,1.44,z,.12,2.88,.13);
      box(m,"tramIvory",x,.82,z,.135,.20,.15);
      strut(m,"steel",[x,2.30,z],[x,2.84,z-Math.sign(z)*.54],.065);
    }
    box(m,"steel",x,2.85,0,.12,.19,2.82);
  }
  box(m,"millScale",0,2.97,0,1.83,.19,.19);
  box(m,"railWeb",0,1.25,0,1.89,2.5,2.85);
  for(const z of [-1.30,1.30])box(m,"pine",0,1.34,z,1.74,.94,.29);
  return m;
}
