// Preview the planned yard by substituting this module for the query-free Kiln scene.
import {worldScene as kiln} from "/assets/worlds/kiln-arcade/scene.js?base-scene";
import {box, face, instance, mesh, solid, strut} from "/assets/depot/geometry.js";

const study = mesh("kiln-glaze-test-yard-study");
const colors = {
  clayBody:"#bb8263", lutedEdge:"#d4a17f", clayStampDark:"#8c604f", shelfEnd:"#8a6555",
  honey:"#c58038", honeyLip:"#eed29b", celadon:"#94c2ae", celadonLip:"#d9e6c6",
  cobalt:"#305e78", cobaltLip:"#a8d1d2", crackle:"#6d9988", kilnWad:"#ccbaa0"
};
const samples = [["honey","honeyLip"],["celadon","celadonLip"],["cobalt","cobaltLip"]];

function rectangle(material, surface, u, v, width, height, lift) {
  const l=u-width/2, r=u+width/2, b=v-height/2, t=v+height/2;
  face(study,material,[surface(l,b,lift),surface(l,t,lift),surface(r,t,lift),surface(r,b,lift)]);
}

function line(surface, points, material, width, lift) {
  for (let i=1; i<points.length; i++) {
    strut(study,material,surface(...points[i-1],lift),surface(...points[i],lift),width);
  }
}

// One stamp per tile. Both the unfired board and the glazed test use the same master.
function stamp(surface, index, material, width, lift) {
  if (index===0) {
    const rosette=Array.from({length:33},(_,i)=>{
      const a=i*Math.PI/16, r=.117+.034*Math.cos(6*a);
      return [r*Math.cos(a),r*Math.sin(a)];
    });
    line(surface,rosette,material,width,lift);
  } else if (index===1) {
    line(surface,[[-.14,-.10],[.03,.02],[.13,.16]],material,width,lift);
    line(surface,[[.03,.02],[-.06,.12],[-.19,.14],[-.14,.045],[.03,.02]],material,width,lift);
    line(surface,[[.02,.02],[.105,-.045],[.16,-.025],[.11,.04],[.02,.02]],material,width,lift);
  } else {
    for (const y of [-.063,.063]) {
      const wave=Array.from({length:13},(_,i)=>[-.166+i*.0277,y+.043*Math.sin(i*Math.PI/6)]);
      line(surface,wave,material,width,lift);
    }
  }
}

// Clip a glaze cell to the perpendicular bisector between its seed and a neighbour.
function clipCell(polygon, seed, other) {
  const dx=other[0]-seed[0], dy=other[1]-seed[1];
  const mx=(seed[0]+other[0])/2, my=(seed[1]+other[1])/2;
  const distance=([x,y])=>(x-mx)*dx+(y-my)*dy;
  const clipped=[];
  for(let i=0;i<polygon.length;i++){
    const a=polygon[i], b=polygon[(i+1)%polygon.length], da=distance(a), db=distance(b);
    if(da<=0) clipped.push(a);
    if((da<0)!==(db<0)){
      const t=da/(da-db);
      clipped.push([a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1])]);
    }
  }
  return clipped;
}

// The fired surface crazes in irregular cells. Each shared boundary receives one hairline.
function glazeCrackle(surface) {
  const seeds=[];
  for(let row=0;row<5;row++) for(let col=0;col<6;col++){
    const x=-.269+col*.108+.038*Math.sin(2.38*col+4.31*row);
    const y=-.232+row*.131+.039*Math.cos(4.27*col-2.19*row);
    seeds.push([x,y]);
  }
  const drawn=new Set();
  const key=([x,y])=>Math.round(x*100000)+","+Math.round(y*100000);
  for(const seed of seeds){
    let polygon=[[-.315,-.286],[.315,-.286],[.315,.335],[-.315,.335]];
    for(const other of seeds) if(other!==seed) polygon=clipCell(polygon,seed,other);
    for(let i=0;i<polygon.length;i++){
      const a=polygon[i], b=polygon[(i+1)%polygon.length];
      const edge=[key(a),key(b)].sort().join("|");
      if(drawn.has(edge)||Math.hypot(a[0]-b[0],a[1]-b[1])<.001) continue;
      drawn.add(edge);
      line(surface,[a,b],"crackle",.004,.024);
    }
  }
}

function testTile(x, z, index, fired) {
  // The fired tests stand against the kiln shelf. The unfired board slopes toward the visitor.
  const surface = fired
    ? (u,v,lift)=>[x+u,1.24+v,z-.234-lift]
    : (u,v,lift)=>[x+u,.978+.29*v+lift,z+.90*v];
  const [glaze, edge]=samples[index];
  rectangle("clayBody",surface,0,0,.78,.80,.004);
  rectangle(fired ? edge : "lutedEdge",surface,0,.025,.701,.699,.010);
  rectangle(fired ? glaze : "clayBody",surface,0,.025,.651,.649,.017);
  if(fired && index===1) glazeCrackle(surface);
  stamp(surface,index,fired ? edge : "clayStampDark",.016,.033);
  // A stamped tally on the bare foot can still be read after glazing and firing.
  for(let i=0;i<=index;i++)line(surface,[[i*.045-.05,-.367],[i*.045-.032,-.326]],"clayStampDark",.012,.019);
}

for(const x of [12.56,15.44]) for(const z of [21.42,22.18])
  box(study,"shelfEnd",x,.384,z,.105,.768,.112);
box(study,"kilnFlint",14,.81,21.8,3.2,.10,1.05);
solid(study,"shelfEnd",[
  [12.45,.86,21.43],[15.55,.86,21.43],[15.55,.8605,21.43],[12.45,.8605,21.43],
  [12.45,.86,22.17],[15.55,.86,22.17],[15.55,1.087,22.17],[12.45,1.087,22.17]
]);
for(let i=0;i<3;i++)testTile(12.99+i*1.01,21.8,i,false);

for(const x of [16.83,20.47])box(study,"kilnIron",x,.95,24.95,.105,1.90,.14);
box(study,"kilnFlint",18.65,1.23,24.96,3.85,1.05,.14);
box(study,"shelfEnd",18.65,.784,24.86,3.85,.093,.408);
box(study,"kilnPewter",18.65,1.781,24.88,3.85,.032,.335);
for(let i=0;i<3;i++)testTile(17.44+i*1.21,24.90,i,true);

// Open refractory crate with angular setters and kiln wads for spacing the next firing.
box(study,"kilnFlint",14.1,.11,27,2.45,.22,1);
for(const side of [-1,1]){
  box(study,"clayBody",14.1+side*1.171,.412,27,.108,.61,1);
  box(study,"lutedEdge",14.1,.349,27+side*.448,2.29,.484,.104);
}
for(let i=0;i<4;i++) {
  const x=13.36+i*.47;
  strut(study,"kilnWad",[x-.10,.244,26.89],[x,.657,27.06],.102);
  strut(study,"kilnWad",[x,.657,27.06],[x+.128,.245,27.14],.102);
}

export const worldScene={
  ...kiln,
  materials:{...kiln.materials,...Object.fromEntries(Object.entries(colors).map(([id,color])=>[id,{color}]))},
  meshes:[...kiln.meshes,study],
  instances:[...kiln.instances,instance(study.id,0,0,0)]
};
