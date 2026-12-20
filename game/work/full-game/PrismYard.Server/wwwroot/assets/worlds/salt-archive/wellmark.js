import {box,mesh,strut} from "../../depot/geometry.js";
import {makeDrawell} from "./drawell.js";
import {panel} from "../../depot/panel.js";

// The survey is pinned to a slanting mahogany board. Coordinates are mm
// on the elevation. Positive relief stands proud of the printed contours.
const project=([x,y,d])=>[6.6+x*.001,1.33+y*.001,21.88+(.32*y-d)*.001];
const sites=[-520,0,520];
export const wellSites=sites.map(x=>project([x,95,50.4]));
const ink=[21,46,55],bay=[13,79,88],pine=[13,109,102],sage=[71,157,131],sea=[56,169,183];
const paper=[255,237,188],white=[255,255,228],ochre=[231,182,104],shade=[187,135,81],sand=[245,210,151];
const wood=[85,48,42],cherry=[137,56,36],rust=[184,68,31],fox=[244,98,27],sun=[255,181,55];
const deep=[5,87,129],blue=[7,205,245],surf=[175,255,247],alarm=[245,43,34];
const tau=2*Math.PI;
const smooth=u=>u<=0?0:u>=1?1:u*u*(3-2*u);
const line=(p,color,path,width,d)=>{
  for(let i=1;i<path.length;i++)p.brace(color,...path[i-1],...path[i],width,d);
};
function fan(p,color,x,y,r,n,d){
  for(let i=0;i<n;i++){
    const a=i*tau/n;
    p.brace(color,x+.61*r*Math.cos(a),y+.61*r*Math.sin(a),x+r*Math.cos(a),y+r*Math.sin(a),5,d);
  }
}
function perch(m,p){
  for(const s of [-1,1]){
    const x=6.6+s*.7;
    for(const side of [-1,1])strut(m,wood,[x,.012,21.75+side*.36],[x,.946,21.72],.077,.085);
    box(m,ochre,x,.763,21.675,.09,.061,.086);
    box(m,wood,x,.906,21.67,.154,.094,.7);
  }
  box(m,wood,6.6,.488,21.667,1.42,.068,.07);
  box(m,wood,6.6,.876,21.69,1.86,.098,.72);
  box(m,shade,6.6,.929,21.69,1.86,.026,.72);
  box(m,ochre,6.6,.88,21.324,1.85,.015,.012);
  // Sloped paper, walnut rails, mitred brass corner guards and registration ticks.
  p.rect(wood,0,4,-28,1690,932);
  p.rect(shade,0,4,-22,1654,898);
  p.rect(ink,0,4,-16,1606,872);
  p.rect(paper,0,4,-8,1574,846);
  for(const s of [-1,1]){
    p.rect(bay,s*758,5,-4,5,788);
    p.rect(bay,0,5+s*394,-4,1520,5);
    for(const v of [-1,1]){
      p.rect(cherry,803*s,v*405,2,78,87);
      p.rect(sun,803*s,v*405,5,66,74);
      p.disk(wood,s*803,v*405,7,17);
      p.disk(ochre,s*803,v*405,9,10);
      p.brace(ink,s*798,v*400,s*808,v*410,5,11);
    }
    for(let j=-11;j<=11;j++)p.rect(shade,60*j,s*378,1,5,j%3?10:21);
  }
  for(const x of [-302,300]){
    p.rect(sand,x,0,-4,16,752);
    p.rect(white,x+10,0,-2,6,752);
  }
}
function ridge(p,x,y,r,side){
  const at=(a,b,d)=>[x+a*r,y+b*r,d];
  const peak=at(0,1,45),toe=at(-.83,0,12),edge=at(.92,.05,13),fold=at(.24,.048,27);
  p.patch(side?sage:ochre,[toe,fold,peak]);
  p.patch(side?bay:rust,[fold,edge,peak]);
  const notch=at(-.19,.54,46);
  p.patch(white,[at(-.46,.49,35),notch,peak]);
  p.patch(white,[notch,at(.18,.37,41),at(.36,.65,37),peak]);
  for(let i=0;i<3;i++){
    const h=i*.101;
    p.patch(side?sea:sand,[at(-.55+h,.1+h,34),at(.18,.16+h,38),at(.18,.11+h,39)]);
  }
}
function cypress(p,x,y,s,d){
  p.rect(wood,x,y+.27*s,d,.09*s,.58*s);
  p.patch(pine,[[x-s*.28,y+.19*s,d],[x,y+s,d],[x,y+.1*s,d+13]]);
  p.patch(bay,[[x,y+.1*s,d+13],[x,y+s,d],[x+s*.28,y+.3*s,d]]);
}
function village(p){
  for(const [x,y,r] of [[-691,-230,146],[-631,-105,139],[-464,-131,100],[-318,-180,94],[-374,-304,75]])cypress(p,x,y,r,23);
  for(const [x,y,s] of [[-563,-168,75],[-453,-169,49],[-654,-229,57],[-551,-271,67],[-425,-248,60]]){
    const at=(u,v,d)=>[x+u*s,y+v*s,d];
    const b=at(.55,.04,91),a=at(-.55,.04,91),e=at(.55,1,91),f=at(-.55,1,91),peak=at(0,1.61,108);
    p.patch(white,[a,b,e,f]);p.patch(sand,[at(.55,.04,91),at(1.05,.23,64),at(1.05,1.11,64),e]);
    p.patch(sun,[f,e,peak]);
    p.patch(rust,[peak,at(.55,1.73,75),at(1.24,1,74),at(.65,.93,115)]);
    for(const k of [-1,1])p.brace(cherry,x,y+1.63*s,x+.71*k*s,y+.91*s,11,118);
    p.rect(ink,x-.15*s,y+.34*s,102,s*.29,s*.64);
    p.rect(bay,x+.26*s,y+.68*s,102,s*.24,s*.26);
    p.disk(bay,x,y+1.2*s,109,s*.11,6);
    p.brace(wood,x-s*.64,y,x+s*.58,y,5,116);
  }
  for(const x of [-700,-616,-527,-427]){
    p.brace(shade,x,-327,x+51,-327,7,15);
    p.brace(shade,x+19,-339,x+67,-339,5,15);
  }
}
function mill(p){
  const x=-285,y=229;
  p.patch(sand,[[x-62,62,41],[x+65,62,41],[x+34,211,41],[x-34,211,41]]);
  p.patch(white,[[x-62,62,44],[x,62,61],[x,224,61],[x-34,211,44]]);
  p.patch(rust,[[x-53,206,66],[x,274,75],[x+54,206,66]]);
  p.rect(ink,x,93,71,31,62);
  for(let i=0;i<4;i++){
    const a=.58+i*tau/4,u=Math.cos(a),v=Math.sin(a);
    const at=(r,s,d)=>[x+u*r-v*s,y+v*r+u*s,d];
    p.patch(bay,[at(37,0,93),at(46,23,100),at(135,36,110),at(135,-4,98)]);
    p.brace(wood,x,y,x+u*139,y+v*139,11,114);
    for(let j=0;j<3;j++){
      const b=78+j*19;
      p.brace(sand,...at(b,6,0).slice(0,2),...at(b,26,0).slice(0,2),5,118);
    }
  }
  p.disk(ink,x,y,124,24);p.disk(sun,x,y,129,14);
}

// The folded runner has a white tail tip and a separate dark paper reverse.
function runner(p){
  const a=[522,-159,54],b=[406,-257,46],c=[584,-284,76],d=[494,-220,92];
  p.patch(rust,[a,b,d]);p.patch(fox,[a,d,c]);p.patch(cherry,[b,c,d]);
  p.patch(white,[b,d,[476,-309,77]]);
  p.patch(fox,[a,c,[550,-324,84]]);
  p.patch(rust,[[484,-233,98],[523,-225,93],[494,-308,96]]);
  p.patch(white,[[461,-260,83],[484,-271,104],[476,-307,106]]);
  p.patch(ink,[[484,-291,112],[493,-322,114],[455,-322,112]]);
  p.patch(ink,[[546,-290,81],[569,-328,89],[525,-327,87]]);
  const root=[564,-274,73],tip=[695,-66,46],joint=[652,-202,86];
  p.patch(rust,[root,[674,-243,51],joint]);
  p.patch(fox,[root,[592,-153,68],joint]);
  p.patch(fox,[[592,-153,68],[674,-243,51],[692,-139,63]]);
  p.patch(white,[[592,-153,75],tip,[692,-139,65],[650,-179,93]]);
  const ear=[489,-55,112],chin=[325,-196,147],jaw=[430,-241,156];
  p.patch(cherry,[[355,-91,105],[373,-162,125],[429,-129,122]]);
  p.patch(rust,[ear,[455,-154,149],[522,-178,119]]);
  p.patch(ink,[ear,[484,-140,153],[512,-146,137]]);
  p.patch(fox,[[365,-140,137],chin,[455,-154,149],ear]);
  p.patch(white,[chin,jaw,[498,-171,152],[455,-154,149]]);
  p.patch(fox,[ear,[455,-154,149],[498,-171,152]]);
  p.patch(sun,[[482,-96,148],[467,-142,154],[489,-146,156]]);
  p.patch(ink,[[319,-195,158],[348,-181,159],[342,-208,162]]);
  p.brace(ink,380,-162,407,-158,10,155);
  p.brace(bay,437,-238,505,-206,20,161);
  for(const s of [0,14])p.brace(white,456+s,-241+s*.45,446+s,-222+s*.45,6,165);
}

const bed=[[509,38],[464,-23],[368,-39],[269,-132],[173,-130],[88,-214],
           [-38,-231],[-153,-164],[-217,-195],[-315,-237]];
function relief(m,p){
  perch(m,p);
  // Two cancelled blue survey runs stop high on the salt flats.
  for(const path of [[[-751,53],[-669,89],[-613,71],[-550,100]],
                     [[-114,394],[-93,314],[-5,266],[0,127]]]){
    line(p,bay,path,25,4);line(p,sea,path,13,7);
  }
  // Split banks of the old village channel. Dashes occupy the dry bed.
  for(const k of [-1,1])line(p,cherry,bed.map(([x,y])=>[x,y+k*20]),8,4);
  for(let i=1;i<bed.length;i++){
    const [x,y]=bed[i-1],[u,v]=bed[i];
    p.brace(rust,x*.89+u*.11,y*.89+v*.11,x*.11+u*.89,y*.11+v*.89,20,8);
  }
  for(const [x,y] of bed)p.disk(ochre,x,y,11,7,6);
  // Where the east road meets the foothills.
  for(const path of [[[-752,-255],[-605,-211],[-437,-204],[-249,-79],[-285,60]],
                     [[-458,-310],[-137,-313],[146,-284],[403,-331],[665,-324],[742,-282]],
                     [[162,394],[214,220],[152,89],[226,28],[351,68]]]){
    line(p,shade,path,16,2);line(p,white,path,7,4);
  }
  p.disk(sun,508,287,6,79,26);
  for(const [x,y,s,i] of [[-589,219,113,1],[-486,216,146,0],[-389,176,124,1],
                           [84,224,105,0],[414,210,159,0],[632,177,154,1],
                           [556,200,126,0],[305,137,105,1]])ridge(p,x,y,s,i);
  for(const [x,y] of [[-713,167],[-674,192],[-385,32],[-182,72],[217,65],[704,50],[657,24],[161,-259]])
    cypress(p,x,y,74,22);
  for(const [x,y] of [[143,334],[197,363],[251,328],[-693,-61],[-643,-38]])
    line(p,ink,[[x-20,y+10],[x,y],[x+20,y+10]],7,20);
  // Etched compass and a hand-drawn scale.
  const x=-687,y=302;
  p.disk(paper,x,y,55,68,20);
  p.band(bay,x,y,55,50,58,59,20);
  fan(p,bay,x,y,62,8,61);
  for(const k of [-1,1]){
    p.patch(k<0?ink:rust,[[x-13,y,63],[x+13,y,63],[x,y+k*68,63]]);
    p.patch(k<0?shade:bay,[[x,y-11,64],[x,y+11,64],[x+k*48,y,64]]);
  }
  p.disk(sun,x,y,67,9);
  // The salt panners' stepped fields are engraved on the sheet.
  for(const [x,y] of [[-142,-49],[161,-19]]){
    for(let j=0;j<5;j++)line(p,shade,[[x-80,y-11*j],[x-32,y+13-11*j],[x+44,y+13-11*j],[x+68,y-11*j]],4,10);
  }
  for(let j=0;j<12;j++)p.rect(j%2?wood:ochre,(j-5.5)*26,-344,15,26,13);
  mill(p);
  village(p);
  runner(p);
  for(const [i,u] of sites.entries()){
    const h=95;
    p.disk(ink,u,h,23,98,32);
    p.disk(i===2?fox:sea,u,h,30,89,32);
    p.disk(paper,u,h,42,71,32);
    p.band(ink,u,h,60,55,45,49,24);
    for(const side of [-1,1]){
      p.rect(white,u+side*80,h,50,16,8);p.rect(white,u,h+side*80,50,8,16);
    }
  }
}

function censor(p,open){
  if(open>=1)return;
  const y=-163+open*128;
  for(const j of [-1,0,1]){
    const x=129+35*j;
    p.brace(ink,x-19,y-66+16*j,x+20,y+63+16*j,30,46);
  }
  p.patch(alarm,[[52,y,50],[126,y+38,51],[201,y,51],[126,y-38,51]]);
  p.disk(ink,126,y,54,26,12);
  p.disk(white,126,y,58,12);
}

function raiseWell(p,t){
  const lift=smooth(t/.66),flow=smooth((t-.75)/2.63);
  if(!lift)return;
  // Mortared drum in perspective. Its rim is an ellipse on the map.
  const at=(a,h)=>[520+85*lift*Math.sin(a),95+lift*(h-24*Math.cos(a)),110+lift*44*Math.cos(a)];
  for(let j=-5;j<5;j++){
    const a=j*tau/20,b=(j+1)*tau/20;
    for(const h of [-54,-24]){
      p.patch(j===-5||j===4?wood:(j+Math.round(h/30))%2?ochre:shade,[at(a,h),at(b,h),at(b,h+30),at(a,h+30)]);
      p.brace(wood,...at(a,h).slice(0,2),...at(b,h).slice(0,2),4*lift,158);
    }
    p.patch(sun,[at(a,6),at(b,6),at(b,22),at(a,22)]);
  }
  const ellipse=(c,w,h,y,d)=>p.patch(c,Array.from({length:24},(_,i)=>{
    const a=tau*i/24;
    return [520+lift*w*Math.sin(a),95+lift*(y+h*Math.cos(a)),d];
  }));
  ellipse(ink,81,23,22,164);
  ellipse(t<.55?deep:blue,70,16,22,168);
  const local=(x,y,d)=>[520+x*lift,95+y*lift,d];
  const stick=(c,a,b,w,d)=>p.brace(c,...local(...a,d).slice(0,2),...local(...b,d).slice(0,2),w*lift,d);
  for(const side of [-1,1]){
    stick(wood,[side*68,1],[side*68,153],19,176);
    stick(sun,[side*67,1],[side*67,153],8,179);
  }
  stick(ink,[-90,100],[128,100],17,182);
  const angle=tau*2.32*smooth((t-.45)/2.43);
  for(let j=-3;j<=3;j++)stick(j%2?shade:ochre,[j*7,87],[j*7+5,113],8,185);
  const end=[128+32*Math.cos(angle),100+32*Math.sin(angle)];
  stick(fox,[128,100],end,15,186);
  p.disk(ink,...local(...end,189),16*lift);
  p.disk(sun,...local(...end,194),9*lift);
  const h=29+(1-Math.cos(angle))*.5*40;
  stick(wood,[0,91],[0,h],5,186);
  p.patch(bay,[local(-16,h-12,190),local(16,h-12,190),local(22,h+18,194),local(-22,h+18,194)]);
  stick(surf,[-17,h+16],[17,h+16],6,199);
  p.patch(cherry,[local(-112,135,174),local(23,208,156),local(117,139,175)]);
  p.patch(fox,[local(-112,135,174),local(23,208,156),local(-26,129,197)]);
  stick(ink,[-106,134],[114,134],11,204);
  stick(sun,[-9,179],[13,179],8,206);
  if(flow===0)return;
  const path=[[520,109],[520,64],...bed];
  for(let i=1;i<path.length;i++){
    const stage=Math.min(1,flow*(path.length-1)-i+1);
    if(stage<=0)break;
    const [x,y]=path[i-1],[u,v]=path[i],a=x+stage*(u-x),b=y+stage*(v-y);
    const d=i<3?213:24;
    p.brace(deep,x,y,a,b,34,d);p.disk(deep,a,b,d,17);
    p.brace(blue,x,y,a,b,21,d+3);p.disk(blue,a,b,d+3,10);
    const f=(t*1.55+i*.3)%1;
    if(f<stage)p.disk(surf,x+f*(u-x),y+f*(v-y),d+5,5,6);
  }
  // The last fold is the village cistern. Its spray rises only on arrival.
  const h2=smooth((t-3.21)/.56);
  if(h2===0)return;
  p.disk(deep,-315,-237,50,42*h2,14);
  p.disk(blue,-315,-237,54,31*h2,14);
  for(const s of [-1,1]){
    const arc=[];
    for(let i=0;i<=9;i++){
      const u=i/9;
      arc.push([-315+s*73*u*h2,-237+79*(4*u*(1-u)+u*.29)*h2]);
    }
    line(p,deep,arc,13,61);
    line(p,blue,arc,7,64);
    p.disk(surf,...arc[9],67,8*h2,7);
  }
}

function faces(m){
  return m.faces.map(({material,indices})=>({color:material,points:indices.map(i=>m.vertices[i])}));
}

let paperFaces;
const cached=new WeakMap();
function drawSheet({player,canvas}){
  const {stage,slot=0,elapsed=0,still}=player.survey;
  const last=stage==="water"?95:stage==="wrong"?9:0;
  const tick=still?last:Math.min(last,Math.round(Math.max(0,elapsed)*.025));
  const previous=cached.get(canvas);
  if(previous && previous.stage===stage && previous.slot===slot && previous.tick===tick)return previous.sheet;
  if(!paperFaces){
    const art=mesh("wellmark");
    relief(art,panel(art,project,-1));
    paperFaces=faces(art);
  }
  const m=mesh("wellmark-motion"),p=panel(m,project,-1),t=tick/25;
  censor(p,stage==="water"?smooth((t-1.63)/.48):0);
  if(stage==="water")raiseWell(p,t);
  if(stage==="wrong"&&tick>0){
    const w=48*smooth(t/.34),x=sites[slot];
    for(const s of [-1,1]){
      p.brace(cherry,x-w,95-w*s,x+w,95+w*s,32,65);
      p.brace(alarm,x-w,95-w*s,x+w,95+w*s,21,69);
    }
  }
  const sheet=paperFaces.concat(faces(m));
  cached.set(canvas,{stage,slot,tick,sheet});
  return sheet;
}

export function withWellmark(scene){
  const orchard=makeDrawell(project,perch,runner);
  return {...scene,wellSites,seedPackets:orchard.packets,orchardWheel:[orchard.wheelSite],viewFaces(camera,eye,context){
    const prior=scene.viewFaces?.(camera,eye,context);
    if(context.active || !context.player?.survey)return prior;
    const stage=context.player.survey.stage;
    const sheet=stage==="packets" || stage==="sealed" || stage==="wheel" || stage==="harvest"
      ? orchard.draw(context) : drawSheet(context);
    return prior?.length?prior.concat(sheet):sheet;
  }};
}
