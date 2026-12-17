import {box,face,instance,mesh,strut} from "../../depot/geometry.js";
import {buildChartBench,chartPrintMaterials} from "./chart-print-bench.js";

const colors={
  distemper:"#a05643",batten:"#8a483c",pine:"#8d694b",endgrain:"#c5a27a",lining:"#e4d4b8",
  marine:"#57766f",sill:"#475c59",ink:"#2d5263",paper:"#f1ddb0",copper:"#729489",
  stone:"#aba199",bed:"#8c8279",daylight:"#b6d0c6"
};
const paint=name=>"printRoom-"+name;
const finishes=Object.fromEntries(Object.entries(colors).map(([name,color])=>[paint(name),{color}]));
const letters={T:["111","010","010","010","010"],R:["110","101","110","101","101"],
  Y:["101","101","010","010","010"],C:["011","100","100","100","011"],
  K:["101","110","100","110","101"],A:["010","101","111","101","101"],
  J:["011","001","001","101","010"],B:["110","101","110","101","110"],
  O:["010","101","101","101","010"]};

function panel(m,x,z,nx,nz) {
  const at=(u,y,out)=>[x-u*nz+nx*out,y,z+u*nx+nz*out];
  const boxAt=(name,u,y,out,w,h,d)=>box(m,paint(name),...at(u,y,out),nx?d:w,h,nx?w:d);
  return {at,boxAt};
}

function stencil(m,at,word,u,y,cell,front){
  let x=u-(word.length*4-1)*cell/2;
  for(const ch of word){
    for(const [row,bits] of letters[ch].entries())for(const run of bits.matchAll(/1+/g)){
      const left=x+cell*run.index,right=left+cell*run[0].length,top=y+(2.5-row)*cell;
      face(m,paint("paper"),[at(left,top,front),at(right,top,front),at(right,top-cell,front),at(left,top-cell,front)]);
    }
    x+=4*cell;
  }
}

function proofMark(m,at,u,y,size,front) {
  // A hooked island and three register marks repeat the impression visible on the bench.
  const p=(a,b)=>at(u+a*size,y+b*size,front);
  const patch=(name,pts)=>face(m,paint(name),pts.map(([a,b])=>p(a,b)));
  patch("paper",[[-.48,-.39],[.48,-.39],[.48,.39],[-.48,.39]]);
  const xy=(a,b)=>at(u+a*size,y+b*size,front+.002);
  const coast=[[-.29,.10],[-.23,.22],[-.03,.25],[.14,.18],[.24,.07],[.19,.02],[.04,.09],[-.05,.06],[-.06,-.04],[-.19,-.06],[-.27,-.01]];
  // The lower hooked coast is concave, so fill it with contiguous convex patches.
  for(const ids of [[0,1,2,7,8,9,10],[2,3,4,5,6,7]])
    face(m,paint("ink"),ids.map(i=>xy(...coast[i])));
  for(const [a,b] of [[-.36,.28],[.34,.23],[.12,-.24]]){
    for(const [w,h] of [[.096,.022],[.022,.096]])
      face(m,paint("ink"),[xy(a-w/2,b-h/2),xy(a+w/2,b-h/2),xy(a+w/2,b+h/2),xy(a-w/2,b+h/2)]);
  }
}

function nameBoard(m,frame,u,y,word,width,height){
  const {at,boxAt}=frame;
  boxAt("pine",u,y,.138,width,height,.05);
  boxAt("ink",u,y,.170,width-.035,height-.037,.018);
  const cell=Math.min((width*.62)/(word.length*4-1),height*.12);
  proofMark(m,at,u-width*.37,y,height*.77,.182);
  stencil(m,at,word,u+width*.145,y,cell,.182);
}

function opening(m,door,nx,nz,outside,inside,sideMarker){
  const {boxAt}=panel(m,door.x,door.z,nx,nz),r=door.width/2,h=door.height;
  for(const sign of [-1,1]){
    const u=sign*(r+.065);
    boxAt("lining",u,h/2,0,.124,h,.231);
    boxAt("sill",u,.115,0,.128,.23,.239);
    boxAt("pine",u,h-.14,0,.127,.136,.246);
  }
  boxAt("pine",0,h+.071,0,door.width+.28,.142,.231);
  const cap=3.03-h-.142;
  boxAt("distemper",0,h+.142+cap/2,0,door.width,cap,.18);
  for(const side of [-1,1]){
    const frame=panel(m,door.x,door.z,side*nx,side*nz),name=side>0?outside:inside;
    nameBoard(m,frame,0,h+.21,name,1.78,.351);
    nameBoard(m,frame,side*sideMarker*(r+.485),1.57,name,.796,.377);
  }
}

function boarding(m,wall,outwardX,outwardZ){
  const {boxAt}=panel(m,wall.x,wall.z,outwardX,outwardZ);
  const span=outwardX?wall.d:wall.w;
  boxAt("distemper",0,wall.h/2,0,span,wall.h,.177);
  boxAt("lining",0,wall.h/2,-.094,span,wall.h,.010);
  boxAt("marine",0,.413,-.103,span,.826,.011);
  boxAt("pine",0,.844,-.115,span,.038,.025);
  boxAt("sill",0,.098,0,span,.196,.205);
  const boards=Math.ceil(span/.216);
  for(let i=0;i<boards;i++)boxAt("batten",-span/2+(i+.5)*span/boards,1.55,.094,.031,2.71,.012);
  boxAt("lining",0,wall.h-.097,.103,span,.099,.055);
}

function atelier(m,west,east,south,north){
  const x=(west+east)/2,z=(south+north)/2,w=east-west,d=north-south;
  const put=(name,u,y,v,width,height,depth)=>box(m,paint(name),x+u,y,z+v,width,height,depth);
  put("bed",0,.002,0,w,.014,d);
  for(let row=0;row<7;row++)for(let col=0;col<5;col++)
    put((row+2*col)%5===1?"stone":"lining",-w/2+(col+.5)*w/5,.016,-d/2+(row+.5)*d/7,w/5-.013,.012,d/7-.013);
  // Two roof slopes and a narrow glazed ridge bring light down onto the chart.
  for(const side of [-1,1]){
    const edgeX=x+side*(w/2+.12),ridgeX=x+side*.27;
    const roof=[[edgeX,3.032,south-.12],[edgeX,3.032,north+.25],[ridgeX,3.488,north+.25],[ridgeX,3.488,south-.12]];
    face(m,paint("copper"),roof);
    face(m,paint("lining"),[...roof].reverse().map(([u,y,v])=>[u,y-.073,v]));
    for(let j=0;j<=5;j++){
      const v=south+.17+j*(d-.34)/5;
      strut(m,paint("pine"),[edgeX,2.96,v],[ridgeX,3.416,v],.067,.083);
    }
    put("pine",side*.254,3.48,0,.055,.103,d+.29);
  }
  put("daylight",0,3.532,0,.546,.027,d+.27);
  for(let i=0;i<8;i++)put("copper",0,3.554,-d/2+.13+i*(d-.26)/7,.544,.017,.025);

  // Two drying frames hold plain sheets along the bank wall. The raised grilles leave air between papers.
  const bank=panel(m,east-.112,z,-1,0);
  for(const u of [-1.05,.79]){
    bank.boxAt("pine",u,1.71,.023,1.27,.815,.043);
    bank.boxAt("marine",u,1.71,.051,1.19,.74,.013);
    for(let j=0;j<9;j++)bank.boxAt("sill",u-.55+j*.138,1.71,.062,.025,.71,.016);
    for(const sign of [-1,1]){
      bank.boxAt("lining",u+sign*.24,1.737,.081,.391,.497,.012);
      bank.boxAt("endgrain",u+sign*.24,1.993,.091,.072,.074,.022);
    }
  }
}

function guide(m,post,side){
  const {at,boxAt}=panel(m,post.x+side*(post.w/2+.014),post.z,side,0);
  boxAt("pine",0,1.56,.011,.422,.662,.048);
  boxAt("ink",0,1.56,.042,.388,.629,.018);
  proofMark(m,at,0,1.662,.309,.054);
  // Leaving the pavilion: walk out beside this post, then follow the quay to the print room.
  const arrow=(points)=>face(m,paint("paper"),points.map(([u,v])=>at(u,1.424+v,.056)));
  arrow([[-.014,-.029],[.123,-.029],[.123,.029],[-.014,.029]]);
  arrow([[-.018,-.085],[-.138,0],[-.018,.085]]);
}

export function addChartPrintRoom(scene,layout){
  const block=id=>layout.blocks.find(b=>b.id===id),door=id=>layout.doors.find(d=>d.id===id);
  const bench=block("relief-print-bench"),quay=door("print-quay-door"),bridge=door("print-bridge-door");
  const wallNames=["quay-south","quay-north","bank-wall","bridge-west","bridge-east"];
  const walls=wallNames.map(name=>block("print-"+name)),gable=block("chart-gable"),post=block("chart-west-middle-post");
  if(!bench||!quay||!bridge||!gable||!post||walls.some(w=>!w)||!layout.rooms.some(r=>r.id==="stockholm-chart-print-room"))return scene;
  const room=mesh("stockholm-chart-print-room"),exhibit=buildChartBench(bench);
  for(let i=0;i<walls.length;i++) {
    const nx=i<2?-1:i===2?1:0;
    boarding(room,walls[i],nx,nx===0?1:0);
  }
  atelier(room,quay.x,walls[2].x,gable.z+gable.d/2,bridge.z);
  opening(room,quay,-1,0,"TRYCK","KAJ",1);
  opening(room,bridge,0,1,"TRYCK","BRO",1);
  for(const side of [-1,1])guide(room,post,side);
  return {...scene,materials:{...scene.materials,...finishes,...chartPrintMaterials},
    meshes:[...scene.meshes,room,exhibit],instances:[...scene.instances,instance(room.id,0,0,0),instance(exhibit.id,0,0,0)]};
}

