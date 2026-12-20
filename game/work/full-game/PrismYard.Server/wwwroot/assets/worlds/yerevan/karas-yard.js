import {northTerrace} from "./north-terrace.js";
import {birdRelay} from "./bird-relay.js";
import {firedWing} from "./fired-wing.js";
import {box, face, mesh, instance} from "../../depot/geometry.js";
import {karasYardBounds} from "./karas-yard-bounds.js";
import {karasMaterials,buildKarasVessels} from "./karas-vessels.js";
import {paintWaitingRoomText} from "./waiting-room-furniture.js";
import letterforms from "./waiting-room-letterforms.json" with {type:"json"};

const finishes={...karasMaterials,
  karasFlag:{color:"#c1ae91"}, karasSand:{color:"#c8b99e"}, karasBed:{color:"#978d7c"},
  karasSlip:{color:"#f6e2b7"}, karasBlue:{color:"#35555c"}, karasCoal:{color:"#554d48"}
};

function tile(m,material,left,right,near,far,y) {
  face(m,material,[[left,y,near],[left,y,far],[right,y,far],[right,y,near]]);
}

function pave(m,left,right,near,far,court) {
  tile(m,court?"karasBed":"districtShale",left,right,near,far,.023);
  const pitch=court?1.24:.96, step=court?.83:.69;
  const colors=court?["karasSand","karasFlag","districtStone"]:["districtStone","districtRibbon","districtStone"];
  for(let row=0,z=near;z<far-.02;row++,z+=step) {
    const high=Math.min(z+step,far);
    for(let col=0,x=left-pitch*.5*(row%2);x<right-.02;col++,x+=pitch) {
      const lo=Math.max(x,left)+.015,hi=Math.min(x+pitch,right)-.015;
      if(hi>lo)tile(m,colors[(row+col*2)%3],lo,hi,z+.014,high-.014,.029);
    }
  }
}

function jarMark(m,at,scale) {
  const profile=[[-.50,.13],[-.42,.16],[-.14,.29],[.07,.32],[.22,.25],[.32,.12],[.43,.12],[.43,.15],[.49,.15]];
  for(let i=1;i<profile.length;i++){
    const [lo,l]=profile[i-1],[hi,h]=profile[i];
    if(hi===lo)continue;
    face(m,"karasSlip",[at(-l*scale,lo*scale),at(-h*scale,hi*scale),at(h*scale,hi*scale),at(l*scale,lo*scale)]);
  }
}

function signedGate(m,door,shelf) {
  const [nx,nz]=door.normal;
  const at=(u,y,out)=>[door.x-nz*u+nx*out,y,door.z+nx*u+nz*out];
  const part=(mat,u,y,out,w,h,d)=>box(m,mat,...at(u,y,out),nx?d:w,h,nx?w:d);
  const radius=door.width/2, head=door.height, depth=shelf?.45:.47;
  for(const sign of [-1,1]){
    const u=sign*(radius+.087);
    // Seat the jamb on the wall face. The plinth and capital keep their relief.
    part("districtPale",u,head/2,0,.165,head,shelf?.422:.452);
    part("districtShale",u,.11,0,.173,.22,depth+.121);
    part("districtRusset",u,head-.133,0,.175,.174,depth+.127);
  }
  // The beams spring above the clear opening; the stone base and cornices finish at the two jambs.
  part("districtWood",0,head+.088,0,door.width+.46,.176,depth+.15);
  if(shelf) {
    const top=3.4;
    part("districtRose",0,(top+head+.176)/2,0,door.width,top-head-.176,.42);
  }
  const label="ԿԱՐԱՍ",units=[...label].reduce((length,ch)=>length+letterforms[ch][0].length+2,0)-2;
  for(const side of [-1,1]) {
    const y=head+(shelf?.292:.22),out=side*(depth/2+.102),cell=.028;
    part("districtBrass",0,y,out,1.92,.40,.040);
    part("karasBlue",0,y,out+side*.026,1.865,.352,.019);
    const front=out+side*.039;
    paintWaitingRoomText(m,label,-units*cell/2+.153,y-cell*5.5,cell,"karasSlip",
      (u,v)=>at(side*u,v,front));
    jarMark(m,(u,v)=>at(side*(-.75+u),y+v,front),.275);
  }
  // A stamped tile at eye height is also visible from a shallow angle along the shelf.
  const u=shelf?radius+.41:-radius-.39, y=1.67;
  for(const side of [-1,1]){
    const out=side*(depth/2+.025);
    part("districtPale",u,y,out,.69,.67,.051);
    part("karasBlue",u,y,out+side*.031,.642,.622,.014);
    const front=out+side*.041,letterCell=.55/units;
    jarMark(m,(a,b)=>at(u+side*a,y+.095+b,front),.334);
    paintWaitingRoomText(m,label,-.275,y-.246,letterCell,"karasSlip",
      (a,b)=>at(u+side*a,b,front));
  }
}

function yardShell(shelf,north,curb) {
  const m=mesh("yerevan-karas-yard");
  const {west,east,south,north:back}=karasYardBounds;
  pave(m,west,east,south,back,true);
  // A cooler line of paving runs out of the work floor, turns behind the workshop and returns at the north gate.
  const turnX=-42.60,turnZ=61.25,walkWidth=1.82,near=turnZ-walkWidth/2,far=turnZ+walkWidth/2;
  pave(m,turnX-walkWidth/2,turnX+walkWidth/2,back,near,false);
  pave(m,turnX-walkWidth/2,north.x+walkWidth/2,near,far,false);
  pave(m,north.x-walkWidth/2,north.x+walkWidth/2,north.z-.235,near,false);
  box(m,"karasCoal",curb.x,curb.h/2,curb.z,curb.w,curb.h,curb.d);
  const span=curb.d/7;
  for(let i=0;i<7;i++) {
    const z=curb.z-curb.d/2+(i+.5)*span;
    tile(m,i%3===1?"districtRose":"districtPale",curb.x-curb.w/2+.005,curb.x+curb.w/2-.005,
      z-span/2+.011,z+span/2-.011,curb.h+.002);
  }
  signedGate(m,shelf,true);
  signedGate(m,north,false);
  return m;
}

export function addKarasYard(scene,arena) {
  const block=id=>arena.blocks.find(b=>b.id===id),door=id=>arena.doors.find(d=>d.id===id);
  const unfinished=block("karas-unfinished-plinth"),fired=block("karas-fired-plinth"),curb=block("karas-back-curb");
  const shelf=door("karas-shelf-gate"),north=door("karas-north-gate");
  if(!arena.rooms.some(room=>room.id==="karas-jar-yard")||!unfinished||!fired||!curb||!shelf||!north)return scene;
  const shell=yardShell(shelf,north,curb),vessels=buildKarasVessels(unfinished,fired);
  const details=[northTerrace(arena.halfSize),birdRelay(),...firedWing(fired)];
  return {...scene,materials:{...scene.materials,...finishes},meshes:[...scene.meshes,shell,vessels,...details],
    instances:[...scene.instances,instance(shell.id,0,0,0),instance(vessels.id,0,0,0),...details.map(m=>instance(m.id,0,0,0))]};
}
