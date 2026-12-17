// Intercept the Harbor scene with this module. Keep ?pilot-base on the shipped Harbor scene.
import {worldScene as harbor} from "/assets/worlds/harbor/scene.js?pilot-base";
import {face,instance,mesh,strut} from "/assets/depot/geometry.js";
import {buildLandingShell,landingShellMaterials} from "./landing-shell.scene.js";
import study from "./route-study.json" with {type:"json"};

const paint={pine:"#bd9865",grain:"#9a784e",sap:"#dab77b",end:"#a98154",pitch:"#434f47",wet:"#3f594e",
  wetLip:"#86a9a0",glass:"#aac3b8",recordLow:"#dbbc85",recordHigh:"#e3cfa6",
  bronze:"#ba945b",brass:"#d6b774",iron:"#445755",ironEdge:"#788782",rope:"#917957",
  face:"#6e6b56"};
const mat=k=>"pilot-"+k;
const materials=Object.fromEntries(Object.entries(paint).map(([k,color])=>[mat(k),{color}]));
const dates=[{y:-1.10,finish:"recordLow"},{y:-.74,finish:"recordHigh"}];
const fresh=-1.52, lift=3.00;
// Every level on the raised staff is in one-to-one vertical registration with the offshore witness.
const post=(x,z,nx,nz)=>(u,y,d)=>[x-u*nz+nx*d,y,z+u*nx+nz*d];
function rect(m,k,at,x,y,w,h,d){
  face(m,mat(k),[[x-w/2,y-h/2],[x+w/2,y-h/2],[x+w/2,y+h/2],[x-w/2,y+h/2]].map(([u,v])=>at(u,v,d)));
}
function ring(m,at,cx,cy,d,r,t,metal,facets=18){
  const p=(i,j)=>{
    const a=i*2*Math.PI/facets,b=j*Math.PI/3;
    return at(cx+(r+t*Math.cos(b))*Math.cos(a),cy+(r+t*Math.cos(b))*Math.sin(a),d+t*Math.sin(b));
  };
  for(let i=0;i<facets;i++)for(let j=0;j<6;j++)face(m,mat(metal),[p(i,j),p(i+1,j),p(i+1,j+1),p(i,j+1)]);
}
function plaqueNails(m,at,w,y,number){
  for(let i=0;i<number;i++){
    const x=w*.20+(i-(number-1)/2)*.038;
    rect(m,"pitch",at,x,y+.072,.029,.085,.005);
    rect(m,"brass",at,x-.003,y+.075,.013,.066,.006);
  }
}
function weatheredStake(m,place,width,depth,base,top,dy,witness){
  const w=width/2,d=depth/2,c=.028;
  const section=[[-w+c,d],[w-c,d],[w,d-c],[w,-d+c],[w-c,-d],[-w+c,-d],[-w,-d+c],[-w,d-c]];
  const point=(i,h,extra=0)=>{const [u,v]=section[i%8];return place(u*(1+extra),h+dy,v*(1+extra));};
  function skin(bottom,lowerRim,topRim,finish){
    for(let i=0;i<8;i++){
      const j=(i+1)%8;
      face(m,mat(finish??(i%2?"grain":"pine")),[point(i,bottom,lowerRim),point(j,bottom,lowerRim),point(j,topRim[0],topRim[1]),point(i,topRim[0],topRim[1])]);
    }
  }
  skin(base,0,[fresh,0],"wet");
  skin(fresh,0,[top,0],null);
  face(m,mat("end"),section.map(([u,v])=>place(u,top+dy,v)));
  // Salt dries into broken edges along the grain. The lower pencil of wet colour is still continuous.
  for(const [level,key,thickness] of [[fresh,"wetLip",.028],[dates[0].y,dates[0].finish,.050],[dates[1].y,dates[1].finish,.059]]){
    for(let i=0;i<8;i++){
      const j=(i+1)%8,p0=section[i],p1=section[j],edge=(t,h,e)=>place((p0[0]+t*(p1[0]-p0[0]))*(1+e),dy+level+h,(p0[1]+t*(p1[1]-p0[1]))*(1+e));
      const plies=i%2?1:5;
      for(let k=0;k<plies;k++){
        const a=k/plies,b=(k+1)/plies,drift=k===0?0:Math.sin(k*4.71+i*1.64)*.008;
        const tip=k+1===plies?0:Math.sin((k+1)*4.71+i*1.64)*.008;
        face(m,mat(key),[edge(a,-thickness*.52+drift,.009),edge(b,-thickness*.52+tip,.009),edge(b,thickness*.48+tip,.009),edge(a,thickness*.48+drift,.009)]);
      }
    }
  }
  const front=(u,y,h)=>place(u,y+dy,d+.002+h);
  for(const [i,date] of dates.entries())plaqueNails(m,front,width,date.y,i+1);
  // Short, discontinuous fibres are visible on the dry timber, and two cold reflections sit below the wet edge.
  for(let i=0;i<6;i++){
    const u=(-.39+i*.145)*width,y=-1.38+(i%3)*.047;
    rect(m,"grain",front,u,y,.004,.11+(i%2)*.044,.002);
    rect(m,"sap",front,u*.85,-.91+(i%2)*.036,.003,.114,.002);
  }
  for(let i=0;i<3;i++)rect(m,"glass",front,-.27*width+i*.039,fresh-.082-i*.034,.010,.054,.002);
  if(witness){
    // The zinc cap closes the old driving pile well above all three records.
    skin(top-.083,.018,[top,.018],"ironEdge");
    face(m,mat("iron"),section.map(([u,v])=>place(u*1.020,top+.003+dy,v*1.020)));
  }
}
export function buildTideWitness(){
  const m=mesh("harbor-pilot-tide-witness");
  const at=post(2.80,-23.40,0,1);
  weatheredStake(m,at,.54,.49,-2.12,.12,0,true);
  return m;
}
export function buildRaisedStaff(){
  const m=mesh("harbor-pilot-raised-tide-staff"),x=1.63,z=-14.01;
  const r=Math.hypot(.945,.326),nx=.945/r,nz=.326/r;
  const at=post(x,z,nx,nz),staff=(u,y,d)=>at(u,y,d+.025);
  const corners=(lo,hi,width,back,front)=>[back,front].map(v=>
    [[-width/2,lo],[width/2,lo],[width/2,hi],[-width/2,hi]].map(([u,y])=>at(u,y,v)));
  function casing(k,lo,hi,w,back,front){
    const [far,near]=corners(lo,hi,w,back,front);
    face(m,mat(k),near);
    for(let i=0;i<4;i++){let j=(i+1)%4;face(m,mat(k),[near[i],far[i],far[j],near[j]]);}
    face(m,mat(k),far.reverse());
  }
  casing("pitch",.54,.60,.43,-.185,.145);
  casing("face",.60,2.50,.383,-.150,-.043);
  casing("iron",.61,.68,.404,-.162,-.033);
  weatheredStake(m,staff,.264,.112,-2.12,-.55,lift,false);
  // The marked slat is hauled clear of the tide in its guide. The keeper, pulley and lowering line stay on the landing.
  for(const h of [.837,2.454]){
    casing("iron",h-.028,h+.028,.405,-.154,.099);
    for(const u of [-.175,.175])rect(m,"brass",at,u,h,.020,.020,.102);
  }
  for(const u of [-.100,.100])strut(m,mat("ironEdge"),at(u,2.467,-.072),at(u*.62,2.554,.023),.028);
  ring(m,at,.008,2.505,.047,.052,.016,"bronze");
  strut(m,mat("rope"),at(-.052,2.508,.060),at(-.067,2.433,.072),.012);
  strut(m,mat("rope"),at(.062,2.514,.038),at(.150,.756,-.020),.011);
  // A loose forged eye and saddle take a mooring line at the foot of the rack.
  casing("iron",.668,.816,.195,-.046,.084);
  ring(m,at,0,.746,.124,.071,.016,"brass");
  ring(m,at,0,.812,.105,.031,.011,"ironEdge",12);
  for(const u of [-.069,.069])rect(m,"bronze",at,u,.784,.015,.016,.087);
  return m;
}
const shell=buildLandingShell(study),gauge=buildRaisedStaff(),stake=buildTideWitness();
const models=[shell,gauge,stake];
const decorate=s=>({...s,materials:{...s.materials,...landingShellMaterials,...materials},meshes:[...s.meshes,...models],
  instances:[...s.instances,...models.map(m=>instance(m.id,0,0,0))]});
export const worldScene=decorate(harbor);
if(harbor.prepareBackground)worldScene.prepareBackground=async()=>decorate(await harbor.prepareBackground());
