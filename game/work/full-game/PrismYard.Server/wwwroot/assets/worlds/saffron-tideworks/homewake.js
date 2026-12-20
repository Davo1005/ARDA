import {face,solid} from "../../depot/geometry.js";

// Coordinates share the original model's millimetre scale. The two sets of
// painted scenery sit behind the same crane, clinic and working shutter.
const ink=[12,20,46],indigo=[29,39,81],blue=[56,72,141],plum=[101,61,130];
const gold=[255,182,48],amber=[227,94,48],ivory=[255,249,198],white=[242,255,249];
const teal=[8,91,112],aqua=[31,229,208],mist=[167,255,249],steel=[75,120,146];
const red=[230,49,60],wine=[102,31,61],brass=[154,92,43];
const tau=2*Math.PI;
const ease=t=>t<=0?0:t>=1?1:t*t*(3-2*t);
const anchors=[-480,0,480];

export const nightTimes={signal:0,missed:1040,answer:2400,exposed:1480,home:5240};

function spark(p,c,x,y,z,r){
  p.patch(c,[[x-r,y,z],[x,y+r*.37,z],[x+r,y,z],[x,y-r*.37,z]]);
  p.patch(c,[[x-r*.3,y,z+1],[x,y+r*1.4,z+1],[x+r*.3,y,z+1],[x,y-r*1.4,z+1]]);
}

export function moonrise(p){
  p.rect(ink,0,183,-335,1970,632);
  p.rect(indigo,0,203,-333,1960,526);
  p.rect(blue,0,103,-331,1960,253);
  p.rect(plum,0,80,-329,1960,155);
  p.rect([241,103,104],0,68,-328,1950,78);
  // A crescent and a chain of stars above the roofs.
  p.disk(ivory,358,342,-320,98,48);
  p.disk(indigo,395,375,-317,94,48);
  for(let j=1;j<=69;j++){
    const x=(j*691)%1823-904,y=145+j*177%288;
    if(Math.hypot(x-364,y-341)<120)continue;
    if(j%5===0)spark(p,ivory,x,y,-305,9+j%7);
    else p.rect(j%2?mist:white,x,y,-307,4+j%4,4+j%4);
  }
  for(const [x,y] of [[-410,223],[-372,269],[-302,242],[-239,303],[-163,281]]){
    spark(p,mist,x,y,-298,15);
  }
  for(let i=0;i<15;i++){
    const x=-900+i*128,h=72+((i*79)%111);
    p.patch(indigo,[[x-138,19,-288],[x,h,-288],[x+132,19,-288]]);
    p.patch(ink,[[x-70,28,-284],[x+37,h*.76,-284],[x+158,28,-284]]);
    for(let k=0;k<3;k++)p.rect(k===0?gold:amber,x+19*k,63+(i*7+k*13)%22,-271,11,7);
  }
  p.rect(ink,0,-56,-228,1922,233);
  p.rect([8,59,89],0,-22,-220,1922,157);
  p.rect(teal,0,36,-216,1922,38);
  for(let i=0;i<60;i++)p.rect(i%7?teal:aqua,(i*593%1770)-878,51-(i*47%185),-202,28+i%6*14,4);
  for(let i=0;i<12;i++)p.rect(i%3?steel:mist,360+Math.sin(i*4)*27,53-12*i,-190,138-i*8,6);
  // Two mooring piles at the landing opposite the clinic.
  for(const x of [-695,-584]){
    p.rect(ink,x,-66,44,33,173);
    p.rect(brass,x,12,48,43,22);
    for(const y of [-13,-33])p.rect(ivory,x,y,56,34,10);
  }
  p.rect(brass,-654,-59,62,277,27);
  p.rect(gold,-654,-49,65,278,7);
}

function telegraph(p,active,bad,dark,home){
  for(const [i,x] of anchors.entries()){
    const selected=i===active;
    const rim=selected?(bad?red:gold):brass;
    const lit=selected&&!bad&&!dark;
    p.rect(ink,x,-223,270,308,178);
    p.rect(rim,x,-223,278,295,170);
    p.rect(indigo,x,-223,284,279,154);
    for(const dx of [-122,122]){
      p.disk(steel,x+dx,-223,288,10,8);
      p.rect(ink,x+dx,-223,290,13,4);
    }
    for(let j=0;j<=i;j++){
      const u=x+(j-i*.5)*64;
      p.rect(ink,u,-222,293,48,124);
      p.rect(lit?gold:steel,u,-222,298,38,114);
      p.rect(lit?ivory:selected&&dark?teal:white,u,-222,304,26,92);
    }
    if(selected&&bad){
      for(const k of [-1,1])p.brace(red,x-65,-223+k*56,x+65,-223-k*56,24,313);
    }
    if(selected&&home){
      p.disk(ink,x,-223,309,68,22);
      p.brace(aqua,x-45,-220,x-14,-249,16,315);
      p.brace(aqua,x-19,-249,x+47,-189,16,315);
    }
  }
}

// Rigid hull, wheelhouse and fittings yaw together. The outside of the
// starboard rail comes into view as the bow rounds the pier.
function cutter(m,p,world,x,y,turn,lit,t){
  const angle=Math.PI*turn,c=Math.cos(angle),s=Math.sin(angle);
  const pitch=.037*Math.sin(t*5.4),a=Math.cos(pitch),b=Math.sin(pitch);
  function deck(u,v,d){
    const h=u*a-v*b;
    return world([x+h*c-d*s,y+u*b+v*a,170+h*s+d*c]);
  }
  function block(col,u,v,d,w,h,l){
    const corners=[];
    for(const k of [1,-1])for(const [i,j] of [[-1,-1],[1,-1],[1,1],[-1,1]])
      corners.push(deck(u+i*w*.5,v+j*h*.5,d+k*l*.5));
    solid(m,col,corners);
  }
  const rail=[[-164,-55],[88,-61],[191,0],[88,61],[-164,55]];
  const ring=(h,k)=>rail.map(([u,d])=>deck(u*k,h+u*.07,d*k));
  const top=ring(17,1);
  face(m,brass,top);
  for(const [z,k,v,l,col] of [[17,1,7,.986,gold],[7,.986,-14,.91,red],[-14,.91,-24,.88,ivory],
                              [-24,.88,-48,.78,wine],[-48,.78,-63,.73,ink]]){
    const hi=ring(z,k),lo=ring(v,l);
    for(let i=0;i<5;i++){
      const j=(i+1)%5;
      face(m,col,[hi[i],lo[i],lo[j],hi[j]]);
    }
  }
  block(ivory,-65,49,0,135,89,96);
  block(ink,-65,72,0,139,50,102);
  for(const side of [-1,1]){
    for(let i=-1;i<=1;i++)block(lit?gold:teal,-65+i*40,72,side*52,29,32,4);
    for(const k of [-1,1])block(lit?gold:teal,-65+side*71,72,k*21,4,30,31);
    block(red,-67,10,side*63,49,40,10);
    block(white,-67,10,side*70,19,21,7);
  }
  block(ink,-65,106,0,163,18,120);
  block(red,-65,117,0,131,8,110);
  block(ink,-116,151,0,8,69,8);
  block(gold,-139,169,0,48,21,5);
  block(ink,72,45,0,12,67,12);
  block(lit?ivory:steel,72,85,0,29,33,29);
  block(ink,72,106,0,38,8,38);
  if(lit)spark(p,ivory,x+72*c,y+84,316,39);
}

export function homeward(m,p,world,{stage,slot},t){
  const home=stage==="home",caught=stage==="exposed",reply=stage==="answer";
  const travel=home?ease((t-1.12)/3.48):caught?ease(t/1.3)*.22:0;
  const turn=home||caught?ease(t/1.32):0;
  const speed=Math.sin(Math.PI*travel);
  const x=286-670*travel,y=-48+Math.sin(t*5.7)*4;
  const safe=home?ease((t-4.12)/.85):0;
  const dark=home&&t>=.12&&t<4.64;
  telegraph(p,stage==="signal"?-1:slot,stage==="missed"||caught,dark,safe>.8);
  // The medical lamp pulses twice. Its matching reflection runs back to
  // the crew. The patrol's ray sits behind the boat and tracks a lit bow.
  const pulse=q=>q>0&&q<.48?Math.sin(q*Math.PI/.48):0;
  const flash=reply?pulse(t)+pulse(t-.7):0;
  const replyLight=reply?pulse(t-1.25)+pulse(t-1.9):safe;
  if(flash>0)spark(p,ivory,502,165,190,23+flash*60);
  if(replyLight>0){
    p.patch([249,171,80],[[-552,296,-134],[-95,242,-132],[-95,333,-132]]);
    spark(p,ivory,-552,293,92,28+replyLight*36);
  }
  const awake=reply?ease((t-1.32)/.8):home||caught?1:0;
  if(awake>0){
    const to=caught?x+72*Math.cos(turn*Math.PI):home?440-743*ease(t/1.82)+723*ease((t-1.82)/2.17):417;
    const width=awake*(caught?60:92);
    p.patch(caught?red:wine,[[153,180,83],[to-width,-80,84],[to+width,-80,84]]);
    p.brace(caught?gold:red,153,180,to,-80,6,86);
    p.rect(caught?gold:red,to,-82,87,width*2,7);
  }
  if(travel>0&&travel<1){
    for(let i=0;i<24;i++){
      const k=(t*1.04+i/24)%1,u=x+95+k*355;
      const v=y-54+Math.sin(k*24)*9+(i%3)*6;
      const w=(1-k)*speed;
      p.rect(i%4?aqua:mist,u,v,262,4+64*w,2+7*w);
      if(i%4===0)spark(p,white,u,v+13,268,1+12*w);
    }
  }
  cutter(m,p,world,x,y,turn,!dark,t);
  p.rect(mist,x,y-65,276,221,5);
  if(safe>0){
    for(let j=0;j<9;j++){
      const a=tau*j/9;
      spark(p,j%2?gold:aqua,-378+Math.cos(a)*170,183+Math.sin(a)*95,285,4+safe*(10+j%5));
    }
  }
}
