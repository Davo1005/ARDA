// Serve this study as the query-free Reedline scene, with the adjacent shell and collision JSON.
import {worldScene as reedline} from "/assets/worlds/reedline-conservatory/scene.js?herbarium-base";
import {box,face,instance,mesh,strut} from "/assets/depot/geometry.js";
import {buildHerbariumShell,herbariumShellMaterials} from "./herbarium-shell.scene.js";
import geometry from "./collision-prototype.json" with {type:"json"};

const pigments={
  mountOak:"#705c49",mountGreen:"#48665b",mountBrass:"#c4a978",mountPage:"#eee2bd",
  mountCard:"#d9c9a3",mountInk:"#4c5748",mountTape:"#c4af79",bedPatina:"#667d73",
  bedCoping:"#ae9573",bedEarth:"#645a47",bedCompost:"#897952",
  sedgeStem:"#587348",sedgeBright:"#94ab6b",sedgeLeaf:"#628452",dryStem:"#866a3e",
  dryLeaf:"#96854f",dryLeafLit:"#b09b62",forkBract:"#997633",forkLight:"#d4b55f",
  pendBract:"#725146",pendLight:"#a87a56"
};
export const herbariumStudyMaterials=Object.fromEntries(Object.entries(pigments).map(([id,color])=>[id,{color}]));

function plant(m,kind,map,pressed=false){
  const shape=(material,points)=>face(m,material,points.map(p=>map(...p)));
  const stemMat=pressed?"dryStem":"sedgeStem";
  function rod(path,width){
    for(let i=1;i<path.length;i++){
      const [x0,y0]=path[i-1],[x1,y1]=path[i];
      const length=Math.hypot(x1-x0,y1-y0),du=-(y1-y0)*width/(2*length),dv=(x1-x0)*width/(2*length);
      shape(stemMat,[[x0-du,y0-dv,.014],[x0+du,y0+dv,.014],[x1+du,y1+dv,.014],[x1-du,y1-dv,.014]]);
    }
  }
  // Thin, folded blades have a central crease on both the pressed shoot and the growing plant.
  function blade(sign,wide,high,depth){
    const points=[[0,.01,0,.011],[wide*.22,.39*high,depth*.18,.024],[wide*.63,high*.83,depth*.57,.020],[wide,high,depth,0]];
    for(let i=1;i<points.length;i++){
      const a=points[i-1],b=points[i],v=(q,k)=>[q[0]*sign+k*q[3],q[1],q[2]+(k===0?.014:0)];
      for(const side of [-1,1]){
        const ps=b[3]?[v(a,0),v(a,side),v(b,side),v(b,0)]:[v(a,0),v(a,side),v(b,0)];
        shape(side===1?(pressed?"dryLeafLit":"sedgeBright"):(pressed?"dryLeaf":"sedgeLeaf"),ps);
      }
    }
  }
  blade(-1,.36,.56,-.059);blade(1,.30,.46,-.045);blade(-1,.19,.68,.047);blade(1,.20,.63,.06);
  // Fused bracts make a faceted spike that stays legible as a free silhouette.
  function spike(bx,by,tx,ty,radius,kind){
    const dx=tx-bx,dy=ty-by,len=Math.hypot(dx,dy),nx=-dy/len,ny=dx/len;
    const rings=[[0,.18],[.14,.80],[.49,1],[.76,.77],[1,0]];
    const dark=kind===0?"forkBract":"pendBract",light=kind===0?"forkLight":"pendLight";
    const v=(t,width,offset=0)=>[bx+dx*t+nx*width,by+dy*t+ny*width,.023+offset];
    for(let i=1;i<rings.length;i++){
      const [a,ra]=rings[i-1],[b,rb]=rings[i];
      for(const side of [-1,1]){
        const corners=[v(a,0,.013),v(a,side*ra*radius),v(b,side*rb*radius)];
        if(rb)corners.push(v(b,0,.013));
        shape(side===1?light:dark,corners);
      }
    }
    for(const [j,t] of [.19,.32,.46,.60,.72].entries()){
      const side=j%2?1:-1;
      shape(j%2?dark:light,[v(t,side*radius*.81,.015),v(t+.09,side*radius*.23,.016),v(t+.13,side*radius*.75,.015)]);
    }
  }
  if(kind===0){
    rod([[-.03,0],[.004,.42],[.006,.69],[.004,.842]],.015);
    rod([[.002,.610],[-.083,.716],[-.160,.805]],.014);
    rod([[.005,.681],[.109,.760],[.174,.835]],.014);
    spike(.004,.828,.037,1.054,.042,kind);
    spike(-.154,.801,-.266,.960,.042,kind);
    spike(.169,.827,.292,.975,.043,kind);
  }else{
    rod([[-.045,0],[-.107,.40],[-.091,.70],[-.050,.880],[.029,.979],[.115,1.010],[.176,.987],[.220,.923]],.016);
    rod([[-.084,.785],[-.158,.879],[-.217,.878],[-.245,.820]],.013);
    spike(.218,.933,.262,.579,.056,kind);
    spike(-.245,.826,-.266,.617,.043,kind);
  }
}

function tick(m,p,index){
  for(let i=0;i<=index;i++){
    const u=(i-index/2)*.083;
    face(m,"mountInk",[[u-.016,-.050],[u-.016,.050],[u+.016,.050],[u+.016,-.050]].map(a=>p(...a)));
  }
}
function sheet(m,base,kind){
  const [x,y,z]=base;
  box(m,"mountOak",x,y,z,.092,1.73,1.41);
  box(m,"mountBrass",x+.052,y,z,.020,1.69,1.37);
  box(m,"mountGreen",x+.066,y,z,.016,1.663,1.34);
  box(m,"mountPage",x+.078,y,z,.014,1.59,1.264);
  const plane=x+.087,rootY=y-.545;
  plant(m,kind,(u,v,d)=>[plane+d*.12,rootY+1.19*v,z+1.19*u],true);
  // Two archival paper straps hold the pressed stems above their accession cards.
  for(const [u,h] of (kind===0?[[-.014,.259],[.004,.53]]:[[-.082,.259],[-.091,.53]]))
    box(m,"mountTape",plane+.0055,rootY+1.19*h,z+1.19*u,.004,.024,.103);
  const cy=y-.676;
  box(m,"mountCard",plane+.001,cy,z,.004,.150,.974);
  tick(m,(u,v)=>[plane+.005,cy+v,z-.297+u],kind);
  for(const [v,w] of [[.030,.425],[-.026,.304]])box(m,"dryLeaf",plane+.005,cy+v,z+.011+w/2,.001,.009,w);
}
function bed(m,plan){
  const b=plan.addedBlocks.find(block=>block.id==="herbarium-trial-bed"),top=.537;
  box(m,"bedPatina",b.x,.258,b.z,b.w-.024,.514,b.d-.024);
  box(m,"bedEarth",b.x,top-.025,b.z,b.w-.095,.050,b.d-.095);
  for(const s of [-1,1]){
    box(m,"bedCoping",b.x,.568,b.z+s*(b.d/2-.036),b.w,.104,.072);
    box(m,"bedCoping",b.x+s*(b.w/2-.035),.568,b.z,.070,.104,b.d-.145);
  }
  box(m,"bedCoping",b.x,.548,b.z,.055,.053,b.d-.145);
  for(const [kind,[x,z]] of plan.pavilion.livingPlantCentres.entries()){
    const tufts=[[-.29,-.10,.66,-.93],[.31,.12,.63,.68],[-.15,.09,.83,-.42],[.12,-.12,.87,.57],[.0,.03,1.105,0]];
    for(const [dx,dz,scale,angle] of tufts){
      const c=Math.cos(angle),s=Math.sin(angle);
      plant(m,kind,(u,v,d)=>[x+dx+scale*(-c*u+s*d),top+scale*v,z+dz+scale*(s*u+c*d)]);
    }
    box(m,"mountCard",x,.426,b.z+b.d/2-.001,.302,.188,.014);
    tick(m,(u,v)=>[x-u,.426+v,b.z+b.d/2+.007],kind);
  }
}

export function buildHerbariumSpecimens(plan){
  const m=mesh("reedline-herbarium-specimens-study");
  plan.pavilion.sheetCentres.forEach((p,i)=>sheet(m,p,i));
  bed(m,plan);
  return m;
}
const study=[buildHerbariumShell(geometry),buildHerbariumSpecimens(geometry)];
export const worldScene={...reedline,
  materials:{...reedline.materials,...herbariumShellMaterials,...herbariumStudyMaterials},
  meshes:[...reedline.meshes,...study],instances:[...reedline.instances,...study.map(m=>instance(m.id,0,0,0))]};

