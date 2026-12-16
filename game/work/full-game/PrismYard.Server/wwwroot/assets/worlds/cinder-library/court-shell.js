import {box,face,mesh,strut} from "../../depot/geometry.js";
import {endpaperCourtOutline} from "./endpaper-court-outline.js";

const finishes={
  epClay:"#ab7860",epSalmon:"#b8846b",epOldBrick:"#9d735f",epApron:"#a79680",
  epDry:"#bdb099",epCool:"#ada38c",epMortar:"#827969",epHeader:"#8b6857",
  epEdge:"#c1a784",epFrame:"#544c43",epWeave:"#8f574b",epStripe:"#d8c39a",
  epOxblood:"#834e43",epPaper:"#e9d7ad",epEnamel:"#355a55",epBrass:"#b69a6b"
};
export const courtShellMaterials=Object.fromEntries(Object.entries(finishes).map(([id,color])=>[id,{color}]));

function tile(m,mat,outline,y) {
  face(m,mat,outline.map(([x,z])=>[x,y,z]));
}
function rectangle(l,r,n,f){return [[l,n],[l,f],[r,f],[r,n]]}
function trim(polygon){
  for(let i=0;i<endpaperCourtOutline.length && polygon.length;i++){
    const a=endpaperCourtOutline[i],b=endpaperCourtOutline[(i+1)%endpaperCourtOutline.length];
    const d=([x,z])=>(b[1]-a[1])*(x-a[0])-(b[0]-a[0])*(z-a[1]);
    const next=[];
    for(let j=0;j<polygon.length;j++){
      const p=polygon[j],q=polygon[(j+1)%polygon.length],u=d(p),v=d(q);
      if(u>=0)next.push(p);
      if((u>0 && v<0)||(u<0 && v>0)){
        const t=u/(u-v);next.push([p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1])]);
      }
    }
    polygon=next;
  }
  return polygon;
}

function brickCourt(m,bath){
  tile(m,"epMortar",endpaperCourtOutline,-.022);
  const warm=["epClay","epOldBrick","epClay","epSalmon","epOldBrick"];
  const light=["epApron","epDry","epCool","epDry","epApron"];
  // Pairs of narrow pavers alternate direction. The bath sits on a lighter wash apron.
  for(let row=0;row<11;row++)for(let col=0;col<13;col++){
    const x=-3.43+col*.88,z=19.28+row*.88;
    for(let n=0;n<2;n++){
      const across=(row+col)%2===0,ox=x+(across?0:n*.44),oz=z+(across?n*.44:0);
      const w=across?.88:.44,d=across?.44:.88;
      const poly=trim(rectangle(ox+.009,ox+w-.009,oz+.009,oz+d-.009));
      if(poly.length<3)continue;
      const apron=(Math.abs(ox+w/2-bath.x)<2 && Math.abs(oz+d/2-bath.z)<1.7);
      tile(m,(apron?light:warm)[(row*7+col*3+n)%5],poly,-.005);
    }
  }
  // The short coping around the work yard opens at the bindery door and again beyond the racks.
  function coping(a,b){
    const dx=b[0]-a[0],dz=b[1]-a[1],len=Math.hypot(dx,dz),count=Math.ceil(len/.64);
    const p=t=>[a[0]+dx*t,.010,a[1]+dz*t];
    for(let i=0;i<count;i++)strut(m,i%4?"epHeader":"epEdge",p((i+.014)/count),p((i+.986)/count),.21,.062);
  }
  for(let i=0;i<endpaperCourtOutline.length;i++){
    const a=endpaperCourtOutline[i],b=endpaperCourtOutline[(i+1)%endpaperCourtOutline.length];
    if(i===3){coping(a,[-.33,28.20]);coping([2.57,28.20],b);}
    else if(i===6){coping(a,[7.22,21.80]);}
    else if(i!==7)coping(a,b);
  }
}

// A run of grates drains wash water along the edge of the stone apron.
function drains(m,b){
  const x=b.x+1.83;
  for(let i=0;i<3;i++){
    const z=b.z-.73+i*.73;
    box(m,"epHeader",x,.002,z,.24,.016,.68);
    box(m,"epFrame",x,.011,z,.187,.008,.62);
    for(let j=0;j<7;j++){
      const zz=z-.245+j*.082;
      strut(m,"bindBronze",[x-.090,.017,zz-.025],[x+.090,.017,zz+.025],.024,.012);
    }
  }
}

function threshold(m,door){
  // Two tapered runs meet the actual bevel at the corner of the court.
  const joinZ=[19.36,20.23,21.75],joinX=[6.28+.08*.94/.95,7.22,7.22];
  const sourceZ=[door.z-1.30,door.z,door.z+1.42];
  function point(row,t,v){
    const near=sourceZ[row]+v*(sourceZ[row+1]-sourceZ[row]);
    const far=joinZ[row]+v*(joinZ[row+1]-joinZ[row]);
    const end=joinX[row]+v*(joinX[row+1]-joinX[row]);
    return [door.x-.18+t*(end-door.x+.18),near+t*(far-near)];
  }
  for(let i=0;i<5;i++)for(let row=0;row<2;row++){
    const a=(i+.010)/5,b=(i+.990)/5;
    tile(m,i%2?"epCool":"epDry",[point(row,a,.01),point(row,b,.01),point(row,b,.99),point(row,a,.99)],-.014);
  }
  for(let row=0;row<3;row++){
    for(let col=0;col<4;col++){
      const x=-.33+col*.725,z=28.20+row*.53;
      tile(m,row%2?"epCool":"epDry",rectangle(x+.015,x+.708,z+.014,z+.507),-.017);
    }
  }
}

const letters={
  A:["010","101","111","101","101"],B:["110","101","110","101","110"],D:["110","101","101","101","110"],
  E:["111","100","110","100","111"],G:["011","100","101","101","011"],I:["111","010","010","010","111"],
  L:["100","100","100","100","111"],M:["10001","11011","10101","10001","10001"],
  N:["1001","1101","1011","1001","1001"],R:["110","101","110","101","101"],Y:["101","101","010","010","010"]
};
function inscription(m,word,pitch,at){
  const rows=[...word].map(c=>letters[c]);let left=-(rows.reduce((a,v)=>a+v[0].length+1,0)-1)*pitch/2;
  for(const grid of rows){
    grid.forEach((line,j)=>{
      for(const match of line.matchAll(/1+/g)){
        const u=left+match.index*pitch,r=u+match[0].length*pitch,top=(2.5-j)*pitch;
        face(m,"epPaper",[[u,top],[r,top],[r,top-pitch],[u,top-pitch]].map(([x,y])=>at(x,y)));
      }
    });left+=(grid[0].length+1)*pitch;
  }
}
function wallSign(m,door,inside){
  const side=inside?1:-1,z=door.z+(inside?-3.02:3.10),y=1.72;
  const at=(u,v,d)=>[door.x+side*(.21+d),y+v,z+side*u];
  const part=(mat,u,v,d,w,h,t)=>box(m,mat,...at(u,v,d),t,h,w);
  part("epFrame",0,0,.019,1.62,.80,.077);
  part("epBrass",0,0,.064,1.55,.74,.025);
  part("epEnamel",0,0,.084,1.50,.685,.023);
  // A comb and a folded sheet identify the trade before the lettering can be read.
  const line=(u,v,a,b,w)=>strut(m,"epPaper",at(u,v,.101),at(a,b,.101),w,.015);
  if(inside){
    line(-.45,.18,-.13,.18,.034);
    for(let i=0;i<6;i++)line(-.41+i*.049,.18,-.435+i*.049,.080,.014);
    line(-.13,.18,-.05,.23,.032);
  }else{
    line(-.46,.17,-.26,.09,.025);line(-.26,.09,-.07,.17,.025);
    line(-.46,.217,-.26,.14,.019);line(-.26,.14,-.07,.217,.019);
  }
  // From both plaques the marked doorway is to the reader's right.
  line(.10,.15,.45,.15,.037);line(.45,.15,.34,.23,.037);line(.45,.15,.34,.07,.037);
  inscription(m,inside?"MARBLING":"BINDERY",.035,(u,v)=>at(u,v-.13,.101));
  for(const u of [-.69,.69])for(const v of [-.285,.285])part("epBrass",u,v,.101,.028,.028,.01);
}

function awning(m,door){
  const x=door.x,z=door.z,span=door.width+.72;
  // The canvas projects from the old masonry, with no ground posts in the approach.
  for(const side of [-1,1]){
    const zz=z+side*(span/2-.07);
    strut(m,"epFrame",[x-.23,3.69,zz],[x-1.46,3.14,zz],.065,.070);
    strut(m,"epFrame",[x-.23,2.87,zz],[x-1.46,3.14,zz],.052,.058);
    box(m,"bindBronze",x-.212,3.27,zz,.04,.96,.12);
  }
  const lip=x-1.50;
  for(let i=0;i<12;i++){
    const z0=z-span/2+i*span/12,z1=z0+span/12;
    const mat=i%4===1?"epStripe":i%2?"epWeave":"epOxblood";
    const profile=[[x-.17,3.79],[x-.44,3.70],[x-.85,3.52],[x-1.21,3.36],[lip,3.26]];
    for(let j=1;j<profile.length;j++){
      const [ax,ay]=profile[j-1],[bx,by]=profile[j];
      face(m,mat,[[ax,ay,z0],[bx,by,z0],[bx,by,z1],[ax,ay,z1]]);
    }
    face(m,mat,[[lip,3.26,z0],[lip,3.26,z1],[lip,3.14,z1],[lip,3.10,z0+(z1-z0)*.52],[lip,3.14,z0]]);
  }
  strut(m,"epFrame",[lip+.018,3.23,z-span/2],[lip+.018,3.23,z+span/2],.066);
}

export function buildCourtShell(plan){
  const m=mesh("cinder-marbled-endpaper-court"),bath=plan.blocks.find(b=>b.id==="endpaper-marbling-bath");
  const door=plan.doors.find(d=>d.id==="bindery-west");
  brickCourt(m,bath);drains(m,bath);threshold(m,door);
  awning(m,door);wallSign(m,door,true);wallSign(m,door,false);
  return m;
}
