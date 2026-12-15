import layout from "../../maps/yerevan.json" with {type:"json"};
import letterforms from "./waiting-room-letterforms.json" with {type:"json"};
import {box, face, mesh, strut} from "../../depot/geometry.js";

const walnutFinish = {
  kind:"limestone", tileUrl:new URL("./house-walnut.jpg",import.meta.url).href,
  metres:1.45, strength:.45, roughness:.66, specular:.09
};
export const waitingRoomMaterials = {
  waitingOak: {color:"#aa673b",surface:walnutFinish}, waitingOakLight: {color:"#c58148",surface:walnutFinish},
  waitingOakDark: {color:"#78472e",surface:walnutFinish}, waitingIron: {color:"#364648"},
  waitingBrass: {color:"#ceac70"}, waitingEnamel: {color:"#285951"},
  waitingCard: {color:"#293536"}, waitingSeam: {color:"#152426"},
  waitingCream: {color:"#faebc5"}, waitingTime: {color:"#ffd589"},
  waitingAccent: {color:"#a34c3e"}, waitingPaper: {color:"#e9dcc4"},
  waitingPrint: {color:"#736959"}
};

function stationBench(m, block, facing, withPaper) {
  const {x,z,w,d,h} = block;
  const at = (u,y,v) => [x+u,y,z+facing*v];
  const timber = (material,u,y,v,width,height,depth) =>
    box(m,material,...at(u,y,v),width,height,depth);
  const iron = (u1,y1,v1,u2,y2,v2,width) =>
    strut(m,"waitingIron",at(u1,y1,v1),at(u2,y2,v2),width);

  // Cast brackets flare into feet. The back uprights rake out with the slats.
  for (const u of [-(w/2-.23),w/2-.23]) {
    for (const sign of [-1,1]) {
      timber("waitingIron",u,.064,sign*d*.31,.12,.07,.16);
      iron(u,.092,sign*d*.31,u,.43,sign*d*.22,.068);
    }
    timber("waitingIron",u,.433,0,.11,.084,d*.82);
    iron(u,.434,-.20,u,h-.035,-d*.40,.062);
    iron(u,.145,-.19,u,.39,.19,.043);
    iron(u,.462,.243,u,.662,.198,.045);
    timber("waitingOakDark",u,.682,.02,.097,.059,.44);
    iron(u,.653,-.178,u,.46,-.19,.043);
  }
  timber("waitingIron",0,.252,-.09,w-.46,.051,.055);
  for (let i=0;i<4;i++) {
    timber(i%2?"waitingOak":"waitingOakLight",0,.484,-.216+i*.137,w,.072,.123);
  }
  for (let i=0;i<3;i++) {
    const y=h-.256+i*.099,v=-d*.32-i*.029;
    timber(i===1?"waitingOakLight":"waitingOak",0,y,v,w,.084,.065);
    for (const u of [-(w/2-.23),w/2-.23]) {
      timber("waitingBrass",u,y,v+.035,.018,.018,.008);
    }
  }
  if (!withPaper) return;
  // A folded evening paper lies across two seat boards.
  const u=w*.23;
  timber("waitingPaper",u,.53,.04,.435,.017,.279);
  timber("waitingAccent",u,.542,-.039,.340,.005,.022);
  timber("waitingPrint",u-.118,.542,.019,.094,.005,.060);
  for (let i=0;i<4;i++) {
    timber("waitingPrint",u+.053,.542,.003+i*.027,.182,.005,.009);
  }
}

// Fixed enamel letterforms keep the Armenian signs readable without a device font.
export function paintWaitingRoomText(m,label,left,bottom,cell,ink,at) {
  let u=left;
  for (const char of label) {
    if (char===" ") { u+=cell*4; continue; }
    const rows=letterforms[char];
    for (const [i,row] of rows.entries()) {
      const y=bottom+(rows.length-1-i)*cell;
      for (const run of row.matchAll(/1+/g)) {
        const l=u+run.index*cell, r=l+run[0].length*cell;
        face(m,ink,[at(l,y),at(l,y+cell),at(r,y+cell),at(r,y)]);
      }
    }
    u+=(rows[0].length+2)*cell;
  }
}

function departureBoard(m) {
  const x=-4.30,z=38.731;
  const part = (mat,u,y,v,w,h,d) => box(m,mat,x+u,y,z-v,w,h,d);
  const surface = (mat,points,v) => face(m,mat,points.map(([u,y])=>[x+u,y,z-v]));
  const rect = (mat,l,b,r,t,v) => surface(mat,[[l,b],[l,t],[r,t],[r,b]],v);

  // The header and station names are fixed enamel type; the time uses individual flaps.
  const lettering = (label,left,bottom,cell,ink) =>
    paintWaitingRoomText(m,label,left,bottom,cell,ink,(u,y)=>[x+u,y,z-.118]);

  part("waitingOakDark",0,2.05,0,5.05,1.68,.16);
  part("waitingBrass",0,2.05,.081,4.98,1.60,.027);
  part("waitingEnamel",0,2.05,.095,4.92,1.54,.018);
  for (const u of [-2.396,2.396]) for (const y of [1.352,2.745]) {
    rect("waitingBrass",u-.018,y-.018,u+.018,y+.018,.110);
  }
  rect("waitingBrass",-1.38,1.363,-1.36,2.738,.110);
  lettering("ՄԵԿՆՈՒՄ",-1.18,2.438,.0227,"waitingCream");
  rect("waitingBrass",.84,2.546,2.314,2.563,.109);
  const rows=[
    {y:2.003,time:"08:15",name:"ՏՈՒՖԻ ՁՈՐ"},
    {y:1.510,time:"09:40",name:"ԾԻՐԱՆԻ ԲԱԿ"}
  ];
  for (const {y,time,name} of rows) {
    rect("waitingSeam",-1.215,y-.073,2.333,y+.323,.108);
    rect("waitingCard",-.044,y-.055,2.308,y+.305,.110);
    lettering(name,.066,y+.013,.0204,"waitingCream");
    let u=-1.17;
    for (const ch of time) {
      const width=ch===":"?.10:.238;
      rect("waitingCard",u,y-.055,u+width-.014,y+.305,.111);
      const letterWidth=letterforms[ch][0].length*.021;
      lettering(ch,u+(width-.014-letterWidth)/2,y+.012,.021,"waitingTime");
      u+=width;
    }
  }

  const dialX=-1.92,dialY=2.11;
  function disk(mat,r,v) {
    const points=[];
    for (let i=0;i<40;i++) {
      const angle=i*Math.PI/20;
      points.push([dialX+r*Math.sin(angle),dialY+r*Math.cos(angle)]);
    }
    surface(mat,points,v);
  }
  function hand(mat,angle,from,to,width,v) {
    const p=(r,n)=>[dialX+r*Math.sin(angle)+n*Math.cos(angle),dialY+r*Math.cos(angle)-n*Math.sin(angle)];
    surface(mat,[p(from,-width),p(to,-width*.65),p(to,width*.65),p(from,width)],v);
  }
  disk("waitingBrass",.433,.113);
  disk("waitingCream",.393,.119);
  for (let i=0;i<12;i++) hand("waitingCard",i*Math.PI/6,i%3===0?.301:.33,.370,i%3===0?.019:.012,.124);
  hand("waitingCard",(7+50/60)*Math.PI/6,-.051,.210,.022,.129);
  hand("waitingAccent",10*Math.PI/6,-.048,.310,.014,.133);
  disk("waitingBrass",.031,.138);
  for (const side of [-1,1]) {
    surface("waitingBrass",[[dialX+side*.04,1.525],[dialX+side*.29,1.575],
      [dialX+side*.205,1.500],[dialX+side*.04,1.480]],.112);
  }
}

export function buildWaitingRoomFurniture() {
  const m=mesh("yerevan-station-waiting-room-furniture");
  const find=id=>layout.blocks.find(block=>block.id===id);
  stationBench(m,find("waiting-room-platform-bench"),1,true);
  stationBench(m,find("waiting-room-far-bench"),-1,false);
  departureBoard(m);
  return m;
}
