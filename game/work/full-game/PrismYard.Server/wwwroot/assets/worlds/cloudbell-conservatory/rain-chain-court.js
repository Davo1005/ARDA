import {box, face, mesh, strut} from "../../depot/geometry.js";
import {rainCourtOutline} from "./rain-court-outline.js";

const watercourses=[
  {head:[17.49,19.90],mouth:[20.65,21.95],level:[-.018,-.044],crossing:.40},
  {head:[20.78,24.70],mouth:[18.75,26.43],level:[-.052,-.079],crossing:.33}
];
const colours={
  courtSlate:"#647876",courtPearl:"#87948a",courtSilver:"#788c87",courtFlag:"#71827c",courtWet:"#447476",
  courtHold:"#435650",courtSoil:"#514e3d",courtMoss:"#707d51",courtBlade:"#91a05c",courtRush:"#637651",
  courtFern:"#859462",courtFold:"#5a765c",courtBud:"#b09353",courtRill:"#559087",courtFlash:"#bfdbbe"
};
export const rainCourtMaterials=Object.fromEntries(Object.entries(colours).map(([id,color])=>[id,{color}]));

function rectangle(left,right,near,far){
  return [[left,near],[left,far],[right,far],[right,near]];
}

// In plan view the inside is to the right of each directed outline edge.
function halfPlane(poly,a,b,inside){
  const sign=inside?1:-1;
  const distance=([x,z])=>sign*((b[1]-a[1])*(x-a[0])-(b[0]-a[0])*(z-a[1]));
  const out=[];
  for(let i=0;i<poly.length;i++){
    const p=poly[i],q=poly[(i+1)%poly.length],u=distance(p),v=distance(q);
    if(u>=0)out.push(p);
    if((u<0 && v>0) || (u>0 && v<0)){
      const t=u/(u-v);
      out.push([p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t]);
    }
  }
  return out;
}
function clip(poly,bounds){
  for(let i=0;i<bounds.length && poly.length;i++)poly=halfPlane(poly,bounds[i],bounds[(i+1)%bounds.length],true);
  return poly;
}
function subtract(poly,hole){
  const leftovers=[];
  for(let i=0;i<hole.length && poly.length;i++){
    const a=hole[i],b=hole[(i+1)%hole.length];
    const outside=halfPlane(poly,a,b,false);
    if(outside.length>=3)leftovers.push(outside);
    poly=halfPlane(poly,a,b,true);
  }
  return leftovers;
}
function flat(m,mat,poly,height){
  const area=poly.reduce((sum,[x,z],i)=>{const [u,v]=poly[(i+1)%poly.length];return sum+x*v-u*z;},0);
  if(Math.abs(area)>.00001)face(m,mat,poly.map(([x,z])=>[x,height,z]));
}
function runPoint(run,t,offset){
  const [x,z]=run.head,dx=run.mouth[0]-x,dz=run.mouth[1]-z,len=Math.hypot(dx,dz);
  return [x+dx*t-dz*offset/len,z+dz*t+dx*offset/len];
}
function strip(run,from,to,left,right){
  return [runPoint(run,from,left),runPoint(run,to,left),runPoint(run,to,right),runPoint(run,from,right)];
}

function pavement(m,basins){
  // Keep the open bed of each run and both sunken tank floors below the surrounding flags.
  const cuts=watercourses.map(run=>strip(run,-.012,1.012,.169,-.169));
  for(const b of basins)cuts.push(rectangle(b.x-b.w/2,b.x+b.w/2,b.z-b.d/2,b.z+b.d/2));
  const extent=poly=>{
    const xs=poly.map(p=>p[0]),zs=poly.map(p=>p[1]);
    return [Math.min(...xs),Math.max(...xs),Math.min(...zs),Math.max(...zs)];
  };
  const cutBounds=cuts.map(extent);
  function pavingFace(points,material,y){
    const tile=clip(points,rainCourtOutline);
    if(tile.length<3)return;
    const [x0,x1,z0,z1]=extent(tile);
    let polygons=[tile];
    for(let i=0;i<cuts.length;i++){
      const [left,right,near,far]=cutBounds[i];
      if(x1<=left || x0>=right || z1<=near || z0>=far)continue;
      polygons=polygons.flatMap(p=>subtract(p,cuts[i]));
    }
    for(const p of polygons)flat(m,material,p,y);
  }
  pavingFace(rainCourtOutline,"courtHold",-.012);
  const finishes=["courtFlag","courtSlate","courtSilver","courtSlate","courtPearl","courtFlag"];
  for(let row=0;row<15;row++){
    const z=15.55+row*.93;
    for(let col=-1;col<8;col++){
      const x=14.48+(col+(row%2)*.50)*1.49;
      pavingFace(rectangle(x+.014,x+1.476,z+.013,z+.917),finishes[(row*3+col*5+12)%6],-.002);
    }
  }
  // The court edge is one shallow course; both end gateways open into the wider yard.
  for(let i=0;i<rainCourtOutline.length;i++){
    const a=rainCourtOutline[i],b=rainCourtOutline[(i+1)%rainCourtOutline.length];
    if(a[1]===b[1])continue;
    const len=Math.hypot(b[0]-a[0],b[1]-a[1]),n=Math.ceil(len/.86);
    for(let k=0;k<n;k++){
      const at=t=>[a[0]+t*(b[0]-a[0]),.020,a[1]+t*(b[1]-a[1])];
      strut(m,k%4?"basaltEdge":"courtSilver",at((k+.014)/n),at((k+.986)/n),.16,.092);
    }
  }
  for(const [z,left,right] of [[15.55,16.20,23.20],[29.14,15.90,22.88]]){
    const gateLeft=z<20?18.66:20.02,gateRight=z<20?22.34:22.63;
    for(const [a,b] of [[left,gateLeft],[gateRight,right]]){
      box(m,"basaltEdge",(a+b)/2,.018,z,b-a,.084,.16);
    }
  }
}

function approach(m,start,end,w0,w1,rows){
  // Fan-cut courses join the old east basalt apron and the two level entrances.
  const [x,z]=start,dx=end[0]-x,dz=end[1]-z;
  function point(t,f){
    return [x+t*dx+(w0+(w1-w0)*t)*(f-.5),z+t*dz];
  }
  for(let i=0;i<rows;i++){
    const a=(i+.025)/rows,b=(i+.975)/rows;
    for(let j=0;j<4;j++){
      const l=(j+.012)/4,r=(j+.988)/4;
      flat(m,(i+j)%4?"wetBasalt":"courtSlate",[point(a,l),point(b,l),point(b,r),point(a,r)],-.038);
    }
    for(const f of [.023,.977]){
      const a3=point(a,f),b3=point(b,f);
      strut(m,"basaltEdge",[a3[0],-.025,a3[1]],[b3[0],-.025,b3[1]],.073,.022);
    }
  }
}
function rill(m,run){
  const point=(t,u,y)=>{const [x,z]=runPoint(run,t,u);return [x,y,z];};
  const y=t=>run.level[0]+(run.level[1]-run.level[0])*t;
  const lo=0,hi=1;
  // The water surface descends independently of the level walking pavement.
  face(m,"courtRill",[point(lo,.123,y(lo)),point(hi,.123,y(hi)),point(hi,-.123,y(hi)),point(lo,-.123,y(lo))]);
  for(const side of [-1,1]){
    face(m,"wetBasalt",[point(lo,.162*side,.003),point(hi,.162*side,.003),
      point(hi,.123*side,y(hi)-.006),point(lo,.123*side,y(lo)-.006)]);
    const blocks=9;
    for(let i=0;i<blocks;i++){
      const t0=(i+.018)/blocks,t1=(i+.982)/blocks;
      flat(m,i%4?"courtPearl":"basaltEdge",strip(run,t0,t1,side*.216,side*.162),.003);
    }
  }
  for(let i=0;i<9;i++){
    const t=.022+i*.105,side=i%2?.055:-.058;
    face(m,i%3?"wetSeam":"courtFlash",[point(t,side,y(t)+.0015),point(t+.055,side+.004,y(t+.055)+.0015),
      point(t+.079,side+.018,y(t+.079)+.0015),point(t+.023,side+.013,y(t+.023)+.0015)]);
  }
  // Slotted bronze bridgelets let visitors step across while keeping the water visible.
  const dt=.115;
  for(const side of [-1,1]){
    strut(m,"agedBrass",point(run.crossing-dt,side*.184,.005),point(run.crossing+dt,side*.184,.005),.036,.018);
  }
  for(let i=0;i<11;i++){
    const t=run.crossing-dt+2*dt*i/10;
    strut(m,i%3?"brass":"agedBrass",point(t,-.185,.011),point(t,.185,.011),.036,.018);
  }
}

function fern(m,x,z,scale,angle){
  const p=(r,h,s,a)=>[x+scale*(r*Math.cos(a)-s*Math.sin(a)),scale*h,z+scale*(r*Math.sin(a)+s*Math.cos(a))];
  for(let i=0;i<5;i++){
    const a=angle+i*2.399,reach=.31+(i%3)*.076,height=.33+(i%2)*.08;
    const point=(t,spread=0)=>p(t*reach,.047+height*Math.sin(t*1.92),spread,a);
    strut(m,"courtRush",point(0),point(.43),.012*scale);
    strut(m,"courtRush",point(.43),point(1),.010*scale);
    for(let j=1;j<7;j++){
      const t=j/8,w=.017+.08*Math.sin(t*Math.PI);
      for(const side of [-1,1]){
        const leaf=[point(t-.048),point(t+.02,w*.55*side),point(t+.142,w*side),point(t+.072,.010*side)];
        face(m,(i+j)%3?"courtFern":"courtBlade",leaf);
      }
    }
  }
}
function reeds(m,x,z,scale,angle){
  for(let i=0;i<8;i++){
    const a=angle+i*2.4,height=scale*(.29+.053*(i%6)),lean=scale*(.11+.054*(i%3)),w=.027*scale;
    const dx=Math.cos(a),dz=Math.sin(a),ox=.09*Math.cos(3*a),oz=.09*Math.sin(3*a);
    const p=(t,o,h)=>[x+ox+t*lean*dx-o*dz,h,z+oz+t*lean*dz+o*dx];
    face(m,i%3?"courtRush":"courtBlade",[p(0,-w,.042),p(.36,-w*.65,height*.64),p(1,0,height),p(.36,w*.65,height*.64),p(0,w,.042)]);
    if(i%4===1)strut(m,"courtBud",p(.65,0,height*.80),p(1,0,height+.04),.028*scale);
  }
}
function planting(m,x,z0,z1,hand,count){
  const run=z1-z0;
  const rim=(t,side)=>[x+hand*(.048*Math.sin(t*3.8)+side*(.19+.14*Math.sin(t*Math.PI))),z0+run*t];
  for(let i=0;i<count;i++){
    const a=i/count,b=(i+1)/count;
    flat(m,"courtSoil",[rim(a,-1),rim(b,-1),rim(b,1),rim(a,1)],.008);
    for(const side of [-1,1]){
      const [ax,az]=rim(a,side),[bx,bz]=rim(b,side);
      strut(m,i%3?"courtHold":"basaltEdge",[ax,.035,az],[bx,.035,bz],.077,.075);
    }
    const t=(i+.55)/count,xx=x+.05*Math.cos(i*2),zz=z0+run*t;
    if(i%3===0)fern(m,xx,zz,.65+.16*(i%2),i+hand);
    else reeds(m,xx,zz,.65+.11*(i%4),i*.82+hand);
  }
}

export function buildRainChainCourt(plan){
  const m=mesh("cloudbell-rain-chain-court");
  const tanks=plan.blocks.filter(b=>b.id==="chain-stone-cistern" || b.id==="chain-spill-trough");
  pavement(m,tanks);
  approach(m,[21.9,10.50],[20.50,15.55],2.32,3.72,6);
  approach(m,[21.32,29.14],[21.84,31.53],2.63,1.68,3);
  for(const run of watercourses)rill(m,run);
  planting(m,14.97,17.96,26.88,1,11);
  planting(m,23.62,18.17,27.54,-1,12);
  return m;
}
