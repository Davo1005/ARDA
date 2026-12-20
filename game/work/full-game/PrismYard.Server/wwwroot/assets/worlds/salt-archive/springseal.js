import {panel} from "../../depot/panel.js";

const night="bfNight",blue="bfBlue",sea="bfWater",water="bfMint",ice="bfIce";
const sun="bfSun",gold="lgLatch",red="lgRed",clay="bfClay",rust="bfFlare";
const white="bfSalt",fold="bfFold",wine="bfWine";

// A folded survey on the red binding. All motifs use millimetres as seen
// by the reader. The rolled edges stay on the original collision planes.
function pocket(m,width,height,lip,project){
  const start=m.vertices.length;
  const p=panel(m,pt=>pt,-1);
  const outline=(inset,d)=>{
    const x=width/2-inset,y=height/2-inset;
    return [[-x,-y,d],[-x,y,d],[x,y,d],[x,-y,d]];
  };
  const outer=outline(0,0),inner=outline(lip,-7);
  // Each bevel joins the outer and inner loops with outward winding.
  for(let i=0;i<4;i++){
    const j=(i+1)%4;
    p.patch(red,[outer[i],outer[j],inner[j],inner[i]]);
  }
  p.patch(night,inner);
  const flat=panel(m,([u,v,level])=>[u,v,-7+level*.59],-1);
  return {p:flat,finish(){
    for(let i=start;i<m.vertices.length;i++)m.vertices[i]=project(...m.vertices[i]);
  }};
}

function fox(p,x,y,s){
  const paper=(mat,depth,...points)=>p.patch(mat,points.map(([u,v])=>[x+s*u,y+s*v,depth]));
  for(const k of [-1,1]){
    paper(clay,4,[k*77,8],[k*86,97],[k*19,38]);
    paper(wine,5,[k*64,14],[k*75,70],[k*36,28]);
    paper(k<0?white:fold,6,[0,-70],[k*98,16],[0,50]);
    paper(k<0?rust:clay,7,[0,-45],[k*54,32],[0,50]);
    paper(night,8,[k*20,-14],[k*50,8],[k*25,3]);
  }
  paper(night,8,[-16,-46],[16,-46],[0,-68]);
}

// The village has restored the well under the machine's crossed-out scan.
function well(p,x,y,s){
  const rect=(mat,u,v,d,w,h)=>p.rect(mat,x+u*s,y+v*s,d,w*s,h*s);
  const link=(mat,a,b,c,d,w,h)=>p.brace(mat,x+a*s,y+b*s,x+c*s,y+d*s,w*s,h);
  for(const k of [-1,1]){
    link(gold,0,90,88*k,32,18,3);
    link(white,0,99,91*k,39,8,4);
    rect(fold,57*k,-2,3,11,86);
    rect(rust,57*k,27,4,20,11);
  }
  rect(clay,0,31,5,148,10);
  rect(sun,0,22,5,12,23);
  rect(blue,0,-56,4,135,57);
  rect(ice,0,-26,6,155,12);
  rect(water,0,-40,6,135,10);
  rect(water,0,-61,6,32,40);
  rect(ice,0,-56,7,10,36);
  p.disk(sun,x,y+1*s,6,15*s,10);
  p.disk(wine,x,y+1*s,7,8*s,10);
}

function sight(p,x,y,s){
  for(const k of [-1,1]){
    p.brace(ice,x-70*s,y,x,y+36*k*s,6*s,4);
    p.brace(ice,x+70*s,y,x,y+36*k*s,6*s,4);
  }
  p.disk(blue,x,y,5,32*s,16);
  p.disk(water,x,y,6,23*s,12);
  p.rect(night,x,y,7,12*s,28*s);
  p.brace(wine,x-37*s,y-51*s,x+37*s,y+51*s,23*s,8);
  p.brace(rust,x-37*s,y-51*s,x+37*s,y+51*s,12*s,9);
}

export function springSeal(m,b,low,high){
  const height=(high-low)*b.h*1000;
  const {p,finish}=pocket(m,b.d*1000,height,18,
    (u,v,d)=>[.5+d/(b.w*1000),(low+high)/2+v/(b.h*1000),u/(b.d*1000)]);
  p.rect(blue,0,0,1,666,390);
  p.rect(night,0,0,2,651,375);
  for(const k of [-1,1]){
    p.rect(gold,0,k*213,1,610,6);
    for(const j of [-1,1])p.disk(sun,k*325,j*212,2,11,6);
  }
  // Salt ridges are cut into the map behind the well.
  for(const [x,h] of [[-113,33],[112,57]]){
    p.patch(blue,[[x-65,-79,3],[x,h,3],[x+65,-79,3]]);
    p.patch(sea,[[x,h,4],[x+65,-79,4],[x+21,-48,4]]);
  }
  for(const k of [-1,1])p.rect(gold,k*92,142,4,96,7);
  p.disk(sun,0,147,4,22,12);
  fox(p,-205,17,1);
  well(p,0,8,1.29);
  sight(p,219,43,1.12);
  for(const h of [-119,-151]){
    p.brace(sea,-294,h,-207,h+21,12,5);
    p.brace(water,-207,h+21,-98,h,12,5);
    p.brace(water,-98,h,0,h+16,12,5);
    p.brace(ice,0,h+16,146,h,12,5);
    p.brace(ice,146,h,232,h+13,12,5);
  }
  p.patch(sun,[[224,-157,6],[303,-119,6],[224,-79,6]]);
  p.patch(gold,[[224,-157,7],[303,-119,7],[224,-119,7]]);
  finish();
}

// Continue the blue channel around both corners. It leads to the east
// seal from the paper drawer and back from the dish reader.
export function springEdges(m,b,ratio){
  const centre=ratio/2;
  for(const side of [-1,1]){
    const {p,finish}=pocket(m,(1-ratio)*b.w*1000,b.h*1000,14,
      (u,v,d)=>[centre-side*u/(b.w*1000),.5+v/(b.h*1000),side*(.5+d/(b.d*1000))]);
    for(const k of [-1,1]){
      p.rect(gold,k*77,0,1,4,1736);
      for(const v of [-880,880])p.disk(sun,k*77,v,2,7,6);
    }
    for(const y of [-691,-383,-80,247,561,800]){
      p.rect(blue,0,y,2,138,6);
      p.disk(sun,0,y,3,9,4);
    }
    fox(p,0,419,.68);
    well(p,0,91,.72);
    sight(p,0,-540,.83);
    for(const i of [-1,0,1]){
      const x=i*28;
      p.brace(i?sea:ice,x,-126,x-12,-211,12,3);
      p.brace(i?sea:ice,x-12,-211,x+10,-280,12,3);
      p.brace(i?sea:ice,x+10,-280,x,-335,12,3);
    }
    for(const y of [660,726,-754,-818]){
      for(const k of [-1,1])p.brace(ice,-side*44,y,side*27,y+k*31,11,3);
    }
    finish();
  }
}
