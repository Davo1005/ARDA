import {mesh} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

const ink="flRubber",night="postShadow",bay="postBlue",moon="mailStub",cream="postIvory";
const red="wagasaFlame",flame="postReject",berry="wagasaRim",gold="postGold",bronze="postWax";
const indigo="wagasaPatch",blue="wagasaPatchLight",steel="wagasaScreenEdge",sky="mailOptic";
const skin="wagasaBamboo",shade="postLeather",beam="mailTooth";

// Horizontal coordinates run left to right on the south face of the kitchen.
// Paint a continuous rainy skyline, leaving the wall above and below exposed.
function skyline({rect,disk,shape,line}){
  shape(night,0,[-280,-9],[280,-9],[298,8],[298,98],[281,114],[-281,114],[-298,98],[-298,8]);
  for(const y of [-4,109])rect(steel,0,y,1,556,1.6);
  for(const s of [-1,1]){
    for(const [i,[x,h]] of [[97,34],[124,43],[151,24],[177,43],[197,25],[219,31],[246,38],[271,27]].entries()){
      const w=i%2?19:24;
      rect(i%2?indigo:steel,s*x,h/2+1,1,w,h);
      line(ink,2,5,[s*(x-w*.65),h],[s*x,h+7],[s*(x+w*.65),h]);
      for(const k of [-1,1])rect(i%3?gold:moon,s*x+k*4,h-8,3,3.6,7);
    }
    for(let i=0;i<9;i++){
      const x=s*(93+i*21),h=97-(i%3)*5;
      line(blue,2,1.7,[x,h],[x-7,h-16]);
    }
    disk(gold,s*280,95,2,4,4);
    line(steel,2,2,[s*94,4],[s*275,4]);
  }
}

// West of the courier, the print houses pass sealed letters over the roofs.
// Each bird folds one light and one shaded wing around a red-paper breast.
function paperBird({shape},x,y,s){
  const fold=(c,d,...pts)=>shape(c,d,...pts.map(([u,v])=>[x+s*u,y+s*v]));
  fold("soba-glaze",10,[-9,-2],[-4,20],[5,2]);
  fold(night,11,[-9,-4],[-23,20],[5,2]);
  fold(cream,12,[-9,-3],[-21,18],[3,2]);
  fold(moon,13,[-8,1],[-25,-9],[1,-5]);
  fold(flame,14,[-9,-3],[3,2],[10,1],[1,-7]);
  fold(cream,15,[1,-5],[10,11],[14,10],[9,0]);
  fold(s>1?berry:gold,16,[12,11],[21,6],[12,7]);
}

function printRoofs(p){
  const {shape,line,rect,disk}=p;
  disk(bronze,-268,72,4,23,18);
  disk(gold,-268,72,5,20,18);
  // A sagging strand of paper lamps joins the two attic workshops.
  line(bronze,6,1.8,[-271,42],[-238,23],[-196,15],[-146,19],[-107,46]);
  for(const [x,y] of [[-246,27],[-223,20],[-198,16],[-171,17],[-148,20],[-133,28]]){
    rect(red,x,y-5,7,9,12);
    rect(gold,x,y-5,8,5,9);
    rect(ink,x,y+1,9,8,2);
  }
  for(const x of [-271,-106]){
    rect(berry,x,23,8,25,42);
    shape(red,9,[x-20,40],[x,53],[x+20,40]);
    line(gold,10,2.4,[x-19,40],[x,52],[x+19,40]);
    rect(ink,x,25,10,20,22);
    for(const k of [-1,1]){
      rect(gold,x+k*4.4,26,11,6.5,15);
      rect(cream,x+k*4.4,31,12,6.5,5);
    }
    rect(bronze,x,12,12,29,4);
  }
  paperBird(p,-268,70,1.06);
  paperBird(p,-111,89,.73);
  paperBird(p,-218,94,.57);
}

// At the east gate the machine reads open mail. Its inspection cone stops at
// the red sorting tray. Repeat its toothed eye at a smaller scale over the roofs.
function scanRoofs({shape,line,rect,disk}){
  for(const x of [108,269]){
    shape(bay,5,[x-17,2],[x-17,36],[x-9,45],[x+9,45],[x+17,36],[x+17,2]);
    for(const side of [-1,1]){
      rect(steel,x+side*14,25,6,4,37);
      rect(sky,x+side*14,39,7,4,9);
    }
    shape("soba-glaze",8,[x-13,16],[x-3,66],[x+3,66],[x+13,16]);
    line(sky,9,1.6,[x-12,17],[x-3,66],[x+3,66],[x+12,17]);
    rect(ink,x,18,10,27,16);
    rect(moon,x,21,11,20,10);
    line(shade,12,2,[x-10,26],[x,19],[x+10,26]);
    rect(beam,x,14,13,27,5);
    for(const y of [32,39])rect(sky,x,y,10,10,1.6);
    const y=x===108?80:70;
    for(const side of [-1,1]){
      line(steel,9,5,[x+side*9,y+3],[x+side*14,y+13],[x+side*20,y+13]);
      rect(beam,x+side*17,y+16,10,13,3);
    }
    disk(steel,x,y,10,16,8);
    disk(ink,x,y,11,13,8);
    shape(sky,12,[x-12,y],[x,y+7],[x+12,y],[x,y-7]);
    disk(bay,x,y,13,7,12);
    disk(ink,x,y,14,4.8,10);
    disk(sky,x-2,y+2,15,2.9,6);
  }
  for(const x of [150,180,210]){
    rect(ink,x,12,5,24,21);
    rect(steel,x,23,6,26,4);
    for(const offset of [-7,0,7])rect(beam,x+offset,15,7,3,8);
  }
}

function wings({disk,line,shape},x,y,s){
  for(const k of [-1,1])for(let i=0;i<3;i++){
    const u=k*(2.72-.36*i),v=.90-i*.46;
    shape(moon,4,[x+u*s,y+v*s],[x+(u-k*.30)*s,y+(v-.34)*s],
      [x+k*s,y+(v-.73)*s],[x+.81*k*s,y+(v-.35)*s]);
  }
  disk(ink,x,y,5,1.12*s,14);
  disk(bronze,x,y,6,1.03*s,14);
  disk(gold,x,y,7,.84*s,14);
  for(const k of [-1,1])line(shade,8,.225*s,[x,y-.26*s],[x+k*.56*s,y+.26*s]);
}

function envelope({shape,rect},x,y,w){
  rect(ink,x,y-.8,15,w+1.6,w*.62+1.6);
  rect("postFlap",x,y,16,w,w*.62);
  shape(moon,17,[x-w*.5,y-w*.31],[x,y+.1*w],[x+w*.5,y-w*.31]);
  shape(shade,17,[x-w*.5,y+w*.31],[x+w*.5,y+w*.31],[x,y-.122*w]);
  shape(cream,18,[x-.49*w,y+.31*w],[x+w*.49,y+.31*w],[x,y-.055*w]);
  // Repeat the winged sign on the courier's letter. The flattened wax
  // leaves the folds exposed and the broad shoulders keep the V legible
  // from the gate, where each half can span as little as two pixels.
  const oval=(mat,d,rx,ry,cy)=>shape(mat,d,...Array.from({length:14},(_,i)=>[
    x+w*rx*Math.cos(i*Math.PI/7),cy+w*ry*Math.sin(i*Math.PI/7)]));
  oval(bronze,19,.327,.241,y-.022*w);
  oval(gold,20,.305,.219,y);
  for(const k of [-1,1])shape(night,21,[x,y-.084*w],
    [x+k*.188*w,y+.135*w],[x+k*.26*w,y+.092*w],
    [x+k*.26*w,y+.014*w],[x+k*.034*w,y-.182*w],[x,y-.206*w]);
}

function courier({shape,disk,line,rect}){
  // A running profile with a road coat, knot of hair and scarf streaming west.
  disk("soba-glaze",-35,48,2,37,24);
  for(let i=0;i<3;i++)rect(night,-35,34-i*5,3,72,1.5);
  shape(bay,4,[-78,-2],[-64,13],[-42,32],[-21,33],[-12,18],[-6,-2]);
  shape("soba-glaze",5,[-71,-2],[-45,21],[-30,22],[-25,-2]);
  line(indigo,5,7,[-45,32],[-28,29],[-12,8]);
  shape(shade,4,[-42,40],[-35,57],[-22,47],[-25,32],[-39,25]);
  shape(skin,5,[-40,58],[-27,68],[-12,60],[-10,49],[-14,38],[-19,37],[-36,45]);
  shape(moon,7,[-13,57],[-8,48],[-11,47]);
  shape(skin,6,[-13,53],[-7,47],[-14,46]);
  shape(shade,6,[-33,47],[-19,37],[-24,37],[-31,40]);
  line(ink,7,1.6,[-21,54],[-14,54]);
  line(ink,7,1.45,[-18,51],[-15,51]);
  line(berry,7,1.4,[-12,43],[-16,42]);
  disk(ink,-48,57,5,10,14);
  shape(ink,6,[-46,51],[-37,67],[-20,69],[-24,57]);
  shape(ink,6,[-20,69],[-8,59],[-24,57]);
  shape(ink,7,[-47,56],[-25,59],[-34,39],[-52,34]);
  line(blue,8,1.55,[-48,61],[-42,58],[-29,63]);
  line(gold,8,1.7,[-55,49],[-36,66]);
  disk(red,-54,49,9,3.4);
  disk(skin,-31,48,9,3.8);
  line(bronze,10,1.5,[-32,49],[-30,47]);
  disk(gold,-32,42,10,2.3,4);
  shape(red,9,[-39,31],[-60,45],[-60,35],[-52,29]);
  shape(red,9,[-60,45],[-88,38],[-60,35]);
  shape(flame,10,[-42,29],[-66,33],[-79,23],[-57,25]);
  line(berry,10,9,[-40,35],[-19,28]);
  line(flame,11,6,[-41,37],[-18,30]);
  line(gold,12,1.6,[-18,30],[-41,37]);
  line(gold,11,1.2,[-46,31],[-66,33],[-79,23]);
  // Right hand around the shaft, left hand beneath the letter.
  line(indigo,7,13,[-22,14],[5,10],[16,32]);
  line(moon,8,5,[8,29],[21,24]);
  line(ink,9,5,[20,28],[0,77]);
  line("wagasaCane",10,2.4,[20,28],[0,77]);
  shape(skin,11,[10,32],[13,42],[22,39],[21,33],[16,29]);
  shape(cream,12,[10,32],[13,42],[19,40]);
  line(gold,11,.94,[15,41],[3,69]);
  for(let i=0;i<3;i++)line(shade,12,1.1,[17,40-i*2.4],[22,39-i*2.4]);
  line(bay,9,13,[-51,9],[-21,5]);
  line(moon,12,4,[-26,14],[-25,1]);
  shape(skin,22,[-23,12],[-17,15],[-10,10],[-10,5],[-21,4]);
  line(shade,23,1.2,[-17,9],[-11,8]);
}

function canopy({shape,line,disk}){
  // Vary the ribs and seam colours across the folds. A hand-stitched indigo
  // strip sits just inside the higher cream arc, as on the repaired specimen.
  const crown=[-27,101],edge=[[-89,64],[-70,68],[-50,67],[-27,70],[-4,67],[16,68],[35,64]];
  const upper=[[-81,78],[-64,90],[-44,98],crown,[-10,98],[10,90],[27,78]];
  for(let i=0;i<6;i++){
    const a=edge[i],b=edge[i+1],u=upper[i],v=upper[i+1];
    shape([berry,red,flame,red,flame,red][i],12,a,b,v,u);
    if(i!==2&&i!==3)shape(red,12,crown,v,u);
    line(berry,13,1,[...a],crown);
    line(gold,13,1.2,a,b);
    line(cream,14,2.2,[a[0]+1,a[1]+4],[b[0]-1,b[1]+4]);
  }
  line(ink,10,3,[-27,101],[-27,105]);
  disk(gold,-27,102,14,2.9);
  shape(indigo,15,[-65,86],[-43,95],[-36,77],[-54,74]);
  shape("soba-glaze",16,[-56,88],[-43,95],[-36,77],[-45,77]);
  const hem=[[-65,86],[-43,95],[-36,77],[-54,74]];
  for(let i=0;i<4;i++){
    const [x,y]=hem[i],[u,v]=hem[(i+1)%4];
    for(let j=0;j<4;j++){
      const t=(j+.18)/4;
      line(cream,17,1.45,[x+t*(u-x),y+t*(v-y)],[x+(t+.14)*(u-x),y+(t+.14)*(v-y)]);
    }
  }
}

function sorter({shape,disk,line,rect}){
  // Jaw teeth and the same bare cyan lens that face the return slot.
  shape(indigo,3,[41,3],[52,29],[72,43],[89,26],[89,3]);
  line(steel,4,6,[55,15],[71,29],[79,54]);
  shape(steel,4,[33,56],[46,78],[79,78],[92,56],[79,36],[46,36]);
  shape(ink,5,[36,56],[46,73],[79,73],[89,56],[77,41],[48,41]);
  shape(sky,6,[38,57],[54,66],[71,66],[87,57],[70,48],[53,48]);
  disk(bay,62,57,7,11,14);
  disk(ink,62,57,8,8,14);
  disk(sky,59,61,9,3.5,8);
  for(let i=0;i<5;i++){
    rect(beam,48+i*7,36,6,4,7);
    rect(steel,48+i*7,80,5,3,4);
  }
  for(const s of [-1,1])line(beam,7,3,[65+s*6,22],[65-s*6,10]);
  // The interrupted red sweep lands on the repaired paper.
  line(beam,9,2,[40,57],[26,66]);
  line(sky,9,1.6,[38,55],[27,61]);
  for(const [x,y,u,v] of [[22,74,33,85],[32,69,42,74],[21,79,22,87]])
    line(gold,13,2.8,[x,y],[u,v]);
}

export function shelter(){
  const m=mesh("goldfold-shelter");
  m.decoration=true;
  const p=panel(m,q=>q,-1);
  const shape=(c,d,...pts)=>p.patch(c,pts.map(([x,y])=>[x,y,d]));
  const line=(c,d,w,...pts)=>{
    for(let i=1;i<pts.length;i++)p.brace(c,...pts[i-1],...pts[i],w,d);
  };
  const kit={...p,shape,line};
  skyline(kit);
  printRoofs(kit);
  scanRoofs(kit);
  wings(kit,-180,66,27);
  wings(kit,180,66,27);
  sorter(kit);
  courier(kit);
  envelope(kit,-3,20,34);
  canopy(kit);
  m.vertices=m.vertices.map(([x,y,d])=>[48.75+x*.01,.81+y*.009,-9.95-.00048-d*.00008]);
  return [m];
}
