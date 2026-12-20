// A signal-boat vignette beyond the west sea wall. All distances in metres.
// Models use bow, up, starboard axes. Shared vertices follow a rigid hull,
// while the pennants, line of foam and search beam move independently.
import {box,face,mesh,strut} from "../../depot/geometry.js";

const night=[17,32,48], hull=[21,62,79], teal=[26,119,130], trim=[95,196,190],
  cream=[246,217,152], chalk=[255,242,193], red=[209,54,33], ember=[255,95,45],
  copper=[193,117,50], gold=[255,184,48], glass=[31,81,104], pale=[139,216,212],
  steel=[75,91,100], lamp=[255,249,143], alarm=[255,42,30];
const tau=Math.PI*2;
const ease=x=>{x=Math.min(1,Math.max(0,x));return x*x*(3-2*x);};

function hoop(m,x,y,z,r,width,count,paint){
  const at=(i,d)=>[x+d*Math.cos(i*tau/count),y+d*Math.sin(i*tau/count),z];
  for(let i=0;i<count;i++)
    face(m,paint(i),[at(i,r),at(i+1,r),at(i+1,r-width),at(i,r-width)]);
}

function launch(){
  const m=mesh("water-tug");
  const frame=[[-2.51,.61,.86],[-2.13,.91,.78],[-1.35,1,.74],[.18,1.02,.75],
    [1.23,.96,.84],[1.87,.74,.99],[2.36,.42,1.12],[2.69,.024,1.22]];
  const pt=([x,w,y],s,h,b)=>[x,h*y,s*w*b];
  // Narrow waterline under a flared bow. The deck turns up at the stem.
  for(let i=1;i<frame.length;i++){
    const a=frame[i-1],b=frame[i];
    face(m,copper,[pt(a,-1,1,1),pt(b,-1,1,1),pt(b,1,1,1),pt(a,1,1,1)]);
    for(const s of [-1,1]){
      const strip=(c,h,k,u,v)=>face(m,c,[pt(a,s,h,u),pt(b,s,h,u),pt(b,s,k,v),pt(a,s,k,v)]);
      strip(red,-.36,.15,.65,.83);
      strip(i>5?teal:hull,.15,.7,.83,1);
      strip(gold,.7,.775,1,1.014);
      strip(i>4?hull:teal,.775,.95,1.014,1.017);
      strip(night,.95,1.05,1.03,1.03);
      strip(cream,1.05,1.08,1.03,1.03);
    }
  }
  box(m,hull,-2.49,.32,0,.04,1.03,1.22);
  box(m,red,.38,1.05,0,1.91,.65,1.43);
  box(m,cream,.39,1.35,0,2,.12,1.5);
  box(m,night,.41,1.84,0,1.78,.91,1.32);
  for(const s of [-1,1]){
    const window=(x,span)=>{
      box(m,glass,x,1.86,.667*s,span,.73,.03);
      face(m,teal,[[x-span*.45,1.55,.686*s],[x+span*.45,1.55,.686*s],
        [x+span*.45,1.91,.686*s],[x-span*.45,1.67,.686*s]]);
      strut(m,pale,[x-.16,2.18,.695*s],[x+.08,1.99,.695*s],.019);
    };
    for(const x of [-.175,.408,.99])window(x,.51);
    for(const x of [-.486,.113,.703,1.30])box(m,cream,x,1.866,.7*s,.055,.9,.075);
    for(const x of [-2,-1.32,1.65]){
      const z=(x>1?.82:1.025)*s;
      strut(m,cream,[x,.93,z],[x,.51,z],.035);
      hoop(m,x,.51,z+.016*s,.239,.116,14,i=>i<6?night:steel);
      hoop(m,x,.51,z+.026*s,.187,.055,14,()=>night);
    }
    for(const x of [1.56,1.96,2.36])strut(m,cream,[x,.93+(x-1.56)*.26,(2.96-x)*.61*s],
      [x,1.37+(x-1.56)*.26,(2.96-x)*.61*s],.031);
    strut(m,chalk,[1.55,1.37,.86*s],[2.59,1.64,.15*s],.04);
  }
  // Pilot in amber oilskins behind the front pane.
  box(m,night,1,1.77,.7,.235,.305,.022);
  box(m,gold,.99,1.662,.72,.218,.232,.034);
  box(m,copper,1.024,1.908,.729,.17,.203,.03);
  box(m,night,1,2.007,.753,.227,.078,.04);
  box(m,night,1.12,1.978,.757,.118,.024,.043);
  box(m,cream,1.106,1.91,.753,.047,.044,.023);
  strut(m,ember,[.96,1.737,.75],[1.215,1.65,.75],.057);
  hoop(m,.145,1.245,.792,.335,.174,24,()=>night);
  hoop(m,.145,1.245,.812,.30,.106,24,i=>i%6<2?chalk:ember);
  // Brass portholes on the raised bow and a short row of hull rivets.
  for(const u of [1.44,1.72,2]){
    const w=u===2 ? .694 : .918-(u-1.44)*.38;
    hoop(m,u,.407,w,.098,.096,12,()=>night);
    hoop(m,u,.407,w+.008,.095,.021,12,()=>cream);
  }
  for(let i=0;i<8;i++)box(m,trim,-.962+i*.255,.317,1,.036,.035,.036);
  box(m,night,.366,2.325,0,2.18,.119,1.66);
  box(m,chalk,.366,2.421,0,2.1,.092,1.60);
  box(m,red,.37,2.522,0,1.94,.123,1.52);
  // Funnel, tow bitt, water barrels and the signal mast.
  box(m,night,-.94,1.62,-.08,.43,1.73,.58);
  box(m,red,-.94,2.185,-.08,.445,.36,.589);
  box(m,cream,-.94,2.29,-.08,.45,.062,.594);
  box(m,steel,-.94,2.48,-.08,.5,.09,.65);
  for(const x of [-2.08,-1.64]){
    box(m,teal,x,1.075,.02,.39,.535,.68);
    for(const y of [.9,1.245])box(m,trim,x,y,.02,.404,.045,.695);
    box(m,cream,x,1.37,.02,.15,.07,.21);
  }
  for(const s of [-1,1]){
    strut(m,steel,[-2.29,.92,.78*s],[-2.29,1.45,.78*s],.054);
    strut(m,cream,[-2.29,1.45,.78*s],[-1.325,1.45,.91*s],.044);
  }
  strut(m,steel,[.11,2.55,0],[.11,3.86,0],.06);
  strut(m,night,[.13,3.6,0],[1.4,2.62,0],.016);
  box(m,night,.11,3.85,0,.17,.118,.172);
  box(m,lamp,.11,3.969,0,.114,.12,.123);
  box(m,gold,.96,2.64,0,.24,.13,.25);
  box(m,hull,1.04,2.73,0,.27,.137,.293);
  return m;
}

function watcher(){
  const m=mesh("harbour-eye");
  for(const s of [-1,1]){
    strut(m,night,[.21*s,.015,0],[.68*s,.17,0],.1);
    box(m,steel,.69*s,.17,0,.38,.19,.36);
    box(m,alarm,.69*s,.12,.185,.29,.038,.035);
    box(m,night,.69*s,.311,0,.52,.03,.32);
  }
  box(m,night,0,0,0,.80,.40,.55);
  box(m,steel,0,.205,0,.60,.074,.44);
  box(m,alarm,0,0,.285,.5,.104,.04);
  box(m,chalk,0,0,.314,.14,.052,.022);
  box(m,red,0,-.224,.015,.21,.09,.24);
  return m;
}

function beacon(){
  const m=mesh("decoy");
  box(m,night,0,.074,0,.8,.2,.81);
  box(m,red,0,.253,0,.69,.23,.65);
  box(m,cream,0,.34,0,.7,.061,.66);
  for(const s of [-1,1])strut(m,red,[s*.27,.33,0],[s*.063,1.03,0],.077);
  box(m,night,0,1.055,0,.34,.08,.39);
  box(m,gold,0,1.213,0,.175,.24,.21);
  return m;
}

// Bake the face colours once. Each model gets a single transform per frame.
function finish(m){
  for(const f of m.faces){
    const [a,b,c]=f.indices.map(i=>m.vertices[i]);
    const [x,y,z]=b.map((v,i)=>v-a[i]),[u,v,w]=c.map((q,i)=>q-b[i]);
    const nx=y*w-z*v,ny=z*u-x*w,nz=x*v-y*u;
    const light=.74+.26*Math.max(0,(-.47*nx+.74*ny+.48*nz)/(Math.hypot(nx,ny,nz)||1));
    f.color=f.material.map(k=>Math.round(k*(f.material===lamp||f.material===alarm?1:light)));
  }
  return m;
}

let models;
const frames=new WeakMap();
export function tugFaces(camera,context){
  const signal=context?.player?.tug;
  if(!signal || context.active || camera.x>-10)return [];
  const {phase,still,elapsed}=signal;
  const tick=still?120:Math.min(120,Math.max(0,Math.round(elapsed*.024)));
  const previous=frames.get(context.canvas);
  if(previous?.tick===tick && previous.phase===phase)return previous.faces;
  models??=[launch(),watcher(),beacon()].map(finish);
  const t=tick/24,faces=[];
  // Front of the boat points north. The launch builds speed before the
  // skipper hauls up the pennant. Roll lags the two shorter harbour swells.
  const divert=phase==="free"||phase==="home",fail=phase==="lock";
  const run=phase==="home"?1:divert?ease((t-1)/4):0;
  const lead=phase==="home"?1:divert?ease((t-.2)/1.64):0;
  const lift=phase==="home"?1:divert?ease((t-2.35)/1.32):0;
  const bob=.055*Math.sin(3.02*t+.55)+.018*Math.sin(5*t);
  const cx=-38.16-.65*run,cz=5.15+3.01*run;
  function mount(model,x,y,z,bearing,pitch,roll){
    const C=Math.cos(bearing),S=Math.sin(bearing),P=Math.cos(pitch),Q=Math.sin(pitch),
      R=Math.cos(roll),L=Math.sin(roll);
    const at=([a,b,c])=>{
      const h=R*b-L*c,d=R*c+L*b,along=P*a-Q*h;
      return [x+d*C-along*S,y+a*Q+P*h,z+along*C+d*S];
    };
    const vertices=model.vertices.map(at);
    for(const f of model.faces)faces.push({color:f.color,points:f.indices.map(i=>vertices[i])});
    return at;
  }
  const boat=mount(models[0],cx,-.325+bob,cz,.22-.36*run,.024*Math.sin(t*2.39),.045*Math.sin(t*3.13-1.1));
  const add=(color,points,opacity=1)=>faces.push({color,points,opacity});
  const ocean=(x,z)=>[x,-.26,z];
  // Twin cream sails on an indigo pennant. Each seam travels down the cloth.
  if(lift>0){
    const cloth=(u,v)=>boat([.075-1.22*u,2.56+.99*lift-v*.69-.081*u+.035*u*Math.sin(7*t-7*u),
      .15*u*Math.sin(6*t-8*u)]);
    for(let i=0;i<8;i++){
      const a=i/8,b=a+.125;
      add(i%3===0?hull:teal,[cloth(a,0),cloth(a,1),cloth(b,1),cloth(b,0)]);
    }
    const mark=(u,v)=>{const p=cloth(u,v);p[0]+=.09;return p;};
    for(const [u,w,h]of [[.16,.45,.15],[.50,.83,.33]])
      add(chalk,[mark(u,.74),mark(u,h),mark(w,.74)]);
    add(gold,[mark(.14,.80),mark(.14,.87),mark(.85,.87),mark(.85,.80)]);
  }
  const bx=-36.86,bz=2.20,by=-.328+.06*Math.sin(3.35*t-.46);
  mount(models[2],bx,by,bz,0,.074*Math.sin(3.23*t),.02);
  const dx=-35.99,dz=6.43-3.86*lead+.14*Math.sin(t*1.59),
    dy=3.37+.11*Math.cos(3.24*t)+.13*lead;
  mount(models[1],dx,dy,dz,0,.068*Math.sin(3.04*t),.02);
  const end=fail?boat([1.02,1.85,.79]):boat([.4,2.45,.75]);
  const aim=end.map((v,i)=>v+([bx,by+1.24,bz][i]-v)*lead);
  const half=fail ? .33 : .215;
  const beam=[dx,dy-.232,dz];
  add(ember,[beam,[aim[0],aim[1],aim[2]-half],[aim[0],aim[1],aim[2]+half]],.24);
  add(alarm,[beam,[aim[0],aim[1],aim[2]-.034],[aim[0],aim[1],aim[2]+.034]],.83);
  if(lead||fail){
    const radius=(fail ? .49 : .38)*(.88+.12*Math.sin(5*t));
    const [x,y,z]=aim,glow=(a,r)=>[x+.28,y+Math.sin(a)*r,z+Math.cos(a)*r];
    for(let i=0;i<12;i++)add(fail?alarm:gold,[glow(0,0),glow(tau*i/12,radius),glow(tau*(i+1)/12,radius)],fail ? .23 : .31*lead);
  }
  // The bow wave grows with speed. Scatter the reflection along the ripples.
  const speed=divert&&phase!=="home"?Math.sin(Math.PI*run):0;
  for(let i=0;i<32;i++){
    const u=i/31,wave=Math.sin(i*43.74+t*3),z=cz-2.45+u*4.8+.2*wave;
    const x=cx+1.1+.39*wave+.25*Math.cos(i*5+t);
    const len=.26+.4*(.5+.5*Math.sin(i*23.1));
    add([hull,teal,red,night,cream][i%5],[ocean(x,z),ocean(x+.17,z+len*.45),
      ocean(x+.04,z+len),ocean(x-.12,z+len*.52)],.59);
    if(i<15){
      const u=i/15,w=1.21-.94*u,off=.063*Math.sin(3.52*t+1.61*i);
      add(i%2?pale:chalk,[ocean(cx+w,cz+.7+u*2),
        ocean(cx+w+.116+off,cz+.52+u*2),ocean(cx+w+.13,cz+.93+u*2)],.56+.44*speed);
      const x=bx+.39+.23*wave,b=bz+.103*Math.sin(3*i+t);
      add(i%2?red:gold,[ocean(x,b-.14),ocean(x+.1,b+.08),ocean(x+.09,b-.13)],.41);
    }
    if(i<18){
      const a=(i*.427+t*.54)%1,x0=cx+.99+.81*a,z0=cz+2.32-5.17*a;
      add(pale,[ocean(x0,z0),ocean(x0+.08,z0-.135),ocean(x0+.13,z0-.49)],(.38+speed*.62)*(1-a));
    }
  }
  if(context.canvas)frames.set(context.canvas,{tick,phase,faces});
  return faces;
}
