import {box, face, mesh, strut} from "../../depot/geometry.js";

const east=-14.24, west=-19.56, north=-22.44, south=-29.56;
const floor=.36, loft=3.22, eave=8.2;
const doorZ=-23.83, windowZ=-26.72;
const sill=loft+.70, windowTop=loft+2.60;

function shell(model) {
  // The street wall has two real openings. Jambs and reveals have the same
  // thickness at both faces, so the same window frames the view in both directions.
  function eastPanel(z0,z1,y0,y1) {
    box(model,"butter",east,(y0+y1)/2,(z0+z1)/2,.28,y1-y0,z1-z0);
  }
  eastPanel(south,north,5.82,eave);
  eastPanel(south,windowZ-1.17,0,5.82);
  eastPanel(windowZ-1.17,windowZ+1.17,0,sill);
  eastPanel(windowZ+1.17,doorZ-.89,0,5.82);
  eastPanel(doorZ-.89,doorZ+.89,floor+2.38,5.82);
  eastPanel(doorZ+.89,north,0,5.82);
  box(model,"butter",west,eave/2,-26,.28,eave,7.1);
  for(const end of [north,south]){
    box(model,"butter",-16.90,eave/2,end,5.6,eave,.28);
    face(model,"butter",[[-19.7,eave,end],[-16.90,10.4,end],[-14.1,eave,end]]);
    for(const x of [-18.55,-15.25])for(const y of [1.70,4.12,6.57]){
      const z=end+(end===north?.155:-.155);
      box(model,"limewash",x,y,z,.94,1.30,.09);
      box(model,"glass",x,y,z+(end===north?.058:-.058),.74,1.07,.035);
    }
    box(model,"iron",-16.9,8.69,end+(end===north?.16:-.16),.51,.56,.13);
  }
  for(const x of [west-.22,east+.22]) {
    face(model,"roof",[[x,eave,-29.86],[x,eave,-22.14],[-16.9,10.4,-22.14],[-16.9,10.4,-29.86]]);
  }
  box(model,"brick",-18.08,9.80,-24.25,.56,1.72,.64);
  for(const offset of [-1,1]) {
    box(model,"dressedStone",east+.02,1.52,doorZ+offset*.98,.40,2.72,.21);
    box(model,"limewash",east+.02,(sill+windowTop)/2,windowZ+offset*1.21,.45,windowTop-sill,.13);
    box(model,"enamel",east+.20,(sill+windowTop)/2,windowZ+offset*1.46,.08,windowTop-sill,.38);
    for(const y of [sill+.33,windowTop-.34])box(model,"moss",east+.253,y,windowZ+offset*1.46,.03,.10,.37);
  }
  box(model,"dressedStone",east+.05,floor+2.50,doorZ,.50,.23,2.24);
  box(model,"olderCopper",east+.18,floor+2.67,doorZ,.75,.11,2.37);
  box(model,"limewash",east+.02,windowTop+.09,windowZ,.43,.18,2.54);
  box(model,"dressedStone",east+.06,sill-.06,windowZ,.57,.14,2.63);
  box(model,"honey",east,(sill+windowTop)/2,windowZ,.105,windowTop-sill,.065);
  box(model,"honey",east,windowTop-.40,windowZ,.10,.055,2.31);
  box(model,"enamel",east-.185,1.48,doorZ+1.34,.085,2.16,.80);
}

function floorsAndStair(model,layout) {
  for(const s of layout.walkSurfaces.filter(s=>s.id.startsWith("pilot-"))) {
    const l=s.x-s.width/2,r=s.x+s.width/2,n=s.z-s.depth/2,f=s.z+s.depth/2;
    const exterior=s.id==="pilot-street-rise"||s.id==="pilot-stoop";
    if(s.id==="pilot-stairs") {
      const steps=16;
      for(let i=0;i<steps;i++) {
        const h=loft-(i+.5)*(loft-floor)/steps;
        box(model,"timber",s.x,h/2,n+(i+.5)*s.depth/steps,s.width,h,s.depth/steps);
        box(model,"honey",s.x,h-.038,n+(i+1)*s.depth/steps-.04,s.width,.077,.09);
      }
      strut(model,"honey",[west+.23,loft+.87,n],[west+.23,floor+.87,f],.086);
      for(const t of [.20,.78])box(model,"iron",west+.20,loft+.82-t*(loft-floor),n+t*s.depth,.20,.07,.08);
    } else if(s.startY!==s.endY) {
      face(model,"dressedStone",[[l,s.startY,n],[l,s.startY,f],[r,s.endY,f],[r,s.endY,n]]);
      for(const z of [n,f])face(model,"stoneEnd",[[l,0,z],[l,s.startY,z],[r,s.endY,z],[r,0,z]]);
    } else {
      const h=s.startY;
      // The solid below the raised floor ends inside the shell. Coincident
      // timber and plaster faces would flicker when viewed from the canal.
      const innerL=exterior?l:Math.max(l,west-.08),innerR=exterior?r:Math.min(r,east+.08);
      const innerN=exterior?n:Math.max(n,south-.08),innerF=exterior?f:Math.min(f,north+.08);
      box(model,exterior?"dressedStone":"honey",(innerL+innerR)/2,h/2,(innerN+innerF)/2,innerR-innerL,h,innerF-innerN);
      for(let z=n+.36;z<f;z+=exterior?.62:.38) {
        box(model,exterior?"stoneEnd":"timber",s.x,h+.002,z,s.width,.008,.012);
      }
    }
  }
  // The back of the kitchen is the foot of the raised sleeping room.
  box(model,"washTile",-16.05,1.19,-25.49,3.9,1.64,.05);
  box(model,"tileLip",-16.05,2.04,-25.48,3.9,.07,.10);
  box(model,"limewash",-16.9,6.74,-26,5.30,.18,6.87);
  for(const z of [-28.85,-26.8,-24.7,-23.05])box(model,"timber",-16.9,6.57,z,5.30,.23,.17);
}

function crockery(model,material,x,z,profile) {
  const point=(i,[y,r])=>[x+r*Math.cos(i*Math.PI/6),y,z+r*Math.sin(i*Math.PI/6)];
  for(let ring=1;ring<profile.length;ring++){
    for(let i=0;i<12;i++)face(model,material,[
      point(i,profile[ring-1]),point(i,profile[ring]),point(i+1,profile[ring]),point(i+1,profile[ring-1])
    ]);
  }
}

function kitchen(model,layout) {
  const table=layout.blocks.find(b=>b.id==="pilot-table"),{x,z}=table;
  for(const dx of [-.49,.49])for(const dz of [-.25,.25])box(model,"timber",x+dx,.73,z+dz,.11,.74,.11);
  box(model,"honey",x,1.10,z,table.w,.10,table.d);
  box(model,"linen",x-.20,1.159,z,.38,.016,.78);
  for(const dx of [-.35,.34]) {
    crockery(model,"leadGlass",x+dx,z+.02,[[1.16,.075],[1.19,.14],[1.20,.137],[1.18,.08],[1.18,0]]);
    box(model,"honey",x+dx,1.23,z+.02,.17,.059,.10);
  }
  for(const dx of [-.42,.42]) {
    box(model,"timber",x+dx,.55,z+.47,.43,.38,.27);
    box(model,"olderCopper",x+dx,.76,z+.47,.48,.075,.31);
  }
  const stove=layout.blocks.find(b=>b.id==="pilot-stove");
  box(model,"tileLip",stove.x,.84,stove.z,stove.w,.96,stove.d);
  box(model,"iron",stove.x,1.32,stove.z,.82,.085,.66);
  box(model,"iron",stove.x,.88,stove.z+.30,.47,.44,.06);
  for(const dx of [-.14,0,.14])box(model,"honey",stove.x+dx,.84,stove.z+.34,.055,.13,.018);
  crockery(model,"olderCopper",stove.x,stove.z,[[1.36,.14],[1.41,.21],[1.59,.20],[1.60,.18]]);
  crockery(model,"iron",stove.x,stove.z,[[1.60,.216],[1.64,.17],[1.66,.038],[1.70,.036],[1.70,0]]);
  for(const dx of [-.245,.245])box(model,"iron",stove.x+dx,1.53,stove.z,.11,.045,.06);
  box(model,"honey",-16.3,1.88,-25.32,1.54,.075,.30);
  for(const dx of [-.46,0,.46]) {
    crockery(model,"leadGlass",-16.3+dx,-25.27,[[1.92,.065],[1.96,.11],[2.11,.10],[2.16,.07],[2.19,.076]]);
    crockery(model,"enamel",-16.3+dx,-25.27,[[2.06,.104],[2.085,.104]]);
  }
}

function bedroom(model,layout) {
  const bed=layout.blocks.find(b=>b.id==="pilot-bed"),{x,z}=bed;
  box(model,"timber",x,loft+.21,z,bed.w,.32,bed.d);
  box(model,"linen",x,loft+.44,z,bed.w-.06,.19,bed.d-.02);
  box(model,"honey",x+.94,loft+.47,z,.12,.88,bed.d+.07);
  box(model,"linen",x+.57,loft+.58,z,.52,.15,.70);
  box(model,"enamel",x-.36,loft+.55,z,1.20,.13,.98);
  for(const offset of [-.72,-.55,-.06,.09])box(model,"tileLip",x+offset,loft+.621,z,.055,.018,.98);
  box(model,"timber",-18.54,loft+.29,-29.04,.95,.56,.54);
  box(model,"honey",-18.54,loft+.59,-29.04,1.02,.09,.60);
  box(model,"brass",-18.54,loft+.36,-28.75,.17,.07,.05);
  // A framed sail above the quilt and ochre curtains identify the berth from the stair.
  box(model,"honey",-16.2,loft+1.53,south+.17,1.24,.88,.09);
  box(model,"glass",-16.2,loft+1.53,south+.23,1.10,.74,.04);
  const pz=south+.26;
  face(model,"linen",[[-16.59,loft+1.33,pz],[-16.12,loft+1.84,pz],[-16.12,loft+1.33,pz]]);
  for(const side of [-1,1]){
    box(model,"berry",east-.21,(sill+windowTop)/2,windowZ+side*1.09,.11,1.95,.20);
    box(model,"brass",east-.28,sill+.77,windowZ+side*1.09,.07,.055,.20);
  }
  box(model,"dressedStone",east-.25,sill-.07,windowZ,.48,.13,2.35);
  box(model,"timber",-16.05,loft+.46,-25.55,3.86,.07,.07);
  for(const px of [-17.88,-16.55,-15.22,-14.39])box(model,"honey",px,loft+.24,-25.55,.075,.48,.075);
}

export function makePilotHouse(layout) {
  const model=mesh("stockholm-boat-pilots-house");
  shell(model);
  floorsAndStair(model,layout);
  kitchen(model,layout);
  bedroom(model,layout);
  return model;
}
