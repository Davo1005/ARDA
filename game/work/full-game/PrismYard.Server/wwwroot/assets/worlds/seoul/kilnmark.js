import {mesh} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

const ink="flRubber",teal="glEdge",blue="seedCobalt",milk="seedPorcelain",sky="seedSlip";
const gold="seedLacquer",vein="glVein",leaf="glLeaf",ruby="seedFault",metal="glClamp";
const clay="seedClay",apron="seedGlass",sun="ochre",skin="boardEnd";

// Reuse fired slip, cobalt and the two leaves of the mended bowl. Stencil
// units are centimetres. The lane faces east, the courtyard faces north.
function paint(id,x,y,z,north=false){
  const m=mesh("kilnmark-"+id);
  m.decoration=true;
  const p=panel(m,q=>q,-1);
  const shape=(c,d,...pts)=>p.patch(c,pts.map(([u,v])=>[u,v,d]));
  const line=(c,d,w,...path)=>{
    for(let i=1;i<path.length;i++)p.brace(c,...path[i-1],...path[i],w,d);
  };
  function field(w,h){
    const r=10;
    shape(ink,0,[r,0],[w-r,0],[w,r],[w,h-r],[w-r,h],[r,h],[0,h-r],[0,r]);
    for(const v of [3,h-3])p.rect(teal,w/2,v,1,w-23,2);
    for(const u of [8,w-8])for(const v of [9,h-9])p.disk(vein,u,v,1,2,4);
  }
  function finish(){
    m.vertices=m.vertices.map(([u,v,d])=>{
      const depth=.00055+d*.000145;
      return north?[x-u*.01,y+v*.01,z+depth]:[x+depth,y+v*.01,z+u*.01];
    });
    return m;
  }
  return {...p,shape,line,field,finish};
}

function sprig(p,x,y,s){
  for(const k of [-1,1]){
    p.shape(leaf,7,[x+k*4*s,y+3*s],[x+k*11*s,y+15*s],
      [x+k*29*s,y+18*s],[x+k*19*s,y+5*s]);
    p.line(vein,8,2.3*s,[x,y],[x+k*23*s,y+14*s]);
  }
  p.line(vein,8,2*s,[x,y-4*s],[x,y+1*s]);
}

function vessel(p,x,y,s){
  const {rect,disk,line,shape}=p;
  rect(blue,x,y+2*s,3,46*s,5*s);
  shape(sky,3,[x-21*s,y+4*s],[x+21*s,y+4*s],[x+32*s,y+12*s],[x-32*s,y+12*s]);
  shape(milk,3,[x-32*s,y+12*s],[x+32*s,y+12*s],[x+47*s,y+43*s],[x-47*s,y+43*s]);
  rect(blue,x,y+40*s,4,89*s,5*s);
  for(const k of [-1,1])disk(blue,x+k*29*s,y+27*s,4,6*s,4);
  line(gold,5,3.6*s,[x-10*s,y+4*s],[x-3*s,y+15*s],[x-8*s,y+26*s],[x+5*s,y+40*s]);
  line(gold,5,3*s,[x-8*s,y+26*s],[x-19*s,y+31*s]);
  sprig(p,x+2*s,y+18*s,.72*s);
}

function lane(){
  const p=paint("turn",-13.89,.496,7.80);
  p.field(271,78);
  // Westbound players see the studio door just to the left of this arrow.
  p.shape(gold,2,[14,39],[48,12],[48,66]);
  p.rect(gold,81,39,3,73,18);
  p.shape(vein,3,[23,39],[43,23],[43,55]);
  p.shape(ink,4,[29,39],[37,33],[45,39],[37,45]);
  for(const v of [25,53])p.line(vein,2,1.9,[58,v],[81,v],[86,39+.6*(v-39)]);
  p.line(milk,4,5,[137,24],[121,39],[137,54]);
  p.line(sky,3,3,[145,26],[131,39],[145,52]);
  vessel(p,198,13,1.16);
  for(const u of [180,198,216])p.disk(vein,u,69,3,3,4);
  return p.finish();
}

function samples(){
  // Below the original test chips, transfer the three motifs in firing order.
  const p=paint("trials",-21.18,1.354,9.04);
  for(let i=0;i<3;i++){
    const x=17+i*40;
    p.shape(teal,0,[x-16,5],[x-13,2],[x+13,2],[x+16,5],[x+16,33],[x-16,33]);
    p.rect(vein,x,29,1,23,1.5);
    p.disk(milk,x,32,2,1.3,6);
    if(i<2)p.line(gold,3,2,[x+17,17],[x+23,17]);
  }
  p.disk(milk,17,16,2,11,4);
  p.disk(blue,17,16,3,8,4);
  p.line(vein,1,1.8,[9,5],[25,5]);
  p.line(gold,3,3,[53,7],[59,12],[54,19],[61,25]);
  p.line(gold,3,2,[54,19],[48,18]);
  sprig(p,97,10,.47);
  return p.finish();
}

function sorter({rect,disk,line,shape}){
  // The red verdict, scanning eye and the twin jaws above the rejected half.
  shape(teal,1,[16,32],[16,122],[32,136],[82,136],[97,120],[97,32]);
  rect(ink,55,77,2,68,77);
  shape(metal,3,[22,111],[39,126],[70,126],[89,111],[70,98],[39,98]);
  disk(ink,55,112,4,15,14);
  disk(ruby,55,112,5,10,12);
  disk(milk,58,116,6,3,6);
  for(const k of [-1,1]){
    rect(metal,55+k*26,82,4,7,30);
    rect(metal,55+k*21,69,4,15,7);
    line(ruby,5,6,[55+k*12,91],[55-k*12,68]);
  }
  shape(sky,3,[22,59],[51,59],[44,49]);
  shape(sky,3,[22,59],[44,49],[50,34],[36,34]);
  shape(milk,3,[59,59],[88,59],[73,34],[60,34],[55,49]);
  for(let i=0;i<4;i++)rect(blue,35+14*i,26,3,9,4);
  line(gold,3,5,[99,52],[121,52]);
  shape(vein,4,[117,40],[131,52],[117,64]);
}

function artisan({shape,line,disk,rect}){
  // A potter working in the round window of the firing yard.
  disk(sun,315,91,1,49,28);
  for(let i=0;i<3;i++)rect(ink,315,59+7*i,2,104,2);
  shape(apron,3,[286,10],[367,10],[367,34],[331,72],[288,66]);
  shape(leaf,4,[306,60],[335,69],[349,53],[332,11],[320,11]);
  shape(clay,4,[295,81],[317,103],[334,66],[305,51]);
  shape(skin,5,[274,102],[279,117],[311,116],[318,87],[297,70],[281,71]);
  shape(skin,5,[275,103],[267,87],[281,90]);
  line(ink,6,2.4,[276,94],[284,91]);
  line(ink,6,2.4,[277,98],[286,97]);
  line(clay,6,2.2,[277,79],[284,78]);
  disk(metal,306,118,5,20,16);
  disk(sky,334,111,5,22,16);
  disk(metal,355,89,5,14,14);
  shape(metal,6,[277,108],[286,127],[344,122],[299,109]);
  shape(sky,6,[299,109],[344,122],[334,79],[316,85]);
  disk(skin,312,94,7,8,10);
  disk(clay,312,94,8,4,8);
  line(blue,8,13,[279,111],[318,114],[345,102]);
  line(vein,9,2,[280,109],[319,112],[343,101]);
  disk(teal,333,108,9,8,8);
  disk(vein,333,108,10,4.8,4);
  disk(ink,280,93,8,9.3,12);
  disk(metal,280,93,9,6.5,12);
  line(ink,9,3,[287,94],[306,95]);
  line(teal,10,2.5,[275,93],[283,91]);
  line(milk,10,2,[281,97],[284,94]);
  disk(gold,313,83,9,4,7);
  line(blue,7,7,[302,69],[332,80]);
  line(milk,6,3,[318,56],[329,34],[336,52]);
  // The loaded brush deposits gold into the seam. Its cuff clears the rim.
  line(gold,6,5,[204,69],[261,128]);
  line(clay,7,2,[215,84],[257,128]);
  line(metal,8,8,[211,78],[219,85]);
  shape(milk,9,[213,76],[208,83],[199,76],[196,65]);
  shape(gold,10,[196,65],[203,69],[199,76]);
  disk(gold,195,60,11,2.6,6);
  shape(teal,6,[245,94],[306,49],[297,19],[279,18],[237,72]);
  line(milk,7,9,[238,72],[251,89]);
  shape(skin,9,[244,81],[251,92],[235,104],[221,99],[230,84]);
  for(const i of [0,1,2])line(skin,10,5,[225+i*4,97-i*4],[215+i*4,94-i*5]);
}

function court(){
  const p=paint("rescue",-14.17,.523,1.10,true);
  p.field(388,150);
  sorter(p);
  artisan(p);
  vessel(p,184,16,1.12);
  for(const [x,y,u,v] of [[117,88,141,78],[141,111,154,92],[173,117,174,97]])
    p.line(vein,4,4,[x,y],[u,v]);
  p.disk(leaf,155,126,5,5,4);
  p.disk(vein,188,114,5,4,4);
  return p.finish();
}

export function kilnmark(){
  return [lane(),samples(),court()];
}
