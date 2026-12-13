// UX/UI 02 · original masonry portal, shutter gallery and tidal instrument pool.
import {box,face,mesh,strut} from "../../depot/geometry.js";

function lintelArch(m,x,z,y,span,rise,depth,mat){
  const arch=(a,edge,p)=>[x+(span/2+edge)*Math.cos(a),y+(rise+edge)*Math.sin(a),z+p];
  for(let i=0;i<13;i++){
    const a=i*Math.PI/13,b=(i+1)*Math.PI/13;
    face(m,i%4===0?"stoneCool":mat,[arch(b,0,0),arch(a,0,0),arch(a,.17,0),arch(b,.17,0)]);
    face(m,"stoneCool",[arch(a,0,0),arch(b,0,0),arch(b,0,depth),arch(a,0,depth)]);
  }
}
function disk(m,mat,x,y,z,r,depth) {
  for(let i=0;i<16;i++){
    const point=(j,offset)=>[x+r*Math.cos(j*Math.PI/8),y+r*Math.sin(j*Math.PI/8),z+offset];
    face(m,mat,[[x,y,z],point(i+1,0),point(i,0)]);
    face(m,"copper",[point(i,0),point(i+1,0),point(i+1,depth),point(i,depth)]);
  }
}
function stud(m,x,y,z,mat="copper"){
  box(m,mat,x,y,z,.095,.095,.06);
}

export function hallwork(plan) {
  const m=mesh("saffron-masonry-and-galleries");
  const pool=mesh("saffron-instrument-pool");
  const entry=plan.doors.find(d=>d.id==="south-entry");
  const pier=plan.blocks.find(b=>b.id==="gauge-pier");
  // The portal's three setbacks reveal the thickness of the masonry. The jamb
  // stones stop outside the five metre opening, even at the most projecting course.
  for(const s of [-1,1]){
    const x=entry.x+s*(entry.width/2+.55);
    for(let i=0;i<7;i++){
      const w=i===0?1.14:i===6?1.11:.98+(i%3)*.037;
      const front=entry.z-.48-(i%2)*.04;
      box(m,i%3===0?"sandstone":"shellStone",x,.25+i*.50,front,w,.484,.62);
      box(m,"lime",x-s*(w/2-.047),.25+i*.50,front-.32,.072,.455,.047);
    }
    box(m,"stoneCool",x,3.63,entry.z-.52,1.22,.19,.77);
    box(m,"shellStone",x,3.79,entry.z-.52,1.36,.16,.85);
    box(m,"bronzeDark",entry.x+s*2.58,1.61,entry.z-.15,.12,3.22,.81);
    for(const y of [.35,1.25,2.16,3.03])stud(m,entry.x+s*2.58,y,entry.z-.58);
  }
  for(const [y,w,d,mat] of [[3.49,6.14,.94,"sandstone"],[3.76,7.33,1.06,"shellStone"],[3.97,7.56,1.19,"limestoneLip"]]){
    box(m,mat,entry.x,y,entry.z-.23,w,.23,d);
  }
  // Dark timber struts connect a maintenance gallery to the upper wall clear of head height.
  for(const x of [-8.8,-6.1,-3.4,-.7,2,4.7,7.4]){
    box(m,"woodBlue",x,3.56,8.22,.20,.26,1.24);
    strut(m,"oldWood",[x,2.78,8.69],[x,3.53,7.62],.16,.21);
    box(m,"bronzeDark",x,4.05,7.59,.077,1.0,.077);
  }
  for(const z of [7.61,7.89,8.17,8.45,8.70])box(m,"oldWood",-.65,3.70,z,17.3,.13,.265);
  for(const y of [3.93,4.45])box(m,"copper",-.65,y,7.59,17.4,.067,.065);
  for(const x of [-8.8,-4.7,-.6,3.5,7.6]){
    box(m,"woodBlue",x,4.27,1.53,.21,.27,14.5);
    for(const s of [-1,1]){
      strut(m,"oldWood",[x,3.47,1.5+s*6.94],[x,4.22,1.5+s*5.72],.18,.17);
      box(m,"bronzeDark",x,4.12,1.5+s*6.72,.253,.27,.33);
    }
  }
  // High-level ridge monitor. Glass and stone piers give the profile a second readable mass.
  const ridgeZ=1.45;
  for(const z of [ridgeZ-.83,ridgeZ+.83]){
    box(m,"patinaGlass",-.6,5.59,z,14.7,1.23,.07);
    for(let i=0;i<9;i++){
      const x=-7.75+i*1.78;
      box(m,"bronzeDark",x,5.6,z,.12,1.3,.13);
      box(m,"silver",x+.04,5.62,z-.075,.028,1.18,.025);
    }
    box(m,"oldWood",-.6,5.07,z,14.94,.14,.20);
    box(m,"copper",-.6,6.22,z,15.06,.12,.21);
  }
  for(const side of [-1,1]){
    const z=ridgeZ+side*1.08;
    face(m,"roof",[[-8.26,6.24,z],[-8.26,6.59,ridgeZ],[7.05,6.59,ridgeZ],[7.05,6.24,z]]);
  }
  for(const x of [-8.02,6.8])box(m,"shellStone",x,5.56,ridgeZ,.27,1.43,1.71);
  // Braced gauge cabinet, drip pipe and bell-shaped service lamps. Each stays on a wall or overhead.
  const frontZ=entry.z-.56;
  for(const x of [-8.80,8.53]){
    box(m,"bronzeDark",x,2.12,frontZ,.136,4.2,.15);
    for(const y of [.51,1.57,2.73,3.74])box(m,"copper",x,y,frontZ,.239,.085,.20);
    strut(m,"bronzeDark",[x,3.96,frontZ],[x,4.40,frontZ+.35],.16);
  }
  for(const x of [-8.15,6.9]){
    const z=8.63;
    box(m,"woodBlue",x,1.77,z,1.20,.83,.20);
    box(m,"oldWood",x,2.22,z-.055,1.32,.090,.32);
    disk(m,"gaugeDial",x,1.8,z-.14,.29,-.035);
    strut(m,"bronzeDark",[x,1.8,z-.17],[x+.14,1.93,z-.17],.047);
    for(const u of [-.48,.48])for(const y of [1.50,2.04])stud(m,x+u,y,z-.138);
  }
  for(const x of [-7.8,3.7]){
    const z=1.85;
    box(m,"bronzeDark",x,4.14,z,.042,.72,.042);
    for(let i=0;i<14;i++){
      const p=(j,r,y)=>[x+r*Math.cos(j*Math.PI/7),y,z+r*Math.sin(j*Math.PI/7)];
      face(m,"agedMetal",[p(i,.08,4.01),p(i+1,.08,4.01),p(i+1,.37,3.77),p(i,.37,3.77)]);
      face(m,"gaugeDial",[[x,3.77,z],p(i,.35,3.77),p(i+1,.35,3.77)]);
    }
  }
  // A shallow working basin around the column sits beyond the traffic elbow. The wet
  // floor meets the south and east dry paths at a flush sill, without a new obstruction.
  const cx=pier.x+.70,cz=pier.z+.52,w=4.28,d=3.22;
  function wet(mat,x,z,ww,dd,y) {
    face(pool,mat,[[x-ww/2,y,z-dd/2],[x-ww/2,y,z+dd/2],[x+ww/2,y,z+dd/2],[x+ww/2,y,z-dd/2]]);
  }
  wet("bronzeDark",cx,cz,w+.20,d+.18,.013);
  wet("gaugeWater",cx,cz,w,d,.025);
  for(let i=0;i<27;i++){
    const t=(i+.5)/27,x=cx-w*.47+(i*17%27)*w*.034,z=cz-d*.43+t*d*.87;
    const length=.13+Math.sin(t*12)**2*.68;
    face(pool,i%4===0?"waterSky":"waterGlint",[[x,.030,z],[x+length*.44,.030,z+.018],
      [x+length,.030,z+.008],[x+length*.70,.030,z-.011]]);
  }
  // Waterborne salt deposits mark the lowest actual courses, without flooding the doorway.
  for(const side of [-1,1])wet("grout",cx+side*(w/2+.09),cz,.075,d+.24,.038);
  // The lower flume extends towards the doorway. Its flat, shallow bed is interrupted by a flush
  // grating at the traffic elbow; the authored route stays dry on its way to the east return.
  const flumeX=-.62, flumeZ=-.51, flumeWidth=2.65, flumeDepth=8.65;
  wet("stoneCool",flumeX,flumeZ,flumeWidth+.21,flumeDepth+.22,.018);
  wet("gaugeWater",flumeX,flumeZ,flumeWidth,flumeDepth,.027);
  for(const side of [-1,1]){
    const x=flumeX+side*(flumeWidth/2+.078);
    box(pool,"stoneCool",x,.046,flumeZ,.17,.085,flumeDepth+.1);
    box(pool,"copper",x-side*.055,.091,flumeZ,.043,.021,flumeDepth+.1);
  }
  // Broken sky and shutter reflections ride the shallow ripples. The glass material
  // adds the broad moving highlight; positions here belong to the instrument, not the camera.
  for(let i=0;i<64;i++){
    const t=(i+.5)/64,z=flumeZ-flumeDepth/2+t*flumeDepth;
    const shift=.10*Math.sin(42*t)+.035*Math.cos(78*t);
    const taper=.14+.86*Math.sin(Math.PI*t)**.7;
    const x=flumeX+.50+shift, width=(.48+.21*Math.sin(27*t))*taper;
    const mat=i%4===0?"waterSky":"waterGlint";
    face(pool,mat,[[x-width,.031,z],[x-width*.51,.031,z+.041],
      [x+width,.031,z+.067],[x+width*.67,.031,z+.020]]);
    if(i%3!==1){
      const a=flumeX-.51+shift*.65, stripe=.07+.17*(1-t);
      face(pool,i%7===0?"copper":"deepGlaze",[[a-stripe,.032,z],[a+stripe,.032,z+.027],
        [a+stripe*.8,.032,z+.065],[a-stripe*.70,.032,z+.051]]);
    }
  }
  for(let i=0;i<21;i++)box(pool,"agedMetal",flumeX-flumeWidth/2+i*flumeWidth/20,.047,4.106,
    .062,.045,.52);
  const pierside=(i,t)=>{
    const a=i*Math.PI/16,c=Math.cos(a),s=Math.sin(a),square=Math.max(Math.abs(c),Math.abs(s));
    return [pier.x+c*(.82/square+.39*t)-.10*t,.041,pier.z+s*(.82/square+.27*t)+.08*t];
  };
  for(let i=0;i<32;i++) for(let band=0;band<8;band++){
    const a=band/8,b=(band+1)/8;
    face(pool,"wetOcclusion"+band,[pierside(i,a),pierside(i,b),pierside(i+1,b),pierside(i+1,a)]);
  }
  box(pool,"agedMetal",pier.x,.077,pier.z,1.69,.144,1.69);
  box(pool,"copper",pier.x,.168,pier.z,1.54,.065,1.54);
  for(const [x,z,rx,rz] of [[-3.25,-8.15,2.14,.63],[-.38,-10.64,2.32,.82],[-5.18,-.97,1.57,.40],[3.1,3.67,1.23,.42]]){
    const edge=i=>{
      const a=i*Math.PI/16,rad=1+.12*Math.sin(3*a+.51)+.10*Math.cos(5*a);
      return [x+rad*rx*Math.cos(a),.011,z+rad*rz*Math.sin(a)];
    };
    for(let i=0;i<32;i++)face(pool,"wetFlag",[[x,.011,z],edge(i+1),edge(i)]);
  }
  // Hand-sized chips and salt crust are concentrated at exposed stone corners, rather than
  // scattered across the clean plaster behind a player's shoulders.
  for(const side of [-1,1])for(let i=0;i<18;i++) {
    const course=i%7, fraction=((i*7)%19)/19;
    const x=entry.x+side*(entry.width/2+.48+fraction*.40);
    const z=entry.z-.80-.04*(course%2)-.009,y=.055+course*.50+((i*13)%11)*.029;
    const width=.027+fraction*.10;
    face(m,i%3===0?"stoneCool":"limestoneLip",[[x,y,z],[x+width,y+.027,z],
      [x+width*.74,y+.086,z],[x+width*.12,y+.061,z]]);
  }
  // At each return, a blind gauging arch exposes an inset panel behind the face stones.
  const archZ=8.63;
  for(const x of [-7.15,3.65]){
    lintelArch(m,x,archZ,2.63,2.07,.62,.13,"shellStone");
    box(m,"plasterCool",x,2.48,archZ+.055,1.96,.31,.03);
  }
  return [m,pool];
}
