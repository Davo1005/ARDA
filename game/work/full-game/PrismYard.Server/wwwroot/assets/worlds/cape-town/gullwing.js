import {box,instance,mesh} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

const iron="capeArt-rail", bronze="tmGold", brass="tmSun", ivory="tmLight",
  ink="tmInk", night="tmNight", rust="tmRust", red="tmRed", mint="tmFoam",
  teal="tmReef", sea="tmSea", blue="tmBlue", peach="tmPeach";
const tau=2*Math.PI;
const lintel=3.974, pin=7.284;
const uprights=[-.03,6.03];

// Enamel set between the timber rails. Local right is north and the back
// plates start just outside the planks. The cedar frames project further.
function plaque(m,side){
  const z=uprights[side],x=side?7.2596:7.2662;
  const p=panel(m,([u,v,d])=>[x+.00074*d,2.545+v*.9,z+u*.9],-1);
  const rim=(mat,r,h,d)=>{
    const k=.126;
    p.patch(mat,[[-r+k,h,d],[r-k,h,d],[r,h-k,d],[r,-h+k,d],
      [r-k,-h,d],[-r+k,-h,d],[-r,-h+k,d],[-r,h-k,d]]);
  };
  rim(night,.751,.635,0);
  rim(bronze,.723,.609,1);
  rim(brass,.709,.594,2);
  rim(ink,.692,.575,3);
  rim(side?sea:night,.662,.544,4);
  for(const a of [-1,1])for(const b of [-1,1]){
    p.disk(bronze,.613*a,.468*b,5,.037,8);
    p.disk(ivory,.614*a-.007,.468*b+.007,6,.017,8);
  }
  return p;
}

function scanner(p){
  // Red inspection seal. A brass grating carries the scan across the iris.
  for(let i=0;i<20;i++){
    const a=(i+.5)*tau/20,c=Math.cos(a),s=Math.sin(a);
    p.brace(i%5?rust:brass,.38*c,.38*s,.48*c,.48*s,i%5 ? .024 : .044,5);
  }
  const eye=(mat,w,h,d)=>p.patch(mat,[[-w,0,d],[-w*.44,h*.86,d],[0,h,d],
    [w*.44,h*.86,d],[w,0,d],[w*.44,-h*.86,d],[0,-h,d],[-w*.44,-h*.86,d]]);
  eye(bronze,.64,.353,6);
  eye(red,.613,.325,7);
  eye(ink,.533,.263,8);
  p.disk(rust,0,0,9,.262,24);
  p.disk(red,0,0,10,.212,24);
  p.disk(night,0,0,11,.153,16);
  p.disk(peach,-.043,.058,12,.077,12);
  p.disk(ivory,-.062,.078,13,.036,10);
  for(const s of [-1,1]){
    p.rect(peach,s*.368,.007,11,.275,.034);
    p.rect(red,0,s*.451,6,.21,.027);
  }
}

function water(p){
  // A jug on the water crew's side, decorated with their two uneven sails.
  const patch=(mat,d,pts)=>p.patch(mat,pts.map(([u,v])=>[u,v,d]));
  p.disk(ink,-.135,0,5,.466,30);
  p.disk(bronze,-.135,0,6,.427,30);
  p.disk(brass,-.135,0,7,.392,30);
  p.disk(ink,-.409,.086,8,.185,16);
  p.disk(bronze,-.408,.086,9,.136,16);
  p.disk(sea,-.408,.086,10,.092,16);
  const jug=[[-.446,.011],[-.331,.207],[-.327,.373],[.032,.41],
    [.086,.326],[.38,.36],[.443,.268],[.21,.215],[.112,.065],
    [.146,-.103],[.085,-.313],[-.124,-.408],[-.354,-.316],[-.452,-.158]];
  // The spout, neck and bowl use separate convex faces.
  patch(night,11,[jug[0],jug[1],jug[8],jug[9],...jug.slice(10)]);
  patch(ink,12,[jug[0],jug[2],jug[3],jug[4],jug[8]]);
  patch(ink,12,[jug[4],jug[5],jug[6],jug[7],jug[8]]);
  patch(teal,13,[[-.407,.014],[-.265,.209],[.064,.193],[.112,-.115],
    [.034,-.286],[-.126,-.356],[-.323,-.287],[-.412,-.135]]);
  patch(sea,14,[[-.399,-.011],[-.312,.123],[-.107,.157],[.059,.074],
    [.107,-.106],[.026,-.269],[-.165,-.328],[-.33,-.258]]);
  p.brace(blue,-.296,.307,.012,.339,.053,14);
  p.brace(mint,.022,.368,.395,.32,.033,15);
  patch(ivory,15,[[-.355,-.14],[-.18,.109],[-.18,-.14]]);
  patch(ivory,15,[[-.132,-.14],[-.132,.045],[.01,-.14]]);
  p.rect(brass,-.169,-.188,15,.351,.034);
  for(let i=0;i<3;i++){
    const u=.431-.026*i,v=.094-.202*i;
    patch(mint,14,[[u-.067,v],[u,v+.121],[u+.067,v]]);
    p.disk(mint,u,v,14,.067,12);
    p.disk(blue,u+.007,v-.01,15,.048,10);
    p.disk(ivory,u-.023,v+.008,16,.015,8);
  }
  for(const [v,w]of [[-.438,.456],[-.49,.259]])p.rect(blue,.385,v,9,w,.018);
}

function medallion(m){
  const p=panel(m,([u,v,d])=>[pin+d*.0014,lintel+v,3+u],-1);
  box(m,iron,7.267,lintel,3,.034,.679,3.94);
  p.rect(bronze,0,0,1,3.875,.625);
  p.rect(ink,0,0,2,3.834,.586);
  for(const s of [-1,1]){
    for(const y of [-.251,.251])p.rect(sea,s*1.14,y,3,1.41,.023);
    for(let i=0;i<3;i++){
      const x=s*(.65+i*.415);
      p.disk(bronze,x,0,3,.149,18);
      p.disk(night,x,0,4,.121,16);
      p.disk(sea,x,0,5,.089,12);
    }
    for(const v of [-.202,.202])p.disk(brass,s*1.818,v,4,.028,8);
    p.brace(brass,s*1.718,-.12,s*1.814,0,.037,4);
    p.brace(brass,s*1.814,0,s*1.718,.12,.037,4);
  }
  p.disk(night,0,0,4,.412,32);
  p.disk(bronze,0,0,5,.388,32);
  p.disk(brass,0,0,6,.368,32);
  p.disk(ink,0,0,7,.327,32);
  p.disk(rust,0,0,8,.25,28);
  p.disk(red,0,.016,9,.214,28);
  for(const s of [-1,1]){
    p.patch(ivory,[[0,-.03,10],[s*.119,.112,10],[s*.334,.16,10],[s*.157,.038,10]]);
    p.patch(brass,[[0,-.03,11],[s*.157,.038,11],[s*.05,-.102,11]]);
  }
  p.disk(ivory,0,-.024,12,.058,10);
  p.rect(brass,0,-.163,10,.134,.019);
}

export function withGullwing(scene){
  const m=mesh("spindle-gullwing");
  m.decoration=true;
  scanner(plaque(m,0));
  water(plaque(m,1));
  medallion(m);
  return {...scene,meshes:[...scene.meshes,m],instances:[...scene.instances,instance(m.id,0,0,0)]};
}

// A pair of water signals runs out from the bird with each turn. Keep
// finished lamps stationary and show the final state for reduced motion.
export function hallLights({stage,elapsed,still}){
  const faces=[],t=still ? 1 : Math.min(1,Math.max(0,elapsed/880));
  const flow=t*t*(3-2*t),aqua=[63,238,243],light=[255,255,222],rim=[24,155,191];
  const point=(u,v,d)=>[pin+.021+.002*d,lintel+v,3+u];
  function disc(color,u,v,r,d){
    const points=Array.from({length:16},(_,i)=>{
      const a=i*tau/16;
      return point(u+r*Math.cos(a),v+r*Math.sin(a),d);
    });
    faces.push({color,points});
  }
  for(const s of [-1,1]){
    const end=.65+.415*(stage-1),u=.41+(end-.41)*flow;
    const length=Math.max(u,stage>1?end-.415:.41);
    if(length>.41)faces.push({color:aqua,points:[
      point(s*.41,-.016,0),point(s*length,-.016,0),
      point(s*length,.016,0),point(s*.41,.016,0)]});
    for(let i=0;i<stage;i++){
      const head=i===stage-1,x=s*(head?u:.65+.415*i);
      const r=head ? .053+.068*flow : .121;
      disc(rim,x,0,r,1);
      disc(aqua,x,0,r*.83,2);
      disc(light,x-.014,.017,r*.49,3);
    }
  }
  return faces;
}
