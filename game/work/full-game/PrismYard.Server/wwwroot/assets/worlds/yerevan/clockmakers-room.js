import {clockworkPlans} from "./clockwork-plans.js";
import layout from "../../maps/yerevan.json" with {type:"json"};
import {box, face, instance, mesh, strut} from "../../depot/geometry.js";

const visit={name:"Station Clockmaker",x:-16.7,z:22.2,yaw:0};
const walnut="houseStudio-walnut",brass="districtBrass",cream="clock-enamel",dark="clock-ink";
const finishes={
  "clock-enamel":{color:"#f4e8c7"}, "clock-ink":{color:"#25383b"}, "clock-vermilion":{color:"#b74e39"},
  "clock-jade":{color:"#65827a"}, "clock-deepgreen":{color:"#3e5f56"},"clock-lacquer":{color:"#74453a"},
  "clock-steel":{color:"#aebbb8"}, "clock-light":{color:"#fff0be"}, "clock-honey":{color:"#cfad69"},
  "clock-dial-band":{color:"#e5cca0"},"clock-floor":{color:"#b0a085"}
};
const get=id=>layout.blocks.find(item=>item.id==="clockmaker-"+id);

// All the clockwork is drawn in the dial plane. The workshop dial leans
// back onto its rest; the projecting street sign hangs vertically.
function plane(x,y,z,lean=0){
  return (u,v,front=0)=>[x+u,y+v,z+v*lean-front];
}
function disk(m,mat,at,r,front,segments=40){
  const points=[];
  for(let i=0;i<segments;i++){
    const a=i*2*Math.PI/segments;points.push(at(r*Math.sin(a),r*Math.cos(a),front));
  }
  face(m,mat,points);
}
function ring(m,mat,at,r,inner,front,segments=36){
  const p=(i,d)=>at(d*Math.sin(2*Math.PI*i/segments),d*Math.cos(2*Math.PI*i/segments),front);
  for(let i=0;i<segments;i++)face(m,mat,[p(i,r),p(i+1,r),p(i+1,inner),p(i,inner)]);
}
function stroke(m,mat,at,a,b,w,front){
  const dx=b[0]-a[0],dy=b[1]-a[1],len=Math.hypot(dx,dy),x=-dy*w/len/2,y=dx*w/len/2;
  face(m,mat,[at(a[0]+x,a[1]+y,front),at(b[0]+x,b[1]+y,front),at(b[0]-x,b[1]-y,front),at(a[0]-x,a[1]-y,front)]);
}
function dialHand(m,at,angle,length,width,tail,mat,front){
  const u=Math.sin(angle),v=Math.cos(angle);
  const p=(s,t)=>at(u*s+v*t,v*s-u*t,front);
  face(m,mat,[p(-tail,-width*.40),p(length*.66,-width*.50),p(length,0),p(length*.66,width*.50),p(-tail,width*.4)]);
}
const digits=[
  [[[.25,0],[.75,0],[1,.20],[1,.83],[.76,1],[.24,1],[0,.80],[0,.2],[.25,0]]],
  [[[.18,.74],[.56,1],[.56,0]],[[.12,0],[1,0]]],
  [[[0,.75],[.16,.97],[.77,1],[1,.75],[.9,.60],[0,.03],[1,.03]]],
  [[[0,.90],[.25,1],[.79,1],[1,.79],[.83,.59],[.47,.5],[.9,.4],[1,.19],[.74,0],[.20,.02],[0,.14]]],
  [[[.77,0],[.77,1],[0,.36],[1,.36]]],
  [[[1,1],[.10,1],[.08,.54],[.70,.56],[1,.38],[.94,.15],[.74,0],[.18,0],[0,.14]]],
  [[[.91,.95],[.6,1],[.27,.86],[.06,.59],[.03,.22],[.23,.03],[.73,0],[.96,.18],[.96,.4],[.75,.55],[.44,.56],[.08,.44]]],
  [[[0,1],[1,1],[.29,0]]],
  [[[.24,.5],[.03,.7],[.12,.91],[.31,1],[.72,.99],[.95,.83],[.91,.64],[.72,.5],[.22,.48],[.02,.28],[.09,.1],[.28,0],[.73,0],[.97,.14],[.98,.32],[.72,.51]]],
  [[[.08,.07],[.38,0],[.68,.13],[.90,.41],[.96,.78],[.75,.97],[.26,1],[.04,.83],[.04,.62],[.25,.46],[.57,.44],[.90,.57]]]
];
function numerals(m,at,value,cx,cy,r){
  const text=String(value),height=r*.18,width=height*.55,pitch=width*1.32;
  const start=cx-(width+(text.length-1)*pitch)/2;
  [...text].forEach((d,j)=>{
    const xy=([u,v])=>[start+j*pitch+u*width,cy+(v-.5)*height];
    for(const path of digits[+d])for(let i=1;i<path.length;i++)stroke(m,dark,at,xy(path[i-1]),xy(path[i]),r*.024,.041*r);
  });
}
function clockFace(m,x,y,z,r,full=true){
  const at=plane(x,y,z,full?.085:0);
  disk(m,dark,at,r*1.055,-.016);disk(m,brass,at,r*1.023,0);
  disk(m,"clock-dial-band",at,r*.975,.006);disk(m,cream,at,r*.917,.012);
  ring(m,"clock-lacquer",at,r*.898,r*.887,.016,60);
  for(let i=0;i<60;i++){
    if(!full && i%5!==0)continue;
    const a=i*Math.PI/30,xy=d=>[r*d*Math.sin(a),r*d*Math.cos(a)];
    stroke(m,dark,at,xy(.865),xy(i%5===0?.740:.819),(i%5===0?.036:.014)*r,.031*r);
    if(full && i%5===0)numerals(m,at,i===0?12:i/5,...xy(.621),r);
  }
  dialHand(m,at,-.99,r*.52,r*.084,r*.10,dark,.051);
  dialHand(m,at,.96,r*.78,r*.054,r*.13,dark,.063);
  if(full)dialHand(m,at,2.92,r*.83,r*.020,r*.16,"clock-vermilion",.077);
  disk(m,brass,at,r*.062,.084,14);
}

function gear(m,at,r,teeth,front,material=brass){
  const p=(a,d)=>at(d*Math.cos(a),d*Math.sin(a),front);
  for(let i=0;i<teeth;i++){
    const a=i*2*Math.PI/teeth,t=2*Math.PI/teeth;
    face(m,material,[p(a,.83*r),p(a+.14*t,r),p(a+.55*t,r),p(a+.69*t,.83*r),p(a+t,.83*r),p(a+t,.67*r),p(a,.67*r)]);
  }
  for(let i=0;i<5;i++){
    const a=i*2*Math.PI/5;
    stroke(m,material,at,[0,0],[r*.75*Math.cos(a),r*.75*Math.sin(a)],r*.105,front+.002);
  }
  disk(m,dark,at,r*.14,front+.008,12);
}
function walls(m){
  for(const id of ["south-w","south-e","east","west-s","west-n","north"]){
    const b=get(id),alongX=b.w>b.d;
    box(m,"districtRose",b.x,b.h/2,b.z,b.w,b.h,b.d);
    box(m,"districtReveal",b.x,.21,b.z,b.w+.045,.42,b.d+.045);
    box(m,"districtPale",b.x,.46,b.z,b.w+.07,.11,b.d+.07);
    for(let y=.79;y<b.h-.10;y+=.395){
      const width=alongX?b.w:b.d;
      const row=Math.round((y-.79)/.395);
      for(let v=-width/2+.50+(row%2)*.51;v<width/2-.13;v+=1.05) {
        const xx=b.x+(alongX?v:0),zz=b.z+(alongX?0:v);
        box(m,"districtJoint",xx,y,zz,alongX?.014:b.w+.007,.29,alongX?b.d+.007:.014);
      }
    }
  }
  // Each interior elevation has a separate plaster lining and a walnut dado cap.
  for(const [x,z,w,d] of [[-16,34.91,7.88,.041],[-12.14,32.20,.041,5.23],[-19.86,30.51,.041,2.25],[-19.86,34.31,.041,1.68],[-18.99,29.59,1.97,.041],[-13.74,29.59,3.33,.041]]){
    box(m,"houseStudio-lime",x,2.22,z,w,2.80,d);
    box(m,"clock-jade",x,.57,z,w+.01,1.14,d+.01);
    box(m,walnut,x,1.14,z,w+.038,.080,d+.038);
    box(m,"clock-deepgreen",x,.10,z,w+.024,.18,d+.024);
  }
  const entry=layout.doors.find(d=>d.id==="clockmaker-market-door");
  box(m,"districtPale",entry.x,3.12,entry.z,entry.width+.12,.94,.34);
  for(const side of [-1,1]){
    box(m,walnut,entry.x+.005+1.296*side,1.32,entry.z,.094,2.64,.252);
    box(m,"districtApricot",entry.x+1.45*side,1.57,entry.z-.03,.28,3.13,.25);
    box(m,"districtPale",entry.x+1.45*side,.25,entry.z-.12,.35,.5,.35);
    box(m,"districtPale",entry.x+1.45*side,2.68,entry.z-.11,.36,.18,.34);
  }
  box(m,walnut,entry.x,2.62,entry.z,2.54,.10,.33);
  box(m,"districtPale",-20,3.14,32.55,.27,1.02,1.8);
  // Leave a 1 mm timber lip on the stone opening, clear of grazing views.
  for(const z of [31.6535,33.4565])box(m,walnut,-20,1.31,z,.252,2.62,.065);
  box(m,"districtCopper",-20,2.65,32.55,.30,.105,1.78);
  for(const [y,w,h,d,mat] of [[3.64,8.48,.16,5.95,"districtApricot"],[3.78,8.69,.13,6.12,"districtPale"],[3.90,8.53,.15,6.00,"districtCopper"]])
    box(m,mat,-16,y,32.25,w,h,d);
  // Matte timber ceiling conceals the roof underside.
  box(m,walnut,-16,3.52,32.25,7.85,.095,5.48);
  for(const x of [-18.91,-16.91,-14.91,-12.91])box(m,"districtPine",x,3.43,32.25,.14,.14,5.51);
  box(m,"clock-floor",-16,.020,32.25,8.11,.022,5.66);
  for(let row=0;row<9;row++)for(let col=0;col<13;col++){
    if((row+col)%2===1)continue;
    const x=-19.82+col*.61,z=29.60+row*.61;
    face(m,"districtCream",[[x,.033,z],[x,.033,z+.55],[x+.55,.033,z+.55],[x+.55,.033,z]]);
  }
}

function facade(m){
  const signX=-16,signY=3.19,signZ=29.224;
  box(m,walnut,signX,signY,signZ,6.52,.73,.14);
  box(m,"clock-deepgreen",signX,signY,signZ-.083,6.33,.60,.045);
  for(const y of [2.924,3.454])box(m,brass,signX,y,signZ-.108,6.27,.027,.013);
  // Painted ԺԱՄԱԳՈՐԾ lettering, stored as runs of ink on an 18-row sign grid.
  const lettering=atob("CwAFFQAEHwAFKQAEMwAIPAAFRwAFUwAHZwAIegAHhQAEjwAICwEFFQEEHwEFKQEEMwEIPAEFRwEFUgEKZgEKeAEKhQEEjQEMCwIFFQIEHwIFKQIEMwIIPAIFRwIFUQIMZQIMdwIMhQIEjAINCwMFFQMEHwMFKQMEMwMIPAMFRwMFUAMOZAMOdgMOhgMDiwMOCwQFFQQEHwQFKQQEMwQFPAQFRwQFUAQFWQQFZAQFbQQFdgQFfwQFhgQMlwQCBAUPFQUEHwUFKQUEMwUFPAUFRwUFTwUFWgUFZAUEbgUFdgUFgAUEhgUPAgYRFQYEHwYFKQYEMwYFPAYFRwYFTwYFWgYFYwYFbgYFdgYEgAYWAgcRFQcEHwcFKQcEMwcFPAcFRwcFTwcFWgcFYwcFbgcFdQcFgAcFhgcRAQgSFQgEHwgFKQgEMwgFPAgFRwgFUAgFWggFYwgFbggFdQgFgAgEiQgFkQgHAQkFCwkFFQkEHwkFKQkEMwkFPAkFRwkFUAkSYwkFbgkFdQkFiQkFkwkFAQoECwoFFQoEHwoFKQoEMwoFPAoFRwoFUAoSYwoFbgoFdQoFiQoElAoEAAsFCwsFFQsEHwsGKQsEMwsFPAsFRwsGUQsRYwsFbgsFdQsFiQsElAsEAQwECwwFFQwFHwwHKQwFMwwFPQwFRwwHUwwPYwwFbgwFdQwFiQwFkwwFAQ0FCg0FFQ0FHg0JKQ0FMg0FPQ0FRg0JWg0FYw0Fbg0FdQ0FiQ0Gkw0FAQ4OFQ4SKQ4OPQ4SWg4FYw4Fbg4FdQ4FiQ4PAg8MFg8NJA8DKg8MPg8MTA8DWg8FYw8Fbg8FdQ8Fig8NAxAKFxALJRACKxAKPxALTRACWhAFYxAFbhAFdRAFixALBBEIGREHLREHQBEIWhEFYxEFbhEFdREFjREH");
  const scale=.022;
  for(let i=0;i<lettering.length;i+=3){
    const x=signX+(lettering.charCodeAt(i)-76.5)*scale;
    const y=signY+(9-lettering.charCodeAt(i+1))*scale,z=signZ-.110;
    const dx=scale*lettering.charCodeAt(i+2);
    face(m,cream,[[x,y,z],[x+dx,y,z],[x+dx,y-scale-.001,z],[x,y-scale-.001,z]]);
  }
  for(const x of [-18.8,-13.2])for(const y of [3.04,3.34])disk(m,brass,plane(x,y,signZ-.115),.027,0,8);
  // Street-facing glazed display next to the market door.
  const x=-13.88,z=29.27;
  box(m,walnut,x,1.64,z,2.47,1.89,.17);
  box(m,"districtGlass",x,1.62,z-.10,2.27,1.69,.05);
  for(const u of [-.74,0,.74])box(m,"districtCopper",x+u,1.62,z-.136,.047,1.70,.046);
  for(const v of [1.02,2.06,2.40])box(m,walnut,x,v,z-.136,2.29,.062,.053);
  box(m,"districtPale",x,.68,z-.03,2.65,.16,.36);
  for(const [u,r] of [[-.41,.20],[.35,.245]]){
    strut(m,brass,[x+u,2.03,z-.17],[x+u,1.72,z-.17],.014);
    clockFace(m,x+u,1.54,z-.17,r,false);
  }
  // The pocket watch hanging from the cast bracket is visible from the station.
  box(m,"districtIron",-19.02,2.97,29.13,.091,.11,.85);
  strut(m,"districtIron",[-19.02,2.59,29.27],[-19.02,2.96,28.79],.044);
  ring(m,brass,plane(-19.02,2.76,28.78),.13,.095,.010,16);
  box(m,brass,-19.02,2.62,28.78,.17,.10,.08);
  clockFace(m,-19.02,2.12,28.78,.48,false);
}
function shelfAndBench(m){
  const b=get("dial-bench"),x=b.x,z=b.z;
  box(m,walnut,x,.91,z,b.w,.14,b.d);
  box(m,"districtSlat",x,.965,z,b.w+.08,.062,b.d+.045);
  for(const u of [-1.87,1.87])for(const v of [-.41,.41])box(m,walnut,x+u,.44,z+v,.155,.88,.155);
  for(let i=0;i<3;i++){
    const xx=x-1.45+i*1.46;
    box(m,walnut,xx,.78,z,1.42,.20,b.d-.05);
    box(m,"districtPine",xx,.77,z-.528,1.34,.142,.025);
    box(m,brass,xx,.78,z-.554,.19,.035,.045);
  }
  box(m,"clock-deepgreen",x,.999,z,3.86,.015,.83);
  // The chipped station dial is sitting upright on two visible bench rests.
  for(const u of [-.46,.46]){
    box(m,walnut,x-.24+u,1.045,z-.08,.16,.095,.52);
    strut(m,"districtWood",[x-.24+u,1.05,z+.20],[x-.24+u,1.59,z-.02],.08);
  }
  clockFace(m,x-.24,1.84,z-.076,.80,true);
  // Movement clamped open beside the dial. Three keyed wheels and a pallet
  // sit on posts in front of a blackened plate.
  const xx=x+1.12,zz=z-.05;
  box(m,"clock-lacquer",xx,1.055,zz,.89,.11,.45);
  box(m,dark,xx,1.42,zz,.82,.62,.085);
  for(const [u,v,r,n,mat] of [[-.19,.02,.197,14,brass],[.13,.10,.145,12,"clock-honey"],[.08,-.145,.119,10,brass]])
    gear(m,plane(xx+u,1.42+v,zz-.067),r,n,.012,mat);
  for(const u of [-.32,.32])for(const v of [-.21,.21])disk(m,"clock-steel",plane(xx+u,1.42+v,zz-.054),.026,.009,10);
  // An oil cup, a turning key and a pair of dividers rest on the felt.
  box(m,"clock-honey",x-1.58,1.031,z-.17,.22,.057,.17);
  box(m,"clock-enamel",x-1.58,1.068,z-.17,.14,.024,.095);
  strut(m,"clock-steel",[x-1.21,1.019,z-.29],[x-1.45,1.019,z+.03],.023);
  strut(m,"clock-steel",[x-1.48,1.019,z-.29],[x-1.45,1.019,z+.03],.023);
  box(m,"clock-honey",x-1.45,1.031,z+.025,.051,.020,.05);
  strut(m,brass,[x+.50,1.02,z-.31],[x+.50,1.02,z-.085],.029);
  box(m,brass,x+.50,1.023,z-.30,.15,.029,.054);
  // Hanging hand tools and the parts drawers share one broad maple rack.
  const tx=-13.61,tz=34.72;
  box(m,walnut,tx,2.44,tz,1.47,1.22,.12);
  box(m,"districtPine",tx,2.43,tz-.078,1.33,1.08,.031);
  for(let i=0;i<5;i++){
    const u=tx-.49+i*.245,h=2.56+(i%2)*.09;
    box(m,brass,u,2.88,tz-.102,.051,.055,.026);
    if(i===0 || i===4){
      for(const side of [-1,1])strut(m,"clock-steel",[u+.015*side,h+.23,tz-.111],[u+.10*side,h-.19,tz-.114],.027);
    }else{
      box(m,i%2?"clock-lacquer":walnut,u,h+.108,tz-.110,.069,.22,.057);
      box(m,"clock-steel",u,h-.137,tz-.111,.037,.31,.03);
    }
  }
}
function regulator(m){
  const b=get("regulator"),x=b.x,z=b.z;
  box(m,walnut,x,1.20,z,b.w-.08,2.30,b.d-.08);
  box(m,"districtPine",x,.14,z,b.w,.28,b.d);
  box(m,"districtPine",x,2.37,z,b.w,.13,b.d);
  box(m,dark,x,1.03,z-.21,.64,1.27,.036);
  for(const u of [-.30,.30])box(m,"districtSlat",x+u,1.04,z-.241,.046,1.32,.044);
  for(const u of [-.16,.15]){box(m,brass,x+u,1.25,z-.24,.014,.72,.016);box(m,"clock-honey",x+u,.91-u,z-.25,.075,.26,.067);}
  box(m,brass,x,1.03,z-.253,.019,1.03,.016);
  disk(m,brass,plane(x,.58,z-.269),.158,.002,22);
  clockFace(m,x,1.98,z-.24,.295,false);
}
function lamp(m){
  const x=-15.64,z=33.43;
  box(m,dark,x,3.23,z,.033,.45,.033);
  const p=(r,h,i)=>[x+r*Math.sin(i*Math.PI/8),h,z+r*Math.cos(i*Math.PI/8)];
  for(let i=0;i<16;i++)face(m,"districtCopper",[p(.082,3.12,i),p(.082,3.12,i+1),p(.39,2.92,i+1),p(.39,2.92,i)]);
  face(m,"clock-light",Array.from({length:16},(_,i)=>p(.377,2.919,i)));
}
// The station's original fourth concourse bay extended into this part of the
// market square as distant scenery. Terminate its lower walls against the
// workshop's east wall, retaining the cornice and every adjacent platform bay.
function joinConcourse(m){
  const east=get("east").x,ceiling=3.54;
  const result={...m,vertices:[...m.vertices],faces:[]};
  function cut(points,axis,value,side){
    const kept=[];
    for(let i=0;i<points.length;i++){
      const a=points[(i+points.length-1)%points.length],b=points[i];
      const da=(a[axis]-value)*side,db=(b[axis]-value)*side;
      if((da<0)!==(db<0)){
        const t=da/(da-db);
        kept.push(a.map((v,k)=>v+t*(b[k]-v)));
      }
      if(db>=0)kept.push(b);
    }
    return kept;
  }
  for(const f of m.faces){
    const points=f.indices.map(i=>m.vertices[i]);
    if(!points.every(p=>p[2]>30.5 && p[2]<33.4) || !points.some(p=>p[0]<east && p[1]<ceiling)){
      result.faces.push(f);continue;
    }
    const beside=cut(points,0,east,1),above=cut(cut(points,0,east,-1),1,ceiling,1);
    for(const part of [beside,above])if(part.length>=3)face(result,f.material,part);
  }
  return result;
}
export function addClockmakersRoom(city){
  const m=mesh("yerevan-clockmakers-room");
  const plans=clockworkPlans();
  walls(m);facade(m);shelfAndBench(m);regulator(m);lamp(m);
  return {...city,explorePlace:visit,materials:{...city.materials,...finishes},
    meshes:[...city.meshes.map(part=>part.id==="platform-clock-benches-and-concourse"?joinConcourse(part):part),m,plans],
    instances:[...city.instances,instance(m.id,0,0,0),instance(plans.id,0,0,0)]};
}
