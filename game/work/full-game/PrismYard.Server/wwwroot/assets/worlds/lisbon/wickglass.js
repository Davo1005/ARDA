import {fanlight} from "./fanlight.js";
import {box,instance,mesh} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

const gold="hoistBrass",rust="hoistRed",ivory="hoistBone",night="hoistGlaze",
  ink="flRubber",teal="hlSling",foam="hlKnot",clay="hlFold",red="hlLock",
  blue="tileBlue",steel="hlEdge",peach="hlParcel";
const postX=6.55,postZ=-20.1;
const tileY=3.05,tileZ=-6.55;
const tau=2*Math.PI;
const square=(p,mat,u,v,r,d)=>p.patch(mat,[[u-r,v,d],[u,v+r,d],[u+r,v,d],[u,v-r,d]]);

function crescent(p,u,v,r,d,back){
  p.disk(gold,u,v,d,r,28);
  p.disk(back,u+r*.36,v+r*.19,d+1,.83*r,24);
  square(p,ivory,u+r*.64,v+r*.23,.18*r,d+2);
}

// The granite foot marks the actual stopping width. Paint the street
// faces and taper the cap below ankle height without widening the shaft.
function plinth(m){
  box(m,steel,postX,.339,postZ,.44,.038,.44);
  box(m,gold,postX,.369,postZ,.424,.022,.424);
  box(m,night,postX,.394,postZ,.36,.028,.36);
  box(m,teal,postX,.42,postZ,.224,.024,.224);
  for(const east of [false,true]){
    const p=panel(m,([u,v,d])=>{
      const depth=.2206+d*.00048;
      return east ? [postX+depth,.16+v,postZ+u] : [postX+u,.16+v,postZ-depth];
    },-1);
    p.rect(ink,0,0,0,.438,.30);
    p.rect(east?rust:gold,0,0,1,.425,.275);
    p.rect(east?ink:night,0,0,2,.397,.246);
    for(const s of [-1,1]){
      for(const t of [-1,1])p.disk(ivory,s*.18,t*.103,3,.007,8);
      p.rect(east?red:foam,s*.18,0,3,.012,.115);
    }
    if(east){
      for(const [c,w,h,d] of [[red,.161,.078,3],[ink,.116,.051,4]]){
        p.patch(c,[[-w,0,d],[-w*.45,h,d],[w*.45,h,d],[w,0,d],[w*.45,-h,d],[-w*.45,-h,d]]);
      }
      p.disk(red,0,0,5,.06,16);
      p.disk(ink,0,0,6,.034,12);
      p.disk(ivory,-.01,.014,7,.013,8);
      for(const s of [-1,1])p.rect(red,0,s*.093,3,.124,.009);
    }else{
      for(const x of [-.109,0,.109]){
        p.rect(gold,x,-.021,3,.027,.117);
        p.patch(gold,[[x-.049,.014,3],[x,.088,3],[x+.049,.014,3]]);
        p.rect(foam,x,-.096,3,.058,.008);
      }
    }
  }
}

function lantern(m){
  const p=panel(m,([u,v,d])=>[postX+u,3.48+v,postZ-.156-d*.00085],-1);
  p.rect(steel,0,0,0,.298,.477);
  p.rect(gold,0,0,1,.282,.455);
  p.rect(teal,0,0,2,.261,.437);
  for(const s of [-1,1]){
    p.brace(steel,-.133,s*.108,0,s*.222,.026,3);
    p.brace(steel,.133,s*.108,0,s*.222,.026,3);
    square(p,ivory,0,s*.173,.024,4);
    p.rect(ink,s*.108,0,3,.012,.438);
  }
  p.disk(ink,0,0,4,.145,32);
  p.disk(gold,0,0,5,.13,32);
  p.disk(night,0,0,6,.116,32);
  crescent(p,-.01,0,.081,7,night);
  for(const s of [-1,1]){
    box(m,night,postX+.168*s,3.48,postZ-.168,.037,.194,.037);
    box(m,gold,postX+.168*s,3.48,postZ-.168,.039,.06,.039);
  }
  const q=panel(m,([u,v,d])=>[postX+.156+d*.00085,3.48+v,postZ+u],-1);
  for(const s of [-1,1]){
    q.brace(steel,-.148,s*.066,0,s*.228,.021,1);
    q.brace(steel,.148,s*.066,0,s*.228,.021,1);
    square(q,teal,0,s*.136,.041,2);
  }
  square(q,night,0,0,.129,3);
  square(q,gold,0,0,.096,4);
  q.rect(steel,0,0,5,.026,.118);
  q.rect(steel,0,0,6,.118,.026);
}

// Glazed route board above the painters' workshop. The skyline and the
// working brass rail are built in the same coordinates as the tram.
const track=u=>u*.36-.08;
function nightLine(m){
  box(m,steel,6.205,tileY,tileZ,.02,1.44,2.54);
  const p=panel(m,([u,v,d])=>[6.216+.0012*d,tileY+v,tileZ+u],-1);
  p.rect(ivory,0,0,0,2.516,1.416);
  p.rect(night,0,0,1,2.477,1.383);
  p.rect(gold,0,0,2,2.301,1.207);
  p.rect(ink,0,0,3,2.265,1.168);
  const patch=(c,d,a)=>p.patch(c,a.map(([x,y])=>[x,y,d]));
  for(const s of [-1,1]){
    for(let i=-9;i<=9;i++){
      const x=i*.119;
      square(p,i%2?ivory:teal,x,s*.645,.031,2);
    }
    for(let i=-5;i<=5;i++)square(p,i%2?ivory:teal,s*1.195,i*.11,.032,2);
    for(const t of [-1,1])p.disk(gold,s*1.195,t*.645,2,.035,8);
  }
  // Indigo sky, a crescent and sea lights over the terraced roofs.
  p.rect(night,0,.096,4,2.254,.951);
  crescent(p,-.285,.354,.159,5,night);
  for(const [x,y]of [[-.96,.45],[-.518,.32],[-.019,.449],[.175,.362],[.415,.49]]){
    square(p,ivory,x,y,.019,6);
  }
  for(let i=0;i<10;i++){
    const x=-1.024+i*.224,h=.56+.038*i+.064*Math.sin(i*4);
    p.rect(i%2?blue:steel,x,-.558+h/2,7,.204,h);
    patch(i%2?clay:rust,8,[[x-.105,h-.557],[x,h-.458],[x+.105,h-.557]]);
    for(const s of [-1,1])p.rect(ink,x+.05*s,h-.632,8,.044,.064);
  }
  // Red lens above the pier. Light stays below its own aperture.
  patch(rust,9,[[-.843,.254],[-1.112,-.294],[-.711,-.179]]);
  p.rect(ink,-.806,.28,10,.423,.086);
  p.disk(ink,-.806,.28,11,.123,16);
  p.disk(red,-.806,.28,12,.078,16);
  p.disk(ivory,-.821,.301,13,.024,10);
  for(const s of [-1,1])p.rect(red,-.806+s*.218,.28,11,.076,.032);
  p.rect(ivory,.833,.319,9,.416,.273);
  patch(rust,10,[[.562,.453],[.832,.568],[1.108,.453]]);
  p.rect(steel,.834,.345,11,.165,.046);
  p.rect(steel,.834,.345,12,.046,.165);
  for(const s of [-1,1])p.rect(teal,.833+s*.157,.301,10,.03,.175);
  patch(steel,13,[[-1.117,-.549],[-1.117,track(-1.117)],[1.117,track(1.117)],[1.117,-.549]]);
  for(let i=0;i<10;i++){
    const x=-.862+.19*i;
    p.rect(teal,x,track(x)-.047,14,.168,.055);
  }
  p.brace(gold,-1.115,track(-1.115),1.115,track(1.115),.034,15);
  for(const x of [-.536,-.176,.184,.544,.904]){
    p.disk(ink,x,track(x)-.181,16,.089,12);
    p.disk(night,x,track(x)-.181,17,.065,12);
  }
  for(let i=0;i<3;i++)p.rect(blue,.634,-.493+.048*i,15,.78-.18*i,.017);
}

export function withWickglass(scene){
  const m=mesh("wickglass-marker");
  m.decoration=true;
  plinth(m);
  lantern(m);
  nightLine(m);
  const frame=fanlight(postX,postZ);
  return {...scene,meshes:[...scene.meshes,m,frame],
    instances:[...scene.instances,instance(m.id,0,0,0),instance(frame.id,0,0,0)]};
}

const black=[16,36,54],brass=[225,137,45],amber=[255,209,67],light=[255,255,198],
  glass=[96,222,220],shade=[26,92,112],signal=[255,69,50];
const ease=v=>{const x=Math.min(1,Math.max(0,v));return x*x*(3-2*x);};

function star(p,x,y,d,r,c){
  for(let i=0;i<4;i++){
    const a=i*tau/4,co=Math.cos(a),si=Math.sin(a);
    p.patch(c,[[x-r*.22*si,y+r*.22*co,d],[x+r*co,y+r*si,d],[x+r*.22*si,y-r*.22*co,d]]);
  }
}

function ride(m,stage,t){
  const p=panel(m,([u,v,d])=>[6.248+.002*d,tileY+v,tileZ+u],-1);
  const alarm=stage==="alarm";
  const travel=stage==="lit"?1:stage==="ride"?ease((t-.38)/3.35):0;
  const u=-.869+1.687*travel;
  if(alarm){
    const beam=-.908+.181*Math.cos(3*t);
    p.patch(signal,[[-.82,.215,0],[beam-.08,-.51,0],[beam+.08,-.51,0]]);
    p.disk(light,-.806,.28,1,.04,10);
  }
  for(const x of [-.536,-.176,.184,.544,.904]){
    const r=ease((u-x+.198)/.112);
    if(r>0)star(p,x,track(x)-.181,1,.086*r,amber);
  }

  // Both wheels follow the rail. Their axles slope with the hill while
  // the passenger deck stays level above the uphill wheel.
  const y=track(u)+.189;
  p.brace(black,u-.147,y-.149,u+.148,y-.043,.042,3);
  for(const s of [-1,1]){
    const x=u+s*.125,h=track(x)+.058;
    p.rect(black,x,(h+y)/2,2,.046,y-h);
    p.disk(black,x,h,4,.047,12);
    p.disk(brass,x,h,5,.029,12);
    const a=-Math.hypot(1,.36)*(u+.869)/.047;
    p.disk(light,x+.018*Math.cos(a),h+.018*Math.sin(a),6,.009,6);
  }
  box(m,shade,6.263,tileY+y+.048,tileZ+u,.036,.194,.384);
  p.rect(black,u,y+.05,18,.396,.217);
  p.rect(brass,u,y+.05,19,.364,.188);
  p.rect(amber,u,y-.003,20,.363,.069);
  p.rect(black,u,y+.157,20,.436,.034);
  p.rect(light,u,y+.173,21,.386,.012);
  for(const s of [-1,0,1]){
    const x=u+s*.115;
    p.rect(shade,x,y+.086,20,.102,.092);
    p.rect(glass,x,y+.093,21,.084,.067);
    p.disk(black,x,y+.078,22,.021,10);
    p.rect(black,x,y+.058,23,.06,.023);
  }
  p.rect(black,u,y,21,.109,.059);
  p.rect(light,u,y,22,.048,.013);
  p.rect(light,u,y,23,.013,.048);
  for(const s of [-1,1])p.disk(alarm?signal:light,u+s*.148,y,21,.016,8);
}

function ignite(m,t){
  const p=panel(m,([u,v,d])=>[postX+u,3.48+v,postZ-.168-.001*d],-1);
  for(const s of [-1,1]){
    const k=ease(t*2.4);
    if(k>0)p.rect(light,s*.118,0,1,.009,.403*k);
    for(const side of [-1,1]){
      const r=ease((t-(side+1)*.18)*1.5);
      if(r>0)star(p,s*.055,side*.158,2,.026*r,light);
    }
    star(p,0,s*.181,2,.016+.019*ease(t),amber);
  }
  // A ring of light traces the glass without hiding the crescent.
  for(let i=0;i<32;i++){
    const a=i*tau/32,b=a+tau/32;
    const at=(a,r)=>[r*Math.cos(a),r*Math.sin(a),3];
    if(i<32*ease(t/1.3))p.patch(light,[at(a,.133),at(b,.133),at(b,.118),at(a,.118)]);
  }
}

const signals=new WeakMap();
export function wickFaces(context){
  const {stage,still,elapsed}=context.player.wick;
  const tick=still?96:Math.min(96,Math.max(0,Math.round(elapsed*.024)));
  const cached=signals.get(context.canvas);
  if(cached?.stage===stage && cached.tick===tick)return cached.faces;
  const m=mesh("night-route");
  if(stage==="spark"||stage==="home")ignite(m,tick/24);
  else ride(m,stage,tick/24);
  const faces=m.faces.map(({material,indices})=>({color:material,points:indices.map(i=>m.vertices[i])}));
  if(context.canvas)signals.set(context.canvas,{stage,tick,faces});
  return faces;
}
