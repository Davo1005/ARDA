import lines from "../../frontlines.json" with {type:"json"};
import {face,instance,mesh} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

const paint={
  dwInk:"#102239",dwNight:"#15384a",dwTeal:"#12736e",dwJade:"#1baf84",
  dwRay:"#bbec70",dwWater:"#2fe3f0",dwSky:"#92fcfa",dwIvory:"#fff5ce",
  dwGold:"#ffbe33",dwOchre:"#d06824",dwRuby:"#a8274e",dwRose:"#fb5879",
  dwPetal:"#ffbbbc",dwLilac:"#8c649c"
};
const finishes=Object.fromEntries(Object.entries(paint).map(([id,color])=>[id,{color}]));

function plane(m,x,z,axis,s,step=.00145){
  return panel(m,([u,y,t])=>axis==="x"
    ?[x+s*t*step,y,z+s*u]:[x-s*u,y,z+s*t*step],-1);
}

function stencil(p,x,y,r,t){
  return (mat,layer,...pts)=>p.patch(mat,pts.map(([u,v])=>[x+r*u,y+r*v,t+layer]));
}

function drop(p,x,y,r,t){
  const cut=stencil(p,x,y,r,t);
  cut("dwWater",0,[0,1.37],[-.7,.13],[-.72,-.38],[-.41,-.84],
    [.13,-.96],[.63,-.57],[.73,-.06]);
  cut("dwSky",1,[0,1.37],[-.7,.13],[-.72,-.38],[-.4,-.13]);
  cut("dwTeal",1,[.63,-.57],[.13,-.96],[-.41,-.84],[.22,-.64]);
  p.disk("dwIvory",x-.256*r,y-.29*r,t+2,.131*r,8);
}

function bloom(p,x,y,r,t){
  for(let i=0;i<8;i++){
    const a=i*Math.PI/4+.157;
    const at=(v,w)=>[x+r*(v*Math.cos(a)-w*Math.sin(a)),y+r*(v*Math.sin(a)+w*Math.cos(a)),t];
    p.patch(i%2?"dwPetal":"dwRose",[at(.12,0),at(.861,-.297),at(1.03,-.09),at(.89,.26)]);
    p.patch("dwRuby",[at(.12,0),at(.589,.119),at(.873,.042)].map(([u,v])=>[u,v,t+1]));
  }
  p.disk("dwOchre",x,y,t+2,r*.302,10);
  p.disk("dwGold",x,y,t+3,r*.237,10);
  p.disk("dwIvory",x-.034*r,y+.051*r,t+4,r*.093,8);
}

// The long bill follows the same diagonal as the rolled cloth and the
// fluttering wing. Folding the feathers into separate facets keeps the
// silhouette legible against the pale sun.
function hummingbird(p,x,y,r,t){
  const cut=stencil(p,x,y,r,t);
  cut("dwInk",0,[-1.28,-1.01],[-.62,-.12],[-.23,-.4]);
  cut("dwJade",1,[-1.28,-1.01],[-.62,-.12],[-.63,-.44]);
  cut("dwSky",1,[-1.05,-1.12],[-.53,-.31],[-.27,-.4]);
  cut("dwTeal",1,[-.09,-.04],[.21,1.14],[.35,.72],[.11,.03]);
  cut("dwRay",2,[.21,1.14],[.35,.72],[.294,.405]);
  cut("dwTeal",2,[-.85,-.283],[-.081,.38],[.576,.156],[.17,-.398]);
  cut("dwJade",3,[-.81,-.28],[.19,.04],[.165,-.412]);
  cut("dwIvory",4,[-.73,-.306],[.171,-.397],[.421,-.204]);
  cut("dwRuby",5,[.112,.117],[.651,.18],[.435,-.225],[.173,-.389]);
  cut("dwRose",6,[.236,.023],[.65,.18],[.417,-.18]);
  cut("dwSky",4,[-.56,.084],[-1.449,1.248],[-.343,.882],[.067,.076]);
  cut("dwTeal",5,[-.56,.084],[-1.449,1.248],[-.68,.722]);
  cut("dwJade",6,[-1.449,1.248],[-.343,.882],[-.031,.284]);
  cut("dwRay",7,[-.78,1.018],[-.343,.882],[-.031,.284]);
  cut("dwInk",7,[-1.03,.918],[-.031,.284],[-.531,.386]);
  cut("dwTeal",8,[-.97,.49],[-.63,.002],[.041,-.046]);
  cut("dwGold",9,[.632,.266],[1.727,.047],[.622,.112]);
  cut("dwInk",10,[.632,.201],[1.727,.047],[.622,.112]);
  p.disk("dwTeal",x+.414*r,y+.246*r,t+10,.338*r,12);
  cut("dwRay",11,[.132,.4],[.41,.581],[.656,.484]);
  p.disk("dwIvory",x+.49*r,y+.312*r,t+12,.141*r);
  p.disk("dwInk",x+.518*r,y+.322*r,t+13,.091*r);
}

function frame(p,w,y,h,rim){
  p.rect("dwInk",0,y,1,w,h);
  p.rect(rim,0,y,2,w-.085,h-.079);
  p.rect("dwNight",0,y,3,w-.16,h-.151);
  for(const s of [-1,1])for(const k of [-1,1])
    p.disk("dwIvory",s*(w/2-.105),y+k*(h/2-.105),4,.026,6);
}

// The AI lens counts eight green rectangles. The empty cell repeats
// the bottom centre of the existing scanner by the exchange gate.
function scan(p){
  frame(p,4.26,2.565,1.292,"dwRay");
  for(const k of [-1,1]){
    p.brace("dwRay",-1.894,2.566,-1.123,2.566+k*.408,.06,4);
    p.brace("dwRay",-1.123,2.566+k*.408,-.327,2.566,.06,4);
  }
  for(const [i,c]of ["dwInk","dwJade","dwInk","dwRay"].entries())
    p.disk(c,-1.123,2.565,5+i,[.474,.374,.258,.139][i],14);
  for(let n=0;n<3;n++){
    p.rect("dwJade",.099,2.265+n*.3,5,.52,.046);
    for(let j=-1;j<=1;j++){
      const x=1.174+.473*j,y=2.265+.3*n,gap=n===0 && j===0;
      p.rect(gap?"dwGold":"dwRay",x,y,6,.397,.207);
      if(gap)p.rect("dwInk",x,y,7,.274,.114);
    }
  }
}

function flight(p){
  frame(p,5.578,2.565,1.292,"dwGold");
  p.disk("dwGold",-.229,2.558,4,.539,20);
  for(let i=0;i<4;i++){
    p.rect(i%2?"dwWater":"dwTeal",-1.692,2.303+i*.145,5,1.765-.24*i,.068);
    drop(p,1.052+i*.407,2.536,.119,6);
  }
  hummingbird(p,-.166,2.528,.457,10);
}

function garden(p){
  frame(p,5.527,2.565,1.292,"dwRose");
  for(const s of [-1,1]){
    p.brace("dwJade",s*.68,2.152,s*2.526,2.237,.053,4);
    for(let i=0;i<4;i++){
      const x=s*(.892+.429*i);
      p.brace(i%2?"dwTeal":"dwJade",x,2.208,x+s*.275,2.774+i*.067,.146,5);
    }
  }
  bloom(p,-.27,2.584,.492,7);
  for(let i=0;i<3;i++)p.rect("dwIvory",.432+i*.102,2.557,6,.063,.536);
}

function crest(p){
  frame(p,4.77,1.83,2.59,"dwWater");
  for(let i=0;i<3;i++){
    p.rect("dwTeal",-.743,1.131+.167*i,4,2.681-.234*i,.075);
    drop(p,-1.874+.347*i,2.451,.144,6);
  }
  p.disk("dwGold",-.162,1.877,5,1.029,24);
  hummingbird(p,-.167,1.971,.753,9);
  drop(p,1.193,1.556,.251,6);
  for(const x of [1.583,1.81,2.037])p.rect("dwJade",x,1.81,7,.111,1.922);
}

// The seed room keeps the growers' stitched record. A flap at the lower
// middle position carries the drop. Three ticks belong to the pink cosmos.
function cloth(p){
  frame(p,6.512,1.857,2.627,"dwGold");
  p.rect("dwTeal",-1.712,1.837,4,2.628,2.162);
  for(let i=0;i<3;i++)for(let j=-1;j<=1;j++){
    const x=-1.709+j*.84,y=1.158+.686*i;
    if(i===0 && j===0){
      p.rect("dwIvory",x,y,6,.774,.579);
      p.rect("dwInk",x,y,7,.71,.517);
      drop(p,x,y-.031,.187,8);
    }else{
      const cut=stencil(p,x,y,1,6);
      cut("dwJade",0,[0,-.121],[-.337,.268],[-.113,.222]);
      cut("dwRay",0,[0,-.121],[.089,.189],[.347,.261]);
      p.rect("dwOchre",x,y-.146,7,.718,.205);
      p.rect("dwGold",x,y-.081,8,.735,.064);
    }
  }
  p.disk("dwTeal",1.645,1.834,5,1.132,24);
  p.brace("dwJade",1.675,1.956,1.31,.723,.075,6);
  p.brace("dwRay",1.514,1.178,2.155,1.566,.145,7);
  bloom(p,1.73,2.106,.769,8);
  hummingbird(p,.328,2.026,.377,14);
  p.rect("dwIvory",2.484,1.018,6,.774,.412);
  for(const x of [2.319,2.484,2.649])p.rect("dwInk",x,1.018,7,.087,.294);
}

// The metal at each end is inset from the corner trim. Print below
// its cap, leave the handle open and keep the rail inside the cover.
function arrivals(m,b){
  for(const s of [-1,1]){
    const p=plane(m,b.x,b.z+s*b.d*.495,"z",s,.0004);
    p.rect("dwInk",0,1.367,0.5,.529,.416);
    p.rect("dwGold",0,1.367,2.2,.479,.362);
    for(const x of [-.112,0,.112])p.rect("dwInk",x,1.367,3.9,.063,.239);
    p.rect("dwInk",0,.516,1,.529,.469);
    drop(p,0,.493,.165,2);
    const rail=plane(m,b.x+s*b.w*.49,b.z,"x",s,.00078);
    for(let i=-1;i<=1;i++){
      const x=i*1.381;
      rail.rect("dwInk",x,1.75,1,1.315,.151);
      for(const k of [-1,1])rail.rect("dwWater",x+k*.379,1.75,2,.487,.046);
      for(const u of [-.088,0,.088])rail.rect("dwGold",x+u,1.75,3,.052,.102);
    }
  }
}

// Keep the original triangle fan, including its first vertex. Even a
// coplanar retriangulation can change the last depth bit under a boot.
// The narrow gold ray always points to the east edge of the walk.
function steppingStones(m,ground,stones){
  const inlays=new Set(stones);
  ground.floorFaces=ground.faces;
  ground.faces=ground.faces.filter(f=>!inlays.has(f));
  const colours=["dwTeal","dwJade","dwWater","dwSky","dwGold",
    "dwNight","dwWater","dwSky","dwTeal","dwNight"];
  for(const stone of stones){
    const rim=stone.indices.map(i=>ground.vertices[i]);
    for(let i=1;i<rim.length-1;i++){
      const band=Math.floor((i-1)*colours.length/(rim.length-2));
      face(m,colours[band],[rim[0],rim[i],rim[i+1]]);
    }
  }
}

export function withDewmark(scene,layout,ground,stones){
  const m=mesh("dewmark-cues");
  m.decoration=true;
  const wall=id=>layout.blocks.find(b=>b.id===id);
  const front=wall("north-west"),west=wall("west-north"),inside=wall("partition-south");
  scan(plane(m,-11,front.z+front.d/2,"z",1));
  flight(plane(m,-5.5,front.z+front.d/2,"z",1));
  garden(plane(m,1.1,front.z+front.d/2,"z",1));
  crest(plane(m,west.x-west.w/2,4.95,"x",-1));
  cloth(plane(m,inside.x-inside.w/2,-3.7,"x",-1));
  arrivals(m,lines["rain-gardens"].cover[5]);
  steppingStones(m,ground,stones);
  return {...scene,materials:{...scene.materials,...finishes},
    meshes:[...scene.meshes,m],instances:[...scene.instances,instance(m.id,0,0,0)]};
}
