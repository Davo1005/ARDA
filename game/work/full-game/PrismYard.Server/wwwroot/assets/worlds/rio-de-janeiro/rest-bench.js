import {box,mesh,strut} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

const ink="flRubber", blue="beatOcean", teal="beatTeal", mint="tapeWire", frost="dbTooth";
const pale="beatIvory", rust="tapeTrack", copper="beatBrass", sun="beatAmber", red="dbCrank";

// The guide is chalked on the existing green board. Local dimensions are in
// millimetres, measured from the middle of the bench as seen from the aisle.
function sketch(m,at){
  const {disk,brace,rect,patch}=panel(m,([x,y,d])=>at(x,y,-426+d*.13),1);
  const line=(c,d,w,...pts)=>{
    for(let i=1;i<pts.length;i++)brace(c,...pts[i-1],...pts[i],w,d);
  };
  // Cutaway of the rosette with four strings suspended over the pole pieces.
  const x=-465;
  disk(mint,x,1430,0,215,28);
  disk(blue,x,1430,1,204,28);
  disk(copper,x,1430,2,179,28);
  disk(ink,x,1430,3,165,28);
  for(const y of [1183,1691]){
    rect(pale,x,y,4,256,26);
    for(const s of [-1,1])disk(s>0?sun:frost,x+s*140,y,4,17,7);
  }
  rect(pale,x,1433,5,390,129);
  rect(rust,x,1433,6,370,108);
  for(let i=0;i<6;i++)rect(i%2?copper:red,x,1390+17*i,7,365,10);
  rect(ink,x,1433,8,288,74);
  for(const u of [-105,-35,35,105]){
    disk(sun,x+u,1433,9,27);
    disk(red,x+u,1433,10,15);
    rect(pale,x+u,1437,11,9,500);
    disk(ink,x+u,1183,12,9,6);
  }
  for(const s of [-1,1]){
    const u=x+s*156;
    line(frost,8,9,[u,1581],[u+s*45,1626]);
    line(frost,8,9,[u,1281],[u+s*45,1236]);
  }
  // Twin leads bend around the try square. The red eye loses its four pulses.
  for(const d of [0,1]){
    const u=d*26,y=1630+u;
    line(d?copper:frost,13,13,[-266,1418+u],[-177-u,1418+u],[-177-u,y],[-136,y],
      [-107,y+34],[-65,y+34],[-19,y],[121,y],[173+u,1583+u],[232+u,1583+u],[232+u,1543]);
    disk(d?copper:frost,-267,1418+u,14,12);
  }
  for(const u of [232,258])disk(pale,u,1545,14,10,8);
  line(sun,16,20,[64,1692],[120,1643],[64,1594]);
  patch(mint,[[-136,1751,1],[-96,1786,1],[-50,1751,1],[-96,1716,1]]);
  disk(ink,-96,1751,2,24);
  disk(red,-96,1751,3,14);
  for(let i=0;i<4;i++)rect(frost,-16+i*35,1751,1,17,61);
  line(red,4,16,[-124,1707],[120,1797]);
  // Hand-drawn field receiver with the five uneven marks of the relay call.
  rect(copper,433,1416,0,453,261);
  rect(blue,433,1416,1,431,238);
  rect(teal,433,1416,2,402,214);
  rect(pale,433,1483,3,387,42);
  rect(red,494,1484,4,15,60);
  for(let i=0;i<9;i++)rect(i%3?blue:rust,265+i*41,1471,4,7,i%3?14:27);
  for(let i=0;i<2;i++){
    const u=563+i*42;
    disk(ink,u,1380,4,22);
    disk(pale,u,1380,5,16);
    line(rust,6,7,[u,1380],[u+(i?8:-10),1393]);
  }
  rect(blue,386,1379,3,278,131);
  [.43,.81,.59,1,.47].forEach((n,i)=>{
    rect(sun,280+i*53,1379,4,29,n*112);
    rect(pale,280+i*53,1379+56*n,5,29,11);
  });
  line(pale,5,14,[308,1542],[417,1760]);
  disk(sun,417,1760,6,16);
  for(const u of [0,42,84])line(mint,3,12,[452+u,1728],[467+u,1737],[475+u,1761],[470+u,1783],[455+u,1797]);
  disk(sun,605,1630,6,36,14);
  rect(sun,633,1687,7,16,127);
  patch(sun,[[625,1736,7],[625,1766,7],[697,1711,7],[691,1682,7]]);
  line(frost,3,8,[325,1245],[518,1245]);
  line(frost,4,8,[492,1224],[520,1245],[492,1266]);
}

// Two physical workpieces rest on the top boards, either side of the hand
// plane. Their cable stays behind the tool and in front of the hanging square.
function workpieces(m,at){
  const block=(c,x,y,d,w,h,l)=>box(m,c,...at(x,y,d),w/1000,h/1000,l/1000);
  const rod=(c,a,b,w)=>strut(m,c,at(...a),at(...b),w/1000);
  const {rect,disk,brace}=panel(m,q=>at(...q),1);
  const x=-415;
  block(ink,x,926,176,291,22,134);
  block(pale,x,945,176,228,16,101);
  block(rust,x,988,176,198,70,82);
  for(let i=0;i<6;i++)rect(i%2?copper:red,x,958+i*11,218,198,7);
  block(pale,x,1030,176,228,14,101);
  for(let i=0;i<4;i++){
    const u=x+(i-1.5)*48;
    block(ink,u,1047,176,22,20,24);
    block(copper,u,1061,176,22,8,24);
  }
  for(const s of [-1,1]){
    const y=925+(s+1)*6;
    const path=[[-319,978+s*14,186],[-270,960+s*14,154],[-226,y,85+s*17],
      [92,y,39+s*17],[180,y,57+s*17],[241,980+s*12,120]];
    for(let i=1;i<path.length;i++)rod(s>0?mint:red,path[i-1],path[i],9);
  }
  const u=399;
  block(ink,u,928,140,291,26,123);
  block(rust,u,1017,140,326,166,145);
  block(copper,u,1017,214,312,148,8);
  rect(blue,u,1017,219,297,134);
  rect(teal,358,1017,220,195,119);
  for(let i=0;i<5;i++)rect(ink,358,975+i*20,221,176,9);
  rect(pale,503,1057,221,71,32);
  rect(red,491,1057,222,5,29);
  disk(copper,503,996,221,29,12);
  disk(ink,503,996,222,23,12);
  brace(pale,503,996,510,1014,5,223);
  rod(pale,[271,1097,93],[190,1193,93],8);
  block(copper,190,1193,93,13,13,13);
}

export function restBench(bench){
  const m=mesh("resonance-rest-bench");
  m.decoration=true;
  const at=(u,y,z)=>[bench.x-u/1000,y/1000,bench.z+z/1000];
  sketch(m,at);
  workpieces(m,at);
  return m;
}
