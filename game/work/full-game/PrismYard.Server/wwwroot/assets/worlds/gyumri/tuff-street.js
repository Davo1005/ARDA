import {box,face,strut} from "../../depot/geometry.js";

const shadow="recess", trim="tuffTrim", iron="wrought";

function windowBay(model,x,z,side,base,color,arched) {
  const w=.88, h=1.04, glassZ=z+side*.064;
  box(model,shadow,x,base+h*.5,z+side*.025,w+.28,h+.20,.085);
  box(model,"oldGlass",x,base+h*.5,glassZ,w,h,.045);
  for(const dx of [-.51,.51]) box(model,color,x+dx,base+h*.50,z+side*.09,.13,h+.16,.16);
  box(model,"windowPaint",x,base+h*.54,glassZ+side*.045,.056,h,.044);
  box(model,"windowPaint",x,base+h*.66,glassZ+side*.047,w,.055,.05);
  box(model,trim,x,base-.07,z+side*.085,1.27,.15,.24);
  if(!arched) {
    box(model,color,x,base+h+.13,z+side*.08,1.22,.18,.20);
    return;
  }
  const y=base+h, at=(a,r,depth)=>[x+r*Math.cos(a),y+r*.72*Math.sin(a),z+side*depth];
  for(let j=0;j<7;j++) {
    const a=j*Math.PI/7,b=(j+1)*Math.PI/7;
    const wedge=[at(a,.45,.085),at(a,.61,.085),at(b,.61,.085),at(b,.45,.085)];
    face(model,j===3 ? trim : color, side>0 ? wedge : wedge.reverse());
    const glass=[[x,y,z+side*.065],at(a,.447,.065),at(b,.447,.065)];
    face(model,"oldGlass",side>0 ? glass : glass.reverse());
  }
}

function ironBalcony(model,x,z,side,y,width) {
  const front=z+side*.74, wall=z+side*.08;
  box(model,"walnut",x,y,z+side*.39,width,.12,.78);
  for (const dx of [-width*.35,width*.35]) {
    strut(model,iron,[x+dx,y-.51,wall],[x+dx,y-.05,front],.072);
  }
  for (const height of [.12,.62]) box(model,iron,x,y+height,front,width,.05,.05);
  for(let i=0;i<=10;i++) {
    const dx=-width*.49+i*width*.098;
    strut(model,iron,[x+dx,y+.09,front],[x+dx,y+.64,front],.037);
    if(i%2) {
      const center=x+dx,mid=y+.35;
      for(let j=0;j<8;j++) {
        const p=a=>[center+.095*Math.cos(a),mid+.15*Math.sin(a),front+side*.02];
        strut(model,"ironGlow",p(j*Math.PI/4),p((j+1)*Math.PI/4),.028);
      }
    }
  }
  for(const dx of [-width/2,width/2]) strut(model,iron,[x+dx,y+.62,wall],[x+dx,y+.62,front],.05);
}

function veranda(model,x,z,side,y,width,paint) {
  const out=z+side*.89;
  box(model,"walnut",x,y,z+side*.47,width,.19,1.02);
  box(model,paint,x,y+.96,out,width,.13,.11);
  for(let i=0;i<4;i++) {
    const xx=x+(i/3-.5)*(width-.18);
    box(model,paint,xx,y+.57,out,.105,1.02,.11);
    strut(model,paint,[xx,y+.68,out],[xx+(i===3?-.28:.28),y+.94,out],.07);
  }
  for(let i=1;i<17;i++) {
    const xx=x+(i/18-.50)*width;
    box(model,paint,xx,y+.29,out,.077,.45,.08);
  }
  box(model,paint,x,y+.48,out,width,.10,.14);
  box(model,"roofTin",x,y+1.13,z+side*.48,width+.20,.14,1.17);
}

function shopDoor(model,x,z,side) {
  box(model,shadow,x,.99,z+side*.045,1.22,1.98,.12);
  box(model,"walnut",x,.92,z+side*.113,.99,1.85,.051);
  for(const dx of [-.23,.23]) for(const h of [.48,1.28]) {
    box(model,"walnutLight",x+dx,h,z+side*.147,.34,.54,.03);
    box(model,"walnut",x+dx,h,z+side*.165,.27,.45,.03);
  }
  box(model,"brass",x+.35,1.0,z+side*.19,.047,.16,.04);
  box(model,trim,x,2.04,z+side*.097,1.32,.16,.20);
}

function roof(model,b) {
  const {x,z,w,d,h}=b, y=h+.15, e=.23;
  const l=x-w/2-e,r=x+w/2+e,n=z-d/2-e,f=z+d/2+e;
  const ends=Math.min(1.25,w*.15),rise=Math.min(1.12,d*.16);
  const ridgeL=[l+ends,y+rise,z], ridgeR=[r-ends,y+rise,z];
  face(model,"roofTin",[[l,y,n],ridgeL,ridgeR,[r,y,n]]);
  face(model,"roofSlate",[[r,y,f],ridgeR,ridgeL,[l,y,f]]);
  face(model,"roofDark",[[l,y,f],ridgeL,[l,y,n]]);
  face(model,"roofTin",[[r,y,n],ridgeR,[r,y,f]]);
  strut(model,"roofRim",ridgeL,ridgeR,.083);
}

export function tuffHouse(model,b) {
  const {x,z,w,d,h,finish,id}=b;
  box(model,finish,x,h/2,z,w,h,d);
  box(model,"basaltFoot",x,.31,z,w+.07,.62,d+.07);
  box(model,"stoneBand",x,.66,z,w+.09,.087,d+.09);
  for(const [top,height,amount,color] of [[h-.34,.12,.13,trim],[h-.15,.18,.24,finish],[h+.04,.16,.36,"stoneBand"]]) {
    box(model,color,x,top,z,w+amount,height,d+amount);
  }
  roof(model,b);
  const side=z < -11 ? 1 : -1, facade=z+side*d/2;
  const bays=Math.max(1,Math.floor((w-.58)/1.98));
  const color=finish==="coalTuff"?"carvedCharcoal":"pinkEdge";
  for(let i=0;i<bays;i++) {
    const xx=x+((i+.5)/bays-.5)*(w-.44);
    if(i===Math.floor(bays/2)) shopDoor(model,xx,facade,side);
    else windowBay(model,xx,facade,side,.91,color,true);
    if(h>4.95) windowBay(model,xx,facade,side,h-2.16,color,i%2===0);
  }
  if((id==="blue-balcony"||id==="garden-veranda"||id==="theatre-row") && bays>2) {
    veranda(model,x,facade,side,h-2.48,Math.min(4.9,w-.82),id==="garden-veranda"?"ochreWood":"bluePaint");
  } else if(w>6 && h>4.95) ironBalcony(model,x,facade,side,h-2.42,Math.min(3.34,w-.75));
  // The short end faces have inset windows at the corners where traffic turns.
  for (const end of [-1,1]) {
    const xx=x+end*(w/2+.061);
    for(const dz of [-.75,.75]) {
      box(model,"carvedCharcoal",xx,2.1,z+dz,.13,1.36,.94);
      box(model,"oldGlass",xx+end*.08,2.1,z+dz,.044,1.13,.69);
      box(model,trim,xx+end*.05,1.42,z+dz,.20,.13,1.03);
    }
  }
}

// The face looking into the passage shares its east-west axis with the two workshops.
function workshopDirections(model, pier) {
  const wall = pier.z - pier.d / 2;
  const centerY = 1.57;
  const enamel = wall - .093;
  box(model,"wrought",pier.x,centerY,wall-.037,2.68,.83,.074);
  box(model,"brass",pier.x,centerY,wall-.078,2.61,.76,.028);
  box(model,"potInk",pier.x,centerY,enamel,2.54,.69,.017);

  function paint(material, points, layer=0) {
    face(model,material,points.map(([u,v])=>[pier.x+u,centerY+v,enamel-.012-layer*.003]));
  }
  function stripe(material,x0,y0,x1,y1,layer=0) {
    paint(material,[[x0,y0],[x0,y1],[x1,y1],[x1,y0]],layer);
  }
  function disk(material,x,y,radius,layer) {
    const rim=[];
    for(let i=0;i<24;i++) {
      const angle=-2*Math.PI*i/24;
      rim.push([x+radius*Math.cos(angle),y+radius*Math.sin(angle)]);
    }
    paint(material,rim,layer);
  }

  for(const direction of [-1,1]) {
    const head=direction*1.16, shoulder=direction*.99;
    stripe("tuffTrim",Math.min(direction*.81,shoulder),-.032,Math.max(direction*.81,shoulder),.032);
    paint("tuffTrim",[[head,0],[shoulder,-direction*.102],[shoulder,direction*.102]]);
    for(const dy of [-.27,.27]) disk("brass",direction*1.205,dy,.021,0);
  }
  stripe("brass",-.011,-.235,.011,.235);
  // A riveted copper frying pan marks the western workshop.
  paint("potCopper",[[-.37,.245],[-.33,.208],[-.52,.025],[-.56,.06]]);
  disk("tuffTrim",-.578,-.036,.172,1);
  disk("potCopper",-.578,-.036,.15,2);
  disk("potRed",-.578,-.036,.105,3);
  disk("tuffTrim",-.397,.182,.013,2);
  // The blue-glazed jar has a foot, a wide shoulder and a short neck.
  const profile=[[-.20,.087],[-.16,.108],[-.045,.161],[.050,.174],[.113,.143],[.173,.076],[.215,.076]];
  for(let i=1;i<profile.length;i++) {
    const [low,foot]=profile[i-1], [high,lip]=profile[i], x=.55;
    paint("windowPaint",[[x-foot,low],[x-lip,high],[x+lip,high],[x+foot,low]]);
  }
  stripe("tuffTrim",.45,.20,.65,.235,1);
  stripe("tuffTrim",.405,.02,.695,.043,1);
}

export function carriageArch(model,plan) {
  const door=plan.doors.find(d=>d.id==="carriage-arch");
  const r=door.width/2, cx=door.x, cz=door.z, spring=2.10, top=4.98, half=1.95;
  const along=(x,angle,radius)=>[x,spring+.70*radius*Math.sin(angle),cz+radius*Math.cos(angle)];
  for (const b of plan.blocks.filter(b=>b.kind==="arch-pier")) {
    box(model,b.finish,b.x,b.h/2,b.z,b.w,b.h,b.d);
    box(model,"tuffTrim",b.x,1.85,b.z,b.w+.13,.17,b.d+.06);
    box(model,"basaltFoot",b.x,.24,b.z,b.w+.16,.48,b.d+.08);
    if(b.id==="arch-north-pier") workshopDirections(model,b);
  }
  for(let i=0;i<15;i++) {
    const a=i*Math.PI/15,b=(i+1)*Math.PI/15, gap=.008;
    for(const side of [-1,1]){
      const x=cx+side*half, p=along(x,a,r), q=along(x,b,r);
      const wall=[p,q,[x,top,q[2]],[x,top,p[2]]];
      face(model,"coalTuff",side>0?wall:wall.reverse());
      const outer=i===7?r+.43:r+.31;
      const ring=[along(x+side*.14,a+gap,r),along(x+side*.14,a+gap,outer),along(x+side*.14,b-gap,outer),along(x+side*.14,b-gap,r)];
      face(model,i===7?"tuffTrim":i%2?"pinkEdge":"carvedRose",side>0?ring.reverse():ring);
    }
    const soffit=[along(cx-half,a,r),along(cx-half,b,r),along(cx+half,b,r),along(cx+half,a,r)];
    face(model,i%2?"underArch":"archMortar",soffit);
  }
  box(model,"carvedCharcoal",cx,top-.15,cz,4.08,.22,3.56);
  box(model,"tuffTrim",cx,top+.04,cz,4.25,.16,3.76);
  // A carved rosette is set into each face above the central keystone.
  for(const s of [-1,1]) {
    const x=cx+s*2.06;
    box(model,"carvedCharcoal",x,4.28,cz,.18,.68,1.05);
    for(let i=0;i<8;i++) {
      const a=i*Math.PI/4;
      const p=(angle,rad)=>[x+s*.11,4.28+rad*Math.sin(angle),cz+rad*Math.cos(angle)];
      const petal=[p(a,.043),p(a+.30,.16),p(a,.286),p(a-.30,.16)];
      face(model,"tuffTrim",s>0?petal:petal.reverse());
    }
  }
}
