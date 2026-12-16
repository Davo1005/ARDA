import {box,face,mesh,solid,strut} from "../../depot/geometry.js";

const colors={
  clayBody:"#bd8464",clayEdge:"#cf9d7d",clayDry:"#d3ab87",clayStamp:"#80523e",
  testHoney:"#be8038",honeyPool:"#986337",honeyWax:"#f6d28b",testCeladon:"#b5d6b9",
  celadonPool:"#5f9180",celadonLeaf:"#426c61",celadonCraze:"#73998b",
  testCobalt:"#315773",cobaltPool:"#26475d",cobaltMilk:"#d1e1ce",
  boardOak:"#916a4c",boardEnd:"#b48a5d",saggerBody:"#b28b70",saggerWash:"#ccb192",
  saggerScorch:"#806b59",saggerWad:"#d3c7a9",saggerSalt:"#ddd2b8"
};
export const glazeSampleMaterials=Object.fromEntries(Object.entries(colors).map(([id,color])=>[id,{color}]));
for(const key of ["testHoney","testCeladon","testCobalt"]){
  glazeSampleMaterials[key].surface={kind:"glass",metres:.67,strength:.08,roughness:.40,specular:.24};
}
const tau=2*Math.PI;
const recipes=[
  ["testHoney","honeyPool","honeyWax"],["testCeladon","celadonPool","celadonLeaf"],
  ["testCobalt","cobaltPool","cobaltMilk"]
];

// The three dies retain the rosette, two-leaf sprig and paired waves from the
// field study. Both fired and unfired coupons are pressed with these same paths.
const dies=[
  [Array.from({length:33},(_,i)=>{const a=i*tau/32,r=.117+.034*Math.cos(6*a);return [r*Math.cos(a),r*Math.sin(a)];})],
  [[[-.14,-.10],[.03,.02],[.13,.16]],[[.03,.02],[-.06,.12],[-.19,.14],[-.14,.045],[.03,.02]],
   [[.02,.02],[.105,-.045],[.16,-.025],[.11,.04],[.02,.02]]],
  [-.063,.063].map(y=>Array.from({length:13},(_,i)=>[-.166+i*.0277,y+.043*Math.sin(i*Math.PI/6)]))
];
function grooveDistance(index,u,v){
  let nearest=Infinity;
  for(const path of dies[index])for(let i=1;i<path.length;i++){
    const [x,y]=path[i-1],dx=path[i][0]-x,dy=path[i][1]-y;
    const t=Math.max(0,Math.min(1,((u-x)*dx+(v-y)*dy)/(dx*dx+dy*dy)));
    nearest=Math.min(nearest,Math.hypot(u-x-t*dx,v-y-t*dy));
  }
  return nearest;
}

const rawFrame=(x,u,v,h)=>[x+u,.977+.25*v+Math.sqrt(.9375)*h,21.8+Math.sqrt(.9375)*v-.25*h];
const firedFrame=(x,u,v,h)=>[x+u,1.230+Math.sqrt(1-.139**2)*v+.139*h,24.834+.139*v-Math.sqrt(1-.139**2)*h];
const heightAt=(i,u,v)=>.014-.014*Math.max(0,1-(grooveDistance(i,u,v)/.025)**2);

function stroke(m,at,material,a,b,width,height){
  const dx=b[0]-a[0],dy=b[1]-a[1],len=Math.hypot(dx,dy);
  if(len<1e-5)return;
  const nx=-dy/len*width/2,ny=dx/len*width/2;
  const p=(uv,s)=>{const u=uv[0]+nx*s,v=uv[1]+ny*s;return at(u,v,height(u,v));};
  face(m,material,[p(a,-1),p(b,-1),p(b,1),p(a,1)]);
}

function clipCell(poly,a,b){
  const dx=b[0]-a[0],dy=b[1]-a[1],mx=(a[0]+b[0])/2,my=(a[1]+b[1])/2;
  const side=p=>(p[0]-mx)*dx+(p[1]-my)*dy;
  const cut=[];
  for(let i=0;i<poly.length;i++){
    const p=poly[i],q=poly[(i+1)%poly.length],d=side(p),e=side(q);
    if(d<=0)cut.push(p);
    if(d*e<0){const t=d/(d-e);cut.push([p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1])]);}
  }
  return cut;
}

function crazing(m,at){
  const seeds=[];
  for(let j=0;j<5;j++)for(let i=0;i<6;i++)
    seeds.push([-.269+i*.108+.038*Math.sin(2.38*i+4.31*j),-.232+j*.131+.039*Math.cos(4.27*i-2.19*j)]);
  const seen=new Set(),key=p=>p.map(v=>Math.round(v*1e5)).join(",");
  for(const seed of seeds){
    let cell=[[-.322,-.294],[.322,-.294],[.322,.342],[-.322,.342]];
    for(const other of seeds)if(other!==seed)cell=clipCell(cell,seed,other);
    for(let i=0;i<cell.length;i++){
      const a=cell[i],b=cell[(i+1)%cell.length],length=Math.hypot(a[0]-b[0],a[1]-b[1]);
      const edge=[key(a),key(b)].sort().join("|");
      if(seen.has(edge)||length<.004)continue;
      seen.add(edge);
      // Slightly fractured hairlines stop when they meet the incised leaf.
      const steps=Math.max(2,Math.ceil(length/.022));
      const pt=t=>{const kink=.0035*Math.sin(t*Math.PI)*Math.sin(46*a[0]+75*b[1]);
        return [a[0]+(b[0]-a[0])*t-kink*(b[1]-a[1])/length,a[1]+(b[1]-a[1])*t+kink*(b[0]-a[0])/length];};
      for(let j=0;j<steps;j++){
        const p=pt(j/steps),q=pt((j+1)/steps);
        if(grooveDistance(1,(p[0]+q[0])/2,(p[1]+q[1])/2)>.023)
          stroke(m,at,"celadonCraze",p,q,.0042,()=>.0155);
      }
    }
  }
}

function rim(m,at,loops,metals){
  const ring=([w,b,t,h,k])=>[[-w+k,b],[w-k,b],[w,b+k],[w,t-k],[w-k,t],[-w+k,t],[-w,t-k],[-w,b+k]].map(([u,v])=>at(u,v,h));
  const rings=loops.map(ring);
  face(m,"clayBody",rings[0].slice().reverse());
  for(let j=1;j<rings.length;j++)for(let i=0;i<8;i++){
    const n=(i+1)%8;face(m,metals[j-1],[rings[j-1][i],rings[j-1][n],rings[j][n],rings[j][i]]);
  }
}
function tile(m,x,index,fired){
  const at=(u,v,h)=>(fired?firedFrame:rawFrame)(x,u,v,h);
  const [base,pool,mark]=recipes[index];
  // The heel remains bare refractory clay. Rounded shoulders meet the inset
  // face, leaving a measurable 58 mm slab behind the glaze at every corner.
  const rimMat=fired?base:"clayDry";
  rim(m,at,[[.375,-.386,.390,-.057,.021],[.387,-.398,.400,-.046,.023],
    [.387,-.398,.400,-.004,.023],[.375,-.390,.389,.004,.022],
    [.340,-.307,.355,.005,.012],[.326,-.301,.349,.014,.006]],
    ["clayBody","clayEdge","clayDry","clayEdge",rimMat]);
  // Eight outside strips cover the chamfered field between the rim and
  // the rectangular relief below (four bevels and four corner triangles).
  const iw=.322,lo=-.294,hi=.342;
  const edge=[[-.320,-.301],[.320,-.301],[.326,-.295],[.326,.343],[.320,.349],[-.320,.349],[-.326,.343],[-.326,-.295]];
  const inner=[[-iw,lo],[iw,lo],[iw,lo],[iw,hi],[iw,hi],[-iw,hi],[-iw,hi],[-iw,lo]];
  for(let i=0;i<8;i++){
    const j=(i+1)%8,p=[at(...edge[i],.014),at(...edge[j],.014),at(...inner[j],.014)];
    if(inner[i][0]!==inner[j][0]||inner[i][1]!==inner[j][1])p.push(at(...inner[i],.014));
    face(m,fired?pool:"clayBody",p);
  }
  // Press the same 44 × 44 die grid in both pieces. The perfectly flat regions
  // become rectangles. Cells touched by the die keep their individual triangles.
  const n=44,row=n+1,depths=new Float64Array(row*row),indices=new Int32Array(row*row).fill(-1);
  const U=i=>-iw+2*iw*i/n,V=j=>lo+(hi-lo)*j/n;
  for(let j=0;j<=n;j++)for(let i=0;i<=n;i++)depths[j*row+i]=heightAt(index,U(i),V(j));
  const vertex=(i,j)=>{
    const k=j*row+i;
    if(indices[k]<0){indices[k]=m.vertices.length;m.vertices.push(at(U(i),V(j),depths[k]));}
    return indices[k];
  };
  const quad=(a,b,c,d)=>m.faces.push({material:fired?base:"clayDry",
    indices:[vertex(a,b),vertex(c,b),vertex(c,d),vertex(a,d)]});
  const flat=(i,j)=>{
    const a=j*row+i,b=a+row;
    return depths[a]===.014&&depths[a+1]===.014&&depths[b]===.014&&depths[b+1]===.014;
  };
  let pending=new Map();
  for(let j=0;j<=n;j++){
    const next=new Map();
    for(let i=0;j<n&&i<n;){
      if(!flat(i,j)){quad(i,j,i+1,j+1);i++;continue;}
      const left=i;
      while(i<n&&flat(i,j))i++;
      const key=left*row+i;
      next.set(key,pending.get(key)??[left,j,i]);
    }
    for(const [key,span] of pending)if(!next.has(key))quad(...span,j);
    pending=next;
  }
  if(fired&&index===1)crazing(m,at);
  // Tint only the bed of the stamp. Both dies share identical local lines.
  // The substrate is tessellated, so the narrow coloured stripe follows its
  // triangle surface exactly instead of disappearing below interpolated edges.
  const inkHeight=(u,v)=>{
    const gx=(u+iw)*n/(2*iw),gy=(v-lo)*n/(hi-lo);
    const i=Math.floor(gx),j=Math.floor(gy),sx=gx-i,sy=gy-j;
    const H=(a,b)=>depths[(j+b)*row+i+a];
    const value=sx>=sy?H(0,0)*(1-sx)+H(1,0)*(sx-sy)+H(1,1)*sy:
      H(0,0)*(1-sy)+H(1,1)*sx+H(0,1)*(sy-sx);
    return value+.0027;
  };
  for(const path of dies[index])for(let j=1;j<path.length;j++){
    const a=path[j-1],b=path[j],parts=Math.ceil(Math.hypot(b[0]-a[0],b[1]-a[1])/.010);
    const p=t=>[a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t];
    for(let k=0;k<parts;k++)stroke(m,at,fired?mark:"clayStamp",p(k/parts),p((k+1)/parts),.018,inkHeight);
  }
  for(let i=0;i<=index;i++)stroke(m,at,"clayStamp",[i*.047-.052,-.368],[i*.047-.030,-.330],.011,()=>.0058);
}

function greenware(m){
  for(const sx of [-1,1])for(const sz of [-1,1]){
    const x=14+sx*1.396,z=21.8+sz*.409;
    box(m,"boardEnd",x,.394,z,.139,.788,.124);
    box(m,"kilnIron",x,.084,z,.145,.082,.132);
    strut(m,"boardOak",[x,.527,z],[x-sx*.284,.771,z],.061);
  }
  for(const sz of [-1,1]){
    box(m,"boardOak",14,.295,21.8+sz*.409,2.913,.084,.073);
    box(m,"boardOak",14,.722,21.8+sz*.409,3.13,.126,.107);
  }
  const p=(u,v)=>rawFrame(14,u,v,-.057),low=(u,v)=>{const q=p(u,v);q[1]=.782;return q;};
  const a=-1.60,b=1.60,c=-.481,d=.476;
  solid(m,"boardEnd",[low(a,c),low(b,c),p(b,c),p(a,c),low(a,d),low(b,d),p(b,d),p(a,d)]);
  for(let i=0;i<3;i++){
    const x=12.99+i*1.01;
    tile(m,x,i,false);
    // Two low board stops take the downhill weight of each damp tile.
    for(const side of [-1,1])box(m,"boardOak",x+side*.269,.842,21.412,.088,.040,.044);
  }
}
function showcase(m){
  for(const side of [-1,1]){
    const x=18.65+side*1.801;
    box(m,"kilnIron",x,.957,24.984,.106,1.886,.113);
    box(m,"kilnFlint",x,.069,24.938,.192,.138,.380);
    strut(m,"kilnIron",[x,.490,25.011],[x,.803,24.724],.038);
  }
  // Match the lowest bevel and the high back corner of the leaning clay body.
  const shelfTop=firedFrame(18.65,0,-.398,-.046)[1];
  const backStop=firedFrame(18.65,0,.390,-.057)[2];
  box(m,"kilnFlint",18.65,1.281,backStop+.059,3.85,.940,.118);
  box(m,"kilnPewter",18.65,1.765,24.986,3.85,.059,.215);
  box(m,"boardOak",18.65,shelfTop-.047,24.898,3.85,.094,.478);
  for(let i=0;i<3;i++){
    const x=17.44+i*1.21;
    tile(m,x,i,true);
    for(const s of [-1,1])box(m,"saggerScorch",x+s*.271,.849,24.752,.091,.044,.047);
  }
}

function setter(m,x,z,level){
  const feet=[[-.132,-.110],[.132,-.110],[0,.132]];
  const crossSection=feet.flatMap((p,i)=>{
    const a=feet[(i+2)%3],b=feet[(i+1)%3];
    return [a,b].map(q=>[p[0]*.86+q[0]*.14,p[1]*.86+q[1]*.14]);
  });
  const ring=h=>crossSection.map(([dx,dz])=>[x+dx*1.16,h,z+dz*1.16]);
  const low=ring(.382),high=ring(.432);
  face(m,"saggerBody",low);face(m,"saggerSalt",high.slice().reverse());
  for(let i=0;i<low.length;i++){
    const j=(i+1)%low.length;face(m,"saggerWash",[low[i],high[i],high[j],low[j]]);
  }
  function taper(dx,dz,bottom,top,rb,rt,material){
    const at=(a,r,h,spread)=>[x+dx*spread+r*Math.cos(a),h,z+dz*spread+r*Math.sin(a)];
    const lower=[],upper=[];
    for(let i=0;i<10;i++){
      lower.push(at(tau*i/10,rb,bottom,bottom<.2?1.12:1));
      upper.push(at(tau*i/10,rt,top,top>.5?.84:1));
    }
    for(let i=0;i<10;i++){const j=(i+1)%10;face(m,material,[lower[i],upper[i],upper[j],lower[j]]);}
    face(m,material,upper.reverse());
  }
  for(const [dx,dz] of feet){
    taper(dx,dz,.1665,.390,.048,.036,"saggerWash");
    taper(dx,dz,.432,.605+.039*level,.037,.008,"saggerSalt");
  }
}

function crate(m){
  const x=14.1,z=27,w=2.45,d=1;
  box(m,"saggerScorch",x,.072,z,w,.144,d);
  box(m,"saggerWash",x,.146,z,w-.216,.041,d-.196);
  for(const s of [-1,1]){
    box(m,"saggerBody",x+s*1.168,.381,z,.114,.506,d);
    box(m,"saggerWash",x+s*1.168,.648,z,.114,.028,d);
    box(m,"saggerBody",x,.330,z+s*.450,w-.228,.396,.10);
    box(m,"saggerScorch",x,.540,z+s*.450,w-.228,.024,.10);
    // Pick slots open through the upper end course.
    for(const off of [-.319,.319])
      box(m,"saggerWash",x+s*1.168,.687,z+off,.114,.079,.362);
    box(m,"saggerWash",x+s*1.168,.733,z,.114,.034,d);
  }
  for(let i=0;i<4;i++)setter(m,x-.804+i*.522,z-.049+.045*(i%2),i%3);
}

export function buildGlazeSamples(){
  const m=mesh("kiln-glaze-samples");greenware(m);showcase(m);crate(m);return m;
}
