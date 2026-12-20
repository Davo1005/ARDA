import lines from "../../frontlines.json" with {type:"json"};
import {instance,mesh} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

const enamel={
  wpInk:"#101d36",wpDeep:"#242956",wpSky:"#165768",wpSurf:"#198990",
  wpFoam:"#84f8e9",wpScan:"#37b2ec",wpLight:"#fff4ce",wpAmber:"#ffbd36",
  wpCoral:"#ff6b35",wpRed:"#d72735",wpPlum:"#731d46"
};
const finishes=Object.fromEntries(Object.entries(enamel).map(([key,color])=>[key,{color}]));

// Positive u points right when standing in front of the print.
function plane(m,x,z,axis,s,step=.0014){
  return panel(m,([u,y,t])=>axis==="x"
    ?[x+s*step*t,y,z+s*u]:[x-s*u,y,z+s*step*t],-1);
}

// The bridge crew fly a signal over the safe arch. Its two ribbon knots
// repeat on the ticket and on the approach seen from the other bank.
function kite(p,x,y,r,t){
  const fold=(mat,n,...pts)=>p.patch(mat,pts.map(([u,v])=>[x+r*u,y+r*v,t+n]));
  fold("wpLight",0,[-.84,.13],[.1,1],[.88,.12],[-.11,-1.09]);
  fold("wpCoral",1,[-.71,.13],[.08,.88],[.01,.13]);
  fold("wpRed",1,[.09,.88],[.76,.13],[.02,.13]);
  fold("wpPlum",1,[-.71,.1],[.01,.1],[-.1,-.96]);
  fold("wpRed",1,[.02,.1],[.76,.1],[-.1,-.96]);
  p.brace("wpLight",x-.1*r,y-1.02*r,x-.68*r,y-1.38*r,.069*r,t+1);
  p.brace("wpLight",x-.68*r,y-1.38*r,x-1.35*r,y-1.16*r,.069*r,t+1);
  for(const [u,v] of [[-.41,-1.21],[-1.01,-1.27]]){
    for(const s of [-1,1])fold("wpCoral",2,[u,v],[u-.17,v+s*.17],[u+.13,v+s*.19]);
  }
}

function eye(p,x,y,r,t){
  for(const s of [-1,1]){
    p.patch("wpFoam",[[x+s*r,y,t],[x,y+.55*r,t],[x,y-.55*r,t]]);
    p.rect("wpScan",x+s*r*1.19,y,t,.12*r,.47*r);
  }
  for(const [i,c] of ["wpInk","wpScan","wpDeep","wpLight"].entries())
    p.disk(c,x,y,t+1+i,r*[.59,.472,.303,.125][i],12);
}

function frame(p,w,y,h,edge){
  p.rect("wpInk",0,y,1,w,h);
  p.rect(edge,0,y,2,w-.072,h-.072);
  p.rect("wpDeep",0,y,3,w-.116,h-.116);
  for(const s of [-1,1])for(const k of [-1,1])
    p.disk("wpLight",s*(w/2-.091),y+k*(h/2-.091),4,.018,6);
}

// Enamel side panels read as a continuous railway from across the river.
// The arches are negative space under three linked spans.
function skyline(p,cold){
  frame(p,2.82,3.62,1.47,cold?"wpFoam":"wpAmber");
  p.disk(cold?"wpSky":"wpAmber",-.65,3.8,4,.443,20);
  for(let i=0;i<3;i++){
    p.rect(cold?"wpSurf":"wpPlum",.26,3.46+.086*i,5,2.09-.22*i,.049);
    p.rect(cold?"wpScan":"wpCoral",.88,4.1-.089*i,5,.55+i*.104,.034);
  }
  p.rect("wpInk",0,3.216,6,2.675,.487);
  for(const x of [-.86,0,.86]){
    for(const [i,color] of [cold?"wpScan":"wpRed","wpSky"].entries()){
      const r=.392-.058*i;
      const points=Array.from({length:9},(_,j)=>[x+r*Math.cos(j*Math.PI/8),3.03+r*Math.sin(j*Math.PI/8),7+i]);
      p.patch(color,points);
    }
    p.rect("wpFoam",x,3.077,9,.535,.028);
    p.rect("wpSurf",x-.06,3.147,9,.321,.031);
  }
  p.rect(cold?"wpFoam":"wpLight",0,3.46,9,2.676,.048);
  if(cold)eye(p,-.202,3.86,.525,10);
  else kite(p,.226,3.885,.366,10);
}

function ticketBoard(p){
  frame(p,3.58,1.563,1.85,"wpAmber");
  p.disk("wpPlum",-.916,1.603,4,.736,20);
  kite(p,-.835,1.632,.561,5);
  p.rect("wpInk",.765,1.518,4,1.602,1.25);
  p.rect("wpAmber",.765,1.56,5,1.458,1.128);
  p.rect("wpLight",.765,1.524,6,1.383,.748);
  for(const s of [-1,1]){
    p.disk("wpDeep",.765+s*.729,1.547,7,.097);
    p.disk("wpRed",.765+s*.283,1.538,7,.221,16);
    p.disk("wpInk",.765+s*.283,1.538,8,.168,16);
  }
  for(let i=0;i<11;i++)p.rect("wpPlum",.171+i*.118,1.063,7,i%3?.034:.075,.099);
}

// Stencil under the span, solid blue scanner trace over the broken rail.
function footpath(p){
  frame(p,3.58,1.563,1.85,"wpFoam");
  p.rect("wpSky",0,1.265,4,3.36,1.062);
  for(const s of [-1,1]){
    p.rect("wpInk",s*1.262,1.42,5,.802,.778);
    p.rect("wpLight",s*.977,1.83,6,1.384,.096);
    p.brace("wpCoral",s*.268,1.99,s*.306,1.666,.074,7);
    for(let i=0;i<4;i++){
      p.rect("wpSurf",s*1.25,1.097+.195*i,6,.741,.033);
      p.rect("wpScan",s*(.084+.162*i),1.833,8,.092,.063);
    }
  }
  eye(p,0,2.146,.344,9);
  p.rect("wpInk",0,1.139,6,1.808,.69);
  p.disk("wpInk",0,1.243,6,.568,16);
  p.brace("wpAmber",-1.171,.901,.694,.901,.084,8);
  for(const s of [-1,1])p.brace("wpAmber",.704,.901,.483,.901+s*.162,.077,8);
  kite(p,.04,1.415,.252,9);
}

// Broad foil reflectors remain distinct from the metal case at a distance.
// At the gate each upright carries one hole, like the ticket on the wall.
function reflector(p,count){
  const y=1.447;
  if(count===1){
    p.rect("wpInk",0,y,1,.412,.385);
    p.disk("wpFoam",0,y,2,.179,16);
    p.disk("wpInk",0,y,3,.088,16);
    for(const s of [-1,1])for(const k of [-1,1]){
      const corner=(u,v)=>[s*u,y+k*v,2];
      p.patch("wpSurf",[corner(.193,.179),corner(.09,.179),corner(.193,.076)]);
    }
    return;
  }
  // Across the span, stacked cutouts would alternate with the backing at
  // near-equal depth. Tile the twin foil strips on one flush face instead.
  const d=3, pitch=.117, half=.078;
  // The divider opens at the shoulders. Keep the punched row at its
  // original width and tile the two strips flush with the dark enamel.
  p.rect("wpInk",0,y,d,.078,.156);
  for(const k of [-1,1]){
    const levels=[[.078,.039],[.1325,.062],[.1765,.062]];
    for(let j=0;j<2;j++){
      const [v,a]=levels[j],[w,b]=levels[j+1];
      const u=y+k*v,t=y+k*w;
      p.patch("wpInk",[[-a,u,d],[a,u,d],[b,t,d],[-b,t,d]]);
      for(const s of [-1,1]){
        p.patch(j?"wpLight":"wpAmber",[[s*a,u,d],[s*.195,u,d],[s*.195,t,d],[s*b,t,d]]);
      }
    }
    p.rect("wpInk",0,y+k*.1845,d,.390,.016);
  }
  for(const s of [-1,1]){
    const x=s*pitch;
    p.rect("wpInk",s*.2005,y,d,.011,.385);
    const ring=(i,outer)=>{
      const a=i*Math.PI/8,c=Math.cos(a),v=Math.sin(a);
      const r=outer?half/Math.max(Math.abs(c),Math.abs(v)):.059;
      return [x+r*c,y+r*v,d];
    };
    p.disk("wpInk",x,y,d,.059,16);
    for(let i=0;i<16;i++)
      p.patch("wpAmber",[ring(i,false),ring(i,true),ring(i+1,true),ring(i+1,false)]);
  }
}

// dispatchScreen's short steel face is recessed to 49.25% of its length.
// Keep every layer below the edge and leave its central slot exposed.
function punch(m,b,count,sides=[-1,1]){
  const alongX=b.w>b.d,span=Math.max(b.w,b.d);
  for(const s of sides){
    const offset=s*.4925*span;
    const p=alongX?plane(m,b.x+offset,b.z,"x",s):plane(m,b.x,b.z+offset,"z",s);
    reflector(p,count);
    p.rect("wpDeep",0,.536,1,.412,.554);
    kite(p,.04,.565,.178,2);
  }
}

export function withWaypost(scene,layout){
  const m=mesh("waypost-cues");
  m.decoration=true;
  const wall=id=>layout.blocks.find(b=>b.id===id);
  for(const [id,s,cold] of [["south-east",-1,false],["north-west",1,false],["north-east",1,true]]){
    const b=wall(id);
    skyline(plane(m,b.x+.37*Math.sign(b.x),b.z+s*b.d/2,"z",s),cold);
  }
  const north=wall("north-east"),east=wall("east"),west=wall("west");
  const lintel=plane(m,0,north.z+north.d/2,"z",1);
  frame(lintel,3.76,4.091,1.106,"wpScan");
  eye(lintel,0,4.091,.61,4);
  for(const s of [-1,1])for(let i=0;i<4;i++)
    lintel.rect(i===3?"wpFoam":"wpSurf",s*(.926+i*.225),4.091,4,.137,.57-.112*i);
  ticketBoard(plane(m,east.x-east.w/2,0,"x",-1));
  footpath(plane(m,west.x+west.w/2,5.5,"x",1));
  const {cover}=lines["opal-viaduct"];
  const barrier=cover[3],rail=plane(m,barrier.x,barrier.z+.495*barrier.d,"z",1,.00058);
  for(const x of [-1.77,-.59,.59,1.77]){
    rail.rect("wpInk",x,1.767,1,1.051,.128);
    for(const s of [-1,1])rail.rect("wpAmber",x+s*.269,1.767,2,.39,.051);
    rail.disk("wpFoam",x,1.767,2,.04,6);
  }
  punch(m,cover[5],1);
  // Print only on the return side of the south post. The bare east end
  // keeps the grazing view between the two outside seats clear.
  punch(m,cover[6],1,[-1]);
  punch(m,cover[7],2);
  return {...scene,materials:{...scene.materials,...finishes},
    meshes:[...scene.meshes,m],instances:[...scene.instances,instance(m.id,0,0,0)]};
}
