import {box} from "../../depot/geometry.js";
import {nightFerry} from "./nightferry.js";
import {panel} from "../../depot/panel.js";

const ink="bfNight",sky="bfBlue",ridge="bfSlate",ice="bfIce",teal="bfWater";
const light="bfSalt",gold="bfSun",rust="bfClay",flame="bfFlare",shadow="bfWine";

// Keep the steel post and its four long edges. Recess the illustration
// into a single face. The coordinates on each print are in millimetres.
function enamel(m,points,width,height,project){
  const rim=panel(m,p=>p,-1);
  const outer=points.map(([u,v])=>[u*width/2,v*height/2,0]);
  const inner=points.map(([u,v])=>[u*(width/2-12),v*(height/2-12),-6]);
  const start=m.vertices.length;
  for(let i=0;i<4;i++){
    const j=(i+1)%4;
    rim.patch(i%2?"lgLatch":"lgRed",[outer[i],outer[j],inner[j],inner[i]]);
  }
  rim.patch(ink,inner);
  const p=panel(m,([u,v,h])=>[u,v,-6+.55*h],-1);
  return {p,seal(){
    for(let i=start;i<m.vertices.length;i++)m.vertices[i]=project(...m.vertices[i]);
  }};
}

function lantern(p,x,y,s){
  const patch=(mat,h,...points)=>p.patch(mat,points.map(([u,v])=>[x+s*u,y+s*v,h]));
  patch(shadow,4,[-64,53],[64,53],[51,-72],[-51,-72]);
  patch(flame,5,[-50,44],[50,44],[36,-56],[-36,-56]);
  patch(gold,6,[-36,37],[35,37],[20,-43],[-20,-43]);
  patch(light,7,[-20,-15],[4,30],[18,-12],[6,-32],[-12,-32]);
  patch(gold,6,[-74,51],[0,94],[74,51]);
  patch(rust,7,[-74,51],[0,94],[-13,51]);
  p.rect(light,x,y+48*s,8,148*s,8*s);
  p.rect(gold,x,y-69*s,8,122*s,11*s);
  p.disk("lgLatch",x,y+99*s,7,10*s,8);
}

// A lantern keeper leads the thread out of the machine's field of view.
function keeper(p){
  const patch=(mat,h,points)=>p.patch(mat,points.map(([u,v])=>[u,v,h]));
  p.rect(sky,0,98,1,508,685);
  p.disk(gold,-76,194,2,142,28);
  for(const [x,y,r] of [[163,368,11],[108,271,6],[202,216,8],[-205,367,6],[-222,282,9]]){
    for(const k of [-1,1])patch(ice,2,[[x-r,y],[x,y+k*2*r],[x+r,y]]);
  }
  // Cold search beams end at the snow line.
  patch(ridge,2,[[128,339],[148,339],[225,30],[-4,30]]);
  for(const k of [-1,1]){
    p.brace(ice,60,337,131,337+37*k,9,3);
    p.brace(ice,131,337+37*k,202,337,9,3);
  }
  p.disk(ink,131,337,4,27,12);
  p.rect(ice,131,337,5,11,34);
  for(const [x,h,w] of [[-153,133,101],[55,214,143],[177,105,77]]){
    const y=-83;
    patch(teal,3,[[x-w,y],[x,h],[x+w,y]]);
    patch(ink,4,[[x,h],[x+w,y],[x-22,y]]);
    patch(ice,5,[[x-w*.36,h-(h-y)*.36],[x,h],[x+w*.36,h-(h-y)*.36],[x,h-(h-y)*.24]]);
  }
  patch(ink,4,[[-254,-194],[-254,-29],[254,-135],[254,-266]]);
  // The keeper's coat, hood, folded scarf and the lantern pole.
  patch(rust,5,[[-208,-214],[-133,10],[-58,19],[3,-196]]);
  patch(shadow,6,[[-208,-214],[-133,10],[-107,-165]]);
  patch(flame,7,[[-160,42],[-126,107],[-70,75],[-60,0],[-132,-26]]);
  patch(ink,8,[[-105,42],[-69,67],[-57,4],[-96,1]]);
  p.rect(light,-72,34,9,10,11);
  patch(gold,9,[[-201,-5],[-137,2],[-85,-9],[-128,-22]]);
  p.brace("lgLatch",-14,-195,61,89,15,7);
  p.brace(gold,61,89,160,89,12,7);
  p.rect(gold,142,56,7,8,64);
  p.brace(flame,-84,-46,32,-83,42,8);
  p.disk(gold,30,-81,9,19,8);
  lantern(p,142,-62,.87);
  // A coloured thread stitches the safe route back into the ledger.
  const line=[[-235,-294],[-109,-237],[53,-304],[197,-210],[237,-236]];
  for(let i=1;i<line.length;i++)p.brace(gold,...line[i-1],...line[i],15,6);
  for(const [x,y] of line.slice(1,-1)){
    p.disk(rust,x,y,7,23,8);
    p.disk(light,x,y,8,11,8);
  }
  for(let i=0;i<3;i++)p.rect(ice,0,-369-23*i,5,265-71*i,8);
}

function trail(p,side){
  for(const k of [-1,1]){
    p.rect("lgLatch",k*116,0,1,6,1272);
    for(const y of [-535,-196,241,530])p.disk(gold,k*116,y,2,11,8);
  }
  const thread=[[-81,498],[70,401],[-57,297],[0,220]];
  for(let i=1;i<thread.length;i++){
    p.brace(gold,...thread[i-1],...thread[i],18,3);
    p.disk(flame,...thread[i],4,20,8);
    p.disk(light,...thread[i],5,10,8);
  }
  lantern(p,0,64,1.54);
  for(const y of [-153,-251,-349]){
    for(const k of [-1,1])p.brace(ice,-side*61,y,side*49,y+53*k,22,4);
  }
  for(const k of [-1,1])p.brace(rust,-82,-481,82,-481+53*k,12,4);
}

export function threadwell(m,b){
  const corners=[[-1,-1],[-1,1],[1,1],[1,-1]];
  // Use the same post, handle and scales as the plain archive drawer.
  box(m,"flSteel",.466,.501,0,.063,.75,.981);
  m.faces.splice(-6,2);
  for(const side of [-1,1]){
    const print=enamel(m,corners,.063*b.w*1000,.75*b.h*1000,
      (u,v,d)=>[.466-side*u/(b.w*1000),.501+v/(b.h*1000),side*(.4905+d/(b.d*1000))]);
    trail(print.p,side);
    print.seal();
  }
  box(m,"flRubber",.484,.538,0,.032,.531,.76);
  m.faces.splice(-3,1);
  const end=enamel(m,corners,.76*b.d*1000,.531*b.h*1000,
    (u,v,d)=>[.5+d/(b.w*1000),.538+v/(b.h*1000),u/(b.d*1000)]);
  keeper(end.p);
  end.seal();
  nightFerry(m,b);
}
