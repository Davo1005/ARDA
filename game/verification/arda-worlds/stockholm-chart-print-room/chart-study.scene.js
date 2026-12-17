// Overlay the Stockholm scene URL for the isolated print-room study.
import {worldScene as stockholm} from "/assets/worlds/stockholm/scene.js?chart-print-base";
import {box, face, mesh, instance, strut} from "/assets/depot/geometry.js";
import study from "./route-study.json" with {type:"json"};

const tones={cabinet:"#854d40",rail:"#684d3a",top:"#b18b61",end:"#d0a773",
  brass:"#bd9b62",iron:"#435556",slate:"#446768",paper:"#f1e0ba",paperEdge:"#d7bd91",
  ink:"#275871",inkRoll:"#2e5261",pearwood:"#a57248",board:"#b78b60",gouge:"#996d46",
  relief:"#e6bc80",bevel:"#d8a568",cut:"#865d3c",mark:"#e6bc80",scale:"#e6bc80"};
const key=name=>"chartProof-"+name;
const materials=Object.fromEntries(Object.entries(tones).map(([name,color])=>[key(name),{color}]));
const pitch=.315, up=Math.sqrt(1-pitch*pitch), datum=1.34;

// These six original shorelines give the print a bent headland, a divided inlet,
// a chain of low skerries and an angular southern island.
const coasts=[
  [[-.412,.098],[-.395,.172],[-.320,.185],[-.292,.224],[-.205,.213],[-.133,.188],
   [-.085,.140],[-.108,.113],[-.186,.143],[-.235,.121],[-.222,.075],[-.263,.041],[-.322,.053],[-.348,.087]],
  [[.022,.124],[.026,.200],[.075,.247],[.142,.216],[.146,.175],[.099,.154],[.081,.106],[.053,.099]],
  [[.207,-.053],[.231,-.016],[.275,-.031],[.309,.013],[.368,.018],[.402,-.035],
   [.369,-.067],[.384,-.106],[.342,-.127],[.299,-.109],[.273,-.138],[.222,-.108]],
  [[-.194,-.127],[-.129,-.106],[-.089,-.068],[-.041,-.084],[-.064,-.127],[-.115,-.160],[-.180,-.171],[-.215,-.149]],
  [[-.011,-.189],[.023,-.154],[.069,-.161],[.081,-.196],[.041,-.219],[-.001,-.214]],
  [[.125,.039],[.146,.067],[.175,.056],[.179,.033],[.145,.017]]
];
const crossCentres=[[-.456,.250],[.403,.200],[-.286,-.257]];

function softened(points) {
  const result=[];
  for(let i=0;i<points.length;i++){
    const a=points[i],b=points[(i+1)%points.length];
    for(const f of [.14,.86])result.push([a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f]);
  }
  return result;
}
const det=(a,b,c)=>(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);

function triangles(points){
  // The cut in the headland is concave; triangulate inward-facing coves without covering their water.
  const indices=points.map((_,i)=>i);
  const area=points.reduce((sum,a,i)=>{const b=points[(i+1)%points.length];return sum+a[0]*b[1]-b[0]*a[1];},0);
  if(area<0)indices.reverse();
  const out=[];
  while(indices.length>3){
    const i=indices.findIndex((b,k)=>{
      const n=indices.length,a=indices[(k+n-1)%n],c=indices[(k+1)%n];
      if(det(points[a],points[b],points[c])<=1e-12)return false;
      return !indices.some(t=>t!==a&&t!==b&&t!==c&&det(points[a],points[b],points[t])>=-1e-12&&
        det(points[b],points[c],points[t])>=-1e-12&&det(points[c],points[a],points[t])>=-1e-12);
    });
    if(i<0)throw Error("Invalid study shoreline");
    const n=indices.length;out.push([indices[(i+n-1)%n],indices[i],indices[(i+1)%n]]);indices.splice(i,1);
  }
  out.push(indices);return out;
}

function display(m,bench,cx,printed){
  const at=(u,v,d)=>[cx+u,datum+up*v+pitch*d,bench.z+.255-pitch*v+up*d];
  const part=(mat,points)=>face(m,key(mat),points);
  function slab(mat,polygon,back,front,edge=mat){
    const tris=triangles(polygon);
    for(const t of tris){
      part(mat,t.map(i=>at(...polygon[i],front)));
      part(edge,[...t].reverse().map(i=>at(...polygon[i],back)));
    }
    for(let i=0;i<polygon.length;i++){
      const a=polygon[i],b=polygon[(i+1)%polygon.length];
      part(edge,[at(...a,back),at(...b,back),at(...b,front),at(...a,front)]);
    }
  }
  const rect=(x,y,w,h)=>[[x-w/2,y-h/2],[x+w/2,y-h/2],[x+w/2,y+h/2],[x-w/2,y+h/2]];
  const mirror=printed?-1:1, floor=printed?.006:0, height=printed?.007:.032;
  function feature(polygon,reliefMaterial="relief"){
    const flat=polygon.map(([x,y])=>[mirror*x,y]);
    for(const tri of triangles(polygon)){
      const ids=printed?[...tri].reverse():tri;
      part(printed?"ink":reliefMaterial,ids.map(i=>at(...flat[i],height)));
    }
    if(printed)return;
    const center=polygon.reduce(([x,y],[u,v])=>[x+u/polygon.length,y+v/polygon.length],[0,0]);
    const foot=polygon.map(([x,y])=>[center[0]+(x-center[0])*1.035,center[1]+(y-center[1])*1.035]);
    for(let i=0;i<flat.length;i++){
      const j=(i+1)%flat.length,a=flat[i],b=flat[j];
      part("bevel",[at(...a,height),at(...b,height),at(...foot[j],.023),at(...foot[i],.023)]);
      part("cut",[at(...foot[i],.023),at(...foot[j],.023),at(...foot[j],floor),at(...foot[i],floor)]);
    }
  }
  slab("slate",rect(0,0,1.22,.733),-.095,-.060,"rail");
  if(printed){
    const edge=[[-.555,-.315],[-.40,-.321],[-.25,-.318],[-.15,-.324],[.0,-.320],[.18,-.323],
      [.35,-.316],[.55,-.319],[.562,-.21],[.56,.13],[.553,.319],[.22,.32],[-.08,.316],[-.55,.319]];
    slab("paper",edge,-.056,.006,"paperEdge");
    for(const u of [-.48,.48])slab("brass",rect(u,.328,.059,.040),-.053,.008);
  }else{
    slab("board",rect(0,0,1.11,.638),-.057,0,"pearwood");
    // Long, interrupted gouge cuts belong only to the lowered printing bed.
    for(let j=0;j<9;j++)for(let i=0;i<5;i++){
      const x=-.51+i*.208+(j%3)*.018,v=-.291+j*.071;
      part("gouge",[at(x,v,.0007),at(x+.113,v+.006,.0007),at(x+.131,v+.006,.0007),at(x+.055,v+.0006,.0007)]);
    }
  }
  for(const coast of coasts)feature(softened(coast));
  for(const [x,y] of crossCentres){
    const r=.027,w=.0065;
    feature([[-w,-r],[w,-r],[w,-w],[r,-w],[r,w],[w,w],[w,r],[-w,r],[-w,w],[-r,w],[-r,-w],[-w,-w]]
      .map(([u,v])=>[u+x,v+y]),"mark");
  }
  for(let i=0;i<4;i++)feature(rect(.237+i*.047,-.249,.030,i%2?.009:.016),"scale");
  for(const sign of [-1,1]){
    // The narrow timber easel touches the rear of the backing and leaves its front face free.
    const x=cx+sign*.44;
    strut(m,key("rail"),[x,.917,bench.z-.150],[x,1.56,bench.z+.042],.039);
    strut(m,key("rail"),[x,.917,bench.z+.321],[x,1.075,bench.z+.244],.043);
  }
}

export function buildChartBench(bench){
  const m=mesh("stockholm-chart-print-study"),x=bench.x,z=bench.z,w=bench.w,d=bench.d;
  const put=(mat,u,y,t,l,h,depth)=>box(m,key(mat),x+u,y,z+t,l,h,depth);
  for(const sign of [-1,1])for(const side of [-1,1]){
    put("rail",sign*(w/2-.15),.451,side*(d/2-.14),.114,.835,.114);
    put("iron",sign*(w/2-.15),.071,side*(d/2-.14),.126,.095,.126);
  }
  put("cabinet",0,.650,0,w-.22,.423,d-.17);
  for(const sign of [-1,1])for(const y of [.568,.740]){
    put("rail",sign*w*.235,y,d/2-.071,w*.434,.143,.042);
    put("end",sign*w*.235,y,d/2-.045,w*.416,.115,.018);
    put("brass",sign*w*.235,y,d/2-.024,.178,.020,.033);
  }
  for(let i=0;i<5;i++)put(i===1||i===3?"end":"top",0,.898,-d/2+(i+.5)*d/5,w,.082,d/5-.003);
  for(const sign of [-1,1]){
    put("rail",sign*.82,.956,.245,1.20,.041,.235);
    put("end",sign*.82,.982,.309,1.19,.029,.103);
  }
  display(m,bench,x-.82,false);
  display(m,bench,x+.82,true);
  put("iron",0,.950,.270,.241,.022,.177);
  put("inkRoll",.005,.965,.268,.181,.010,.119);
  const axle=[x-.046,1.023,z+.395],end=[x+.045,1.023,z+.395];
  strut(m,key("inkRoll"),axle,end,.044,.044);
  for(const u of [-.052,.052])strut(m,key("iron"),[x+u,1.023,z+.395],[x+u,1.031,z+.465],.008);
  strut(m,key("rail"),[x-.052,1.031,z+.465],[x+.052,1.031,z+.465],.017);
  return m;
}

const bench=study.addedBlocks.find(b=>b.id==="relief-print-bench");
const exhibit=buildChartBench(bench);
function decorate(scene){
  return {...scene,materials:{...scene.materials,...materials},meshes:[...scene.meshes,exhibit],
    instances:[...scene.instances,instance(exhibit.id,0,0,0)]};
}
export const worldScene=decorate(stockholm);
if(stockholm.prepareBackground)worldScene.prepareBackground=async()=>decorate(await stockholm.prepareBackground());

