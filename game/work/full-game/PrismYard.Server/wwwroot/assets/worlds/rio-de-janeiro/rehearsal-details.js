import {box, face, instance, mesh, strut} from "../../depot/geometry.js";

const mineral=(color,kind="limestone")=>({color,surface:{kind,cell:1,metres:.76,strength:.23}});
const finishes={
  "roda-cobalt":mineral("#31578a","wet-tile"), "roda-aqua":mineral("#729aac","wet-tile"),
  "roda-ivory":mineral("#eee3c7","wet-tile"), "roda-pollen":mineral("#cfa15d","wet-tile"),
  "roda-ink":{color:"#283537"}, "roda-paper":{color:"#fff0cd"}, "roda-page-shade":{color:"#e6d8b4"},
  "roda-cane":{color:"#d2ab70"}, "roda-rattan":{color:"#a97949"}, "roda-vine":{color:"#865e3e"}
};
function line(m,material,at,a,b,width,front=0){
  const dx=b[0]-a[0],dy=b[1]-a[1],length=Math.hypot(dx,dy);
  const x=-dy*width/(2*length),y=dx*width/(2*length);
  face(m,material,[at(a[0]+x,a[1]+y,front),at(b[0]+x,b[1]+y,front),
    at(b[0]-x,b[1]-y,front),at(a[0]-x,a[1]-y,front)]);
}
function printedOval(m,material,at,cx,cy,rx,ry,front,lean=0){
  face(m,material,Array.from({length:14},(_,i)=>{
    const a=i*Math.PI/7,dy=Math.sin(a)*ry;
    return at(cx+rx*Math.cos(a)+dy*lean,cy+dy,front);
  }));
}

function tiledGate(m,door){
  const z=door.z-.159;
  for(const side of [-1,1]){
    const x=door.x+side*(door.width/2+.49),y=1.51;
    box(m,"bairro-grout",x,y,z,.74,1.09,.08);
    const at=(u,v,d=0)=>[x+u,y+v,z-.052-d];
    for(const row of [-1,0,1])for(const column of [-1,1]){
      const u=column*.176,v=row*.352;
      box(m,"roda-ivory",x+u,y+v,z-.04,.343,.343,.020);
      // Adjacent half-flowers complete a rosette across the vertical grout line.
      const centre=u-column*.161;
      for(const i of [-1,0,1]){
        const a=i*.57,du=column*Math.cos(a),dv=Math.sin(a);
        const p=(length,offset)=>at(centre+du*length-dv*offset,v+dv*length+du*offset,.004);
        face(m,"roda-cobalt",[p(.036,0),p(.111,.028),p(.173,.018),p(.211,0),p(.159,-.024),p(.103,-.025)]);
      }
      printedOval(m,"roda-pollen",at,centre,v,.042,.041,.009);
      const tip=u+column*.142;
      face(m,"roda-aqua",[at(tip-column*.080,v+.139,.004),at(tip,v+.141,.004),at(tip,v+.055,.004)]);
      face(m,"roda-aqua",[at(tip-column*.080,v-.139,.004),at(tip,v-.141,.004),at(tip,v-.055,.004)]);
    }
    for(const v of [-.56,.56])box(m,"roda-cobalt",x,y+v,z-.019,.77,.048,.079);
  }
}

function caneChair(m,b){
  // In the rehearsal circle the honey-coloured chair faces west.
  const at=(u,y,v)=>[b.x-v,y,b.z+u];
  const rod=(colour,a,c,width)=>strut(m,colour,at(...a),at(...c),width);
  function arc(points,material,width){
    for(let j=1;j<points.length;j++)rod(material,points[j-1],points[j],width);
  }
  for(const side of [-1,1]){
    for(const end of [-1,1]){
      rod("roda-vine",[side*.25,.02,end*.24],[side*.198,.47,end*.18],.052);
    }
    rod("roda-vine",[side*.20,.48,-.20],[side*.22,.77,-.252],.043);
  }
  const edge=(i,y)=>[.256*Math.cos(i*Math.PI/12),y,.233*Math.sin(i*Math.PI/12)];
  face(m,"roda-cane",Array.from({length:24},(_,i)=>at(...edge(i,.475))));
  for(let i=0;i<24;i++)rod("roda-rattan",edge(i,.468),edge(i+1,.468),.044);
  for(let i=-4;i<=4;i++){
    const p=i*.045,q=Math.sqrt(1-(p/.236)**2);
    rod("roda-rattan",[p,.481,-.213*q],[p,.481,.213*q],.009);
    rod("roda-rattan",[-.241*q,.485,p],[.241*q,.485,p],.008);
  }
  const hoop=[];
  for(let i=0;i<=16;i++){
    const a=i*Math.PI/16;
    hoop.push([.22*Math.cos(a),.742+.178*Math.sin(a),-.246-.018*Math.sin(a)]);
  }
  arc(hoop,"roda-vine",.048);
  rod("roda-rattan",[-.22,.68,-.247],[.22,.68,-.247],.042);
  for(let i=-2;i<=2;i++){
    const u=i*.068,h=.735+.178*Math.sqrt(1-(u/.219)**2);
    rod("roda-cane",[u,.686,-.247],[u,h-.014,-.257],.024);
  }
}

const lettering={
 C:[[[1,.92],[.71,1],[.2,.96],[0,.7],[0,.26],[.22,.01],[.75,0],[1,.12]]],
 H:[[[0,0],[0,1]],[[0,.50],[1,.50]],[[1,0],[1,1]]],
 O:[[[.17,0],[.82,0],[1,.20],[1,.79],[.8,1],[.2,1],[0,.8],[0,.2],[.17,0]]],
 R:[[[0,0],[0,1],[.74,1],[1,.80],[.94,.59],[.73,.5],[0,.5]],[[.55,.5],[1,0]]]
};
function musicStand(m,b){
  const x=b.x,z=b.z;
  const stem=(mat,a,c,w)=>strut(m,mat,[x+a[0],a[1],z+a[2]],[x+c[0],c[1],z+c[2]],w);
  // Three rubber-tipped legs leave the flagstones visible beneath the stand.
  for(const angle of [Math.PI/2,7*Math.PI/6,11*Math.PI/6]){
    const dx=.31*Math.sin(angle),dz=.28*Math.cos(angle);
    stem("bairro-steel",[0,.25,0],[dx,.044,dz],.038);
    box(m,"roda-ink",x+dx,.036,z+dz,.067,.055,.061);
  }
  box(m,"bairro-steel",x,.44,z,.067,.80,.067);
  box(m,"bairro-bronze",x,.84,z,.095,.095,.086);
  box(m,"bairro-steel",x,1.02,z,.040,.42,.040);
  stem("bairro-brass",[-.052,.84,0],[.14,.84,0],.021);
  const at=(u,y,d=0)=>[x+u,y,z-.175+(y-1.12)*.41-d];
  const rect=(material,left,low,right,high,d)=>face(m,material,[
    at(left,low,d),at(right,low,d),at(right,high,d),at(left,high,d)]);
  rect("roda-ink",-.455,1.105,.455,1.712,.004);
  for(const side of [-1,1]){
    strut(m,"bairro-steel",[x,1.03,z],[x+.372*side,1.53,z-.01],.040);
  }
  rect("bairro-red",-.406,1.133,.406,1.691,.011);
  // The pages fan away from their cloth spine and the pencil rests on the ledge.
  function page(u,y,d=0){return at(u,y,.020+.019*(1-Math.min(1,Math.abs(u)/.397))+d);}
  for(const side of [-1,1]){
    const l=side<0?-.389:.009,r=side<0?-.009:.389;
    face(m,side<0?"roda-paper":"roda-page-shade",[page(l,1.149),page(r,1.149),page(r,1.671),page(l,1.671)]);
  }
  rect("bairro-brass",-.44,1.109,.44,1.134,.052);
  strut(m,"roda-rattan",at(.11,1.132,.066),at(.33,1.134,.066),.013);
  // An original two-system phrase is visible on each page: stave, clef,
  // noteheads, stems, beams and final double bar.
  for(const [side,melody] of [[-1,[1,3,4,5,3,2,4,1]],[1,[2,4,5,6,5,4,2,0]]]){
    const left=side<0?-.354:.042,right=left+.31;
    for(let sys=0;sys<2;sys++){
      const low=1.223+sys*.169,space=.018;
      for(let k=0;k<5;k++)line(m,"roda-ink",page,[left,low+k*space],[right,low+k*space],.0043,.005);
      const clef=[[.028,.103],[.041,.109],[.045,.093],[.024,.066],[.008,.044],[.010,.025],[.027,.018],
        [.043,.028],[.044,.043],[.030,.054],[.019,.047],[.018,.036]];
      for(let j=1;j<clef.length;j++)line(m,"roda-ink",page,[left+clef[j-1][0],low+clef[j-1][1]],[left+clef[j][0],low+clef[j][1]],.008,.007);
      line(m,"roda-ink",page,[left+.029,low+.091],[left+.036,low-.018],.006,.007);
      const notes=[];
      for(let j=0;j<4;j++){
        const u=left+.082+j*.057,y=low+melody[sys*4+j]*space*.50;
        printedOval(m,"roda-ink",page,u,y,.013,.009,.007,.4);
        line(m,"roda-ink",page,[u+.010,y],[u+.010,y+.061],.0055,.008);
        notes.push([u+.010,y+.061]);
      }
      line(m,"roda-ink",page,notes[0],notes[1],.010,.009);
      line(m,"roda-ink",page,[right-.008,low],[right-.008,low+space*4],.005,.008);
    }
  }
  for(const [i,c] of [..."CHORO"].entries()){
    const xx=-.344+.039*i,xy=([u,v])=>[xx+u*.025,1.596+v*.043];
    for(const path of lettering[c])for(let j=1;j<path.length;j++)line(m,"bairro-red",page,xy(path[j-1]),xy(path[j]),.006,.009);
  }
  for(const u of [-.327,.329]){
    line(m,"bairro-brass",page,[u,1.645],[u,1.685],.014,.013);
    line(m,"bairro-brass",page,[u,1.685],[u+.033,1.685],.012,.013);
  }
}
export function furnishRehearsal(scene,map){
  // The archival donor has neither the rehearsal stand nor its chair.
  const stand=map.blocks.find(b=>b.id==="choro-music-stand");
  if(!stand)return scene;
  const m=mesh("rio-rehearsal-details");
  tiledGate(m,map.doors.find(d=>d.id==="choro-arcade"));
  caneChair(m,map.blocks.find(b=>b.id==="choro-cane-chair"));
  musicStand(m,stand);
  return {...scene,materials:{...scene.materials,...finishes},meshes:[...scene.meshes,m],instances:[...scene.instances,instance(m.id,0,0,0)]};
}
