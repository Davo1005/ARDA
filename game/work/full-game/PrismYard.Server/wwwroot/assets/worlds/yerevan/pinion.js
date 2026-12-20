import {mesh,box,strut,face} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

// An escapement clipped to the old clock. The spindle, porcelain tiles and
// flight path share a frame in millimetres relative to the enamel dial.
const world=([u,v,d])=>[-15.44+u/1000,1.84+v/1000,34.02-d/1000];
export const pinionKey=[world([0,0,184])];
export const pinionTiles=[[...world([-1100,-210,158]),1]];
const ink=[19,29,48],slate=[43,60,84],navy=[16,47,73],night=[9,31,51];
const brass=[185,106,42],bronze=[121,63,29],gold=[255,183,55],honey=[255,216,118],glint=[255,246,195];
const copper=[211,81,36],red=[194,39,37],orange=[248,122,33],wine=[95,25,34];
const jade=[18,133,134],lagoon=[20,182,174],mint=[124,245,207],blue=[48,103,155],pearl=[234,242,220];
const tau=Math.PI*2;
const ease=x=>x<=0?0:x>=1?1:x*x*(3-2*x);
const cache=new WeakMap();
const rod=(m,c,a,b,w)=>strut(m,c,world(a),world(b),w/1000);
const block=(m,c,x,y,d,w,h,l)=>box(m,c,...world([x,y,d]),w/1000,h/1000,l/1000);
const faces=m=>m.faces.map(({material,indices})=>({color:material,points:indices.map(i=>m.vertices[i])}));

function star(p,x,y,d,r,angle=0){
  for(let j=0;j<4;j++){
    const a=angle+j*tau/4,c=Math.cos(a)*r,s=Math.sin(a)*r;
    p.patch(j%2?honey:glint,[[x-s*.25,y+c*.25,d],[x+c,y+s,d],[x+s*.25,y-c*.25,d]]);
    p.patch(j%2?gold:brass,[[x,y,d+1],[x+c,y+s,d+1],[x+s*.25,y-c*.25,d+1]]);
  }
  p.disk(gold,x,y,d+2,r*.206,8);
}

function toothedWheel(p,x,y,d,r,n,a){
  p.disk(bronze,x,y,d,r,32);
  p.disk(honey,x,y,d+2,r*.93,32);
  p.disk(brass,x,y,d+3,r*.86,32);
  p.disk(night,x,y,d+5,r*.72,28);
  for(let j=0;j<n;j++){
    const f=a+j*tau/n,c=Math.cos(f),s=Math.sin(f);
    p.brace(gold,x+c*r*.91,y+s*r*.91,x+c*r*1.116,y+s*r*1.116,r*2.7/n,d+6);
  }
  for(let j=0;j<6;j++){
    const f=a+j*tau/6,c=Math.cos(f),s=Math.sin(f);
    p.brace(gold,x,y,x+c*r*.78,y+s*r*.78,r*.12,d+8);
  }
  p.disk(honey,x,y,d+9,r*.235);
  p.disk(ink,x,y,d+11,r*.142);
  p.brace(steel,x-6*Math.cos(a),y-6*Math.sin(a),x+6*Math.cos(a),y+6*Math.sin(a),5,d+13);
}
const steel=[112,151,167];

function dial(m,p){
  p.disk(ink,0,0,2,423,72);
  p.disk(bronze,0,0,6,414,72);
  p.disk(honey,0,0,9,398,72);
  p.disk(brass,0,0,12,386,72);
  p.disk(night,0,0,16,377,72);
  for(let i=0;i<48;i++){
    const a=i*tau/48,c=Math.cos(a),s=Math.sin(a);
    if(i%6===0)p.disk(glint,403*c,403*s,18,9,8);
    p.brace(i%4?brass:glint,351*c,351*s,370*c,370*s,i%4?5:12,20);
  }
  // A small midnight landscape behind the moving gear train.
  p.disk(navy,0,0,21,338,56);
  p.disk(blue,0,-43,24,286,48);
  p.disk(honey,117,131,27,88,34);
  p.disk(navy,146,164,30,84,34);
  for(const [x,y,r] of [[-150,180,18],[-88,225,13],[-46,116,22],[221,57,11],[0,281,16],[-253,91,13]])
    star(p,x,y,34,r);
  p.patch(ink,[[-317,-29,39],[-160,92,39],[43,-118,39],[-274,-154,39]]);
  p.patch(slate,[[-160,92,40],[-205,25,40],[-159,45,40],[-103,-15,40]]);
  p.patch(jade,[[-136,-152,41],[164,31,41],[325,-64,41],[236,-219,41]]);
  p.patch(night,[[-267,-115,44],[44,-28,44],[258,-147,44],[0,-318,44]]);
  // Hinges and bearing posts attach to the plate, not the moving leaves.
  for(const side of [-1,1]){
    block(m,bronze,286*side,0,69,42,216,66);
    for(const v of [-75,0,75])block(m,gold,286*side,v,104,51,32,15);
  }
}

function cabinet(m,p){
  // Narrow silvered panel on the left of the original bench.
  for(const k of [-1,1]){
    block(m,bronze,-1100+k*191,-678,96,56,292,104);
    block(m,gold,-1100+k*191,-592,103,82,52,128);
  }
  block(m,ink,-1100,-170,66,620,886,122);
  block(m,brass,-1100,-170,130,594,850,20);
  p.rect(glint,-1100,-170,142,561,817);
  p.rect(navy,-1100,-170,144,538,799);
  for(const k of [-1,1]){
    for(const v of [-525,182])p.disk(gold,-1100+k*229,v,151,12);
  }
  // The miniature retains the jug, copper band and arrow of the actual turn.
  for(const u of [-111,111])for(const v of [-78,78])
    p.rect(blue,-1100+u,-305+v,150,216,150);
  p.patch(pearl,[[-1221,-221,154],[-1162,-221,154],[-1165,-268,154],[-1219,-268,154]]);
  p.disk(pearl,-1193,-323,156,67,20);
  p.disk(pearl,-1145,-278,158,29,16);
  p.disk(blue,-1145,-278,159,18,16);
  p.rect(copper,-1193,-340,161,119,15);
  p.rect(pearl,-1040,-305,161,92,28);
  p.patch(pearl,[[-1004,-362,162],[-937,-305,162],[-1004,-248,162]]);
  p.rect(steel,-1100,41,151,423,267);
  p.rect([33,77,97],-1100,41,155,407,252);
  star(p,-1100,-514,165,39);
  rod(m,brass,[-1363,-614,169],[-790,-614,169],20);
  for(let i=0;i<4;i++)p.disk(i%2?brass:gold,-1162+i*41,-111,164,11);
}

function mechanism(m,p,turn,t,open){
  const motion=turn*1.11+ease(t/4.35)*4.1;
  toothedWheel(p,0,-196,55,104,18,-motion);
  toothedWheel(p,-162,-131,57,60,10,motion*1.8+.13);
  toothedWheel(p,162,-131,57,60,10,motion*1.8-.13);
  // A pair of curved shutters opens on vertical pivots. Each tapered
  // stave turns about the same hinge, leaving a clear view of the moon.
  const a=ease(t/1.26)*1.49;
  for(const side of [-1,1]){
    const leaf=panel(m,([u,v,d])=>world([side*(277+(u-277)*Math.cos(a)+d*Math.sin(a)),v,
      128+(277-u)*Math.sin(a)+d*Math.cos(a)]),-side);
    for(let j=-8;j<=8;j++){
      const y1=j*30-15,y2=j*30+15;
      const x1=Math.sqrt(275**2-y1*y1),x2=Math.sqrt(275**2-y2*y2);
      leaf.patch(j%2?navy:slate,[[0,y1,0],[x1,y1,0],[x2,y2,0],[0,y2,0]]);
      leaf.rect(j%2?steel:brass,Math.min(x1,x2)/2,y1+2,2,Math.min(x1,x2),3);
    }
    leaf.rect(gold,6,0,7,12,511);
    leaf.brace(brass,34,-161,188,0,9,10);
    leaf.brace(brass,188,0,34,161,9,10);
  }
  for(let i=0;i<3;i++){
    const x=(i-1)*89,y=-317+Math.abs(i-1)*14;
    p.disk(ink,x,y,153,36);
    p.disk(i<turn-.4?mint:brass,x,y,156,25);
    p.disk(i<turn-.4?glint:slate,x,y+2,158,14);
  }
  if(!open){
    const a=turn*tau/6;
    p.disk(ink,0,0,156,145,32);
    p.disk(brass,0,0,160,133,32);
    p.disk(wine,0,0,164,116,32);
    p.disk(turn>2.9?jade:red,0,0,168,101,30);
    p.disk(ink,0,0,170,82,30);
    for(const k of [-1,1]){
      const x=172*Math.cos(a)*k,y=-172*Math.sin(a)*k;
      p.brace(glint,0,0,x,y,30,176);
      p.disk(brass,x,y,177,43);p.disk(honey,x,y,180,30);
    }
    star(p,0,0,184,99,-a);
    p.disk(turn>2.9?mint:copper,0,0,189,16,10);
  }
}

// The wings turn at the shoulders. Each primary feather has a separate
// rachis and a later phase at the tip, held by the same brass joint.
function plumage(p,raised,side){
  const d=side>0?88:-82;
  for(let i=7;i>=0;i--){
    const angle=-.62+i*.096+raised*(.75+i*.054);
    const c=Math.cos(angle),s=Math.sin(angle);
    const feather=(u,v,h)=>[u*c-v*s-38,u*s+v*c+13,d+side*h];
    const n=242+34*Math.sin(i*.57)+i*5;
    const b=28+i*1.2,z=(8-i)*3;
    p.patch(ink,[feather(0,0,z),feather(n*.63,-b,z),feather(n+14,-4,z),feather(n*.65,b,z)]);
    p.patch([lagoon,jade,blue][i%3],[feather(0,0,z+1),feather(n*.67,-b+5,z+1),feather(n,0,z+1),feather(n*.64,b-3,z+1)]);
    p.patch(i%2?gold:honey,[feather(n*.66,3,z+2),feather(n,-2,z+2),feather(n*.76,12,z+2)]);
  }
  p.disk(ink,-37,16,d+side*30,61,16);
  p.disk(gold,-37,16,d+side*33,50,16);
  p.disk(copper,-37,16,d+side*36,37,16);
  star(p,-37,16,d+side*38,32);
}

function songbird(project,m,wave,tilt,miniature){
  const cs=Math.cos(tilt),sn=Math.sin(tilt);
  const p=panel(m,([x,y,d])=>project([x*cs-y*sn,x*sn+y*cs,d]),-1);
  if(!miniature)plumage(p,wave,-1);
  for(let j=0;j<3;j++){
    const end=-16-j*59+28*wave;
    const tip=326-j*21;
    p.patch(j===1?copper:ink,[[62,22,-16+j],[tip,end,-16+j],[tip-44,end-37,-16+j],[48,-43,-16+j]]);
    p.brace(j===1?gold:jade,88,-9,tip-25,end-12,14,1+j);
  }
  p.patch(ink,[[-146,94,6],[95,39,6],[235,-7,6],[108,-84,6],[-69,-117,6],[-156,-22,6]]);
  p.patch(jade,[[-143,85,9],[99,31,9],[213,-5,9],[96,-78,9],[-61,-104,9],[-144,-25,9]]);
  p.patch(gold,[[-134,29,15],[61,-66,15],[-61,-102,15],[-139,-32,15]]);
  p.patch(glint,[[-140,28,17],[-38,-71,17],[-82,-79,17],[-135,-26,17]]);
  for(const x of [-52,30]){
    p.brace(brass,x,-73,x-12,-130,12,20);
    p.brace(honey,x-10,-126,x-51,-134,12,24);
  }
  if(!miniature)plumage(p,wave,1);
  else p.patch(mint,[[-16,21,59],[230,78+167*wave,59],[120,-27,59]]);
  // A red ribbon in the family colours, and the matching two pale bands.
  p.brace(wine,-161,33,-65,14,37,123);
  p.brace(red,-160,40,-64,21,23,126);
  for(const i of [-101,-86])p.brace(glint,i,16,i+4,42,7,131);
  p.patch(ink,[[-144,130,123],[-94,212,123],[-104,117,123]]);
  p.patch(copper,[[-140,134,124],[-102,191,124],[-111,131,124]]);
  p.disk(ink,-134,100,134,89,22);
  p.disk(lagoon,-132,101,138,79,22);
  p.patch(jade,[[-183,133,141],[-61,104,141],[-109,37,141],[-165,47,141]]);
  p.patch(brass,[[-203,123,144],[-305,77,144],[-199,63,144]]);
  p.patch(honey,[[-201,118,147],[-301,78,147],[-199,91,147]]);
  p.disk(copper,-113,63,152,24,12);
  p.disk(glint,-162,113,153,37,16);
  p.disk(ink,-167,115,158,28,16);
  p.disk(white,-177,127,162,9);
}
const white=[255,255,249];

function flightFaces(m,p,t){
  const lift=ease((t-.32)/1.25),glide=ease((t-1.74)/2.26);
  const settle=ease((t-3.58)/.98);
  const rise=Math.sin(glide*Math.PI);
  const wave=(.52-.48*Math.cos(Math.max(0,t-.32)*9.1))*(1-settle)+settle*.49;
  const x=-497*glide;
  const y=33+rise*122+Math.sin(t*9.1)*10*(1-settle);
  // The arm extends from a pivot behind the aperture, then supports both feet.
  const perch=-Math.min(554,glide*564);
  rod(m,bronze,[0,-193,86],[perch,-132,441],25);
  rod(m,gold,[perch-93,-107,446],[perch+122,-107,446],22);
  p.disk(brass,0,-190,131,35);
  p.disk(honey,0,-190,132,21);
  if(lift>0){
    const scale=.28+.72*lift;
    const tilt=rise*-.16+.08*Math.sin(t*6.2)*(1-settle);
    songbird(([u,v,d])=>world([x+scale*u,y+scale*v,231+211*lift+d*scale]),m,wave,tilt,false);
    songbird(([u,v,d])=>world([-1110+.20*(x+250)+u*.45,17+.28*y+.45*v,203+d*.32]),m,wave,tilt,true);
    const sx=-1148+glide*196;
    p.brace(mint,sx-78,-71,sx,151,5,269);
    p.brace(steel,sx-62,-71,sx+16,151,13,270);
  }
  for(let i=0;i<9;i++){
    const u=ease((t-1.36-i*.21)/1.27);
    if(u<=0||u>=1)continue;
    star(p,-735*u,55+206*Math.sin(u*Math.PI)+42*Math.sin(i*2.1),405,26*Math.sin(Math.PI*u));
  }
  if(settle>0){
    for(const side of [-1,1])star(p,-1100+215*side,-305,182,21*settle);
    star(p,0,0,153,71*settle);
  }
}

let backdrop;
export function pinionFaces({canvas,player}){
  const {stage,level,from,elapsed=0,still}=player.pinion;
  const open=stage==="flight",end=open?4720:480;
  const ms=still?end:Math.min(end,Math.round(Math.max(0,elapsed)/40)*40);
  const previous=cache.get(canvas);
  if(previous&&previous.ms===ms&&previous.stage===stage&&previous.level===level&&previous.from===from)
    return previous.result;
  if(!backdrop){
    const m=mesh("pinion-case"),p=panel(m,world,-1);
    cabinet(m,p);dial(m,p);
    backdrop=faces(m);
  }
  const m=mesh("pinion-bird"),p=panel(m,world,-1);
  const start=from??level,turn=start+(level-start)*ease(ms/480);
  mechanism(m,p,turn,open?ms/1000:0,open);
  if(open)flightFaces(m,p,ms/1000);
  const result=backdrop.concat(faces(m));
  cache.set(canvas,{ms,stage,level,from,result});
  return result;
}
