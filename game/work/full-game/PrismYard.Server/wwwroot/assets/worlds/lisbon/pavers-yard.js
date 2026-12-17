import {box,face,instance,mesh,strut} from "../../depot/geometry.js";
import plan from "../../maps/lisbon.json" with {type:"json"};
import {buildPaversBench,paverMaterials} from "./pavers-wave-bench.js";
import {paintLetters} from "./painted-letters.js";

const colors={lime:"#dfcda7",clay:"#b87c5c",heel:"#887b65",plinth:"#b5a389",cap:"#dfd3af",
  indigo:"#244a5a",cream:"#fff0cb",copper:"#b57548",grain:"#c9ae84",iron:"#687674"};
const finishes=Object.fromEntries(Object.entries(colors).map(([k,color])=>["paver-yard-"+k,{color}]));
const coat=k=>"paver-yard-"+k;

function curb(m,b,floor){
  const longX=b.w>b.d,span=longX?b.w:b.d,h=b.h-floor;
  const course=(finish,v,t,extra)=>box(m,coat(finish),b.x,floor+v,b.z,b.w+(longX?0:extra),t,b.d+(longX?extra:0));
  course("lime",h/2,h,0);course("heel",.092,.184,.016);course("plinth",.209,.052,.021);
  course("clay",h-.142,.073,.013);course("cap",h-.050,.10,.024);
  const blocks=Math.ceil(span/.43),pitch=span/blocks;
  for(let i=1;i<blocks;i++){
    const u=-span/2+i*pitch;
    box(m,coat("heel"),b.x+(longX?u:0),b.h-.049,b.z+(longX?0:u),longX?.009:b.w+.027,.092,longX?b.d+.027:.009);
  }
}

function plaque(m,door,normalX,normalZ,offset,inside,floor){
  const support=(u,y,v)=>[door.x-normalZ*u+normalX*v,floor+y,door.z+normalX*u+normalZ*v];
  for(const side of [1,-1]){
    const anchor=side===1?"PEDRA":inside;
    const width=anchor==="MIRADOURO"?1.41:1.20,height=anchor==="MIRADOURO"?.117:.146;
    const at=(u,y,v)=>support(offset+side*u,y,side*v);
    const field=(finish,x,y,w,h,v)=>face(m,coat(finish),[[x-w/2,y-h/2],[x-w/2,y+h/2],[x+w/2,y+h/2],[x+w/2,y-h/2]].map(([u,t])=>at(u,t,v)));
    field("clay",0,.536,width+.056,.376,.110);
    field("cream",0,.536,width,.348,.112);
    field("indigo",0,.536,width-.028,.32,.113);
    for(const sy of [-1,1])field("copper",0,.536+sy*.137,width-.11,.010,.114);
    for(const sx of [-1,1])face(m,coat("cream"),[[0,.025],[.023,0],[0,-.025],[-.023,0]].map(([u,v])=>at(sx*(width/2-.052)+u,.536+v,.115)));
    const text=mesh("lettering");
    paintLetters(text,anchor,0,.538-height/2,.116,height,coat("cream"));
    for(const f of text.faces)face(m,f.material,f.indices.map(i=>at(...text.vertices[i])));
  }
}

function stockAndTools(m,b,floor){
  const x=b.x,z=b.z,wood="calcada-wood",iron=coat("iron");
  // The two loaded bins sit on the ground under the workbench, within its solid.
  for(const [i,dx] of [-.95,1.00].entries()){
    const cx=x+dx;
    box(m,wood,cx,floor+.098,z-.06,.97,.105,.55);
    for(const q of [-1,1]){
      box(m,"calcada-worn",cx+q*.46,floor+.25,z-.06,.052,.30,.54);
      for(const y of [.17,.30])box(m,wood,cx,floor+y,z-.06+q*.26,.97,.09,.045);
    }
    for(let k=0;k<12;k++){
      const u=(k%4-1.5)*.185,v=(Math.floor(k/4)-1)*.13;
      box(m,"calcada-"+(i?"limestone":"basalt")+(k%3),cx+u,floor+.215,z-.06+v,.164-(k%2)*.025,.17+(k%3)*.049,.115);
    }
  }
  // Burnished paver's hammer and straightedge left on the front lip of the bench.
  strut(m,"calcada-worn",[x-.28,floor+.924,z-.484],[x+.10,floor+.924,z-.365],.043);
  strut(m,iron,[x+.08,floor+.929,z-.408],[x+.037,floor+.929,z-.299],.063,.072);
  box(m,"calcada-worn",x+.91,floor+.908,z-.442,.76,.025,.058);
}

export function withPaversYard(scene){
  const room=plan.rooms?.find(b=>b.id==="calcada-pavers-yard");
  if(!room)return scene;
  const bench=plan.blocks.find(b=>b.id==="pavers-wave-bench"),curbs=plan.blocks.filter(b=>b.kind==="paving-yard");
  const east=plan.doors.find(d=>d.id==="pavers-calcada-gate"),south=plan.doors.find(d=>d.id==="pavers-lookout-gate");
  const terrace=plan.walkSurfaces.find(s=>s.id==="miradouro");
  if(!bench||!east||!south||!terrace||curbs.length!==6)return scene;
  const floor=terrace.startY,m=mesh("lisbon-pavers-yard");
  for(const b of curbs)curb(m,b,floor);
  plaque(m,east,1,0,-1.87,"AZULEJO",floor);
  plaque(m,south,0,-1,2.01,"MIRADOURO",floor);
  stockAndTools(m,bench,floor);
  const models=[m,buildPaversBench(bench,floor)];
  return {...scene,materials:{...scene.materials,...finishes,...paverMaterials},
    meshes:[...scene.meshes,...models],instances:[...scene.instances,...models.map(m=>instance(m.id,0,0,0))]};
}

