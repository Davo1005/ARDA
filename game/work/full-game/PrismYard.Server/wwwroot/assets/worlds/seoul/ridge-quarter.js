import {box, face} from "../../depot/geometry.js";

// Cool reflected sky and warm granite keep the ridge distinct from the near gate.
export const ridgeMaterials = {
  ridgeGranite:{color:"#c1bbae"}, ridgeCornice:{color:"#ddd0b5"},
  ridgeTile:{color:"#849295"}, ridgeEave:{color:"#707e80"},
  ridgeLime:{color:"#c7c0ac"}, ridgeBeam:{color:"#9c8a7d"},
  ridgeScreen:{color:"#aba99b"}, ridgeCedar:{color:"#84948b"},
  farNeedles:{color:"#9ba79c"}, farBranch:{color:"#998f83"}
};

// Ring points include the middle of each side so only the four hips turn upwards.
const outline=[[-1,-1],[0,-1],[1,-1],[1,0],[1,1],[0,1],[-1,1],[-1,0]];
function ring(x,y,z,halfWidth,halfDepth,lift=0) {
  return outline.map(([u,v])=>[x+u*halfWidth,y+Math.abs(u*v)*lift,z+v*halfDepth]);
}

function band(model,material,lower,upper) {
  for(let i=0;i<lower.length;i++) {
    const j=(i+1)%lower.length;
    face(model,material,[lower[i],upper[i],upper[j],lower[j]]);
  }
}

function tiledRoof(model,x,y,z,width,depth,rise) {
  const w=width/2, d=depth/2, lift=rise*.30;
  const edge=ring(x,y,z,w,d,lift);
  const middle=ring(x,y+rise*.42,z,w*.70,d*.66,lift*.38);
  const crest=ring(x,y+rise,z,Math.max(.22,w-d*.78),.13);
  band(model,"ridgeEave",ring(x,y-.16,z,w*.98,d*.98,lift),edge);
  band(model,"ridgeTile",edge,middle);
  band(model,"ridgeTile",middle,crest);
  box(model,"ridgeCornice",x,y+rise+.04,z,Math.max(.60,2*(w-d*.78)+.28),.11,.28);
}

function stonePagoda(model,x,z,base) {
  // The five stone roofs sit close to one another, with projecting corner slabs.
  box(model,"ridgeGranite",x,base+.49,z,5.4,.98,5.4);
  box(model,"ridgeCornice",x,base+1.08,z,5.7,.24,5.7);
  let y=base+1.20;
  for(let level=0;level<5;level++) {
    const w=4.85-level*.60, shaft=w*.50, height=level===0?1.44:.91;
    box(model,"ridgeGranite",x,y+height/2,z,shaft,height,shaft);
    if(level===0) {
      box(model,"ridgeBeam",x+shaft/2+.012,y+.66,z,.04,.94,.68);
      box(model,"ridgeBeam",x,y+.66,z-shaft/2-.012,.68,.94,.04);
    }
    y+=height;
    box(model,"ridgeEave",x,y+.10,z,w*.74,.20,w*.74);
    const edge=ring(x,y+.35,z,w/2,w/2,.22);
    band(model,"ridgeGranite",ring(x,y+.18,z,w*.48,w*.48,.22),edge);
    band(model,"ridgeCornice",edge,ring(x,y+.96,z,w*.22,w*.22));
    box(model,"ridgeGranite",x,y+.98,z,w*.47,.10,w*.47);
    y+=1.03;
  }
  for(const [width,height] of [[.87,.37],[.53,.34],[.68,.23],[.35,.48],[.17,.87]]) {
    box(model,"ridgeCornice",x,y+height/2,z,width,height,width);
    y+=height;
  }
}

function ridgeHouse(model,x,z,width,depth,base,bays) {
  const eave=base+2.08;
  box(model,"ridgeGranite",x,base/2,z,width,base,depth);
  box(model,"ridgeLime",x,base+1.04,z,width,2.08,depth);
  // The east façade faces the market, so the screen bays run along z.
  const east=x+width/2;
  for(let i=0;i<bays;i++) {
    const bayDepth=depth/bays, center=z-depth/2+bayDepth*(i+.5);
    box(model,"ridgeBeam",east+.03,base+1.08,center,.08,1.74,bayDepth-.18);
    box(model,"ridgeScreen",east+.08,base+1.18,center,.04,1.19,bayDepth-.45);
  }
  tiledRoof(model,x,eave,z,width+1.22,depth+1.05,1.2);
}

function pineCrown(model,x,y,z,radius) {
  const rim=Array.from({length:9},(_,i)=>{
    const angle=i*Math.PI*2/9, r=radius*(1+.11*Math.cos(3*angle));
    return [x+Math.cos(angle)*r*.74,y+.22*Math.cos(2*angle),z+Math.sin(angle)*r];
  });
  for(let i=0;i<rim.length;i++) {
    const next=rim[(i+1)%rim.length];
    face(model,"farNeedles",[[x-.4,y+.78,z+.2],next,rim[i]]);
    face(model,"ridgeCedar",[[x+.1,y-.42,z],rim[i],next]);
  }
}

function outerCourts(model) {
  // A second, paler row closes the gap behind the near tiles. Its roofline steps
  // down toward the southern end, leaving the existing mountain crest in view.
  for(const [x,z,depth,base] of [[-83,13,8.5,11.0],[-85,22,10.0,12.2],[-82,33,11.6,13.2],[-85,46,14.0,13.6]]) {
    ridgeHouse(model,x,z,6.8,depth,base,3);
  }
  for(const [x,z,y] of [[-82.5,17.8,11.0],[-79.5,27.6,12.2],[-82,39.9,13.2],[-84.3,52,13.6]]) {
    box(model,"farBranch",x,y/2+2.1,z,.57,y+4.2,.53);
    pineCrown(model,x+.45,y+3.35,z-1.10,2.45);
    pineCrown(model,x-.54,y+4.08,z+1.04,2.13);
    pineCrown(model,x,y+4.84,z+.23,1.46);
  }
}

export function buildRidgeQuarter(model) {
  // These terraces are west of the playable district. Their easternmost foot lies
  // behind the existing roofs, and the eastern mountain face masks the northern end.
  outerCourts(model);
  ridgeHouse(model,-63,21,6.5,6.8,5.6,3);
  ridgeHouse(model,-67,27,6.0,5.1,7.0,2);
  ridgeHouse(model,-61,32,5.4,6.4,5.8,3);
  ridgeHouse(model,-66,43,7.0,7.8,7.1,3);
  ridgeHouse(model,-73,48,5.4,5.3,8.4,2);
  const x=-69,z=36.2;
  box(model,"ridgeGranite",x,3.5,z,9.0,7,9.1);
  box(model,"ridgeCedar",x,7.25,z,8.8,.50,8.9);
  box(model,"ridgeGranite",x,8.04,z,6.9,1.08,6.9);
  stonePagoda(model,x,z,8.58);
}
