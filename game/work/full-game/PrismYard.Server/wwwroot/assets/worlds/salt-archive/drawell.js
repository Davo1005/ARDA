// Relief coordinates on the survey board, in millimetres. The same folded
// fox carries the key on the vault door and watches the orchard fill.
import {mesh} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

const night=[14,31,51],ink=[22,53,68],blue=[23,85,108],cyan=[77,206,232],foam=[213,255,239];
const pine=[8,82,75],jade=[23,136,104],lime=[170,214,88],gold=[255,191,67],sun=[255,225,127];
const bronze=[173,96,42],oak=[112,52,40],red=[212,28,55],hot=[255,85,57],white=[255,249,218];
const blush=[255,178,168],petal=[255,232,213],rose=[213,63,90],plum=[95,59,129],lilac=[174,126,227];
const tau=2*Math.PI;
const smooth=t=>t<=0?0:t>=1?1:t*t*(3-2*t);
const tri=(p,c,d,a,b,e)=>p.patch(c,[[...a,d],[...b,d],[...e,d]]);
function leaf(p,x,y,d,w,h,a,b){
  const at=(u,v,k)=>[x+u*w-v*h,y+u*h+v*w,d+k];
  p.patch(a,[at(0,0,0),at(.37,.24,5),at(.74,.18,6),at(1,0,0)]);
  p.patch(b,[at(0,0,0),at(.47,-.23,3),at(1,0,0)]);
}
function dots(p,x,y,d,n){
  p.rect(night,x,y,d,208,75);
  for(const s of [-1,1])p.disk(night,x+s*104,y,d,37.5,14);
  for(let i=0;i<n;i++){
    const u=x+64*(i-(n-1)*.5);
    p.disk(bronze,u,y,d+4,26,12);
    p.disk(gold,u,y,d+7,21,12);
    p.disk(sun,u-4,y+6,d+9,10,8);
  }
}
const slots=[-464,0,464];
function seedBank(p,fox){
  p.rect(night,0,0,7,1480,732);
  p.rect(blue,0,254,11,1448,190);
  for(let i=-3;i<=3;i++)p.rect(ink,0,252+i*23,13,1410,6);
  // A red shutter and the fox's two-punch brass key.
  for(const s of [-1,1]){
    p.brace(bronze,-552,250,-552+s*132,250,61,18);
    for(let i=0;i<3;i++)p.rect(sun,-552+s*(93+i*21),250,19,10,32);
  }
  p.disk(night,-552,250,23,92,8);
  p.band(hot,-552,250,62,78,25,31,8);
  p.disk(red,-552,250,32,52,12);
  p.rect(white,-552,250,36,76,15);
  for(let i=0;i<4;i++)tri(p,gold,26,[-373+i*52,288],[-345+i*52,252],[-373+i*52,216]);
  p.rect(bronze,0,248,26,340,114);
  p.rect(sun,0,254,29,329,104);
  dots(p,0,255,33,2);
  p.rect(sun,207,254,25,103,23);
  p.rect(gold,222,238,28,29,49);
  fox(.73,-5,392,11);
  for(const [i,x] of slots.entries()){
    const edge=[jade,red,plum][i],mid=[lime,hot,lilac][i];
    p.rect(blue,x,-91,15,435,459);
    p.rect(bronze,x+11,-101,19,371,404);
    p.rect(white,x,-79,22,368,426);
    p.rect(edge,x,-79,26,330,393);
    p.rect(white,x,-79,29,314,378);
    for(let j=-5;j<=5;j++){
      tri(p,white,26,[x+32*j-16,130],[x+32*j+16,130],[x+32*j,149]);
      tri(p,white,26,[x+32*j-16,-288],[x+32*j+16,-288],[x+32*j,-304]);
    }
    for(const s of [-1,1]){
      tri(p,edge,34,[x+s*143,94],[x+s*83,94],[x+s*143,44]);
      p.disk(mid,x+118*s,-219,33,9,6);
    }
    if(i===0){
      p.brace(oak,x,-11,x+16,79,15,41);
      leaf(p,x+13,45,45,-87,34,jade,pine);
      p.disk(mid,x,-83,47,83,18);
      p.disk(mid,x,0,48,51,14);
      p.patch(mid,[[x-80,-68,49],[x-48,16,49],[x+48,16,49],[x+78,-68,49]]);
      p.disk(jade,x+22,-100,51,45,14);
      p.disk(sun,x-37,-59,54,19,10);
    }else if(i===1){
      for(const s of [-1,1]){
        const u=x+63*s,v=-87+s*14;
        p.brace(pine,u,v,x,71,14,38);
        p.disk(red,u,v,51,63,18);
        p.disk(hot,u-8,v+13,54,47,14);
        p.disk(white,u-23,v+28,57,15,8);
      }
      leaf(p,x,60,45,107,-32,lime,jade);
      leaf(p,x,60,44,-77,-20,jade,pine);
    }else{
      p.brace(oak,x,-20,x-21,82,14,40);
      leaf(p,x-17,54,44,112,17,lime,jade);
      p.disk(plum,x,-66,47,96,18);
      p.disk(lilac,x-21,-42,53,62,14);
      p.brace(plum,x,-144,x-11,18,8,56);
      p.disk(white,x-45,-16,59,13,8);
    }
    dots(p,x,-218,64,i+1);
  }
}

const axle=[-517,-74];
function wheel(p,angle){
  const at=(i,r)=>[axle[0]+Math.cos(i+angle)*r,axle[1]+Math.sin(i+angle)*r];
  p.disk(ink,...axle,92,183,28);
  p.band(bronze,...axle,140,167,99,107,28);
  for(let i=0;i<12;i++){
    const a=i*tau/12;
    p.brace(oak,...axle,...at(a,157),18,110);
    p.brace(gold,...at(a,37),...at(a,161),8,114);
    p.brace(gold,...at(a-.145,175),...at(a+.11,175),23,116);
    p.disk(white,...at(a,148),120,7,7);
  }
  p.band(sun,...axle,132,141,117,120,28);
  p.disk(oak,...axle,123,47,12);
  p.disk(gold,...axle,127,34,12);
  p.disk(night,...axle,129,16,8);
  p.brace(white,...at(0,-13),...at(0,13),5,131);
}
function valley(p,fox){
  p.rect([255,198,128],0,0,7,1480,731);
  p.rect([255,166,107],0,276,10,1479,175);
  p.disk(white,345,202,14,126,30);
  for(const [x,y] of [[-590,242],[47,280],[510,264]]){
    p.rect(white,x,y,17,203,13);
    p.rect(white,x+51,y+24,17,111,10);
  }
  for(const [x,h] of [[-500,337],[-277,256],[314,239],[539,323]]){
    tri(p,plum,21,[x-204,-21],[x,h],[x+200,-21]);
    tri(p,lilac,24,[x-204,-20],[x,h],[x+33,11]);
    tri(p,white,26,[x-73,h*.62],[x,h],[x+72,h*.62]);
    tri(p,petal,28,[x-28,h*.63],[x+24,h*.42],[x+56,h*.63]);
  }
  p.rect(jade,0,-182,30,1479,367);
  for(let i=0;i<10;i++){
    const x=-666+i*146;
    p.disk(pine,x,-34,33,76+32*Math.cos(i*4),10);
  }
  for(const [x,y,s] of [[412,-55,80],[610,-63,103],[515,-92,92]]){
    p.rect(white,x,y+s*.4,43,s,s*.8);
    p.rect(oak,x+s*.29,y+s,45,s*.16,s*.57);
    tri(p,red,47,[x-s*.72,y+s*.78],[x,y+s*1.47],[x+s*.72,y+s*.78]);
    p.rect(ink,x-s*.18,y+s*.21,51,s*.23,s*.42);
    p.rect(gold,x+s*.21,y+s*.48,51,s*.23,s*.21);
  }
  for(let i=-3;i<4;i++){
    p.brace(pine,i*205,-123,i*205+65,-105,5,42);
    p.brace(lime,i*190,-295,i*190+67,-277,6,42);
  }
  p.rect(oak,-585,123,60,308,64);
  p.rect(gold,-585,135,64,305,24);
  p.rect(oak,-680,0,58,37,233);
  p.rect(ink,-234,-222,60,976,77);
  p.rect(bronze,-234,-222,63,976,56);
  for(let i=0;i<4;i++)p.rect(oak,-246+i*140,-222,65,24,68);
  fox(.93,33,-32,26);
}

function orchard(p,t){
  const flow=smooth(t/1.57),turn=smooth((t-.19)/3.37);
  if(flow>0){
    p.rect(cyan,-590,131,72,298,14);
    for(let i=0;i<12;i++){
      const a=i/12,b=Math.min(i/12+1/12,t*2.5);
      if(b<=a)break;
      const jet=u=>[-444+143*u,130-354*u*u];
      p.brace(foam,...jet(a),...jet(b),29,74);
      p.brace(cyan,...jet(a),...jet(b),15,77);
    }
    for(let i=0;i<8;i++){
      const v=(t*1.9+i*.125)%1;
      if(t>.4)p.disk(foam,-303+(i%2?1:-1)*v*63,-212+171*v*(1-v),85,5*(1-v),6);
    }
    p.rect(cyan,-519+376*flow,-222,78,752*flow,33);
    for(let i=0;i<10;i++){
      const f=(i*.1+t*.28)%1;
      if(f<flow)p.rect(foam,-490+657*f,-229+i%3*6,81,44,5);
    }
  }
  wheel(p,-turn*tau*1.14);
  // Water reaches the roots from the left. Buds open at the ends of
  // the growing branch segments, then pairs of cherries hang from them.
  const base=[52,-195];
  p.disk(oak,...base,90,34,10);
  tri(p,oak,91,[-52,-237],[45,-183],[138,-237]);
  for(let i=0;i<5;i++){
    const x=-38+49*i;
    leaf(p,x,-240,92,i%2?20:-17,25+i%3*12,lime,pine);
  }
  for(const s of [-1,1])leaf(p,...base,93,s*64,38,lime,pine);
  const grow=(u,v,start,span,w,d)=>{
    const f=smooth((t-start)/span);
    if(!f)return;
    const end=u.map((x,i)=>x+(v[i]-x)*f);
    p.brace(oak,...u,...end,w,d);
    p.brace(bronze,...u,...end,w*.39,d+2);
    p.disk(oak,...end,d+3,w*.51,8);
  };
  const fork=[18,-22],top=[55,111];
  grow(base,fork,.94,.49,57,100);
  grow(fork,top,1.43,.43,43,105);
  const boughs=[[-182,14,1.44],[-104,130,1.52],[226,12,1.58],[270,137,1.86],
    [-73,207,1.95],[133,199,2.01],[26,258,2.06]];
  for(const [i,[x,y,start]] of boughs.entries()){
    grow(i<3?fork:top,[x,y],start,.54,22,109);
    const s=smooth((t-start-.38)/.59);
    if(!s)continue;
    const d=120+i*8;
    for(let j=0;j<6;j++){
      const a=j*tau/6+.21*i;
      leaf(p,x,y,d,113*s*Math.cos(a),84*s*Math.sin(a),j%2?jade:pine,j%3?pine:lime);
    }
    for(let j=0;j<5;j++){
      const a=j*tau/5+.4*i;
      const X=x+s*55*Math.cos(a),Y=y+s*39*Math.sin(a);
      p.disk(rose,X,Y,d+2,37*s,9);
      p.disk(j%2?blush:petal,X,Y+7*s,d+5,30*s,10);
      p.disk(white,X+9*s,Y+11*s,d+6,13*s,8);
      p.disk(gold,X,Y,d+7,8*s,6);
    }
    const f=smooth((t-start-1.35)/.61);
    if(f>0)for(const k of [-1,1]){
      const X=x+k*f*22,Y=y-f*(57+k*9);
      p.brace(pine,x,y,X,Y,6,186);
      p.disk(red,X,Y,188,22*f,13);
      p.disk(hot,X-3*f,Y+6*f,190,15*f,10);
      p.disk(white,X-7*f,Y+10*f,192,5*f,7);
    }
  }
  if(t>2.59 && t<4.8)for(let i=0;i<22;i++){
    const u=(t-2.59-i*.025)/1.67;
    if(u<=0 || u>=1)continue;
    const x=49+239*Math.sin(i*7)+111*u+24*Math.sin(7*u+i);
    p.disk(petal,x,202-70*Math.cos(4*i)-394*u,212,9*Math.sin(u*Math.PI),5);
  }
}

export function makeDrawell(project,perch,runner){
  const spot=(x,y,d,i)=>[...project([x,y,d]),i];
  const packets=slots.flatMap((x,i)=>[-201,-51,78].map(y=>spot(x,y,58,i)));
  const wheelSite=spot(...axle,122,0);
  const backgrounds=new Map(),last=new WeakMap();
  function paper(){
    const m=mesh("orchard-sheet");
    const fox=(s,u,v,w)=>runner(panel(m,([x,y,d])=>project([x*s+u,y*s+v,d*s+w]),-1));
    return {m,p:panel(m,project,-1),fox};
  }
  const faces=m=>m.faces.map(f=>({color:f.material,points:f.indices.map(i=>m.vertices[i])}));
  function draw({canvas,player}){
    const {stage,slot,elapsed,still}=player.survey;
    const locked=stage==="packets"||stage==="sealed";
    const end=stage==="harvest"?120:stage==="sealed"?10:0;
    const tick=still?end:Math.min(end,Math.floor(Math.max(0,elapsed)/40));
    const prior=last.get(canvas);
    if(prior && prior.stage===stage && prior.tick===tick && prior.slot===slot)return prior.sheet;
    if(!backgrounds.has(locked)){
      const {m,p,fox}=paper();
      perch(m,p);
      if(locked)seedBank(p,fox);
      else valley(p,fox);
      backgrounds.set(locked,faces(m));
    }
    const {m,p}=paper();
    if(!locked)orchard(p,tick/25);
    else if(tick){
      const x=slots[slot],w=104*smooth(tick/10);
      for(const s of [-1,1]){
        p.brace(night,x-w,-65-w*s,x+w,-65+w*s,45,89);
        p.brace(red,x-w,-65-w*s,x+w,-65+w*s,25,91);
      }
    }
    const sheet=backgrounds.get(locked).concat(faces(m));
    last.set(canvas,{stage,slot,tick,sheet});
    return sheet;
  }
  return {packets,wheelSite,draw};
}
