import {box, mesh, strut} from "/assets/depot/geometry.js";

const colours={
  fernYardSlate:"#647879",fernYardFlag:"#89988c",fernYardWet:"#728c89",
  fernYardClay:"#a3826a",fernYardMortar:"#514f4a",fernYardCap:"#a7ad96",
  fernYardTube:"#577671",fernYardBronze:"#b29561",fernYardPlate:"#426660",
  fernYardIvory:"#e4dabe",fernYardRust:"#946648"
};
export const fernNurseryMaterials=Object.fromEntries(Object.entries(colours).map(([id,color])=>[id,{color}]));

function flags(m,left,right,south,north){
  box(m,"fernYardMortar",(left+right)/2,-.040,(south+north)/2,right-left,.055,north-south);
  const stones=["fernYardSlate","fernYardWet","fernYardFlag","fernYardWet"];
  let row=0;
  for(let z=south;z<north-.025;z+=.82,row++){
    const endZ=Math.min(z+.82,north);
    for(let i=-1;i<Math.ceil((right-left)/1.32)+1;i++){
      const start=left+1.32*(i+(row%2)*.5);
      const a=Math.max(left,start)+.009,b=Math.min(right,start+1.32)-.009;
      if(b<=a)continue;
      box(m,stones[(row*3+i+5)%4],(a+b)/2,-.007,(z+endZ)/2,b-a,.022,endZ-z-.018);
    }
  }
}

function gardenWall(m,b){
  const alongX=b.w>b.d,length=alongX?b.w:b.d,thickness=alongX?b.d:b.w;
  const course=(finish,u,y,span,h,thick)=>box(m,finish,b.x+(alongX?u:0),y,b.z+(alongX?0:u),alongX?span:thick,h,alongX?thick:span);
  course("fernYardMortar",0,.32,length,.64,thickness-.018);
  for(let level=0;level<3;level++){
    const size=.69,offset=level%2*.345;
    for(let start=-length/2-size+offset;start<length/2;start+=size){
      const left=Math.max(start,-length/2)+.005,right=Math.min(start+size,length/2)-.005;
      if(right-left>.012)course(level===1?"fernYardClay":"fernYardRust",(left+right)/2,.103+level*.213,right-left,.204,thickness);
    }
  }
  const count=Math.ceil(length/1.04);
  for(let i=0;i<count;i++)course("fernYardCap",(i+.5)*length/count-length/2,b.h-.031,length/count-.009,.062,thickness+.016);
}

function overflowAccess(m){
  // A closed pipe carries the trough overflow below grade. The inspection covers
  // follow its bends from the existing outlet; the walking surface stays level.
  const route=[[16.12,27.575],[16.12,28.12],[15.11,28.12],[13.85,27.37],[12.77,27.12]];
  for(let i=1;i<route.length;i++){
    const [ax,az]=route[i-1],[bx,bz]=route[i],from=-.094-.006*(i-1),to=from-.006;
    strut(m,"fernYardTube",[ax,from,az],[bx,to,bz],.100,.018);
  }
  for(const [x,z] of route.slice(1)){
    box(m,"fernYardTube",x,.006,z,.32,.021,.27);
    box(m,"fernYardBronze",x,.018,z,.258,.008,.201);
    for(const offset of [-.075,0,.075])box(m,"fernYardPlate",x+offset,.023,z,.018,.003,.107);
  }
}

function fernPlaque(m,gate,external){
  const east=gate.axis==="z",along=east?-1:1,offset=along*1.54;
  const outward=east?1:-1,direction=(external?1:-1)*outward;
  const point=(u,y,v)=>east?[gate.x+direction*v,y,gate.z+offset+u]:[gate.x+offset+u,y,gate.z+direction*v];
  const area=(finish,u,y,v,w,h,d)=>box(m,finish,...point(u,y,v),east?d:w,h,east?w:d);
  area("fernYardBronze",0,.42,.100,.60,.39,.024);
  area("fernYardPlate",0,.42,.118,.56,.35,.015);
  const line=(ax,ay,bx,by,width)=>strut(m,"fernYardIvory",point(ax,ay,.133),point(bx,by,.133),width,.012);
  if(external){
    line(-.11,.29,.10,.545,.019);
    for(let j=0;j<4;j++){
      const u=-.087+j*.046,y=.32+j*.059;
      line(u,y,u-.075,y+.016,.017);line(u,y,u+.041,y+.055,.017);
    }
  }else if(east){
    for(const y of [.34,.44,.54]){
      line(-.096,y,.010,y-.052,.018);line(.010,y-.052,.108,y,.018);
    }
  }else{
    line(-.095,.375,-.056,.51,.02);line(-.056,.51,.055,.51,.02);
    line(.055,.51,.097,.375,.02);line(-.108,.367,.110,.367,.021);
    line(0,.364,0,.315,.017);
  }
}

export function buildFernNursery(study){
  const m=mesh("cloudbell-fern-nursery-study"),curbs=study.addedBlocks.filter(b=>b.kind==="fern-curb");
  const west=curbs.find(b=>b.id==="fern-west-bed"),north=curbs.find(b=>b.id==="fern-north-bed");
  const overflow=study.addedDoors.find(d=>d.id==="fern-overflow-gate"),south=study.addedDoors.find(d=>d.id==="fern-conservatory-gate");
  flags(m,west.x,overflow.x,south.z,north.z);
  flags(m,south.x-south.width/2,south.x+south.width/2,south.z-1.42,south.z);
  flags(m,overflow.x,overflow.x+1.24,overflow.z-overflow.width/2,overflow.z+overflow.width/2);
  for(const wall of curbs)gardenWall(m,wall);
  for(const gate of [south,overflow])for(const external of [false,true])fernPlaque(m,gate,external);
  overflowAccess(m);
  return m;
}
