import {box,face,mesh} from "../../depot/geometry.js";

const colors={
  netBacking:"#354d50",netInset:"#3d5858",netOak:"#a47b4f",netEnd:"#765c45",netCleat:"#d0ae7d",
  netFlax:"#c5ab7c",netTwist:"#e4c993",netShadow:"#806d51",netCork:"#c58d55",netCorkLip:"#e1b175",
  netMend:"#dd6c4f",netMendLit:"#ffad82",netMendShade:"#944636",netFray:"#e2ce99",
  netInk:"#355451",netCard:"#e4d4ad",netNeedle:"#d29862",netNeedleSide:"#926141",netBrass:"#d3ad65"
};
export const mendingNetMaterials=Object.fromEntries(Object.entries(colors).map(([id,color])=>[id,{color}]));
const meshTint=["netFlax","netTwist","netShadow","netFlax"];
const repairTint=["netMend","netMendLit","netMendShade","netMend"];
const route=[
  [3,7],[4,6],[3,5],[4,4],[5,5],[4,6],[5,7],[6,6],[7,7],[6,8],
  [7,9],[6,10],[5,9],[4,10],[3,9],[4,8],[5,9],[6,8],[5,7],[4,8],[3,7]
];
const nodeId=([r,c])=>r*20+c;
function strandId(a,b){
  const i=nodeId(a),j=nodeId(b);
  return Math.min(i,j)*200+Math.max(i,j);
}
const missing=new Set(route.slice(1).map((p,i)=>strandId(route[i],p)));
const tau=2*Math.PI;

// The viewer faces east; the display's horizontal coordinate increases towards the south.
const world=(center,[u,y,x])=>[x,y,center-u];
function cord(m,center,a,b,r,tints){
  const du=b[0]-a[0],dy=b[1]-a[1],length=Math.hypot(du,dy);
  if(length===0)return;
  const nx=-dy*r/length,ny=du*r/length;
  const section=p=>[[p[0]-nx,p[1]-ny,p[2]],[p[0],p[1],p[2]-r*.79],
    [p[0]+nx,p[1]+ny,p[2]],[p[0],p[1],p[2]+r*.79]].map(q=>world(center,q));
  const aa=section(a),bb=section(b);
  for(let i=0;i<4;i++)face(m,tints[i],[aa[i],bb[i],bb[(i+1)%4],aa[(i+1)%4]]);
}
function point([r,c]){
  const u=(c-8)*.1425,weight=(1-(u/1.24)**2)*Math.sin(Math.PI*r/9);
  return [u,2.399-r*.170-weight*.051,13.296-weight*.032];
}
function strand(m,center,a,b,tints){
  const p=point(a),q=point(b);
  const mid=[(p[0]+q[0])/2,(p[1]+q[1])/2-.005,(p[2]+q[2])/2-.003];
  cord(m,center,p,mid,.0118,tints);cord(m,center,mid,q,.0118,tints);
}
function knot(m,center,p,tints){
  const [u,y,x]=p;
  cord(m,center,[u-.021,y-.014,x-.001],[u+.022,y+.013,x-.002],.017,tints);
  cord(m,center,[u-.004,y+.018,x-.009],[u+.008,y-.015,x-.012],.011,tints);
}
function brokenEnds(m,center){
  for(const [a,b,bend] of [
    [[3,5],[4,4],-.027],[[4,4],[5,5],.023],[[3,7],[4,6],-.024],
    [[3,9],[4,8],.012],[[4,10],[5,9],-.027],[[6,10],[5,9],-.027],
    [[7,9],[6,8],-.020],[[7,7],[6,6],-.032],[[6,6],[5,7],.024]
  ]){
    const p=point(a),q=point(b);
    const tip=[p[0]+(q[0]-p[0])*.39+bend,p[1]+(q[1]-p[1])*.15-.043,p[2]-.013];
    const mid=[(p[0]+tip[0])/2,(p[1]+tip[1])/2+.007,p[2]-.009];
    cord(m,center,p,mid,.0104,meshTint);cord(m,center,mid,tip,.009,meshTint);
    for(const sign of [-1,1]){
      const fray=[tip[0]+sign*.012,tip[1]-.026,tip[2]-.003];
      cord(m,center,tip,fray,.0043,["netFray","netFlax","netShadow","netFray"]);
    }
  }
}
const glyphs={D:["110","101","101","101","110"],E:["111","100","110","100","111"],
 M:["10001","11011","10101","10001","10001"],N:["1001","1101","1011","1001","1001"],
 O:["111","101","101","101","111"],R:["110","101","110","101","101"],T:["111","010","010","010","010"]};
function label(m,center,name){
  const y=.596,pitch=.019,letters=[...name].map(c=>glyphs[c]);
  box(m,"netEnd",13.313,y,center,.036,.195,.926);
  box(m,"netCard",13.291,y,center,.016,.160,.890);
  let u=-(letters.reduce((n,rows)=>n+rows[0].length+1,0)-1)*pitch/2;
  for(const g of letters){
    g.forEach((row,j)=>{
      for(const run of row.matchAll(/1+/g)){
        const lo=u+run.index*pitch,hi=lo+run[0].length*pitch,up=y+(2.5-j)*pitch;
        face(m,"netInk",[[lo,up,13.28],[hi,up,13.28],[hi,up-pitch,13.28],[lo,up-pitch,13.28]].map(q=>world(center,q)));
      }
    });
    u+=(g[0].length+1)*pitch;
  }
}
function header(m,center){
  // The small cork floats are bored and threaded onto the same headrope across the panel.
  const y=2.437;
  cord(m,center,[-1.265,y,13.297],[1.265,y,13.297],.021,meshTint);
  for(const u of [-1.032,-.52,0,.52,1.032]){
    const rings=[[-.079,.028],[-.060,.051],[.054,.051],[.079,.028]];
    const p=([offset,r],i)=>world(center,[u+offset,y+r*Math.sin(i*tau/10),13.297+r*Math.cos(i*tau/10)]);
    for(let k=1;k<rings.length;k++)for(let j=0;j<10;j++)
      face(m,k===2?"netCork":"netCorkLip",[p(rings[k-1],j),p(rings[k],j),p(rings[k],j+1),p(rings[k-1],j+1)]);
  }
  for(let c=0;c<=16;c+=2){
    const p=point([0,c]);
    cord(m,center,p,[p[0]-.012,y+.003,13.289],.008,meshTint);
    cord(m,center,p,[p[0]+.012,y+.003,13.289],.008,meshTint);
  }
}
function panel(m,center,repaired){
  box(m,"netEnd",13.576,1.65,center,.151,2.27,2.704);
  box(m,"netBacking",13.475,1.65,center,.070,2.14,2.60);
  for(const s of [-1,1]){
    box(m,"netOak",13.403,1.65,center+s*1.341,.194,2.235,.061);
    box(m,"netOak",13.407,1.65+s*1.103,center,.184,.061,2.731);
    box(m,"netCleat",13.337,2.443,center+s*1.263,.102,.085,.077);
  }
  header(m,center);
  const surviving=new Set(),replaced=new Set();
  for(let r=0;r<9;r++)for(let c=r%2;c<=16;c+=2)for(const step of [-1,1]){
    if(c+step<0||c+step>16)continue;
    const a=[r,c],b=[r+1,c+step];
    if(missing.has(strandId(a,b))){
      replaced.add(nodeId(a));replaced.add(nodeId(b));continue;
    }
    strand(m,center,a,b,meshTint);
    surviving.add(nodeId(a));surviving.add(nodeId(b));
  }
  if(repaired){
    for(let i=1;i<route.length;i++)strand(m,center,route[i-1],route[i],repairTint);
  }else{
    brokenEnds(m,center);
  }
  for(let r=0;r<=9;r++)for(let c=r%2;c<=16;c+=2){
    const key=nodeId([r,c]),p=point([r,c]);
    if(surviving.has(key))knot(m,center,p,meshTint);
    if(repaired && replaced.has(key))knot(m,center,[p[0],p[1],p[2]-.014],repairTint);
  }
  // Weighted footrope follows the last row and closes the sawtooth bottom edge.
  cord(m,center,[-1.15,.829,13.298],[1.15,.829,13.298],.019,meshTint);
  for(let c=1;c<=15;c+=2){
    const p=point([9,c]);cord(m,center,p,[p[0],.829,13.298],.009,meshTint);
  }
  label(m,center,repaired?"MENDED":"TORN");
}

function shuttle(m){
  // A tapered flat needle has an open eye, an interior tongue, a notched heel and coral twine.
  const at=(u,v,x)=>world(0,[u+.14*(v-.5),1.18+v,x]);
  function piece(pts){
    const a=pts.map(([u,v])=>at(u,v,13.232)),b=pts.map(([u,v])=>at(u,v,13.270));
    face(m,"netNeedle",a);face(m,"netNeedleSide",[...b].reverse());
    for(let i=0;i<a.length;i++){const j=(i+1)%a.length;face(m,"netNeedleSide",[a[i],a[j],b[j],b[i]]);}
  }
  const eye=[[.188,.092,.044],[.414,.099,.066],[.705,.103,.074],[.815,.091,.068],
    [.895,.065,.043],[.949,.039,.0]];
  for(const sign of [-1,1]){
    for(let i=1;i<eye.length;i++){
      const [a,outerA,innerA]=eye[i-1],[b,outerB,innerB]=eye[i];
      piece([[sign*outerA,a],[sign*innerA,a],[sign*innerB,b],[sign*outerB,b]]);
    }
    piece([[sign*.089,.018],[sign*.062,0],[sign*.023,.083],[sign*.019,.166],[sign*.087,.168]]);
  }
  piece([[-.039,.949],[.039,.949],[0,1.031]]);
  piece([[-.088,.147],[.089,.147],[.092,.218],[-.092,.218]]);
  piece([[-.029,.216],[.026,.216],[.020,.662],[0,.731],[-.018,.667]]);
  for(let i=0;i<7;i++){
    const v=.292+i*.034;
    const near=at(-.094,v,13.226),far=at(.094,v+.029,13.226);
    cord(m,0,[-near[2],near[1],near[0]],[-far[2],far[1],far[0]],.016,repairTint);
  }
  for(const y of [1.31,1.987])box(m,"netBrass",13.375,y,0,.232,.046,.040);
}
export function buildMendingNets(){
  const m=mesh("harbor-mending-nets");
  panel(m,-1.60,false);panel(m,1.60,true);shuttle(m);
  return m;
}

