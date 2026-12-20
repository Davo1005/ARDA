import {box,mesh,strut} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";
import {butterfly} from "./sunshower.js";

// Front of the specimen cabinet, looking south from the seed pocket.
// Signed distances follow the viewer's right, up, and out of the cabinet.
const xyz=(x,y,z)=>[-5.5-x,1.33+y,11.46+z];
const tau=2*Math.PI,soft=t=>t<0?0:t>1?1:t*t*(3-2*t);
const ink=[8,26,43],deep=[5,53,68],slate=[30,78,92],teal=[19,136,136];
const copper=[174,94,45],brass=[243,164,58],gold=[255,212,99],ivory=[255,245,196];
const blue=[20,115,166],ice=[112,236,252],foam=[202,255,240],spruce=[1,84,71];
const jade=[11,153,114],lime=[162,230,91],mint=[106,255,184],scarlet=[247,59,49];
const plum=[118,24,80],rose=[225,46,111],pink=[255,114,148],silk=[255,207,188];
const plants=[[-.73,.09,.122],[-.397,.231,.154],[0,.058,.228],[.403,.249,.146],[.742,.075,.132]];
const centres=[-2,-1,0,1,2].map(i=>i*.416);
export const seedSites=centres.map(x=>xyz(x,-.164,.2));

// Raised enamel on the five brass plungers and the three punched tags.
function numeral(p,n,x,y,d,r,tone){
  const bars=["bc","abged","abgcd","fgbc","afgcd"][n];
  for(const [i,b] of ["a","g","d"].entries())if(bars.includes(b))
    p.rect(tone,x,y+(1-i)*r,d,1.14*r,.255*r);
  for(const [i,b] of ["f","b","e","c"].entries())if(bars.includes(b))
    p.rect(tone,x+(i%2?.515:-.515)*r,y+(i<2?.5:-.5)*r,d,.255*r,.92*r);
}

function casework(m,p){
  box(m,ink,...xyz(0,0,0),2.346,1.269,.058);
  p.rect(deep,0,0,.036,2.243,1.18);
  for(const side of [-1,1]){
    box(m,copper,...xyz(side*1.128,0,.065),.078,1.25,.088);
    p.rect(gold,side*1.135,0,.119,.018,1.19);
    box(m,slate,...xyz(0,side*.574,.063),2.245,.105,.098);
    p.rect(brass,0,side*.616,.117,2.273,.017);
    for(const end of [-1,1]){
      const x=1.129*side,y=.566*end;
      p.disk(copper,x,y,.124,.067,8);
      p.disk(gold,x,y,.132,.041,10);
      p.brace(ink,x-.018,y-.016,x+.018,y+.016,.014,.137);
    }
    for(let j=0;j<7;j++)p.rect(teal,side*(.998-j*.069),.572,.12,.036,.022);
  }
  // The scanner keeps eight lamps even after the compartment opens.
  p.rect(ink,0,.572,.124,.88,.088);
  for(let j=0;j<8;j++){
    const x=(j-3.5)*.103;
    p.rect(teal,x,.572,.131,.076,.043);
    p.rect(mint,x,.572,.134,.052,.023);
  }
  p.rect(ink,0,-.575,.131,.275,.075);
  p.rect(gold,-.061,-.575,.137,.017,.055);
  for(const s of [-1,1])p.brace(gold,-.011,-.575+s*.026,.053,-.575-s*.026,.015,.137);
}

function cipher(m,{order,count,error},t,slide){
  if(slide>=1)return;
  // Both shutters hinge towards the visitor. The final quarter turn
  // takes the panels into the brass lips above and below the bed.
  const a=slide*Math.PI*.5,c=Math.cos(a),s=Math.sin(a);
  function shutter(side){
    const hinge=side*.521;
    return panel(m,([x,y,z])=>xyz(x,hinge+(y-hinge)*c+side*(z-.126)*s,
      .126+(z-.126)*c-side*(y-hinge)*s),1);
  }
  let p=shutter(1);
  p.rect(ink,0,.31,.126,2.159,.42);
  for(const s of [-1,1]){
    const x=s*.844;
    p.rect(slate,x,.319,.132,.379,.29);
    for(let j=0;j<3;j++){
      const v=x+(j-1)*.092;
      p.brace(teal,v-.037,.388,v+.027,.31,.022,.139);
      p.brace(teal,v+.027,.31,v-.037,.232,.022,.139);
    }
  }
  for(const [i,n] of order.entries()){
    const x=(i-1)*.402,y=.303,lit=i<count;
    p.rect(lit?mint:brass,x,y,.14,.323,.337);
    p.rect(lit?spruce:ink,x,y,.146,.287,.297);
    p.rect(i===count?gold:lit?mint:teal,x,.445,.151,.252,.014);
    numeral(p,n,x,y,.158,.091,lit?mint:ivory);
    if(i<2){
      const a=x+.197;
      p.patch(brass,[[a-.013,.331,.149],[a+.018,y,.149],[a-.013,.275,.149]]);
    }
  }
  p=shutter(-1);
  p.rect(slate,0,-.209,.124,2.159,.62);
  p.rect(ink,0,-.167,.13,2.15,.09);
  for(const [i,x] of centres.entries()){
    const lit=order.slice(0,count).includes(i),wrong=error===i && t<.54;
    const d=lit?.164:.196,y=-.164,r=wrong?.172+.006*Math.sin(21*t):.172;
    p.disk(ink,x,y-.026,.137,r*1.1,22);
    p.band(copper,x,y,.882*r,r,.144,d,24);
    p.band(lit?mint:brass,x,y,.803*r,.929*r,d,d+.004,24);
    p.disk(wrong?scarlet:lit?spruce:deep,x,y,d+.007,.808*r,24);
    numeral(p,i,x,y,d+.012,r*.483,lit?mint:ivory);
    p.rect(ink,x,-.412,.145,.214,.056);
    p.rect(lit?mint:wrong?scarlet:blue,x,-.412,.151,.178,.026);
  }
}

function blade(p,x,y,z,w,h,d,shade,light){
  const at=(a,b,f)=>[x+a*w-b*h,y+a*h+b*w,z+f*d];
  const root=at(0,0,0),tip=at(1,0,.38),ridge=at(.52,0,1.1);
  for(const k of [-1,1]){
    const edge=at(.44,.251*k,.58);
    p.patch(k<0?shade:light,[root,edge,ridge]);
    p.patch(k<0?shade:light,[ridge,edge,tip]);
  }
}
function flower(m,p,x,y,r,i,slot,t){
  const age=t-.78-slot*.237;
  const growth=soft(age/.99);
  if(!growth)return;
  const start=.92*x,bend=.065*Math.sin(4*i+.45);
  const stem=u=>[start+(x-start)*u+bend*Math.sin(u*Math.PI),-.369+(y+.369)*u,.155+.058*u];
  for(let j=0;j<6;j++){
    const a=j/6,b=Math.min((j+1)/6,growth);
    if(b<=a)break;
    strut(m,jade,xyz(...stem(a)),xyz(...stem(b)),.021,.019);
  }
  for(const side of [-1,1]){
    const at=side>0?.35:.56,L=soft((growth-at)/.4);
    if(L>0)blade(p,...stem(at),side*.176*L,.109*L,.043*L,spruce,lime);
  }
  const [X,Y,Z]=stem(growth);
  p.disk(lime,X,Y,Z+.012,.03*growth,9);
  const open=soft((age-.78)/.897);
  if(open<=0)return;
  const a=slot<3?[rose,pink,silk]:[blue,teal,ice];
  const size=r*(.21+.79*open);
  for(let j=0;j<9;j++){
    const u=j*tau/9+i*.58,k=Math.cos(u),l=Math.sin(u);
    const at=(v,b,h)=>[X+size*(v*k-b*l),Y+size*(v*l+b*k),Z+size*h];
    const base=at(.11,0,.16),mid=at(.59,0,.56),tip=at(1,0,.18+.59*(1-open));
    for(const sign of [-1,1]){
      const side=at(.663,sign*.266,.29),rim=at(.915,sign*.176,.22);
      p.patch(a[0],[base,side,mid]);
      p.patch(a[sign<0?1:2],[mid,side,rim,tip]);
    }
  }
  p.disk(plum,X,Y,Z+.67*size,size*.316,16);
  p.disk(gold,X,Y,Z+.7*size,size*.23,16);
  for(let j=0;j<6;j++){
    const u=j*tau/6;
    p.disk(ivory,X+Math.cos(u)*size*.17,Y+Math.sin(u)*size*.17,Z+.72*size,size*.045,6);
  }
}
function habitat(m,p,order,t){
  const shutter=soft(t/.94);
  p.rect(ink,0,.063,.057,2.176,.916);
  // Glazed ribs and a capillary tube along the underside of the rack.
  for(let j=-5;j<=5;j++){
    const x=j*.193;
    p.rect(deep,x,.06,.071,.176,.892);
    p.brace(slate,x-.08,.39,x+.05,.476,.012,.072);
    p.brace(slate,x-.08,.348,x+.088,.46,.017,.072);
    for(let k=0;k<3;k++){
      const a=j*154.17+k*37;
      p.disk(k===2?teal:ice,x+Math.cos(a)*.055,.08+Math.sin(a)*.31,.084,.006+(1+Math.cos(a))*.004,7);
    }
  }
  p.rect(copper,0,-.416,.19,2.107,.201);
  p.rect(ink,0,-.434,.201,2.038,.105);
  const reach=soft((t-.12)/1.47);
  for(const side of [-1,1]){
    p.rect(blue,side*.531,-.432,.207,.9,.047);
    if(reach>0)p.rect(ice,side*(.981-.45*reach),-.432,.211,.9*reach,.021);
    p.disk(gold,side*.979,-.432,.215,.041,10);
    p.disk(ink,side*.979,-.432,.217,.02,8);
  }
  p.disk(gold,0,-.432,.219,.062,12);p.disk(mint,0,-.432,.221,.041,12);
  if(!shutter)return;
  const buds=order.concat(centres.map((_,i)=>i).filter(i=>!order.includes(i)));
  for(let j=0;j<16;j++){
    const x=(j-7.5)*.124;
    blade(p,x,-.33,.104,(j%2?.064:-.063)*shutter,(.109+.108*Math.sin(j*16)**2)*shutter,.056,spruce,jade);
  }
  for(const [slot,i] of buds.entries())flower(m,p,...plants[i],i,slot,t);
  for(const [j,i] of order.entries()){
    p.rect(ink,centres[i]*.897,-.302,.233,.154,.139);
    numeral(p,i,centres[i]*.897,-.302,.24,.044,soft((t-.8-j*.237)*2)>.5?gold:teal);
  }
  if(t<1.12)return;
  const flight=soft((t-1.12)/3.05);
  const [x,y,r]=plants[order[2]];
  const angle=tau*flight;
  const X=-.79*(1-flight)+x*flight+.35*Math.sin(angle);
  const Y=.232*(1-flight)+(y+.47*r)*flight+.08*Math.sin(angle*2);
  const tilt=.22+.33*Math.cos(angle);
  const place=(a,b,d)=>xyz(X+a*Math.cos(tilt)-b*Math.sin(tilt),Y+a*Math.sin(tilt)+b*Math.cos(tilt),.411+d);
  butterfly(m,place,t,flight<1);
}

const cache=new WeakMap();
export function underleafFaces({canvas,player}){
  const {stage,order,count,error,elapsed,still}=player.underleaf;
  const end=stage==="open"?115:error==null?0:15;
  const tick=still?end:Math.min(end,Math.max(0,Math.floor(elapsed/40)));
  const prev=cache.get(canvas);
  if(prev && prev.order===order && prev.tick===tick && prev.stage===stage && prev.count===count && prev.error===error)
    return prev.faces;
  const m=mesh("underleaf"),p=panel(m,point=>xyz(...point),1),t=tick/25;
  casework(m,p);
  if(stage==="open")habitat(m,panel(m,([x,y,z])=>xyz(x,y,.042+(z-.042)*(.38+.62*soft((t-.72)/.51))),1),order,t);
  cipher(m,{order,count,error},t,stage==="open"?soft(t/.94):0);
  const faces=m.faces.map(f=>({color:f.material,points:f.indices.map(i=>m.vertices[i])}));
  cache.set(canvas,{stage,order,tick,count,error,faces});
  return faces;
}
