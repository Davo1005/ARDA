import {mesh} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

const black="swPitch",night="swEnamel",sea="chartProof-ink",teal="rimeTray";
const red="rimeSeal",alarm="rimeLatch",sun="swSun",gold="rimeBrass",ice="rimeGate";
const frost="rimeInsulation",milk="iwIce",tan="chartProof-relief",clay="swClay";
const pine="swPine",tip="swTip",sprout="swStem",nut="swSeed";

// Hand-printed layers measured in centimetres from the left of each wall.
function block(id,origin,bank){
  const m=mesh("inkferry-"+id);
  m.decoration=true;
  const p=panel(m,q=>q,-1);
  const shape=(c,d,...pts)=>p.patch(c,pts.map(([u,v])=>[u,v,d]));
  const line=(c,d,w,...pts)=>{
    for(let i=1;i<pts.length;i++)p.brace(c,...pts[i-1],...pts[i],w,d);
  };
  function finish(){
    const [x,y,z]=origin;
    m.vertices=m.vertices.map(([u,v,d])=>{
      const lift=.00048+d*.000135;
      return bank?[x-lift,y+v*.01,z-u*.01]:[x-u*.01,y+v*.01,z+lift];
    });
    return m;
  }
  return {...p,shape,line,finish};
}

function pressman({shape,rect,line,disk}){
  // Mariner's cap and a salt-white beard. Warm ink picks out the windward side.
  disk(teal,51,176,0,40,26);
  for(let j=0;j<3;j++)rect("printRoom-lining",51,157+j*7,1,81,2);
  shape(night,1,[5,92],[10,141],[32,167],[66,158],[86,119],[85,92]);
  shape(red,2,[9,92],[13,137],[32,160],[64,140],[46,92]);
  shape(clay,3,[33,150],[37,167],[64,180],[63,143],[49,137]);
  shape(gold,4,[38,191],[70,188],[73,160],[65,150],[47,155],[37,168]);
  shape(gold,4,[70,181],[80,167],[68,166]);
  shape(tan,5,[43,182],[59,164],[54,150],[43,160]);
  shape(milk,5,[69,180],[79,167],[74,167]);
  shape(ice,5,[31,185],[47,188],[42,161],[32,151],[25,162]);
  shape(milk,5,[44,176],[55,161],[54,154],[44,161]);
  shape(milk,5,[55,161],[67,146],[54,154]);
  shape(frost,6,[52,163],[72,160],[69,143],[62,138],[55,151]);
  shape(milk,7,[52,162],[63,166],[76,161],[68,158]);
  disk(gold,46,171,7,5.2);
  disk(clay,46,171,8,2.6);
  shape(night,6,[28,181],[23,192],[27,199],[54,207],[71,190],[60,184]);
  line(black,7,8,[28,183],[71,190],[84,189]);
  disk(black,71,190,7,4,8);
  line(sun,8,1.65,[62,192],[81,191]);
  line(teal,8,3,[30,185],[58,189]);
  disk(gold,39,193,9,4,4);
  line(black,7,2.5,[60,178],[69,178]);
  line(black,7,2.8,[62,174],[68,173]);
  line(clay,7,1.9,[55,171],[60,170]);
  line(milk,8,1.7,[58,157],[62,148]);
  shape(alarm,8,[17,157],[58,139],[54,127],[22,139]);
  line(sun,9,3,[21,150],[52,137]);
  // Coat cuff and thumb wrap the wooden handle of a red print roller.
  shape(red,9,[15,131],[38,127],[59,101],[52,92],[23,92]);
  shape(clay,10,[31,93],[68,112],[78,96],[74,92]);
  shape(red,11,[32,99],[65,119],[75,103],[51,94]);
  line(milk,12,6,[64,119],[73,102]);
  line(black,11,3,[68,121],[77,104]);
  line(gold,11,2.8,[25,115],[32,126]);
  line(gold,11,2.8,[31,113],[38,124]);
  line(night,9,7,[75,130],[105,112]);
  line(clay,10,3,[76,131],[93,121]);
  shape(black,11,[67,118],[78,133],[94,127],[92,111],[76,104]);
  shape(gold,13,[68,117],[81,129],[90,124],[90,114],[76,106]);
  line(milk,14,4.8,[77,128],[87,123]);
  for(let i=0;i<3;i++)line(i?tan:gold,14,3.2,[82,124-i*4],[93-i,119-i*4]);
  line(black,12,4,[98,117],[83,125]);
  line(black,10,3,[103,114],[111,114],[113,103]);
  rect(black,113,101,6,32,15);
  rect(alarm,113,101,7,26,14);
  rect(gold,113,104,8,26,2.5);
  disk(night,98,101,8,6,8);
  disk(ice,98,101,9,2.5,6);
}

function closure({shape,line,rect,disk}){
  // The sealed channel spans the space between, and never covers, the drying frames.
  shape(night,1,[231,135],[231,176],[240,185],[265,185],[274,176],[274,135]);
  shape(ice,2,[232,165],[243,175],[262,175],[273,165],[262,155],[243,155]);
  disk(black,253,165,3,10);
  disk(alarm,253,165,4,7);
  disk(milk,255,168,5,2);
  for(const s of [-1,1]){
    rect(red,253+s*9,139,2,12,18);
    line(milk,3,3,[253+s*6,145],[253-s*6,133]);
    rect(clay,253+s*17,123,2,4,31);
    rect(alarm,253+s*17,133,3,4,5);
  }
  // A fresh ochre route dips under the red lock outside the boom.
  line(red,2,2,[221,119],[285,119]);
  line(gold,4,4,[127,97],[152,113],[193,111],[210,121],[227,120],[229,99],
    [254,96],[277,99],[281,119],[305,119],[323,107]);
  for(const [x,y] of [[193,111],[227,120],[229,99],[277,99],[281,119]])disk(gold,x,y,4,2,8);
  for(const [x,y] of [[152,113],[210,121],[254,96],[305,119]]){
    disk(sun,x,y,5,4.2,8);
    disk(night,x,y,6,1.8,6);
  }
}

function crossing(p,x,y,s){
  // The launch carries the two nursery loads under the short angled stack.
  const rect=(c,d,u,v,w,h)=>p.rect(c,x+u*s,y+v*s,d,w*s,h*s);
  const disk=(c,d,u,v,r,n=10)=>p.disk(c,x+u*s,y+v*s,d,r*s,n);
  const shape=(c,d,...pts)=>p.shape(c,d,...pts.map(([u,v])=>[x+u*s,y+v*s]));
  shape(red,5,[-50,9],[-27,5],[31,5],[48,10],[53,15],[-50,15]);
  shape(night,6,[-48,11],[47,11],[54,17],[-53,17]);
  rect(milk,7,-2,15,90,1.4);
  rect(tan,4,13,21,62,9);
  rect(milk,4,25,28,26,9);
  rect(red,5,25,32,32,2);
  for(const u of [17,25,33])rect(sea,5,u,27,5,5);
  shape(black,4,[-7,25],[-10,37],[-2,37],[1,25]);
  rect(alarm,5,-6,33,7,3);
  rect(milk,5,-17,40,12,1.4);
  rect(ice,5,-26,38,7,1.2);
  rect(milk,5,10,30,1.5,10);
  for(let j=0;j<4;j++)disk(night,5,-8+12*j,21,2,7);
  rect(clay,7,-31,18,33,5);
  for(let j=0;j<2;j++){
    const h=21+6*j,w=10-2*j;
    shape(pine,7+j,[-39-w,h],[-39+w,h],[-39,h+13]);
    shape(tip,9+j,[-39-w,h],[-41,h],[-39,h+13]);
  }
  rect(sprout,7,-24,25,2.8,10);
  disk(sun,8,-24,31,7,12);
  disk(nut,9,-24,31,3.5,10);
  rect(ice,7,-9,3,92,2);
  rect(teal,7,26,0,47,2);
  rect(milk,7,-24,0,39,2);
}

function wall(){
  const p=block("printer",[-5.109,0,1.88],true);
  p.shape(sea,0,[85,91],[409,91],[409,126],[121,126],[85,112]);
  p.shape(teal,1,[138,122],[144,113],[165,118],[178,125]);
  p.shape(ice,1,[164,94],[173,103],[203,106],[205,94]);
  p.shape(ice,1,[288,94],[295,112],[303,105],[311,94]);
  pressman(p);
  closure(p);
  crossing(p,358,92,.85);
  return p.finish();
}

function proofs(){
  // On the clipped sheets only, registration, the blocked course, the detour,
  // then the new forest. A single hooked headland aligns the four pulls.
  const p=block("proofs",[-5.209,0,1.88],true);
  for(const [i,x] of [136.5,184.5,320.5,368.5].entries()){
    const patch=(c,...pts)=>p.shape(c,0,...pts.map(([u,v])=>[x+u,v+173]));
    patch(sea,[-16,5],[-12,13],[-1,14],[-2,7],[-9,2]);
    patch(sea,[-2,7],[-1,14],[8,10],[14,4],[7,5]);
    patch(teal,[-7,-12],[3,-6],[4,-11],[0,-16]);
    for(const [u,v] of [[-14,190],[14,187],[11,156]]){
      p.rect(sea,x+u,v,1,4,1.1);p.rect(sea,x+u,v,1,1.1,4);
    }
    if(i===1){
      p.line(red,2,1.9,[x-15,165],[x+15,173]);
      for(const s of [-1,1])p.line(alarm,2,2.8,[x+4*s,174],[x-4*s,166]);
    }else if(i===2){
      p.line(red,2,2.1,[x-15,166],[x-10,170],[x+1,173],[x+11,171],[x+15,179]);
      p.disk(gold,x+11,171,3,3,4);
    }else if(i===3){
      p.shape(teal,2,[x-11,165],[x+13,165],[x+1,181]);
      p.shape(pine,3,[x-8,172],[x+10,172],[x+1,187]);
      p.rect(clay,x+1,163,3,3,7);
    }
  }
  return p.finish();
}

function panorama(){
  // The top of the easels stays below the long gable print.
  const p=block("crossing",[-5.34,1.93,-3.58],false);
  p.shape(night,0,[4,0],[304,0],[309,5],[309,44],[305,48],[4,48],[0,44],[0,4]);
  p.disk(gold,193,25,1,20,20);
  for(const [x,y] of [[22,34],[50,39],[116,29],[228,37]]){
    p.line(milk,3,1.4,[x-5,y],[x,y-3],[x+6,y+1]);
  }
  p.shape(ice,2,[13,9],[31,21],[71,23],[104,15],[86,9]);
  p.shape(ice,2,[36,16],[73,14],[54,4],[33,4]);
  p.shape(teal,3,[17,11],[31,18],[65,19],[87,14],[70,11]);
  for(let i=0;i<5;i++){
    const x=36+i*13,h=[8,11,5,12,7][i];
    p.rect(i%2?red:tan,x,15+h/2,4,10,h);
    p.shape(milk,5,[x-6,15+h],[x,20+h],[x+6,15+h]);
    p.rect(black,x,17,6,3,4);
    p.rect(gold,x-3,17+h/2,6,2.2,2.2);
  }
  p.shape(ice,2,[208,9],[251,14],[290,17],[303,6],[221,5]);
  for(const [x,y] of [[230,21],[247,27],[275,31],[292,25]]){
    p.shape(teal,3,[x-10,12],[x,12+y],[x+10,12]);
    p.shape(pine,4,[x-9,12],[x,12+y],[x-2,12]);
  }
  for(let i=0;i<4;i++)p.rect(ice,60+i*13,4+(i%2)*3,4,8,1.8);
  crossing(p,159,5,1);
  return p.finish();
}

export function printer(){
  return [wall(),proofs(),panorama()];
}
