import {box,face,mesh} from "../../depot/geometry.js";
import plan from "../../maps/reedline-conservatory.json" with {type:"json"};

const sheetCentres=[[-31.64,1.57,8.50],[-31.64,1.57,10.71]];
const livingCentres=[[-28.77,7.30],[-27.03,7.30]];
const pigments={
  mountOak:"#705c49",mountGreen:"#48665b",mountBrass:"#c4a978",mountPage:"#eee2bd",
  mountCard:"#d9c9a3",mountInk:"#4c5748",mountTape:"#d7bf82",paperShade:"#b7a589",bedPatina:"#667d73",
  bedCoping:"#ae9573",bedEarth:"#645a47",bedCompost:"#897952",
  sedgeStem:"#537346",culmLight:"#88a15a",sedgeBright:"#94ab6b",sedgeLeaf:"#628452",dryStem:"#866a3e",
  dryLeaf:"#96854f",dryLeafLit:"#b09b62",forkBract:"#997633",forkLight:"#d4b55f",
  pendBract:"#725146",pendLight:"#b48156",dryGlume:"#9b8055",spikeEdge:"#dfc779"
};
export const mountingSpecimenMaterials=Object.fromEntries(Object.entries(pigments).map(([id,color])=>[id,{color}]));

function plant(m,kind,map,pressed=false){
  const shape=(material,points)=>face(m,material,points.map(p=>map(...p)));
  const stemMat=pressed?"dryStem":"sedgeStem";
  function rod(path,width){
    for(let i=1;i<path.length;i++){
      const [x0,y0]=path[i-1],[x1,y1]=path[i];
      const length=Math.hypot(x1-x0,y1-y0),du=-(y1-y0)*width/(2*length),dv=(x1-x0)*width/(2*length);
      const v=(atEnd,side,depth)=>[(atEnd?x1:x0)+side*du,(atEnd?y1:y0)+side*dv,depth];
      // Sedge culms have a triangular section. The same cross-section flattens against the sheet.
      shape(stemMat,[v(false,-1,.002),v(false,0,.020),v(true,0,.020),v(true,-1,.002)]);
      shape(pressed?"dryLeafLit":"culmLight",[v(false,0,.020),v(false,1,.002),v(true,1,.002),v(true,0,.020)]);
      shape(stemMat,[v(false,1,.002),v(false,-1,.002),v(true,-1,.002),v(true,1,.002)]);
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
    // The front and back keels share their lateral outline. Each bract joins the keel and folds
    // towards the tip so that the hanging and upright ears can be inspected from the side.
    const at=(t,r,k)=>k===0?v(t,0,r*radius*.70):k===1?v(t,r*radius):
      k===2?v(t,0,-r*radius*.70):v(t,-r*radius);
    for(let i=1;i<rings.length;i++){
      const [a,ra]=rings[i-1],[b,rb]=rings[i];
      for(let k=0;k<4;k++){
        const next=(k+1)%4,corners=[at(a,ra,k),at(a,ra,next),at(b,rb,next)];
        if(rb)corners.push(at(b,rb,k));
        shape(k===0||k===2?light:dark,corners);
      }
    }
    function profile(t){
      const i=rings.findIndex(row=>row[0]>=t);
      const [a,ra]=rings[i-1],[b,rb]=rings[i];
      return (ra+(rb-ra)*(t-a)/(b-a))*radius;
    }
    for(const [j,t] of [.15,.26,.37,.48,.59,.70,.79].entries()){
      const sign=j%2?1:-1;
      const scale=(q,side,raise)=>v(q,side*profile(q),profile(q)*.70*(1-Math.abs(side))+raise);
      shape(pressed?"dryGlume":kind===0?"forkBract":"pendBract",
        [scale(t,sign*.86,.0015),scale(t+.058,sign*.08,.0035),scale(t+.144,sign*.58,.0015)]);
      shape(kind===0?"spikeEdge":"pendLight",
        [scale(t+.052,sign*.12,.004),scale(t+.068,sign*.04,.004),scale(t+.144,sign*.58,.0025)]);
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
const accessionLetters={
  D:["110","101","101","101","110"],E:["111","100","110","100","111"],F:["111","100","110","100","100"],
  G:["111","100","101","101","111"],I:["111","010","010","010","111"],K:["101","101","110","101","101"],
  N:["1001","1101","1011","1001","1001"],O:["111","101","101","101","111"],R:["110","101","110","101","101"]
};
function accession(m,name,center,cell,project){
  const glyphs=[...name].map(c=>accessionLetters[c]);
  let x=center-(glyphs.reduce((sum,g)=>sum+g[0].length+1,0)-1)*cell/2;
  for(const g of glyphs){
    for(const [r,row] of g.entries())for(const run of row.matchAll(/1+/g)){
      const x0=x+run.index*cell,x1=x0+run[0].length*cell,y1=(2.5-r)*cell,y0=y1-cell;
      face(m,"mountInk",[[x0,y0],[x0,y1],[x1,y1],[x1,y0]].map(a=>project(...a)));
    }
    x+=(g[0].length+1)*cell;
  }
}
const names=["FORKED","NODDING"];
function sheet(m,base,kind){
  const [x,y,z]=base;
  for(const side of [-1,1])box(m,"mountOak",x-.053,y,z+side*.539,.018,1.49,.099);
  box(m,"mountOak",x,y,z,.092,1.73,1.41);
  box(m,"mountBrass",x+.052,y,z,.020,1.69,1.37);
  box(m,"mountGreen",x+.066,y,z,.016,1.663,1.34);
  box(m,"mountPage",x+.078,y,z,.014,1.59,1.264);
  const plane=x+.092,rootY=y-.545;
  plant(m,kind,(u,v,d)=>[plane+d*.049,rootY+1.19*v,z+1.19*u],true);
  // Two archival paper straps hold the pressed stems above their accession cards.
  for(const [u,h] of (kind===0?[[-.014,.259],[.004,.53]]:[[-.082,.259],[-.091,.53]]))
    box(m,"mountTape",plane+.0055,rootY+1.19*h,z+1.19*u,.004,.024,.103);
  const cy=y-.675;
  box(m,"paperShade",plane-.003,cy-.004,z+.005,.004,.164,1.115);
  box(m,"mountCard",plane,cy,z,.004,.158,1.115);
  const label=(u,v)=>[plane+.004,cy+v,z+u];
  tick(m,(u,v)=>label(-.415+u,v),kind);
  box(m,"mountBrass",plane+.003,cy,z-.279,.002,.109,.006);
  accession(m,names[kind],.100,.0172,label);
  // Folded retaining corners keep the loose sheet within the oak mount.
  for(const side of [-1,1])for(const edge of [-1,1]){
    const zz=z+.632*side,yy=y+.795*edge,front=x+.088;
    face(m,"mountGreen",[[front,yy,zz],[front,yy-.089*edge,zz],[front,yy,zz-.096*side]]);
  }
}
function bed(m){
  const b=plan.blocks.find(block=>block.id==="herbarium-trial-bed"),top=.537;
  box(m,"bedPatina",b.x,.258,b.z,b.w-.024,.514,b.d-.024);
  box(m,"bedEarth",b.x,top-.025,b.z,b.w-.095,.050,b.d-.095);
  for(const s of [-1,1]){
    box(m,"bedCoping",b.x,.568,b.z+s*(b.d/2-.036),b.w,.104,.072);
    box(m,"bedCoping",b.x+s*(b.w/2-.035),.568,b.z,.070,.104,b.d-.145);
  }
  box(m,"bedCoping",b.x,.548,b.z,.055,.053,b.d-.145);
  // Small drainage slots are punched into the folded metal planter, below the card rail.
  for(let i=0;i<15;i++)box(m,"mountGreen",b.x+(i-7)*.207,.103,b.z+b.d/2-.011,.101,.016,.005);
  for(let i=0;i<34;i++){
    const u=Math.sin(i*18.31)*1.59,w=Math.sin(i*32.82)*.418;
    const r=.012+.007*(i%4);
    const pts=Array.from({length:5},(_,k)=>[b.x+u+r*Math.cos(-k*2*Math.PI/5),top+.001,b.z+w+r*.68*Math.sin(-k*2*Math.PI/5)]);
    face(m,"bedCompost",pts);
  }
  for(const [kind,[x,z]] of livingCentres.entries()){
    const tufts=[[-.29,-.10,.66,-.93],[.31,.12,.63,.68],[-.15,.09,.83,-.42],[.12,-.12,.87,.57],[.0,.03,1.105,0]];
    for(const [dx,dz,scale,angle] of tufts){
      const c=Math.cos(angle),s=Math.sin(angle);
      plant(m,kind,(u,v,d)=>[x+dx+scale*(-c*u+s*d),top+scale*v,z+dz+scale*(s*u+c*d)]);
    }
    const cardZ=b.z+b.d/2-.010;
    box(m,"mountBrass",x,.363,cardZ-.003,.743,.210,.018);
    box(m,"mountCard",x,.363,cardZ+.005,.718,.190,.007);
    const label=(u,v)=>[x-u,.363+v,cardZ+.0096];
    tick(m,(u,v)=>label(u-.256,v),kind);
    accession(m,names[kind],.069,.016,label);
  }
}

export function buildMountingSpecimens(){
  const m=mesh("reedline-mounting-specimens");
  sheetCentres.forEach((p,i)=>sheet(m,p,i));
  bed(m);
  return m;
}
