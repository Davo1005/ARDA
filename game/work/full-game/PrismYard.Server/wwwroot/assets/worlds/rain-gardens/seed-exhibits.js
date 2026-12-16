import {box,face,mesh,solid,strut} from "../../depot/geometry.js";

const colours={
  seedFrame:"#486257",seedBatten:"#769180",seedCounter:"#b38a58",seedOak:"#896541",
  seedEnd:"#c49a65",seedInk:"#34453d",seedCream:"#e2cda3",seedFold:"#f4e2bc",seedCopper:"#af875b",
  bedEarth:"#5e4e3e",bedOchre:"#a7875c",bedDamp:"#76604b",seedStem:"#638151",seedLeaf:"#769464",
  seedDeepLeaf:"#466950",cornLeaf:"#6b9389",goldRay:"#e39b32",goldRim:"#ffd07b",
  blueRay:"#566fc7",blueRim:"#97a9ef",roseRay:"#d581a1",roseRim:"#f2adc1",
  seedAmber:"#9e642f",seedGold:"#e4b144",seedViolet:"#604c79",seedAnther:"#ead599"
};
export const seedExhibitMaterials=Object.fromEntries(Object.entries(colours).map(([key,color])=>[key,{color}]));
const tau=2*Math.PI,bedZ=[12.6,16.65,20.7];
const species=[
  {name:"CALENDULA",rays:12,base:"goldRay",rim:"goldRim",hub:"seedAmber",radius:.119,
   edge:[[-.10,.16],[-.21,.60],[-.19,.88],[-.07,1.01],[.055,1.035],[.18,.91],[.20,.64],[.10,.16]]},
  {name:"CORNFLOWER",rays:7,base:"blueRay",rim:"blueRim",hub:"seedViolet",radius:.108,
   edge:[[-.13,.14],[-.40,.75],[-.28,.70],[-.26,.99],[-.09,.87],[.012,1.08],[.13,.84],[.31,.995],[.32,.71],[.15,.14]]},
  {name:"COSMOS",rays:8,base:"roseRay",rim:"roseRim",hub:"seedGold",radius:.140,
   edge:[[-.11,.13],[-.32,.49],[-.385,.82],[-.24,1.01],[-.045,.965],[.025,.87],[.18,1.025],[.39,.836],[.33,.47],[.11,.13]]}
];

// Singular, stable petal outlines carry both the moulded packet illustration
// and the flower it identifies. Only their orientation and depth profile differ.
function corolla(m,kind,at,embossed){
  const spec=species[kind],deep=embossed?.034:.13;
  for(let ray=0;ray<spec.rays;ray++){
    const a=tau*ray/spec.rays,c=Math.cos(a),s=Math.sin(a);
    const sample=(u,v,h)=>at(c*u-s*v,s*u+c*v,h);
    const edge=spec.edge.map(([u,v])=>sample(u,v,embossed?0:.086*(v-.32)**2+.021*u));
    // A ray uses three coloured fans with a shared keel. Each outline vertex
    // is transformed once; the fan anchor preserves the cornflower's teeth.
    const first=m.vertices.length,k=first+edge.length;
    m.vertices.push(...edge,sample(0,.56,deep));
    const split=Math.floor(edge.length/2)+1;
    for(const [a,b,material] of [[0,2,spec.rim],[2,split,spec.base],[split,edge.length,spec.base]]){
      const indices=[k];
      for(let j=b;j>=a;j--)indices.push(first+j%edge.length);
      m.faces.push({material,indices});
    }
  }
  const hub=kind===1?.245:.286;
  function circle(r,h){return Array.from({length:12},(_,i)=>at(r*Math.cos(tau*i/12),r*Math.sin(tau*i/12),h));}
  const base=circle(hub,embossed?0:.002),lip=circle(hub*.77,embossed?.064:.142);
  for(let i=0;i<12;i++)face(m,spec.hub,[base[i],base[(i+1)%12],lip[(i+1)%12],lip[i]]);
  face(m,spec.hub,lip);
  for(let i=0;i<(kind===1?4:6);i++){
    const a=tau*i/(kind===1?4:6),u=.129*Math.cos(a),v=.129*Math.sin(a),h=embossed?.067:.146,r=.041;
    face(m,kind===1?"blueRim":"seedAnther",[at(u-r,v,h),at(u,v+r*.75,h),at(u+r,v,h),at(u,v-r*.75,h)]);
  }
}

// Small cut-metal names on the drawer fronts, readable from the packet aisle.
const glyphs={A:["010","101","111","101","101"],C:["111","100","100","100","111"],
  D:["110","101","101","101","110"],E:["111","100","110","100","111"],F:["111","100","110","100","100"],
  L:["100","100","100","100","111"],M:["10001","11011","10101","10001","10001"],N:["1001","1101","1011","1001","1001"],
  O:["111","101","101","101","111"],R:["110","101","110","101","101"],S:["111","100","111","001","111"],
  U:["101","101","101","101","111"],W:["10001","10001","10101","11011","10001"]};
function nameplate(m,label,x,y,z){
  const pitch=.0165;
  const length=[...label].reduce((n,c)=>n+glyphs[c][0].length+1,0)-1;
  let start=x-length*pitch/2;
  for(const ch of label){
    const glyph=glyphs[ch];
    for(let row=0;row<5;row++)for(const bit of glyph[row].matchAll(/1+/g)){
      const a=start+bit.index*pitch,b=a+bit[0].length*pitch,top=y+(.5*5-row)*pitch;
      face(m,"seedCream",[[a,top,z],[b,top,z],[b,top-pitch,z],[a,top-pitch,z]]);
    }
    start+=(glyph[0].length+1)*pitch;
  }
}

function packet(m,x,kind){
  const front=17.556,y=1.400,w=.597,h=.705;
  // Each folded envelope stands in a timber slot. The embossed relief starts
  // at the paper surface and its petal folds rise from the surrounding stock.
  box(m,"seedCream",x,y,front+.017,w,h,.034);
  face(m,"seedFold",[[x-w/2,y+h/2,front-.001],[x+w/2,y+h/2,front-.001],
    [x+.086,y+.224,front-.003],[x-.082,y+.224,front-.003]]);
  for(const u of [-.252,.252])box(m,"seedEnd",x+u,y-.067,front-.001,.006,.491,.002);
  const cy=y+.042,scale=.190;
  const at=(u,v,e)=>[x+u*scale,cy+v*scale,front-e*scale];
  // The stem and the two leaves are part of the printed key under the relief.
  strut(m,"seedDeepLeaf",[x-.085,y-.221,front-.005],[x+.012,cy,front-.005],.010);
  face(m,"seedLeaf",[[x-.051,y-.152,front-.006],[x-.112,y-.129,front-.006],[x-.161,y-.071,front-.006],[x-.082,y-.100,front-.006]]);
  face(m,"seedDeepLeaf",[[x-.065,y-.179,front-.006],[x+.004,y-.170,front-.006],[x+.042,y-.122,front-.006],[x-.029,y-.141,front-.006]]);
  corolla(m,kind,at,true);
  for(let j=0;j<=kind;j++)box(m,"seedInk",x+(j-kind*.5)*.042,y-.272,front-.002,.014,.049,.004);
  box(m,"seedCopper",x,y+.358,front+.006,.085,.075,.043);
}

function cabinet(m){
  const x=27.75,z=17.8;
  for(const s of [-1,1]){
    box(m,"seedFrame",x+s*1.90,.921,z+.044,.138,1.842,.467);
    box(m,"seedEnd",x+s*1.90,.079,z+.045,.158,.158,.492);
    strut(m,"seedOak",[x+s*1.900,1.563,z+.192],[x+s*1.900,1.878,z-.238],.067);
  }
  box(m,"seedFrame",x,.594,z+.020,3.72,.969,.572);
  box(m,"seedOak",x,1.447,z+.269,3.74,.794,.111);
  for(let i=0;i<15;i++)box(m,i%3?"seedOak":"seedCounter",x-1.725+i*.246,1.441,z+.205,.238,.779,.016);
  for(const y of [1.18,1.71])box(m,"seedBatten",x,y,z+.172,3.76,.077,.048);
  box(m,"seedEnd",x,1.018,z-.058,3.91,.102,.563);
  // Three recessed pigeonholes hold a front packet and two spare folded slips.
  for(let k=0;k<3;k++){
    const cx=x+(k-1)*1.17;
    box(m,"seedOak",cx,.655,z-.286,1.072,.511,.057);
    box(m,"seedCounter",cx,.653,z-.318,.974,.407,.022);
    box(m,"seedInk",cx,.710,z-.332,.790,.141,.013);
    nameplate(m,species[k].name,cx,.709,z-.339);
    box(m,"seedCopper",cx,.537,z-.333,.201,.079,.030);
    box(m,"seedFrame",cx,.520,z-.347,.139,.028,.018);
    for(let j=0;j<2;j++)box(m,j?"seedCream":"seedFold",cx-.047+j*.032,1.352+j*.015,17.614+j*.028,.575,.617,.027);
    packet(m,cx,k);
    box(m,"seedBatten",cx,1.070,17.532,.706,.056,.052);
  }
  const x0=x-2,x1=x+2,z0=z-.37,z1=z+.37;
  solid(m,"seedFrame",[[x0,1.862,z0],[x1,1.862,z0],[x1,1.916,z0],[x0,1.916,z0],
    [x0,1.954,z1],[x1,1.954,z1],[x1,2.009,z1],[x0,2.009,z1]]);
  for(let i=0;i<8;i++){
    const xx=x-1.858+i*.531;
    strut(m,"seedBatten",[xx,1.920,z0+.013],[xx,2.013,z1-.013],.021,.024);
  }
  box(m,"seedCopper",x,1.886,z0+.014,4,.049,.027);
}

function leaves(m,kind,base,side,turn){
  const [x,y,z]=base,dir=[Math.cos(turn)*side,Math.sin(turn)*side];
  const length=kind===1?.184:.213,width=kind===0?.054:.025;
  const point=(t,w,up)=>[x+dir[0]*t-dir[1]*w,y+up,z+dir[1]*t+dir[0]*w];
  const a=point(0,0,0),b=point(length*.52,width,.057),c=point(length,0,.127),d=point(length*.52,-width,.066);
  if(kind!==2){
    const mid=point(length*.56,0,.079);
    face(m,kind===1?"cornLeaf":"seedLeaf",[a,b,c,mid]);face(m,"seedDeepLeaf",[a,mid,c,d]);
  }else{
    // Cosmos has narrow, divided leaves on a wiry rachis.
    face(m,"seedDeepLeaf",[a,point(length*.52,.010,.068),c,point(length*.52,-.010,.068)]);
    for(const sign of [-1,1])for(const t of [.38,.66]){
      const start=point(t*length,0,t*.126);
      face(m,"seedLeaf",[start,point((t+.11)*length,sign*.019,t*.126+.015),
        point((t+.18)*length,sign*.069,t*.126+.064)]);
    }
  }
}

function plant(m,kind,i,zBed){
  const spec=species[kind],rootX=31.165+i*.406,rootZ=zBed+(i%2?.242:-.197);
  const dx=.058*Math.sin(i*1.79+kind),dz=.052*Math.cos(i*3.01+kind);
  const top=[rootX+dx,.835+.073*kind+.113*Math.cos(i*2.71+kind),rootZ+dz];
  const root=[rootX,.398,rootZ],joint=[rootX+dx*.24,.602+.044*kind,rootZ+dz*.27];
  strut(m,"seedStem",root,joint,.023);strut(m,"seedStem",joint,top,.018);
  leaves(m,kind,joint,-1,i*.71+.14);leaves(m,kind,[joint[0],joint[1]-.105,joint[2]],1,i*.71+.47);
  // The basal rosette breaks up the soil line even when upper leaves are edge-on.
  const low=[rootX,.443,rootZ];
  leaves(m,kind,low,1,i*.77+1.82);
  leaves(m,kind,[rootX,.477,rootZ],-1,i*.77-1.40);
  if(i%3===1){
    const x=rootX-.122,y=top[1]-.138,z=rootZ+.054;
    strut(m,"seedStem",joint,[x,y-.040,z],.013);
    const ring=Array.from({length:6},(_,j)=>[x+.027*Math.cos(tau*j/6),y,z+.027*Math.sin(tau*j/6)]);
    for(let j=0;j<6;j++){
      const a=ring[j],b=ring[(j+1)%6];
      face(m,"seedDeepLeaf",[[x,y-.047,z],a,b]);
      face(m,j%2?"seedLeaf":"cornLeaf",[a,[x-.011,y+.061,z+.005],b]);
    }
  }
  const a=(i===0?-1.13:i%2?Math.PI-.21:.07)+.45*Math.sin(2.73*i+kind*.46);
  const c=Math.cos(a),s=Math.sin(a),e=.69+.12*Math.sin(i+kind),q=Math.sqrt(1-e*e);
  const radius=spec.radius*(.94+.12*Math.cos(i*2.35+kind*.69));
  const at=(u,v,h)=>[top[0]+radius*(c*u-s*q*v+s*e*h),top[1]+radius*(e*v+q*h),
    top[2]+radius*(s*u+c*q*v-c*e*h)];
  // The green involucre joins the back of the petals to the stalk.
  const points=Array.from({length:7},(_,j)=>at(.28*Math.cos(tau*j/7),.28*Math.sin(tau*j/7),-.045));
  const bottom=at(0,0,-.31);
  for(let j=0;j<7;j++)face(m,"seedDeepLeaf",[bottom,points[j],points[(j+1)%7]]);
  corolla(m,kind,at,false);
}

function bed(m,kind){
  const z=bedZ[kind],x=33;
  box(m,"bedEarth",x,.218,z,4.29,.393,1.238);
  for(const s of [-1,1]){
    const zz=z+s*.630;
    for(const y of [.141,.341])box(m,"bedOchre",x,y,zz,4.4,.194,.086);
    box(m,"seedEnd",x,.449,zz,4.4,.028,.087);
    box(m,"seedOak",x+s*2.161,.238,z,.078,.431,1.174);
    for(let j=0;j<4;j++)box(m,"bedDamp",x-2.035+j*1.361,.249,zz+s*.026,.069,.412,.032);
  }
  for(let i=0;i<10;i++)plant(m,kind,i,z);
  const mx=31.12;
  strut(m,"seedOak",[mx,.390,z-.445],[mx,.649,z-.533],.042);
  box(m,"seedCream",mx,.623,z-.536,.282,.141,.033);
  for(let j=0;j<=kind;j++)box(m,"seedInk",mx+(j-kind*.5)*.044,.622,z-.555,.015,.075,.008);
}

export function buildSeedExhibits(){
  const m=mesh("rain-gardens-seed-exhibits");
  cabinet(m);
  for(let kind=0;kind<species.length;kind++)bed(m,kind);
  return m;
}
