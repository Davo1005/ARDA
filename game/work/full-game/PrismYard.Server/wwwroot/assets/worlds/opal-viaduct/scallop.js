import {face,mesh,strut} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

const iron=[17,37,56],steel=[48,75,88],teal=[16,157,160],ice=[124,237,230],cream=[255,247,190];
const gold=[255,182,50],fire=[255,107,31],red=[205,41,39],shade=[136,32,52];
const ease=t=>t<0?0:t>1?1:t*t*(3-2*t);
const tau=2*Math.PI;

// Match the pier and handrail coordinates of the south arcade in trestle.js.
const span=(x,y,z)=>[14+1.18*x,1.18*y,-57+1.18*z];

// The light travels by wire. A hinged pair of copper wings takes the
// load off the line in the wind. Each wheel follows the cable tangent.
function carrier(m,u,t){
  const wire=r=>[11-36*r,12.58-6.2*r*(1-r),2.22];
  const at=k=>span(...wire(k));
  for(let i=0;i<24;i++){
    const a=at(i/24),b=at((i+1)/24);
    strut(m,iron,a,b,.147);
    strut(m,gold,[a[0],a[1],a[2]+.087],[b[0],b[1],b[2]+.087],.064);
  }
  const [x,y,z]=wire(u);
  const cable=panel(m,([a,b,c])=>span(a,b,z+c),1);
  for(const s of [-1,1]){
    const r=u+s*.016,[a,b]=wire(r);
    cable.brace(iron,a,b,x,y-.785,.196,.09);
    cable.brace(gold,a,b,x,y-.785,.064,.14);
    for(const [i,tone] of [iron,gold,iron].entries())cable.disk(tone,a,b,.18+i*.053,.31-.096*i,14);
  }
  const sway=.104*Math.sin(t*4.8)*(1-.8*ease((t-4)/1.2));
  const hinge=(a,b,c)=>span(x+a*Math.cos(sway)-b*Math.sin(sway),y-.78+a*Math.sin(sway)+b*Math.cos(sway),z+c);
  const p=panel(m,([a,b,c])=>hinge(a,b,c),1);
  p.disk(iron,0,0,.21,.245);
  p.disk(ice,0,0,.24,.129);
  // Folded swallow, with swept primary feathers and two forked tail ribbons.
  const joint=hinge(.1,-.96,.1);
  const chest=hinge(-.54,-1.1,.21);
  for(const s of [-1,1]){
    const flap=.31+.68*Math.cos(7*t);
    const wing=(r,v)=>hinge(r,-.74+Math.sin(flap)*v,s*v*Math.cos(flap));
    const elbow=wing(.29,1.23),tip=wing(2.31,2.3);
    face(m,s>0?gold:shade,[chest,joint,elbow]);
    face(m,s>0?red:fire,[elbow,joint,tip]);
    face(m,s>0?cream:gold,[elbow,tip,wing(1.12,1.76)]);
    strut(m,iron,chest,elbow,.067);
    strut(m,shade,elbow,tip,.058);
    const tail=(f,h)=>hinge(.78+2.42*f,-.97+s*(.27+.41*f)+h+.21*f*Math.sin(t*6-f*6),s*.19);
    for(let i=0;i<8;i++){
      const a=i/8,b=(i+1)/8;
      face(m,i===5?cream:s===1?red:gold,[tail(a,.11),tail(a,-.11),tail(b,-.11),tail(b,.11)]);
    }
  }
  p.patch(iron,[[-1.25,-.61,.35],[-.15,-1.63,.35],[1.36,-1.17,.35],[.7,-.59,.35]]);
  p.patch(teal,[[-1.15,-.65,.38],[-.19,-1.5,.38],[1.18,-1.14,.38],[.65,-.69,.38]]);
  p.patch(cream,[[-1.43,-.93,.41],[-.17,-1.49,.41],[.83,-1.19,.41]]);
  p.disk(iron,-.89,-.72,.42,.554,16);
  p.disk(teal,-.88,-.7,.45,.466,16);
  p.disk(iron,-1.055,-.65,.48,.181,12);
  p.disk(cream,-1.096,-.599,.52,.072);
  p.patch(gold,[[-1.33,-.54,.56],[-1.99,-.8,.56],[-1.29,-.9,.56]]);
}

// A six-sided folded paper lantern replaces the dark window on each pier.
// Its two brass shutters slide apart when the trolley passes the contact.
function lantern(m,x,open,t){
  const p=panel(m,([a,b,d])=>span(x+a,6.13+b,d+.25),1);
  p.rect(iron,0,0,0,1.9,2.44);
  p.rect(steel,0,0,.03,1.682,2.26);
  for(const side of [-1,1]){
    const d=side*(.41+.78*open);
    p.rect(iron,d,0,.078,.82,2.17);
    p.rect(teal,d,0,.12,.665,1.99);
    for(let i=-2;i<=2;i++)p.rect(iron,d,.32*i,.16,.478,.088);
    p.rect(gold,d-side*.26,0,.178,.063,1.96);
    p.rect(open>.8?fire:teal,0,side*1.178,.18,2.14,.162);
  }
  if(open<.015)return;
  const ring=(a,v,r)=>span(x+Math.cos(a)*r*open,6.13+v,.51+Math.sin(a)*r*open);
  for(let j=0;j<6;j++){
    const a=j*tau/6,b=(j+1)*tau/6;
    for(const side of [-1,1]){
      const shoulder=side*.63,rim=side*.953;
      face(m,j%2?gold:cream,[ring(a,0,.89),ring(b,0,.89),ring(b,shoulder,.72),ring(a,shoulder,.72)]);
      face(m,fire,[ring(a,shoulder,.72),ring(b,shoulder,.72),ring(b,rim,.39),ring(a,rim,.39)]);
      strut(m,red,ring(a,0,.89),ring(a,shoulder,.72),.058);
    }
  }
  p.rect(fire,0,0,1.221,1.67*open,.083);
  for(let k=-1;k<=1;k++){
    const h=-1.86+.11*Math.abs(k);
    p.brace(red,k*.146,-1.15,k*.172+.16*Math.sin(3*t+k*.36),h,.12,1.19);
  }
}

function crossing(m,stage,t){
  const release=stage==="pass"||stage==="lit";
  const advance=release?ease(t/4.4):stage==="catch"?.165*Math.sin(Math.PI*ease(t/2.2)):0;
  const u=.065+.87*advance;
  const p=panel(m,([x,y,z])=>span(x,y,z+2),1);
  for(const [i,x] of [11,-7,-25].entries()){
    if(i!==1){
      strut(m,iron,span(x,11.3,-.03),span(x,12.58,2.22),.26);
      p.disk(iron,x,12.58,.31,.46,14);
      p.disk(gold,x,12.58,.36,.28,14);
      p.disk(iron,x,12.58,.41,.13);
    }
    lantern(m,x,release?ease((t-[.35,2.12,4.0][i])/.75):0,t);
  }
  carrier(m,u,t);
  // The south-facing camera sees decreasing world X to its right.
  const x=11-36*u,y=12.58-6.2*u*(1-u);
  if(!release)for(let k=0;k<2;k++){
    const a=x-3.02-1.03*k;
    for(const side of [-1,1]){
      p.brace(iron,a,y-1.12,a+.681,y-1.12+side*.58,.51,.28);
      p.brace(stage==="catch"?red:gold,a,y-1.12,a+.681,y-1.12+side*.58,.304,.35);
    }
  }
}

const cache=new WeakMap();
function passLight({player,canvas}){
  const {stage,elapsed,still}=player.lantern;
  const end=stage==="idle"?0:stage==="catch"?55:130;
  const tick=still||stage==="lit"?end:Math.min(end,Math.round(elapsed*.025));
  const previous=cache.get(canvas);
  if(previous?.tick===tick&&previous.stage===stage)return previous.faces;
  const m=mesh("scallop-wire");
  crossing(m,stage,tick/25);
  const faces=m.faces.map(({material,indices})=>({color:material,points:indices.map(i=>m.vertices[i])}));
  cache.set(canvas,{stage,tick,faces});
  return faces;
}

export function withScallop(scene){
  return {...scene,viewFaces(camera,eye,context){
    const rest=scene.viewFaces(camera,eye,context);
    return !context.active&&context.player?.lantern?rest.concat(passLight(context)):rest;
  }};
}
