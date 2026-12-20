import {box,mesh,strut} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

// Millimetres from the centre line of the portable reed bed. The reader
// stands to its north. The hood, crank and cuttings below remain exposed.
const point=([u,h,d])=>[-20-u/1000,h/1000,-9+d/1000];
const plots=[-900,0,900];
export const moonwakeSites=plots.map(x=>point([x,2340,690]));
const ink=[9,31,46],coal=[19,45,59],slate=[53,85,92],peat=[85,46,42],copper=[162,74,42];
const brass=[219,144,61],amber=[255,170,45],gold=[255,213,74],lemon=[255,235,135];
const paper=[255,248,212],milk=[255,255,239],pale=[163,228,201],shade=[74,165,156];
const fir=[12,81,81],leaf=[22,128,91],jade=[43,171,119],lime=[162,219,92],sap=[205,248,150];
const rust=[122,41,39],red=[255,54,42],rose=[255,117,60],blue=[0,104,237],glint=[105,233,255];
const tau=Math.PI*2;
const smooth=v=>v<=0?0:v>=1?1:v*v*(3-2*v);
const mix=(a,b,t)=>a+(b-a)*t;
const rod=(m,c,a,b,w)=>strut(m,c,point(a),point(b),w/1000);
const beam=(m,c,u,h,d,w,b,z)=>box(m,c,...point([u,h,d]),w/1000,b/1000,z/1000);
const diamond=(p,c,u,h,w,b,d)=>p.patch(c,[[u-w,h,d],[u,h+b,d],[u+w,h,d],[u,h-b,d]]);
const facets=m=>m.faces.map(({material,indices})=>({color:material,points:indices.map(i=>m.vertices[i])}));

function rush(p,x,h,d,dx,dy,side){
  const a=[x,h,d],tip=[x+dx,h+dy,d+25];
  const along=[x+dx*.47,h+dy*.69,d+38];
  const left=[x+dx*.35-dy*.146,h+dy*.62+dx*.06,d+4];
  const right=[x+dx*.61+dy*.14,h+dy*.58-dx*.07,d+8];
  p.patch(side?leaf:fir,[a,left,along]);p.patch(side?jade:leaf,[along,left,tip]);
  p.patch(side?lime:jade,[a,along,right]);p.patch(side?sap:shade,[along,tip,right]);
}

function shelter(m,p){
  // The folding canopy clamps to the existing steel shoulders. A second
  // set of ribs behind the first pair carries the woven shade cloth.
  beam(m,ink,0,2008,356,3040,104,720);
  beam(m,slate,0,2016,718,3020,54,22);
  beam(m,brass,0,2042,729,2998,12,11);
  // A sand-filled ceramic cup catches the downward reflection.
  p.patch(peat,[[-1440,2050,571],[-1294,2050,571],[-1269,2134,571],[-1463,2134,571]]);
  p.rect(copper,-1366,2122,581,192,29);
  p.rect(brass,-1366,2139,593,203,11);
  for(const s of [-1,1]){
    const x=s*1445;
    beam(m,ink,x,2170,300,100,1690,157);
    beam(m,peat,x,1683,644,77,758,74);
    beam(m,brass,x,1660,687,25,694,18);
    rod(m,copper,[x,1340,632],[x*.9,1229,623],72);
    beam(m,ink,x*.9,1209,609,166,89,161);
    beam(m,brass,x,2334,390,42,1332,31);
    for(const y of [1660,1880,2084,2890]){
      beam(m,copper,x,y,490,130,80,439);
      p.rect(brass,x,y,713,127,49);
      for(const k of [-1,1])p.disk(ink,x+38*k,y,720,12,6);
    }
    for(const z of [-343,337]){
      const joints=[[1445,2980],[1329,3102],[1020,3209],[532,3308],[0,3334]];
      for(let j=1;j<joints.length;j++){
        const [x,y]=joints[j-1],[a,b]=joints[j];
        rod(m,z>0?brass:fir,[s*x,y,z],[s*a,b,z],37);
        if(z>0){
          beam(m,ink,s*a,b,0,59,51,715);
          p.disk(copper,s*a,b,366,35,8);
          p.disk(gold,s*a,b,372,18,8);
        }
      }
    }
    rod(m,slate,[x,2977,318],[x,2075,-343],42);
    // Keep the reverse side open above the old top rail.
    for(let j=0;j<5;j++){
      const a=s*(1430+103*j),h=2151+98*((j*3)%5),z=-142+j*72;
      const root=[x,2037,z];
      rod(m,j%2?leaf:fir,root,[a,h+92,z],14);
      p.brace(copper,a,h+72,a+19*s,h+193,32,z+7);
      p.disk(brass,a+20*s,h+192,z+16,14,7);
      rush(p,x,2044,z,s*(185+j*66),208+j*53,j%2);
    }
  }
  for(let i=-1;i<=1;i++){
    const x=i*900;
    // Gabled awnings overlap by a narrow hem, with a slit at each ridge.
    for(const s of [-1,1]){
      p.patch(fir,[[x,3072,-365],[x+440*s,3005,-365],[x+440*s,2050,-365],[x,2050,-365]]);
      p.patch(ink,[[x,3050,-355],[x+425*s,2985,-355],[x+425*s,2060,-355],[x,2060,-355]]);
      p.brace(leaf,x,3036,x+411*s,2961,10,-343);
      for(const j of [0,1,2]){
        const h=2060+j*156;
        p.brace(fir,x,h+207,x+406*s,h+519,17,-331);
      }
    }
    p.rect(peat,x,2080,165,780,77);
    p.rect(brass,x,2105,182,737,14);
    for(let j=-2;j<=2;j++)p.disk(brass,x+123*j,2067,191,8,6);
    for(const side of [-1,1]){
      for(let j=0;j<4;j++){
        const u=side*(52+j*45);
        rush(p,x+u,2083,206+j*33,side*(355-59*j),129+88*j,j%2);
      }
      const a=x+side*267;
      rod(m,leaf,[x+side*114,2075,249],[a,2510,306],21);
      rod(m,leaf,[a,2510,306],[x+side*212,2576,345],19);
      p.disk(pale,x+side*211,2557,365,33);
      p.patch(milk,[[x+side*210,2589,374],[x+side*258,2522,374],[x+side*168,2525,374]]);
      p.disk(amber,x+side*211,2515,380,13);
    }
    // Hunched, bowed stem behind the nodding flower.
    rod(m,leaf,[x+88,2096,306],[x+146,2475,397],32);
    rod(m,lime,[x+146,2475,397],[x+34,2621,452],25);
    rod(m,jade,[x+34,2621,452],[x-38,2521,517],27);
  }
}

function lamps(m,p,on){
  for(const [j,x] of plots.entries()){
    const y=j===1?3074:3024;
    const f=smooth((on-j*.14)/.65);
    const light=f>0;
    p.brace(coal,x,y+62,x,(j===1?3334:3223),20,353);
    p.brace(copper,x,y+66,x,j===1?3334:3223,10,371);
    p.band(brass,x,y+75,41,29,384,401,14);
    p.disk(ink,x,y,418,88,16);
    p.disk(light?gold:slate,x,y-19,430,65,16);
    p.disk(light?milk:coal,x,y-28,445,44,12);
    for(const s of [-1,1]){
      p.patch(copper,[[x,y+73,454],[x+s*126,y-5,465],[x,y-5,462]]);
      p.brace(brass,x,y+69,x+s*123,y-3,14,475);
      p.brace(coal,x+s*58,y-11,x+s*41,y-94,9,466);
    }
    p.rect(brass,x,y-4,482,261,20);
    p.rect(ink,x,y-95,463,103,18);
    p.rect(light?amber:slate,x,y-96,468,89,9);
    if(!light)continue;
    for(let k=-2;k<=2;k++){
      const u=x+k*71;
      p.brace(k%2?brass:lemon,x+k*37,y-131,u,y-131-f*47,8,452);
      diamond(p,gold,u,y-255+36*Math.sin(k*2),7*f,18*f,245);
    }
  }
}

function moonbell(p,x,count,open,t){
  const y=2340;
  // A fluted trumpet with seven lobes. The centre stays at the pick
  // point as the throat turns towards the moth and the rim uncurls.
  for(let i=0;i<7;i++){
    const a=tau*i/7+.016*x;
    const u=Math.sin(a),v=Math.cos(a);
    const reach=(274+54*open+12*Math.sin(i*4+t*3*open));
    const at=(r,w,d)=>[x+u*r+v*w,y+v*r*.83-u*w-15*r/268,d];
    const root=at(12,0,488),fold=at(.72*reach,0,622+29*open),tip=at(reach,0,637-39*open);
    for(const s of [-1,1]){
      const elbow=at(.61*reach,103*s,523),corner=at(.89*reach,71*s,585+24*open);
      p.patch(s>0?pale:shade,[root,fold,elbow]);
      p.patch(s>0?paper:pale,[fold,elbow,corner]);
      p.patch(s>0?paper:milk,[fold,corner,tip]);
      p.patch(open>.5?lemon:milk,[at(.58*reach,0,636),at(.84*reach,44*s,621),at(.96*reach,0,625)]);
    }
  }
  // A second tier turns inward. Each folded lobe fans out from the neck,
  // ending in a pale point at the bottom of the cup.
  for(let j=-3;j<=3;j++){
    const w=64+open*10, a=x+j*w, b=y-148+18*Math.abs(j)-22*open;
    const crown=[x+j*28,y+166-6*j*j,619],tip=[a,b,646];
    const left=[a-41,y-40,631],right=[a+41,y-40,631],ridge=[a,y-24,652];
    p.patch(paper,[crown,left,ridge]);p.patch(milk,[crown,ridge,right]);
    p.patch(open>.5?lemon:pale,[left,ridge,tip]);p.patch(milk,[right,ridge,tip]);
  }
  // Flaring lower skirt and amber stamens below the bell's lip.
  for(let j=-2;j<=2;j++){
    const v=y-74-21*(2-Math.abs(j));
    const a=x+j*(56+18*open),b=v-114-17*Math.cos(j*4);
    p.brace(copper,x+j*43,v,a,b,17,629);
    p.brace(lemon,x+j*43,v,a,b,7,645);
    p.disk(gold,a,b,651,20,9);
    p.disk(paper,a-5,b+3,657,8,7);
  }
  const ellipse=(c,h,w,d)=>p.patch(c,Array.from({length:24},(_,i)=>{
    const a=tau*i/24;
    return [x+w*Math.sin(a),y+h*Math.cos(a),d];
  }));
  ellipse(shade,114,175,654);
  ellipse(open>.65?lemon:pale,103,167,658);
  ellipse(open>.65?gold:milk,84,157,663);
  for(let i=0;i<count;i++){
    const a=x+(i-(count-1)/2)*(count===2?123:94);
    p.disk(ink,a,y,678,43,16);
    p.disk(blue,a,y,686,35,16);
    p.disk(glint,a-8,y+10,691,14,10);
  }
  if(open<=0)return;
  for(let j=0;j<20;j++){
    const k=(j/20+t*.85)%1,a=tau*j*.382;
    const r=84+k*279*open;
    const size=(1-k)*open*18;
    diamond(p,j%2?lemon:milk,x+r*Math.cos(a),y+r*Math.sin(a)+123*k,size*.64,size,738+j*2);
  }
}

function vault(m,p){
  const x=1480,y=3040;
  // Weatherproof seed safe on the right post, with shielded catches.
  beam(m,ink,x,y,390,368,281,183);
  p.rect(copper,x,y,486,354,258);
  p.rect(brass,x,y,495,331,231);
  p.rect(fir,x,y,508,309,210);
  p.rect(ink,x,y,516,212,184);
  for(const s of [-1,1]){
    p.rect(peat,x+s*126,y,520,40,166);
    p.rect(brass,x+s*126,y,525,23,83);
    p.rect(gold,x+s*126,y+11,528,23,25);
    p.patch(s===1?jade:sap,[[x,y-27,535],[x+22*s,y+21,538],[x+71*s,y+45,532],[x+53*s,y-1,533]]);
  }
  p.rect(paper,x,y-40,541,11,68);
  p.disk(ink,x,y+89,532,33);
  p.disk(sap,x,y+89,542,17);
  rod(m,brass,[x,y-155,306],[x,2665,306],47);
}

function eye(m,p,stage,t){
  // The beam meets a central blade; all three blades are mechanically
  // linked. Their tilt sends the reflection up to the vault or down to soil.
  const bad=stage==="glare",hit=stage==="caught";
  const safe=stage==="shade"||stage==="bloom"||stage==="wrong";
  const f=bad||stage==="shade"?smooth(t/1.4):safe?1:0;
  const x=-1595,y=2740,mirror=-1220;
  beam(m,coal,x,y,221,226,167,184);
  p.disk(ink,x,y,492,147,12);
  p.disk(copper,x,y,499,126,12);
  p.disk(ink,x,y,505,110,12);
  diamond(p,rust,x,y,179,91,514);
  p.disk(red,x,y,526,71,16);
  p.disk(ink,x+17,y,541,37,16);
  p.disk(paper,x+26,y+13,550,14);
  for(let i=0;i<6;i++){
    const a=tau*i/6;
    p.disk(brass,x+118*Math.cos(a),y+118*Math.sin(a),550,9,7);
  }
  const ray=(u,v,a,b)=>{
    p.brace(rust,u,v,a,b,25,495);
    p.brace(red,u,v,a,b,13,505);
    p.brace(rose,u,v,a,b,4,514);
  };
  const u=mix(1402,bad?1480:-1382,f),v=mix(y,bad?3129:2106,f);
  ray(x+117,y,mirror,y);ray(mirror,y,u,v);
  const light=safe&&f===1;
  p.disk(light?copper:rust,u,v,624,34,12);
  p.disk(light?amber:red,u,v,636,20);
  if(bad&&f>.82){
    p.disk(rust,1480,3039,626,93);
    p.disk(red,1480,3039,634,74,18);
    p.rect(milk,1480,3053,637,19,65);
    p.disk(milk,1480,3004,637,11,8);
  }
  for(const s of [-1,1]){
    beam(m,ink,mirror+s*137,y,335,23,426,56);
    p.rect(brass,mirror+s*137,y,373,10,402);
    for(const b of [-1,1])p.disk(copper,mirror+s*137,y+b*199,379,20,8);
  }
  const tilt=(bad?1:-1)*f*1.06;
  for(const j of [-1,0,1]){
    const h=y+136*j;
    const blade=panel(m,([l,b,d])=>point([mirror+l,h+Math.cos(tilt)*b-Math.sin(tilt)*d,
      548+Math.sin(tilt)*b+Math.cos(tilt)*d]),-1);
    blade.rect(ink,0,0,0,262,119);
    blade.rect(copper,0,0,7,249,105);
    blade.rect(j===0?(bad&&f>.5?red:light?jade:slate):fir,0,0,13,225,86);
    for(const s of [-1,1]){
      blade.brace(j?brass:paper,0,mix(0,bad?27:-27,f),82*s,mix(0,bad?-14:14,f),14,20);
      rod(m,brass,[mirror+137*s,h,350],[mirror+128*s,h,548],19);
    }
  }
  if(hit){
    const r=smooth((t-.77)/.33);
    if(!r)return;
    p.disk(ink,-98,y,1390,98*r,16);
    for(const s of [-1,1])p.brace(red,-98-55*r,y-55*r*s,-98+55*r,y+55*r*s,28,1398);
  }
}

// Follow the folded, swallow-tailed silhouette on the herbarium wall.
// Forewings and hindwings have slightly different hinge angles.
function flyer(m,{x,y,d,roll,fold,size}){
  const c=Math.cos(roll),s=Math.sin(roll);
  const turn=([u,v,w])=>point([x+size*(c*u-s*v),y+size*(s*u+c*v),d+size*w]);
  const p=panel(m,turn,-1);
  for(const k of [-1,1]){
    const hinge=a=>panel(m,([u,v,w])=>turn([k*(u*Math.cos(a)-w*Math.sin(a)),v,u*Math.sin(a)+w*Math.cos(a)]),-k);
    const back=hinge(fold*.72),wing=hinge(fold);
    back.patch(ink,[[11,-15,0],[148,-93,0],[94,-219,0],[52,-155,0]]);
    back.patch(amber,[[17,-34,5],[134,-95,10],[91,-200,4],[64,-151,12]]);
    back.patch(lemon,[[81,-99,14],[119,-98,15],[91,-195,8]]);
    back.patch(copper,[[8,9,14],[161,-9,18],[116,-121,22],[57,-107,24]]);
    back.patch(gold,[[12,7,25],[140,-13,25],[107,-102,27],[68,-85,26]]);
    back.disk(rose,102,-63,31,23,10);
    back.disk(paper,102,-63,36,11,8);
    wing.patch(ink,[[8,-37,43],[13,49,43],[125,137,43],[279,178,43],[224,-11,43],[64,-86,43]]);
    wing.patch(amber,[[13,-28,49],[19,41,49],[124,126,49],[264,162,49],[212,-5,49],[66,-71,49]]);
    wing.patch(gold,[[16,17,53],[100,93,70],[263,159,51],[162,-16,56],[63,-39,55]]);
    wing.patch(lemon,[[23,36,64],[128,129,61],[248,156,64],[112,71,69]]);
    wing.patch(copper,[[23,0,63],[174,-17,63],[65,-63,63]]);
    wing.brace(paper,62,-31,185,-5,8,72);
    for(const j of [0,1,2])wing.disk(milk,206+13*j,16+39*j,73,10,8);
    wing.disk(ink,133,44,80,57,16);
    wing.disk(glint,133,44,87,43,16);
    wing.disk(blue,133,44,92,32,16);
    wing.disk(milk,124,56,97,10,7);
    p.brace(ink,0,43,k*41,133,9,71);
    p.disk(amber,k*41,134,75,12,7);
  }
  p.patch(ink,[[-26,52,72],[-18,-104,72],[0,-151,73],[18,-104,72],[26,52,72]]);
  p.rect(brass,0,-30,83,21,143);
  for(let j=0;j<4;j++)p.rect(milk,0,13-29*j,88,24,12);
  p.disk(ink,0,57,84,30);
  p.disk(lemon,0,58,89,16);
}

function wings(t,stage){
  const flight=stage==="bloom",caught=stage==="caught";
  const a=flight?smooth(t/.99):caught?smooth(t/.79):0;
  const b=flight?smooth((t-.68)/1.28):0,c=flight?smooth((t-1.73)/1.26):0;
  const land=flight?smooth((t-2.72)/1.62):0;
  const beat=(flight||caught)?smooth(t/.27)*(1-land):0;
  const wave=Math.sin(tau*3.46*t)*beat;
  return {x:-493+395*a+501*b+444*c,y:2935+(stage==="glare"?116*smooth(t/1.16):0)-195*a+97*b-217*c+wave*29+56*land,
    d:824+195*a-183*c,roll:-.12-.25*a+.59*b-.54*c+.36*land,
    fold:.17+.48*beat+.44*wave+.42*land,size:1-.075*a-.13*b-.2*c};
}

function awake(m,p,{stage,slot},t){
  const active=stage==="shade"||stage==="bloom"||stage==="wrong";
  const grow=stage==="bloom"?smooth((t-2.54)/1.57):0;
  const power=stage==="shade"?Math.max(0,t-.31):active?1:0;
  lamps(m,p,power);
  eye(m,p,stage,t);
  for(const [i,x] of plots.entries()){
    moonbell(p,x,[1,3,2][i],i===2?grow:0,t);
  }
  if(stage==="wrong"&&t>0){
    const x=plots[slot],r=78*Math.sin(Math.PI*.64*smooth(t/.7));
    p.disk(ink,x,2145,823,r,12);
    for(const s of [-1,1])p.brace(red,x-r*.52,2145-r*.52*s,x+r*.52,2145+r*.52*s,19,836);
  }
  if(stage==="bloom"){
    for(let j=0;j<16;j++){
      const v=t-.049*(j+1);
      if(v<=0||v>3.32)continue;
      const q=wings(v,stage),r=(18-j)*.78;
      diamond(p,j%2?gold:milk,q.x+19*Math.sin(3*j),q.y+23*Math.cos(2*j),r,r*1.47,q.d-41);
    }
  }
  flyer(m,wings(t,stage));
}

const durations={watch:0,glare:1400,caught:1100,shade:1400,wrong:700,bloom:4600};
const cache=new WeakMap();
let frame;
function moonwake({player,canvas}){
  const state=player.moonwake;
  const {stage,slot,elapsed=0,still}=state,end=durations[stage]??0;
  const ms=still||elapsed>=end?end:Math.floor(Math.max(0,elapsed)/40)*40;
  const last=cache.get(canvas);
  if(last&&last.stage===stage&&last.slot===slot&&last.ms===ms)return last.faces;
  if(!frame){
    const m=mesh("moonwake-shelter"),p=panel(m,point,-1);
    shelter(m,p);
    vault(m,p);
    frame=facets(m);
  }
  const moving=mesh("moonwake");
  awake(moving,panel(moving,point,-1),state,ms/1000);
  const faces=frame.concat(facets(moving));
  cache.set(canvas,{stage,slot,ms,faces});
  return faces;
}

export function withMoonwake(scene){
  return {...scene,moonwakeSites,viewFaces(camera,eye,context){
    const prior=scene.viewFaces?.(camera,eye,context);
    if(context.active||!context.player?.moonwake)return prior;
    const flowers=moonwake(context);
    return prior?.length?prior.concat(flowers):flowers;
  }};
}
