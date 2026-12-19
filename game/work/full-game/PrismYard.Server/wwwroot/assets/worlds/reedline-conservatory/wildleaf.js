import {instance,mesh} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

// The gardeners use gold wings to link the damaged irrigation pipe
// to the herbarium. The sorter puts its own red stroke across the moth.
const palette={
  wlNight:"#0a2134",wlWater:"#13475a",wlTeal:"#207775",wlJade:"#36b78f",
  wlMint:"#a8edb8",wlPaper:"#fff5cf",wlAmber:"#ffb331",wlSun:"#ffe67a",
  wlRust:"#d35031",wlAlert:"#ff452e",wlBlue:"#0085ec",wlSky:"#63e8ff"
};
const materials=Object.fromEntries(Object.entries(palette).map(([id,color])=>[id,{color}]));

// Local u reads left to right from the garden. Stand the large enamel
// panels off the plaster to keep their colours separate across the yard.
// The small pipe markings sit flush against the narrow corners.
function outside(m,b,axis,sign,centre,layer=.0008){
  const x=b.x+sign*b.w/2,z=b.z+sign*b.d/2;
  return panel(m,([u,y,t])=>axis==="x"
    ? [x+sign*t*layer,y,centre+sign*u]
    : [centre-sign*u,y,z+sign*t*layer],-1);
}

function frame(p,width,y,h){
  p.rect("wlNight",0,y,2,width,h);
  p.rect("wlAmber",0,y,4,width-.088,h-.084);
  p.rect("wlWater",0,y,6,width-.135,h-.132);
  p.rect("wlNight",0,y,8,width-.22,h-.224);
  for(const a of [-1,1])for(const b of [-1,1]){
    p.rect("wlPaper",a*(width/2-.11),y+b*(h/2-.113),10,.063,.064);
  }
}

function moth(p,cx,cy,k){
  for(const s of [-1,1]){
    const wing=(mat,t,points)=>p.patch(mat,points.map(([x,y])=>[cx+s*x*k,cy+y*k,t]));
    // The long tail follows the fold of the hindwing.
    wing("wlRust",13,[[0,-.12],[.55,-.04],[.62,-.44],[.44,-.69],[.1,-.45]]);
    wing("wlAmber",15,[[.07,-.22],[.54,-.16],[.56,-.42],[.42,-.59],[.14,-.41]]);
    wing("wlSun",17,[[.38,-.44],[.47,-.46],[.33,-.8]]);
    wing("wlAmber",18,[[.02,.09],[.41,.43],[1,.63],[.83,.04],[.12,-.31]]);
    wing("wlSun",20,[[.05,.11],[.42,.43],[1,.63],[.84,.41]]);
    wing("wlRust",20,[[.1,-.07],[.83,.04],[.12,-.31]]);
    wing("wlPaper",22,[[.65,.008],[.82,.26],[.75,.05]]);
    const x=cx+s*.51*k,y=cy+.126*k;
    p.disk("wlNight",x,y,23,.195*k,12);
    p.disk("wlSky",x,y,25,.143*k,12);
    p.disk("wlBlue",x,y,27,.092*k,10);
    p.brace("wlPaper",cx,cy+.128*k,cx+s*.212*k,cy+.403*k,.025*k,22);
  }
  p.brace("wlNight",cx,cy-.498*k,cx,cy+.16*k,.152*k,26);
  p.brace("wlPaper",cx,cy-.342*k,cx,cy+.074*k,.044*k,28);
  p.disk("wlPaper",cx,cy+.16*k,28,.086*k,10);
}

function moonbells(p,x,y,k){
  const pos=(u,v)=>[x+u*k,y+v*k];
  const line=(a,b,c,d,w)=>p.brace("wlJade",...pos(a,b),...pos(c,d),k*w,13);
  line(.08,-.74,.08,.62,.048);
  for(const s of [-1,1]){
    const tip=pos(s*.62,-.22);
    p.patch("wlJade",[[...pos(.08,-.72),15],[...pos(s*.315,-.34),15],[...tip,15]]);
    p.patch("wlMint",[[...pos(.08,-.72),17],[...pos(s*.48,-.53),17],[...tip,17]]);
  }
  for(const [u,v] of [[-.36,.52],[.414,.352],[-.224,.012]]){
    const side=Math.sign(u);
    line(.08,v+.045,u-side*.072,v+.129,.038);
    line(u-side*.072,v+.129,u,v,.038);
    p.disk("wlAmber",...pos(u,v-.31),19,k*.06,8);
    p.patch("wlPaper",[[-.197,-.282],[-.114,-.044],[0,.032],[.114,-.044],[.197,-.282]]
      .map(([a,b])=>[...pos(u+a,v+b),21]));
    p.patch("wlMint",[[...pos(u+.072,v-.048),23],[...pos(u+.197,v-.282),23],[...pos(u+.044,v-.282),23]]);
  }
}

function trail(p,x,y,end,count){
  for(let i=0;i<count;i++){
    const u=i/(count-1),h=y+.098*Math.sin(u*Math.PI*2);
    p.disk(i%3?"wlAmber":"wlPaper",x+(end-x)*u,h,14,i%3 ? .028 : .044,8);
  }
}

function gallery(m,block){
  const pole=block("gallery-end-cap");
  const bands=[outside(m,pole,"z",1,pole.x),...[-1,1].map(s=>outside(m,pole,"x",s,pole.z))];
  for(const p of bands){
    for(const y of [1.81,2.54,3.65]){
      p.rect("wlAmber",0,y,1,.124,.574);
      p.rect("wlNight",0,y,2,.102,.493);
      p.disk("wlSky",0,y,3,.044,8);
      for(const s of [-1,1])p.brace("wlPaper",0,y+s*.074,0,y+s*.195,.024,3);
    }
  }

  const scan=outside(m,block("north-west"),"z",1,-6.5,.00075);
  frame(scan,5.72,2.88,1.86);
  for(const s of [-1,1]){
    for(let i=0;i<4;i++){
      const x=s*(1.288+i*.292);
      scan.rect("wlTeal",x,2.88,10,.218,1.33);
      scan.rect("wlAlert",x,2.54+i*.193,12,.151,.145);
    }
    scan.rect("wlAlert",s*2.51,2.88,10,.092,1.318);
  }
  moth(scan,0,2.96,.935);
  scan.brace("wlAlert",-.83,2.194,.83,3.57,.113,31);
  const side=outside(m,block("west-north"),"x",-1,8.2,.00075);
  frame(side,3.50,1.7,2.45);
  moth(side,0,1.803,1.314);
  for(const s of [-1,1])trail(side,s*.71,1.12,s*1.424,6);
}

function herbarium(m,block){
  const wall=block("herbarium-south");
  const field=outside(m,wall,"z",-1,wall.x,.00065);
  frame(field,7.61,1.499,1.822);
  // The moth flies past the reeds to the white flowers.
  for(let i=0;i<6;i++){
    const x=-3.365+.213*i,h=[1.74,1.97,1.53,1.89,1.66,1.958][i];
    field.rect("wlJade",x,(h+.789)/2,11,.033,h-.789);
    field.rect("wlAmber",x,h,13,.114,.363);
    field.brace("wlMint",x,.92,x+.132,1.32,.046,14);
  }
  moth(field,-.707,1.545,.825);
  trail(field,.257,1.52,1.932,11);
  moonbells(field,2.8,1.476,.939);

  const west=outside(m,block("herbarium-west"),"x",-1,11.48,.00035);
  frame(west,2.93,1.50,1.80);
  moonbells(west,-.612,1.485,.919);
  moth(west,.62,1.605,.608);
  const north=outside(m,block("herbarium-north-west"),"z",1,-29.72,.0005);
  frame(north,3.69,1.5,1.797);
  for(const x of [-1.054,1.054])moonbells(north,x,1.472,.92);
  north.disk("wlWater",0,1.5,11,.481,20);
  north.disk("wlSun",0,1.5,13,.374,20);
  north.disk("wlWater",.133,1.606,15,.314,20);
}

export function withWildleaf(scene,plan){
  const m=mesh("wildleaf-cues");
  m.decoration=true;
  const block=id=>plan.blocks.find(b=>b.id===id);
  gallery(m,block);
  herbarium(m,block);
  return {...scene,materials:{...scene.materials,...materials},
    meshes:[...scene.meshes,m],instances:[...scene.instances,instance(m.id,0,0,0)]};
}
