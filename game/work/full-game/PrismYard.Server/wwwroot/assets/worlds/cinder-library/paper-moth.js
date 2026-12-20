import {box,mesh,strut} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

// The cut-paper theatre uses millimetres from the centre of the proscenium.
// Positive relief is toward the reader. One pair of wings per bookmark.
const world=([x,y,d])=>[16+x/1000,1.33+y/1000,6.75-d/1000];
const marks=[-510,0,510];
export const mothSites=marks.map(x=>world([x,-189,310]));
const soot=[12,14,32],slate=[34,30,60],claret=[85,27,51],leather=[122,47,42];
const mahogany=[67,33,39],copper=[174,92,45],brass=[218,149,62],gold=[255,192,46];
const honey=[255,217,132],ivory=[255,242,196],milk=[255,255,227],clay=[220,159,101];
const midnight=[22,33,72],indigo=[52,57,117],iris=[92,77,155],lilac=[193,146,233];
const violet=[150,86,198],mulberry=[120,42,104],rose=[225,71,91],red=[252,49,43];
const ink=[9,41,65],lapis=[27,77,133],teal=[9,114,129],jade=[22,166,158],aqua=[114,241,214];
const tau=Math.PI*2;
const ease=u=>u<=0?0:u>=1?1:u*u*(3-2*u);
const mix=(a,b,t)=>a+(b-a)*t;
const block=(m,c,x,y,d,w,h,z)=>box(m,c,...world([x,y,d]),w/1000,h/1000,z/1000);
const beam=(m,c,a,b,w)=>strut(m,c,world(a),world(b),w/1000);
const diamond=(p,c,x,y,w,h,d)=>p.patch(c,[[x-w,y,d],[x,y+h,d],[x+w,y,d],[x,y-h,d]]);
function star(p,c,x,y,r,d){
  const point=(a,v)=>[x+Math.sin(a)*v,y+Math.cos(a)*v,d];
  for(let i=0;i<5;i++){
    const a=tau*i/5;
    p.patch(c,[[x,y,d],point(a-.1*tau,r*.44),point(a,r),point(a+.1*tau,r*.44)]);
  }
}

function carpentry(m,p){
  for(const s of [-1,1]){
    for(const d of [-302,273])beam(m,mahogany,[s*750,-433,d],[s*823,-1325,d+Math.sign(d)*44],94);
    beam(m,copper,[s*788,-697,291],[s*519,-454,291],42);
    block(m,mahogany,s*945,0,-166,126,1080,541);
    block(m,copper,s*945,0,112,92,1042,25);
    block(m,claret,s*945,0,131,58,1026,18);
    for(const y of [-355,0,355])diamond(p,brass,s*945,y,21,60,146);
  }
  block(m,mahogany,0,-702,287,1595,70,69);
  block(m,mahogany,0,-451,0,1990,83,865);
  block(m,copper,0,-429,435,1930,15,12);
  block(m,mahogany,0,534,-166,2015,77,553);
  block(m,brass,0,516,113,1980,9,13);
  // A recessed night sky and a luminous moon rising above the spires.
  p.rect(midnight,0,121,-495,1930,905);
  p.rect(indigo,0,69,-477,1750,245);
  p.rect(iris,0,46,-470,1668,113);
  p.disk(indigo,-198,249,-464,161,36);
  p.disk(iris,-198,249,-459,135,36);
  p.disk(honey,-198,249,-452,111,36);
  p.disk(milk,-192,255,-447,105,36);
  for(const [x,y] of [[-235,299],[-261,256],[-192,206],[-155,285],[-224,227]])p.disk(ivory,x,y,-443,12,9);
  for(const [x,y,r] of [[-413,220,91],[-273,174,116],[-85,186,118],[62,232,90],[497,190,91]])
    p.brace(lilac,x-r,y,x+r,y+4,7,-436);
  for(let j=0;j<38;j++){
    const x=(j*151)%1131-562,y=139+((j*67)%253);
    if(Math.hypot(x+198,y-249)<142)continue;
    diamond(p,j%3?milk:honey,x,y,3+j%5,5+j%11,-426);
  }
}

const blocks=[[-622,57,122],[-508,37,99],[-390,85,134],[-243,18,118],[-96,45,131],
              [17,90,82],[124,13,126],[263,50,117],[403,87,155],[548,27,113],[638,87,87]];
function town(p,on){
  // Each lit sash replaces its own dark pane as the signal travels left.
  for(const [i,[x,y,w]] of blocks.entries()){
    const d=-392+i*4,lit=on>(10-i)/12;
    p.rect(i%3?ink:lapis,x,y-107,d,w,221);
    p.patch(i%2?slate:midnight,[[x-w*.6,y,d+1],[x,y+54,d+1],[x+w*.6,y,d+1]]);
    p.brace(i%2?iris:lapis,x-w*.61,y,x,y+54,7,d+3);
    p.rect(midnight,x+w*.24,y+29,d-2,16,54);
    if(i===8||i===2){
      p.rect(slate,x,y+69,d+2,47,91);
      p.patch(ink,[[x-32,y+114,d+4],[x,y+160,d+4],[x+32,y+114,d+4]]);
      p.rect(indigo,x,y+78,d+6,13,23);
    }
    for(let k=0;k<3;k++)for(const s of [-1,1]){
      const c=lit?((k+i+s)%3?honey:gold):((k+i)%3?indigo:lapis);
      p.rect(c,x+s*.21*w,y-32-48*k,d+5,17,27);
    }
  }
  for(let i=0;i<13;i++){
    const x=(i-6)*103,y=-26-((i*43)%87),d=-297+i*3;
    p.rect(soot,x,y-76,d,96,152);
    p.patch(i%2?ink:claret,[[x-57,y,d+2],[x-4,y+48,d+2],[x+57,y,d+2]]);
    for(const s of [-1,1])p.rect(on>(12-i)/14?gold:iris,x+21*s,y-22,d+7,14,24);
  }
}

function receiver(p,t){
  const alive=t>0;
  p.brace(brass,403,216,403,291,8,-315);
  p.disk(copper,403,238,-309,24);
  p.disk(alive?gold:teal,403,238,-306,15);
  p.rect(brass,403,269,-298,83,7);
  for(const s of [-1,1])p.rect(honey,403+s*37,275,-293,7,34);
  p.disk(alive?milk:rose,403,298,-292,12);
  if(!alive)return;
  for(let i=0;i<3;i++){
    const r=19+ease((t-i*.14)/.64)*(32+26*i);
    if(r<=19)continue;
    for(const s of [-1,1])for(let j=-2;j<2;j++){
      const at=a=>[403+s*r*Math.cos(a),298+r*Math.sin(a)];
      p.brace(i%2?honey:milk,...at(j*.29),...at((j+1)*.29),6,-290+i);
    }
  }
}

function arch(m,p){
  // Individually set pieces of hammered glass, with lead cames between
  // them. The inner arch remains open for the letter to fly through.
  const at=(i,t,d)=>[Math.cos(i*Math.PI/22)*(584+206*t),78+Math.sin(i*Math.PI/22)*(306+90*t),d];
  const palette=[teal,lapis,indigo,mulberry,iris];
  for(let i=0;i<22;i++){
    const a=at(i,0,2),b=at(i,1,2),c=at(i+1,1,2),e=at(i+1,0,2),j=Math.min(i,21-i);
    const centre=at(i+.5,.5,32);
    p.patch(claret,[b,c,[c[0],520,0],[b[0],520,0]]);
    p.patch(palette[j%5],[a,centre,b]);
    p.patch(j%2?teal:iris,[b,c,centre]);
    p.patch(j%2?lapis:mulberry,[centre,c,e]);
    p.patch(j%2?indigo:teal,[a,e,centre]);
    p.brace(soot,...a.slice(0,2),...b.slice(0,2),9,36);
    p.brace(copper,...a.slice(0,2),...e.slice(0,2),19,40);
    p.brace(gold,...a.slice(0,2),...e.slice(0,2),5,43);
    p.brace(brass,...b.slice(0,2),...c.slice(0,2),13,40);
    diamond(p,j%3?honey:aqua,centre[0],centre[1],11,18,43);
  }
  for(const s of [-1,1]){
    p.rect(slate,s*862,75,-12,143,873);
    p.rect(soot,684*s,-102,4,212,356);
    for(const x of [584,783,867])block(m,copper,x*s,14,21,23,x===867?981:390,59);
    for(let j=0;j<4;j++)diamond(p,j%2?jade:indigo,s*686,13-j*89,91,43,19);
    for(let j=0;j<4;j++){
      const x=s*(653+j*51);
      p.rect(brass,x,382-j*27,55,5,245+j*50);
      diamond(p,j%2?rose:gold,x,245-j*54,19,37,61);
    }
    for(const k of [-1,1])p.rect(gold,s*584,78+k*12,61,59,8);
  }
}

function lampRow(p,t){
  for(const i of [-1,0,1]){
    const f=ease((t-4.10+i*.35)/.26),x=334*i,y=58;
    p.rect(soot,x,y-89,-245,48,95);
    p.rect(copper,x,y-89,-241,12,76);
    p.disk(soot,x,y,-236,73,24);
    p.disk(f>0?brass:lapis,x,y,-232,62,24);
    p.disk(ink,x,y,-229,54,24);
    if(f>0){
      p.disk(gold,x,y,-222,54*f,24);
      p.disk(milk,x,y,-218,38*f,24);
      for(let k=0;k<8;k++){
        const a=k*tau/8,u=Math.cos(a),v=Math.sin(a);
        p.brace(honey,x+75*u,y+75*v,x+(75+20*f)*u,y+(75+20*f)*v,6,-199);
      }
    }
    p.rect(claret,x,y+70,-211,73,12);
    p.rect(soot,x,y+82,-205,39,17);
  }
}

function paper(m,p){
  // A sewn spine sits lower than the two bowed leaves. Gilding and
  // print follow the same curve, even at the rolled ends of a page.
  for(const s of [-1,1]){
    const sheet=(u,v,z)=>{
      const r=u/765;
      return [s*(u+v*r*.18),-368+48*Math.sin(3.18*r)+v,z+171-v*.46];
    };
    const page=panel(m,([x,y,z])=>world(sheet(x,y,z)),-s);
    for(let i=0;i<12;i++){
      const x=i*63,b=x+64;
      const leaf=(c,y,t,d)=>page.patch(c,[[x,y,d],[x,t,d],[b,t,d],[b,y,d]]);
      leaf(claret,-63,258,0);
      leaf(brass,-46,247,14);
      leaf(clay,-33,239,25);
      leaf(ivory,-4,238,42);
      leaf(honey,221,228,48);
      for(const h of [-15,-27])leaf(mahogany,h,h+4,37);
      for(let j=0;j<4;j++){
        const y=16+j*13;
        if((i+j*3)%9===0)continue;
        page.brace(j===2?leather:copper,x+7,y,b-5-(i%2)*19,y,4,58);
      }
    }
    page.rect(copper,69,98,52,15,185);
    page.rect(brass,31,104,53,22,174);
    for(let n=0;n<4;n++){
      const x=146+n*152;
      page.rect(clay,x,140,52,124,117);
      page.rect(milk,x,140,56,114,107);
      for(let j=0;j<3;j++)page.rect(copper,x,110+24*j,61,84-j*8,6);
      page.rect(leather,x,177,63,64,9);
    }
  }
  p.rect(leather,0,-268,190,37,318);
  for(const s of [-1,1]){
    p.rect(gold,s*17,-259,196,5,300);
    p.patch(red,[[0,-367,221],[s*31,-323,210],[s*36,-434,233]]);
    p.patch(red,[[0,-367,221],[s*31,-318,212],[0,-308,211]]);
  }
  p.disk(mahogany,0,-314,225,42,18);
  p.disk(gold,0,-314,228,33,18);
  // The fifth volume's gilt seal remains visible after the letter leaves.
  for(const s of [-1,1])p.brace(claret,s*15,-297,0,-332,9,236);
}

function wing(m,at,side,fold,kind,beat){
  // Rotate the paper about the thorax. Layers sit on the rotating plane,
  // so spots and veins follow the wing when viewed nearly edge-on.
  const a=Math.cos(fold),b=Math.sin(fold);
  const p=panel(m,([x,y,d])=>at([side*(x*a-d*b),y,x*b+d*a]),-side);
  const lining=kind===0?mulberry:kind===1?teal:indigo;
  const silk=kind===0?rose:kind===1?jade:iris;
  const shape=(color,z,pts)=>p.patch(color,pts.map(([x,y])=>[x,y,z]));
  const base=[9,-8,7],tail=[111+beat*13,-161,4];
  p.patch(soot,[base,[57,-116,7],tail,[168,-54,7],[166,21,7]]);
  p.patch(lining,[[26,-14,13],[71,-95,20],[101,-128,11],[153,-45,19],[131,5,14]]);
  p.patch(milk,[[83,-86,23],tail,[122,-89,18]]);
  p.patch(silk,[[21,-7,22],[122,-76,27],[148,-24,17]]);
  p.disk(ink,101,-60,28,30,12);
  p.disk(honey,101,-60,31,22,12);
  p.disk(rose,101,-60,34,14,12);
  // Kite-shaped forewing, knife fold and bright enamel leading edge.
  shape(soot,38,[[4,-18],[11,55],[140,142],[247,146],[211,38],[165,-16]]);
  shape(milk,42,[[14,0],[20,48],[139,130],[235,134],[192,42],[155,-4]]);
  shape(lining,46,[[26,9],[50,59],[156,121],[211,122],[181,40],[134,5]]);
  p.patch(silk,[[25,8,50],[54,60,57],[145,119,50]]);
  p.patch(brass,[[20,10,57],[148,11,54],[158,-7,53]]);
  for(let j=0;j<4;j++){
    const x=179+13*j,y=20+j*33;
    p.disk(j%2?ink:gold,x,y,52,7,7);
  }
  p.brace(ink,37,20,143,73,6,58);
  p.disk(soot,135,63,62,58,20);
  p.disk(kind===1?ink:midnight,135,63,64,51,20);
  if(kind===1)star(p,gold,135,62,49,69);
  if(kind===0){
    p.disk(milk,135,63,68,39,20);
    p.disk(midnight,151,74,71,32,20);
  }
  if(kind===2){
    diamond(p,aqua,135,63,40,47,69);
    diamond(p,indigo,135,63,18,22,73);
  }
}

function moth(m,x,y,z,size,roll,fold,kind,flap){
  const c=Math.cos(roll),s=Math.sin(roll);
  const at=([u,v,d])=>world([x+size*(u*c-v*s),y+size*(u*s+v*c),z+size*d]);
  const p=panel(m,at,-1);
  for(const sign of [-1,1]){
    wing(m,at,sign,fold,kind,flap);
    p.brace(soot,5*sign,69,30*sign,106,7,75);
    p.brace(soot,30*sign,106,54*sign,119,6,78);
    p.disk(gold,54*sign,119,82,9,7);
  }
  p.patch(soot,[[-19,49,73],[-14,-78,73],[0,-107,73],[14,-78,73],[19,49,73]]);
  p.rect(brass,0,-14,80,17,129);
  p.disk(ink,0,53,84,23,12);
  p.disk(honey,0,55,87,14,10);
  // A folded radio schedule bound with crimson thread.
  p.rect(leather,0,-9,86,64,66);
  p.rect(ivory,0,-9,88,54,56);
  for(let j=0;j<3;j++)p.rect(ink,-4+j*3,11-j*13,91,32-j*3,5);
  p.rect(red,0,-27,95,59,8);
  p.disk(claret,0,-24,97,9);
}

function watch(p,turn,catching){
  // A rotating violet pane deflects the guard's scan into the lead frame.
  const u=-468,y=126;
  p.brace(claret,-721,y,u,y,21,155);
  p.brace(red,-721,y,u,y,10,159);
  const v=mix(568,-510,turn),w=mix(y,266,turn);
  p.brace(claret,u,y,v,w,15,155);
  p.brace(red,u,y,v,w,8,158);
  p.disk(turn?gold:red,v,w,163,12);
  for(const k of [-1,1]){
    p.brace(brass,u,y+68*k,u-104,y+99*k,11,165);
    p.disk(honey,u-104,y+99*k,171,10);
  }
  const a=35+39*turn;
  diamond(p,ink,u,y,a+12,91,172);
  diamond(p,lilac,u,y,a,79,179);
  for(const k of [-1,1]){
    p.patch(k>0?violet:mulberry,[[u,y+71*k,182],[u-a+7,y,186],[u,y,201]]);
    p.patch(k>0?indigo:iris,[[u,y+71*k,182],[u+a-7,y,186],[u,y,201]]);
  }
  p.brace(milk,u-a+13,y-22*turn,u+a-13,y+22*turn,7,209);
  p.disk(turn===1?aqua:rose,u,y,213,13);
  // Iron iris and a chipped ceramic brow on the left jamb.
  p.disk(soot,-696,y,79,124,12);
  p.disk(copper,-696,y,84,111,12);
  p.disk(ink,-696,y,88,96,16);
  for(let j=0;j<8;j++){
    const b=tau*j/8;
    p.disk(honey,-696+105*Math.cos(b),y+105*Math.sin(b),91,7,6);
  }
  diamond(p,mulberry,-696,y,109,67,169);
  p.disk(red,-696,y,173,54,20);
  p.disk(soot,-686,y,180,31,16);
  p.disk(milk,-674,y+10,183,10);
  if(catching>0){
    const r=59*catching;
    p.disk(soot,-64,126,392,r*1.3,12);
    for(const s of [-1,1])p.brace(red,-64-r,126-s*r,-64+r,126+s*r,23,396);
  }
}

function flight(m,p,t){
  // Three distinct beats. Lift off the gutter, bank past the glass and
  // settle on the antenna. The way back out of the beam is physically open.
  const pose=clock=>{
    const rise=ease(clock/1.28),slip=ease((clock-.9)/1.04),arc=ease((clock-1.45)/1.76);
    const bank=ease((clock-2.25)/1.22),stop=ease((clock-3.12)/.58);
    const air=ease(clock/.39)*(1-stop);
    const flap=Math.sin(tau*clock*(2.15+.14*clock))*air;
    return {x:-118*rise+189*slip+332*arc,
      y:-63+142*rise+145*slip+64*arc-27*stop+21*flap+43*Math.sin(tau*bank),
      d:245+66*rise-429*slip-181*arc,angle:.4*rise-.86*slip+.56*arc-.1*stop,
      size:1.17+.14*rise-.49*slip-.56*arc,flap,fold:.18+.51*air+.47*flap+.33*stop};
  };
  for(let i=0;i<14;i++){
    const a=t-(i+1)*.061;
    if(a<.24||a>3.35)continue;
    const q=pose(a);
    const r=(14-i)*.83;
    diamond(p,i%3?honey:milk,q.x+15*Math.cos(i*3),q.y+13*Math.sin(i*2.4),r,r*1.52,q.d-5);
  }
  const q=pose(t);
  moth(m,q.x,q.y,q.d,q.size,q.angle,q.fold,1,q.flap);
}

function perform(m,p,{stage,slot=0},t){
  const ready=stage==="ready",bad=stage==="caught",sent=stage==="sent";
  const selecting=stage==="fold"||stage==="wrong";
  const arrival=sent?t:0;
  lampRow(p,arrival);
  receiver(p,Math.max(0,arrival-3.49));
  watch(p,sent?1:stage==="shield"?ease(t/1.38):0,bad?ease((t-.75)/.45):0);
  if(sent){
    flight(m,p,t);
    return;
  }
  const opening=selecting?0:ready?ease(t/1.45):1;
  const shrink=ready?ease(t/.7):opening;
  if(shrink<1){
    for(const i of [0,2])moth(m,marks[i],-189-52*shrink,310-116*shrink,
      .78*(1-shrink),0,.18+.95*shrink,i,0);
  }
  const seized=bad?ease(t/.81):0,flutter=Math.sin(opening*Math.PI);
  moth(m,-64*seized,-189+126*opening+189*seized,310-65*opening,
    .78+.39*opening-.24*seized,.28*seized,.18+.87*flutter+.68*seized,1,flutter);
  if(stage==="wrong"&&t>0){
    const x=marks[slot],r=51*ease(t/.36);
    p.disk(soot,x,-189,464,r*1.5,12);
    for(const s of [-1,1])p.brace(red,x-r,-189-r*s,x+r,-189+r*s,23,470);
  }
}

function faces(m){
  return m.faces.map(({material,indices})=>({color:material,points:indices.map(i=>m.vertices[i])}));
}
const durations={fold:0,wrong:360,ready:1450,caught:1200,shield:1380,sent:4800};
let cabinet,unlit;
const cache=new WeakMap();
function letter({player,canvas}){
  const {stage,slot,still,elapsed=0}=player.paperMoth;
  const end=durations[stage]??0;
  const ms=still||elapsed>=end?end:Math.floor(Math.max(0,elapsed)/40)*40;
  const prior=cache.get(canvas);
  if(prior&&prior.stage===stage&&prior.slot===slot&&prior.ms===ms)return prior.result;
  if(!cabinet){
    const art=mesh("lantern"),p=panel(art,world,-1);
    carpentry(art,p);
    arch(art,p);
    paper(art,p);
    cabinet=faces(art);
    const homes=mesh("lantern-town");
    town(panel(homes,world,-1),0);
    unlit=cabinet.concat(faces(homes));
  }
  const m=mesh("lantern-flight"),p=panel(m,world,-1);
  const lights=stage==="sent"?ease((ms-3620)/1110):0;
  if(lights)town(p,lights);
  perform(m,p,player.paperMoth,ms/1000);
  const result=(lights?cabinet:unlit).concat(faces(m));
  cache.set(canvas,{stage,slot,ms,result});
  return result;
}

export function withPaperMoth(scene){
  return {...scene,mothSites,viewFaces(camera,eye,context){
    const prior=scene.viewFaces?.(camera,eye,context);
    if(context.active||!context.player?.paperMoth)return prior;
    const flightFaces=letter(context);
    return prior?.length?prior.concat(flightFaces):flightFaces;
  }};
}
