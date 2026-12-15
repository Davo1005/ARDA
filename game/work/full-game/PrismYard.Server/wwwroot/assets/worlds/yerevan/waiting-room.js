import layout from "../../maps/yerevan.json" with {type:"json"};
import letterforms from "./waiting-room-letterforms.json" with {type:"json"};
import {box,face,instance,mesh} from "../../depot/geometry.js";
import {buildWaitingRoomFurniture,paintWaitingRoomText,waitingRoomMaterials} from "./waiting-room-furniture.js";

const ceiling=3.65;
const finish={
  waitingPlaster:{color:"#e8d8bc"},waitingDado:{color:"#789587"},waitingJoint:{color:"#bac2ae"},
  waitingTerrazzo:{color:"#d6c7af"},waitingTileWarm:{color:"#c9bba7"},waitingTilePale:{color:"#ded4bf"},
  waitingTileGreen:{color:"#506e67"},waitingOpal:{color:"#fff1c9"},waitingRoof:{color:"#4b6864"}
};

function facade(m,x,z,nx,nz){
  const at=(u,y,out)=>[x-nz*u+nx*out,y,z+nx*u+nz*out];
  const panel=(mat,u,y,out,w,h,d)=>box(m,mat,...at(u,y,out),nx?d:w,h,nx?w:d);
  return {at,panel};
}

function stoneWall(m,id,nx,nz,window){
  const block=layout.blocks.find(b=>b.id==="waiting-room-"+id);
  const length=nx?block.d:block.w;
  const {panel}=facade(m,block.x,block.z,nx,nz);
  function masonry(l,r,b,t){
    if(r-l<.01||t-b<.01)return;
    const u=(l+r)/2,y=(b+t)/2;
    panel("districtRose",u,y,0,r-l,t-b,.30);
    panel("waitingPlaster",u,y,-.153,r-l,t-b,.012);
    const lower=Math.min(t,1.09);
    if(lower>b)panel("waitingDado",u,(b+lower)/2,-.165,r-l,lower-b,.016);
    if(b<1.09&&t>1.09)panel("waitingOakDark",u,1.09,-.177,r-l,.053,.034);
    if(b<.06)panel("waitingTileGreen",u,.083,-.163,r-l,.166,.040);
    for(let row=.42;row<t-.08;row+=.5){
      if(row<b+.04)continue;
      panel("districtRusset",u,row,.151,r-l,.016,.009);
    }
  }
  if(window){
    const [wide,sill,head]=window,l=-wide/2,r=wide/2;
    masonry(-length/2,l,0,ceiling);masonry(r,length/2,0,ceiling);
    masonry(l,r,0,sill);masonry(l,r,head,ceiling);
    for(const edge of [l,r])panel("districtPale",edge,(sill+head)/2,.137,.13,head-sill+.12,.14);
    for(const y of [sill,head])panel("districtPale",0,y,.12,wide+.28,.12,.29);
    for(const edge of [l,r])panel("waitingRoof",edge,(sill+head)/2,0,.07,head-sill,.13);
    for(const offset of [-wide/4,0,wide/4])panel("waitingRoof",offset,(sill+head)/2,0,.042,head-sill,.073);
    panel("waitingRoof",0,head-.31,0,wide,.043,.073);
    panel("waitingOakLight",0,sill,-.13,wide+.17,.077,.20);
  }else masonry(-length/2,length/2,0,ceiling);
  panel("districtRusset",0,.19,.147,length,.36,.105);
  panel("districtPale",0,3.53,.14,length+.05,.14,.20);
}

function enamelSign(m,x,z,nx,nz,label,width){
  const {at,panel}=facade(m,x,z,nx,nz);
  const units=Array.from(label).reduce((n,ch)=>n+letterforms[ch][0].length+2,0)-2;
  const cell=Math.min(.031,(width-.36)/units);
  const y=3.12;
  panel("waitingBrass",0,y,.235,width,.49,.065);
  panel("waitingEnamel",0,y,.274,width-.058,.435,.018);
  paintWaitingRoomText(m,label,-units*cell/2,y-5.5*cell,cell,"waitingCream",(u,v)=>at(u,v,.29));
  for(const u of [-(width-.17)/2,(width-.17)/2])panel("waitingBrass",u,y,.292,.033,.037,.014);
}

function entrance(m,x,z,nx,nz,width,insideLabel,outerLabel){
  const {at,panel}=facade(m,x,z,nx,nz),r=width/2;
  panel("districtRose",0,(ceiling+2.75)/2,0,width,ceiling-2.75,.3);
  for(const sign of [-1,1]){
    panel("districtPale",sign*(r+.07),1.26,.11,.16,2.52,.16);
    panel("waitingRoof",sign*(r+.012),1.26,-.015,.047,2.52,.28);
    panel("waitingBrass",sign*(r+.07),2.34,.13,.23,.09,.19);
    panel("waitingDado",sign*(r+.075),1.23,-.164,.18,2.46,.035);
  }
  for(let i=0;i<15;i++){
    const a=i*Math.PI/15,b=(i+1)*Math.PI/15;
    const arch=(theta,outer,out)=>at((r+(outer?.145:0))*Math.cos(theta),2.40+(outer?.49:.34)*Math.sin(theta),out);
    const cap=(theta,out)=>at(r*Math.cos(theta),2.78,out);
    face(m,"districtRose",[arch(a,false,.15),arch(b,false,.15),cap(b,.15),cap(a,.15)]);
    face(m,i%3===0?"districtApricot":"districtPale",[arch(a,false,.201),arch(b,false,.201),arch(b,true,.201),arch(a,true,.201)]);
    face(m,"waitingDado",[arch(a,false,-.157),arch(b,false,-.157),cap(b,-.157),cap(a,-.157)]);
    face(m,"waitingBrass",[arch(a,false,-.157),arch(b,false,-.157),arch(b,false,.17),arch(a,false,.17)]);
  }
  panel("waitingTileGreen",0,.019,0,width,.03,.57);
  for(const out of [-.23,.23])panel("waitingBrass",0,.037,out,width,.008,.031);
  enamelSign(m,x,z,nx,nz,outerLabel,outerLabel==="ՍՊԱՍԱՍՐԱՀ"?3.55:2.55);
  enamelSign(m,x,z,-nx,-nz,insideLabel,2.15);
}

// Visitors crossing the west threshold face the clockmaker's wall and turn left.
function marketLaneSign(m){
  const wall=layout.blocks.find(b=>b.id==="clockmaker-east");
  const {at,panel}=facade(m,wall.x+wall.w/2,34.2,1,0);
  panel("waitingBrass",0,1.55,.057,1.44,.51,.07);
  panel("waitingEnamel",0,1.55,.099,1.38,.45,.035);
  paintWaitingRoomText(m,"ՇՈՒԿԱ",-.17,1.445,.019,"waitingCream",(u,y)=>at(u,y,.124));
  face(m,"waitingTime",[[-.625,1.55],[-.433,1.689],[-.433,1.598],[-.267,1.598],[-.267,1.502],[-.433,1.502],[-.433,1.411]].map(([u,y])=>at(u,y,.124)));
}

function roomFloor(m){
  const x=-3.85,z=35,w=10.80,d=8.0;
  box(m,"waitingJoint",x,.008,z,w,.032,d);
  const tileMaterials=["waitingTerrazzo","waitingTileWarm","waitingTilePale","waitingTerrazzo"];
  for(let ix=0;ix<9;ix++)for(let iz=0;iz<7;iz++){
    const l=x-w/2+ix*w/9+.008,r=l+w/9-.016,b=z-d/2+iz*d/7+.008,t=b+d/7-.016;
    face(m,tileMaterials[(ix*7+iz*3+(iz%3)*ix)%4],[[l,.026,b],[l,.026,t],[r,.026,t],[r,.026,b]]);
  }
  for(const offset of [.44,.55]){
    const wide=w-2*offset,deep=d-2*offset;
    for(const side of [-1,1]){
      box(m,"waitingTileGreen",x,.029,z+side*deep/2,wide,.008,.044);
      box(m,"waitingTileGreen",x+side*wide/2,.029,z,.044,.008,deep);
    }
  }
  const cx=-4.15,cz=34.75;
  for(let i=0;i<8;i++){
    const a=i*Math.PI/4;
    const p=(theta,r)=>[cx+Math.sin(theta)*r,.035,cz+Math.cos(theta)*r];
    face(m,i%2?"waitingTileGreen":"waitingTileWarm",[p(a,.86),p(a+Math.PI/8,.24),p(a,0),p(a-Math.PI/8,.24)]);
  }
}

function canopy(m){
  box(m,"waitingPlaster",-3.85,ceiling+.085,35,11.35,.17,8.50);
  box(m,"districtPale",-3.85,3.84,35,11.52,.17,8.64);
  box(m,"waitingRoof",-3.85,3.965,35,11.62,.12,8.75);
  for(const z of [31.7,34.2,36.7,38.6])box(m,"waitingJoint",-3.85,3.61,z,10.55,.09,.13);
  for(const x of [-6.75,-3.85,-.95])box(m,"waitingJoint",x,3.61,35,.10,.09,7.75);
  for(const x of [-6.65,-1.35]){
    const z=35.15;
    box(m,"waitingBrass",x,3.46,z,.044,.37,.044);
    box(m,"waitingBrass",x,3.26,z,.31,.079,.31);
    for(let i=0;i<8;i++){
      const a=i*Math.PI/4,b=a+Math.PI/4;
      const p=(theta,y,r)=>[x+r*Math.cos(theta),y,z+r*Math.sin(theta)];
      face(m,"waitingOpal",[p(a,3.24,.135),p(b,3.24,.135),p(b,3.12,.24),p(a,3.12,.24)]);
      face(m,"waitingOpal",[p(a,3.12,.24),p(b,3.12,.24),p(b,3.0,.132),p(a,3.0,.132)]);
      face(m,"waitingCream",[p(a,3.0,.132),p(b,3.0,.132),[x,2.98,z]]);
    }
  }
}

export function addStationWaitingRoom(city){
  const room=mesh("yerevan-station-waiting-room");
  stoneWall(room,"front-left",0,-1,[2.74,1.34,2.95]);
  stoneWall(room,"front-right",0,-1,[2.02,1.91,2.95]);
  stoneWall(room,"market-left",-1,0);
  stoneWall(room,"market-right",-1,0,[1.80,1.25,2.95]);
  stoneWall(room,"back",0,1);
  stoneWall(room,"track-wall",1,0,[5.66,1.25,2.95]);
  entrance(room,-3.20,31,0,-1,2.80,"ՀԱՐԹԱԿ","ՍՊԱՍԱՍՐԱՀ");
  entrance(room,-9.25,34.2,-1,0,2.50,"ՇՈՒԿԱ","ՍՊԱՍԱՍՐԱՀ");
  roomFloor(room);canopy(room);marketLaneSign(room);
  const furniture=buildWaitingRoomFurniture();
  return {...city,materials:{...city.materials,...finish,...waitingRoomMaterials},
    meshes:[...city.meshes,room,furniture],instances:[...city.instances,instance(room.id,0,0,0),instance(furniture.id,0,0,0)]};
}
