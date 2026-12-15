import {box, face, mesh, strut} from "../../depot/geometry.js";

const ceramic={kind:"wet-tile",metres:.85,strength:.14,roughness:.54,specular:.23};
export const iceHouseMaterials={
  coldRoomTile:{color:"#a5c3b9",surface:ceramic},coldRoomGrout:{color:"#ccd4c4"},
  coldRoomNavy:{color:"#264956"},coldRoomBlue:{color:"#42737f"},
  coldRoomIce:{color:"#cbe6da"},coldRoomLight:{color:"#f3e5c3"},
  coldRoomSea:{color:"#77b2b5"},coldRoomTerra:{color:"#b49277"},
  coldRoomSand:{color:"#c5aa90"},coldRoomStone:{color:"#ab9988"}
};

// Elevation coordinates run across the wall, up, and out towards the viewer.
function elevation(m,x,z,nx,nz) {
  const at=(u,y,out=0)=>[x-nz*u+nx*out,y,z+nx*u+nz*out];
  const panel=(mat,u,y,out,w,h,d)=>box(m,mat,...at(u,y,out),nx?d:w,h,nx?w:d);
  const paint=(mat,points,out)=>face(m,mat,points.map(([u,y])=>at(u,y,out)));
  return {at,panel,paint};
}

function dressedWall(m,b,nx,nz,window) {
  const {panel}=elevation(m,b.x,b.z,nx,nz);
  const width=nx?b.d:b.w, left=-width/2, right=width/2;
  function section(l,r,bottom,top) {
    const w=r-l,mid=(l+r)/2,y=(bottom+top)/2;
    panel("cobalt",mid,y,0,w,top-bottom,.28);
    panel("capeArt-whitewash",mid,y,-.141,w,top-bottom,.009);
    const dado=Math.min(1.33,top);
    if(bottom<dado) {
      panel("coldRoomTile",mid,(bottom+dado)/2,-.152,w,dado-bottom,.016);
      for(let j=0;j<4;j++) {
        const lo=Math.max(bottom,.335*j),hi=Math.min(dado,(j+1)*.335);
        if(hi<=lo)continue;
        panel("coldRoomGrout",mid,lo,-.164,w,.010,.009);
        for(let u=l+.32+(j%2)*.32;u<r-.012;u+=.64) {
          panel("coldRoomGrout",u,(lo+hi)/2,-.165,.009,hi-lo,.009);
        }
      }
      if(top>=1.33)panel("coldRoomBlue",mid,1.34,-.157,w,.061,.030);
    }
    if(bottom===0) {
      panel("capeArt-wetStone",mid,.19,.147,w,.38,.043);
      panel("coldRoomBlue",mid,.091,-.175,w,.17,.037);
    }
  }
  if(window) {
    const [w,bottom,top]=window;
    section(left,-w/2,0,b.h);section(w/2,right,0,b.h);
    section(-w/2,w/2,0,bottom);section(-w/2,w/2,top,b.h);
    for(const side of [-1,1])panel("capeArt-netGreen",side*w/2,(bottom+top)/2,0,.089,top-bottom,.31);
    for(const y of [bottom,top])panel("capeArt-netGreen",0,y,0,w+.12,.099,.33);
    panel("capeArt-whitewash",0,bottom-.055,.094,w+.20,.095,.41);
    for(const part of [-.25,0,.25])panel("capeArt-dustyIron",w*part,(bottom+top)/2,0,.033,top-bottom,.045);
    panel("capeArt-dustyIron",0,(bottom+top)/2,0,w,.036,.045);
  } else section(left,right,0,b.h);
}

// Each jamb and the door head sit outside the map's clear opening.
function portal(m,door,nx) {
  const {panel}=elevation(m,door.x,door.z,nx,0);
  const w=door.width, head=door.height;
  panel("cobalt",0,(4.30+head)/2,0,w,4.30-head,.28);
  panel("capeArt-whitewash",0,(4.30+head)/2,-.145,w,4.30-head,.018);
  for(const side of [-1,1]){
    const jamb=side*(w/2+.067);
    panel("capeArt-oak",jamb,head/2,0,.134,head,.35);
    panel("coldRoomLight",jamb,head/2,.19,.135,head,.068);
    panel("coldRoomNavy",jamb,head/2,-.18,.134,head,.052);
    panel("capeArt-roofEdge",jamb,.20,.227,.145,.40,.027);
    for(const y of [.16,.30,1.16,2.47])panel("capeArt-bolt",jamb,y,.25,.031,.031,.011);
  }
  panel("capeArt-oak",0,head+.10,0,w+.38,.20,.40);
  panel("coldRoomLight",0,head+.10,.198,w+.38,.20,.06);
  panel("coldRoomNavy",0,head+.06,-.18,w+.30,.12,.07);
  panel("capeArt-quayStone",0,.012,0,w,.026,.61);
  for(const v of [-.25,.25])panel("capeArt-copper",0,.028,v,w,.006,.042);
}

const letters={
  I:["111","010","010","010","111"], C:["111","100","100","100","111"],
  E:["111","100","110","100","111"], L:["100","100","100","100","111"],
  A:["010","101","111","101","101"], N:["1001","1101","1011","1001","1001"]
};
function word(f,word,cx,cy,cell,out) {
  const width=[...word].reduce((sum,c)=>sum+letters[c][0].length+1,-1)*cell;
  let u=cx-width/2;
  for(const c of word) {
    const glyph=letters[c];
    glyph.forEach((row,i)=>{
      for(const run of row.matchAll(/1+/g)) {
        const w=run[0].length*cell;
        f.panel("coldRoomLight",u+run.index*cell+w/2,cy+(2-i)*cell,out,w,cell,.009);
      }
    });
    u+=(glyph[0].length+1)*cell;
  }
}

function iceMark(f,cx,cy,size,out) {
  const poly=(mat,points)=>f.paint(mat,points.map(([x,y])=>[cx+x*size,cy+y*size]),out);
  poly("coldRoomLight",[[-.5,.20],[-.03,.44],[.49,.20],[.02,-.04]]);
  poly("coldRoomSea",[[-.5,.20],[.02,-.04],[.02,-.43],[-.48,-.18]]);
  poly("coldRoomIce",[[.02,-.04],[.49,.20],[.47,-.20],[.02,-.43]]);
  poly("coldRoomBlue",[[.20,-.006],[.25,.022],[.24,-.096],[.19,-.123]]);
}

function wayfinding(m) {
  // The quay runs parallel to the west facade. Both approaches see a face of the hanging board.
  box(m,"capeArt-rail",-20.09,3.55,11.98,.18,.38,.20);
  strut(m,"capeArt-rail",[-20.07,3.48,11.98],[-21.40,3.48,11.98],.063);
  strut(m,"capeArt-rail",[-20.08,3.77,11.98],[-20.98,3.48,11.98],.047);
  for(const x of [-20.49,-21.24])strut(m,"capeArt-copper",[x,3.47,11.98],[x,3.02,11.98],.036);
  box(m,"capeArt-copper",-20.86,2.56,11.98,1.27,.94,.115);
  for(const nz of [-1,1]) {
    const f=elevation(m,-20.86,11.98,0,nz);
    f.panel("coldRoomNavy",0,2.56,.063,1.205,.874,.029);
    iceMark(f,0,2.72,.48,.084);
    word(f,"ICE",0,2.35,.052,.088);
    for(const u of [-.53,.53])for(const y of [2.19,2.93])f.panel("capeArt-copper",u,y,.084,.035,.035,.012);
  }
  const inside=elevation(m,-14.295,17,-1,0);
  inside.panel("capeArt-copper",0,3.13,.037,1.74,.47,.062);
  inside.panel("coldRoomNavy",0,3.13,.073,1.66,.40,.023);
  word(inside,"LANE",-.14,3.13,.062,.095);
  // A forward arrow painted as a perspective chevron identifies the open lane beyond.
  inside.paint("coldRoomLight",[[.47,3.10],[.61,3.23],[.75,3.10],[.69,3.08],[.61,3.15],[.53,3.08]],.092);
}

function slidingDoor(m) {
  const f=elevation(m,-19.86,16.34,-1,0);
  // A parked insulated timber leaf with iron straps runs clear of the public threshold.
  f.panel("capeArt-roofEdge",0,1.37,.19,2.54,2.66,.13);
  for(let i=0;i<11;i++)f.panel(i%3?"coldRoomBlue":"capeArt-netGreen",-1.14+i*.228,1.37,.273,.219,2.54,.042);
  for(const y of [.43,2.32]) {
    f.panel("capeArt-dustyIron",0,y,.306,2.50,.087,.041);
    for(const u of [-1.13,-.58,.58,1.13])f.panel("capeArt-bolt",u,y,.336,.036,.036,.017);
  }
  f.panel("capeArt-roofEdge",1.21,2.95,.207,5.35,.085,.12);
  for(const u of [-.93,.93]) {
    f.panel("capeArt-rail",u,2.77,.303,.084,.34,.065);
    f.panel("capeArt-copper",u,2.92,.315,.14,.10,.079);
  }
  iceMark(f,-.28,1.61,.78,.306);
  word(f,"ICE",.43,1.60,.064,.309);
  for(const y of [1.03,1.34])f.panel("capeArt-copper",.99,y,.34,.08,.065,.14);
  f.panel("capeArt-copper",.99,1.185,.405,.062,.365,.056);
}

function roomFloor(m) {
  box(m,"capeArt-mortar",-17,.006,15,5.71,.042,7.69);
  const x0=-19.855, z0=11.155;
  for(let j=0;j<11;j++)for(let i=0;i<8;i++) {
    const mat=(j*7+i*3)%9===0?"coldRoomSand":(i+j)%4?"coldRoomTerra":"coldRoomStone";
    box(m,mat,x0+(i+.5)*.714,.030,z0+(j+.5)*.699,.696,.012,.681);
  }
  // Salt-washed terracotta tiles lead to a long grated meltwater channel.
  box(m,"capeArt-wetStone",-16.96,.043,14.12,4.50,.010,.22);
  for(let i=0;i<43;i++)box(m,"capeArt-bolt",-19.16+i*.104,.053,14.12,.028,.014,.19);
  for(const z of [14.019,14.221])box(m,"capeArt-roofEdge",-16.96,.050,z,4.50,.012,.018);
}

function ceiling(m) {
  box(m,"capeArt-whitewash",-17,4.255,15,5.72,.07,7.73);
  for(const z of [11.83,14.04,16.25,18.46]) {
    box(m,"capeArt-netGreen",-17,4.10,z,5.74,.215,.13);
    for(const x of [-19.69,-14.31]) {
      const end=x<-17?x+.36:x-.36;
      strut(m,"capeArt-netGreen",[x,3.67,z],[end,4.02,z],.080);
    }
  }
  for(const z of [13.22,16.93]) {
    const x=-17.15;
    strut(m,"capeArt-rail",[x,4.22,z],[x,3.77,z],.044);
    const ring=(r,y,i)=>[x+r*Math.cos(i*Math.PI/7),y,z+r*Math.sin(i*Math.PI/7)];
    for(let i=0;i<14;i++) {
      face(m,"coldRoomBlue",[ring(.095,3.78,i),ring(.095,3.78,i+1),ring(.31,3.61,i+1),ring(.31,3.61,i)]);
      face(m,"coldRoomLight",[ring(.31,3.61,i),ring(.31,3.61,i+1),ring(.12,3.57,i+1),ring(.12,3.57,i)]);
    }
    box(m,"coldRoomLight",x,3.57,z,.12,.075,.12);
  }
}

export function buildIceHouse(plan) {
  const m=mesh("cape-quay-ice-house");
  const sections=[["quay-south",-1,0],["quay-north",-1,0],["north",0,1,[3.30,2.18,3.47]],
    ["south",0,-1],["delivery-south",1,0],["delivery-north",1,0]];
  for(const [id,nx,nz,window] of sections) {
    dressedWall(m,plan.blocks.find(b=>b.id==="ice-house-"+id),nx,nz,window);
  }
  portal(m,plan.doors.find(d=>d.id==="ice-house-quay-door"),-1);
  portal(m,plan.doors.find(d=>d.id==="ice-house-delivery-door"),1);
  roomFloor(m);ceiling(m);slidingDoor(m);wayfinding(m);
  return m;
}
