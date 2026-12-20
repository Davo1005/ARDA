import {mesh} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

const night="spNight",ink="spInk",dusk="spDusk",blue="spBlue",sky="spSky",ice="spIce",snow="spSnow";
const red="spRed",rust="spRust",gold="spGold",sun="spSun",skin="spWool",pine="spPine";
const tau=2*Math.PI;

// The two enamel pieces use centimetres across the boards and shallow
// layers of paint. Both read left to right from the repair aisle.
function paint(m,x,y,z,side){
  const p=panel(m,([u,v,d])=>[x+side*d*.00023,y+v*.01,z+side*u*.01],-1);
  const shape=(colour,d,pts)=>p.patch(colour,pts.map(([u,v])=>[u,v,d]));
  const rect=(c,d,u,v,w,h)=>p.rect(c,u,v,d,w,h);
  const disk=(c,d,u,v,r,n=12)=>p.disk(c,u,v,d,r,n);
  const line=(c,d,a,b,e,f,w)=>p.brace(c,a,b,e,f,w,d);
  return {shape,rect,disk,line};
}

function service(p,u,v,r,d){
  p.disk(ink,d,u,v,r,16);
  p.disk(blue,d+1,u,v,r*.84,16);
  p.rect(snow,d+2,u,v,r*1.24,r*.39);
  p.rect(snow,d+3,u,v,r*.39,r*1.24);
}

// Six salvaged lengths make twelve spokes. The brass sleeves at the rim
// repeat the tapered stock pulled from the press on the opposite panel.
function wheel(p,x,y,r,d,bright){
  const {disk,line}=p;
  disk(night,d,x,y,r,28);
  disk(bright?gold:ice,d+1,x,y,.92*r,28);
  disk(dusk,d+2,x,y,.81*r,28);
  for(let i=0;i<6;i++){
    const a=i*tau/12,dx=Math.cos(a)*r,dy=Math.sin(a)*r;
    line(bright?sun:sky,d+3,x-dx*.84,y-dy*.84,x+dx*.84,y+dy*.84,.065*r);
    if(bright)for(const s of [-1,1]){
      line(gold,d+4,x+s*dx*.64,y+s*dy*.64,x+s*dx*.8,y+s*dy*.8,.12*r);
    }
  }
  if(bright)service(p,x,y,.39*r,d+5);
  else disk(ice,d+4,x,y,r*.18,10);
}

function winter(p){
  const {shape,rect,disk,line}=p;
  rect(ink,0,230,80,460,160);
  rect(gold,1,230,80,455,155);
  rect(dusk,2,230,80,452,152);
  rect(blue,3,230,82,441,139);
  // The warm sun is picked up again by the front wheel and the bench.
  disk(gold,4,389,106,39,32);
  disk(sun,5,389,106,34,32);
  for(let i=0;i<4;i++)rect(blue,6,389,82+i*6,79,2);
  for(const [a,b,c] of [[121,218,119],[196,248,84],[245,300,114],[313,364,93],[374,419,107]]){
    const l=a===121?10:a-53,r=Math.min(450,b+65);
    shape(dusk,7,[[l,16],[b,c],[r,16]]);
    shape(ice,8,[[b-(b-l)*.25,c-(c-16)*.25],[b,c],[b+2,c-11]]);
    shape(ice,8,[[b+2,c-11],[b,c],[b+(r-b)*.22,c-(c-16)*.22]]);
  }
  for(const x of [143,183,209,239,255,279,411,430]){
    const h=48+x%43;
    shape(pine,9,[[x-13,17],[x,h],[x+13,17]]);
    shape(ice,10,[[x-5,h-17],[x,h],[x+1,h-13]]);
    shape(ice,10,[[x+1,h-13],[x,h],[x+6,h-21]]);
  }
  rect(ice,11,230,20,441,21);
  shape(snow,11.5,[[11,20],[103,32],[273,24],[273,10],[11,10]]);
  shape(snow,11.5,[[273,24],[449,27],[449,10],[273,10]]);
  for(const [u,v] of [[139,137],[169,114],[261,139],[293,130],[420,65],[435,130],[275,91]]){
    shape(snow,10,[[u,v+5],[u+1.5,v],[u,v-5],[u-1.5,v]]);
    shape(snow,11,[[u+4,v],[u,v+1],[u-4,v],[u,v-1]]);
  }
  for(const u of [6,454])for(const v of [6,154]){
    disk(ink,4,u,v,3,8);disk(sun,5,u,v,1.8,6);
  }
}

function salvage(p){
  const {shape,rect,disk,line}=p;
  rect(night,12,63,25,100,17);
  rect(ink,13,65,69,89,87);
  rect(rust,14,65,69,73,80);
  for(let i=0;i<5;i++)rect(ink,15,37+14*i,66,7,70);
  // Battered jaws and the relay's red optic.
  rect(night,16,62,66,102,21);
  rect(ice,17,62,71,96,6);
  for(let i=0;i<8;i++)line(red,18,19+i*11,58,25+i*11,65,4);
  for(const x of [37,87])rect(ice,15,x,104,9,51);
  shape(night,16,[[17,136],[102,141],[111,123],[106,95],[16,95]]);
  rect(red,17,62,119,85,23);
  shape(ink,18,[[19,118],[48,136],[75,136],[103,118],[75,101],[48,101]]);
  disk(snow,19,62,118,17,20);
  disk(night,20,62,118,14,18);
  disk(red,21,62,118,9.5,16);
  disk(sun,22,59,122,3);
  for(const i of [-1,0,1]){
    line(gold,19,38,40+i*6,94,40+i*6,3);
    rect(sun,20,95,40+i*6,6,4);
  }
  // A mitten and spanner lift a fourth rod clear of the die.
  line(ink,20,91,70,177,103,8);
  line(gold,21,91,70,177,103,4);
  disk(sun,22,91,70,4);
  disk(sun,22,177,103,4);
  line(night,23,140,28,114,79,13);
  line(ice,24,140,28,114,79,8);
  for(const s of [-1,1]){
    line(ice,25,117,72,114+s*10,78,6);
    line(ice,26,114+s*10,78,108+s*10,89,6);
  }
  shape(ink,27,[[200,17],[157,14],[123,42],[137,64],[195,51]]);
  shape(sky,28,[[193,21],[158,20],[130,44],[138,59],[191,48]]);
  line(snow,29,148,28,159,55,8);
  shape(night,30,[[113,57],[125,68],[139,65],[143,57],[128,37],[117,41]]);
  line(blue,31,121,47,134,59,6);
  line(blue,32,127,42,139,54,5);
  service(p,174,36,12,32);
  for(const i of [-1,0,1]){
    line(gold,14,193,88+i*13,256,88+i*13,3.8);
    rect(sun,15,194,88+i*13,7,6);
    for(const side of [-1,1])line(sun,16,251,88+i*13+side*5,258,88+i*13,3);
  }
}

function courier(p){
  const {shape,rect,disk,line}=p;
  const stroke=(c,k,u,v,x,y,w)=>{
    line(ink,k,u,v,x,y,w+4);
    line(c,k+1,u,v,x,y,w);
  };
  // The real bicycle carries the same red frame and ivory hand pump.
  rect(sky,13,340,20,181,3);
  wheel(p,290,54,34,14,false);
  wheel(p,387,54,36,14,true);
  line(ink,18,330,99,356,70,17);
  line(ink,19,356,70,346,45,14);
  rect(night,20,352,43,23,7);
  for(const [u,v,x,y] of [[290,54,325,93],[290,54,341,52],[325,93,341,52],
    [341,52,373,94],[325,93,373,94],[373,94,383,67]]){
    stroke(red,21,u,v,x,y,5);
  }
  line(snow,23,333,87,340,66,3);
  line(ink,23,319,94,344,94,7);
  stroke(ice,23,373,93,370,106,3);
  line(night,25,368,106,385,106,4);
  disk(ink,26,341,52,10);
  disk(snow,27,341,52,6);
  line(ink,28,341,52,353,60,3);
  service(p,387,54,14,29);
  // A high rack keeps the insulated medical case above the rear rim.
  line(ink,22,263,92,313,92,5);
  rect(night,23,286,110,43,33);
  rect(red,24,286,110,38,29);
  rect(gold,25,286,119,38,3);
  service(p,286,109,13,26);
  // Upstroke on the near pedal, a turned boot and a reflective cuff.
  stroke(dusk,27,323,99,358,84,16);
  stroke(dusk,29,358,84,339,68,14);
  disk(dusk,30,358,84,8);
  line(ice,31,339,78,350,68,5);
  shape(night,32,[[332,61],[335,71],[346,68],[362,60],[361,56],[336,56]]);
  line(snow,33,335,56,361,56,2);
  // Bent winter coat and the far sleeve on the raised handlebar.
  shape(ink,32,[[307,95],[319,122],[337,136],[354,132],[352,112],[339,94]]);
  shape(sky,33,[[312,99],[324,123],[340,133],[351,128],[347,111],[334,99]]);
  line(blue,34,315,103,341,103,6);
  line(snow,35,323,121,335,127,4);
  stroke(blue,36,341,121,358,105,12);
  stroke(sky,38,358,105,376,107,10);
  line(snow,40,369,100,367,113,4);
  disk(ink,41,378,107,7,10);
  line(gold,42,381,106,374,106,2);
  // Wool cap, earflap and a scarf streaming behind the courier.
  shape(red,36,[[346,123],[308,132],[285,142],[315,143],[345,134]]);
  line(snow,37,305,134,307,143,4);
  shape(skin,38,[[342,131],[342,144],[361,146],[364,133],[359,126],[351,126]]);
  shape(skin,39,[[361,137],[369,132],[360,132]]);
  rect(night,40,358,136,4,2.5);
  line(rust,41,354,130,361,131,2);
  line("spCopper",42,349,132,353,133,2.5);
  shape(ink,41,[[338,132],[337,144],[348,152],[359,150],[365,142],[345,133]]);
  line(red,42,336,136,364,144,6);
  line(snow,43,342,125,359,122,6);
  line(red,44,339,129,357,125,5);
}

function bench(m){
  const p=paint(m,24.879,1.95,13.98,-1);
  p.rect(ink,0,135,14,268,24);
  for(const s of [-1,1]){
    p.rect(gold,1,135,14+s*10,264,1.1);
    for(let i=0;i<4;i++){
      const x=135+s*(32+i*27);
      p.line(sun,2,x-9,10,x+8,18,2);
      p.disk(gold,3,x+8,18,2.2,8);
    }
  }
  wheel(p,135,14,10,2,true);
}

export function goldspoke(){
  const m=mesh("goldspoke-repair");
  m.decoration=true;
  const p=paint(m,19.352,.39,7.92,1);
  winter(p);
  salvage(p);
  courier(p);
  bench(m);
  return m;
}
