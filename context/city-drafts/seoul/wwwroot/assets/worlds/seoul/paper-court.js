import {box, face, strut} from "../../depot/geometry.js";

function finish(color, cell, metres, strength, roughness, specular) {
  return {color, surface:{kind:cell===3 ? "wet-tile" : "limestone", cell, metres, strength, roughness, specular}};
}

export const courtMaterials = {
  paleStone:finish("#c9b99a",0,1.7,.42,.88,.06), smokedStone:finish("#978978",0,1.7,.42,.88,.06),
  heartwood:finish("#814a33",1,1.4,.38,.72,.12), oldWood:finish("#493c34",1,1.4,.32,.83,.09),
  unbleached:finish("#e2c696",2,.68,.3,.94,.04), fibre:finish("#f8e4bc",2,.75,.28,.94,.04),
  sunlitBoards:finish("#c5a37d",1,1.15,.46,.74,.12),
  dyed:finish("#3d6068",2,.85,.36,.96,.03), paleDye:finish("#839b98",2,.85,.32,.95,.03),
  sage:{color:"#64775e"}, pine:{color:"#354d46"}, branch:{color:"#644e42"}
};

function approach(portico, roof) {
  // The stone apron and two wall-backed corbels leave the existing doorway clear.
  for (let course=0;course<4;course++) {
    const left=-5.57, right=-1.43, z=-6.63+course*.62;
    let x=left;
    while (x<right-.03) {
      const width=Math.min(x===left && course%2 ? .77 : 1.55, right-x);
      box(portico,course===3?"smokedStone":"paleStone",x+width/2,.022,z,width-.025,.025,.59);
      x+=width;
    }
  }
  for (const x of [-5.82,-1.18]) {
    box(portico,"heartwood",x,1.71,-4.28,.31,3.42,.19);
    box(portico,"granite",x,.23,-4.32,.42,.46,.24);
    strut(portico,"oldWood",[x,2.62,-4.29],[x,3.30,-5.57],.16,.22);
    box(portico,"bracket",x,3.27,-4.95,.36,.17,1.46);
  }
  roof(portico,-3.5,3.36,-4.88,6.25,2.12,.72);
  box(portico,"oldWood",-3.5,3.31,-5.77,5.75,.20,.19);
  // Three separately cut indigo door cloths leave a long clear view below the eave.
  for (const [i,x] of [-4.67,-3.5,-2.33].entries()) {
    const hem=2.65+.07*i;
    face(portico,"dyed",[[x-.54,3.25,-5.79],[x+.54,3.25,-5.79],[x+.51,hem,-5.87],[x+.07,hem+.035,-5.86],[x-.54,hem-.02,-5.89]]);
    strut(portico,"paleDye",[x-.49,hem+.09,-5.90],[x+.48,hem+.12,-5.90],.035);
  }
}

function paperScreens(hall) {
  // Sheets hang from two timber rails against the west wall. The east wall stays backlit.
  for (const [bay,z] of [-2.3,1.3,4.9].entries()) {
    for (const end of [-1,1]) {
      const postZ=z+end*1.39;
      box(hall,"oldWood",-7.68,1.48,postZ,.14,2.73,.14);
      strut(hall,"heartwood",[-7.71,2.3,postZ],[-7.45,2.89,postZ],.095);
    }
    box(hall,"heartwood",-7.48,2.83,z,.13,.13,2.99);
    for (let i=0;i<2;i++) {
      const a=z-1.22+i*1.27, b=a+1.13, bottom=.99+.15*((bay+i)%3);
      const mat=bay===0 ? "paleDye" : (i===0 ? "unbleached" : "fibre");
      face(hall,mat,[[-7.42,2.78,a],[-7.42,2.78,b],[-7.38,bottom+.05,b],[-7.43,bottom,(a+b)/2],[-7.39,bottom+.08,a]]);
      for (const end of [a+.15,b-.15]) box(hall,"bronze",-7.41,2.79,end,.08,.12,.065);
    }
  }
  // Inner face of the wall beside the court door: a drying screen and its bamboo battens.
  box(hall,"heartwood",-5.78,1.74,6.68,2.86,1.70,.12);
  box(hall,"unbleached",-5.78,1.74,6.60,2.62,1.48,.04);
  for (let i=0;i<10;i++) box(hall,"boards",-7.0+i*.27,1.74,6.56,.024,1.45,.035);
  for (const y of [1.16,2.31]) box(hall,"oldWood",-5.78,y,6.53,2.61,.06,.045);
  for (const z of [-2.8,.8,4.4]) {
    for (const x of [-7.55,.57]) {
      const sign=x<0 ? 1 : -1;
      strut(hall,"heartwood",[x,2.53,z],[x+sign*.91,3.44,z],.18,.17);
    }
    box(hall,"oldWood",-3.5,3.46,z,8.5,.16,.20);
  }
  for (const x of [-3.93,.16]) box(hall,"heartwood",x,1.57,6.69,.21,3.14,.25);
  box(hall,"oldWood",-1.89,3.13,6.68,4.34,.21,.31);
  // Raking light from the court lands on individual boards inside the exit reveal.
  for (let i=0;i<6;i++) {
    const x=-3.70+i*.62, front=4.35+i*.14;
    face(hall,"sunlitBoards",[[x,.047,front],[x,.047,6.82],[x+.595,.047,6.82],[x+.595,.047,front+.13]]);
  }
}

function gallery(court, roof, x, z, width, bays, floor) {
  const front=z-1.7, bayWidth=width/bays;
  box(court,"smokedStone",x,floor/2,z,width+.5,floor,4.4);
  box(court,"plaster",x,floor+1.35,z+.18,width,2.7,3.1);
  for(let i=0;i<bays;i++) {
    const center=x-width/2+(i+.5)*bayWidth;
    box(court,"oldWood",center,floor+1.28,front+.21,bayWidth-.22,2.32,.18);
    box(court,"hanji",center,floor+1.54,front+.09,bayWidth-.59,1.45,.08);
    for(const u of [-.29,0,.29]) box(court,"heartwood",center+u*bayWidth,floor+1.54,front+.02,.07,1.49,.10);
    box(court,"heartwood",center,floor+1.35,front+.02,bayWidth-.48,.075,.1);
  }
  for(let i=0;i<=bays;i++) {
    const at=x-width/2+i*bayWidth;
    box(court,"lacquer",at,floor+1.33,front-.54,.24,2.65,.24);
    box(court,"bracket",at,floor+2.65,front-.44,.58,.21,.77);
  }
  box(court,"oldWood",x,floor+2.73,front-.51,width+.44,.19,.30);
  roof(court,x,floor+2.87,z-.1,width+1.42,5.55,1.16);
}

function pineCrown(court,x,y,z,spread) {
  const ring=Array.from({length:10},(_,i)=>{
    const angle=i*Math.PI/5, r=spread*(.91+.1*Math.sin(3*angle+.6));
    return [x+r*Math.cos(angle),y+.14*Math.cos(3*angle),z+.65*r*Math.sin(angle)];
  });
  for(let i=0;i<ring.length;i++) {
    const next=ring[(i+1)%ring.length];
    face(court,"sage",[[x-.28,y+.65,z],next,ring[i]]);
    face(court,"pine",[[x+.2,y-.32,z],ring[i],next]);
  }
}

function courtEnd(court, roof) {
  // The stepped roofs belong to the next block, beyond the playable north boundary (z=27).
  box(court,"pavement",0,.003,31.73,40,.012,16.50);
  for(let i=0;i<14;i++) {
    const z=23.54+i*.98;
    box(court,"sandstone",0,.015,z,34,.009,.034);
    for(let j=-3;j<=3;j++) {
      box(court,"joint",j*4.85+(i%2)*1.93,.014,z+.48,.024,.007,.93);
    }
  }
  gallery(court,roof,-9.3,30.8,10.5,4,.55);
  // The playable Pine Court hanok occupies the eastern wing.
  gallery(court,roof,.65,37.4,8,3,3.05);
  for(const [x,w,z] of [[-16.9,4.6,29.4],[-3.61,.55,30.1],[2.25,3.15,30.1]]) {
    box(court,"smokedStone",x,.52,z,w,1.04,.57);
    box(court,"lime",x,1.31,z,w,.56,.45);
    box(court,"tile",x,1.65,z,w+.22,.18,.81);
  }
  // The stair climbs to the recessed middle gallery between the two lower wings.
  for(let i=0;i<13;i++) {
    const height=(i+1)*3.05/13, z=29.78+i*.45;
    box(court,"smokedStone",-1.37,height/2,z,3.67,height,.45);
    box(court,"paleStone",-1.37,height-.026,z-.035,3.73,.052,.46);
  }
  for(const x of [-3.30,.56]) {
    strut(court,"coping",[x,.28,29.52],[x,3.25,35.43],.20,.17);
  }
  for(const x of [-1.98,-.76]) {
    box(court,"heartwood",x,4.27,35.50,1.17,2.42,.19);
    box(court,"dyed",x,4.67,35.38,.93,1.32,.08);
    for(const u of [-.30,0,.30]) box(court,"boards",x+u,4.67,35.31,.038,1.28,.05);
    box(court,"bronze",x+Math.sign(-1.37-x)*.41,4.05,35.29,.085,.16,.07);
  }
  const root=[2.30,0,31.1], fork=[2.04,2.63,31.14], elbow=[3.02,4.28,31.33];
  strut(court,"branch",root,fork,.40,.36);
  strut(court,"branch",fork,elbow,.31,.27);
  for(const [from,to,r] of [[fork,[-.05,3.52,30.92],1.76],[elbow,[4.38,4.8,31.6],1.88],[elbow,[2.51,5.92,31.12],1.56]]) {
    strut(court,"branch",from,to,.18,.16);
    pineCrown(court,...to,r);
    const tip=[to[0]+r*.63,to[1]+.30,to[2]+r*.35];
    strut(court,"branch",to,tip,.095,.085);
    pineCrown(court,...tip,r*.59);
  }
}

export function buildPaperCourt(portico,hall,court,roof) {
  approach(portico,roof);
  paperScreens(hall);
  courtEnd(court,roof);
}
