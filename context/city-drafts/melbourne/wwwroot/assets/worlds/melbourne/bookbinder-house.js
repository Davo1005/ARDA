import {box, face, mesh, strut} from "../../depot/geometry.js";

const timber=(color)=>({color,surface:{kind:"limestone",cell:2,metres:1.45,strength:.16,roughness:.65,specular:.12}});
export const houseFinishes={
  oak:timber("#b37c4d"),darkOak:timber("#72513b"),lightOak:timber("#d3ac78"),
  linen:{color:"#eddfbf",surface:{kind:"limestone",metres:.58,strength:.14}},
  cream:{color:"#e8cda2",surface:{kind:"limestone",metres:1.45,strength:.24}},
  fern:{color:"#54776a",surface:{kind:"wet-tile",metres:.52,strength:.23}},
  redCloth:{color:"#ae5950"},blueCloth:{color:"#50738a"},ochreCloth:{color:"#bc9354"},
  leaf:{color:"#49775a"},paper:{color:"#f0dab1"},iron:{color:"#364750"}
};

function table(m,x,z,w,d,h){
  box(m,"oak",x,h-.065,z,w,.13,d);
  for(const dx of [-1,1])for(const dz of [-1,1])
    box(m,"darkOak",x+dx*(w/2-.12),(h-.13)/2,z+dz*(d/2-.12),.13,h-.13,.13);
}

function vessel(m,color,x,y,z,r,profile){
  const sides=12;
  for(let ring=1;ring<profile.length;ring++)for(let i=0;i<sides;i++){
    const point=(j,k)=>[x+r*profile[k][1]*Math.cos(j*2*Math.PI/sides),y+profile[k][0],
      z+r*profile[k][1]*Math.sin(j*2*Math.PI/sides)];
    face(m,color,[point(i,ring-1),point(i+1,ring-1),point(i+1,ring),point(i,ring)]);
  }
}

function kitchen(m){
  table(m,-21.75,20.15,1.7,.91,.83);
  box(m,"linen",-21.56,.84,20.15,.43,.015,.94);
  vessel(m,"blueTile",-21.50,.85,20.14,.20,[[0,.52],[.08,.86],[.22,.91],[.28,.50],[.36,.46]]);
  for(const side of [-1,1]){
    const z=20.15+side*.64;
    table(m,-21.78,z,.49,.41,.46);
    box(m,"darkOak",-21.78,.74,z+side*.19,.47,.12,.07);
    for(const dx of [-.19,.19])box(m,"oak",-21.78+dx,.69,z+side*.19,.06,.49,.06);
    vessel(m,"paper",-21.75+side*.44,.83,20.15,.17,[[0,.72],[.035,1],[.048,1]]);
  }
  box(m,"fern",-19.05,.43,18.95,2.6,.86,.68);
  box(m,"sandstone",-19.05,.92,18.95,2.64,.14,.72);
  for(const x of [-20.01,-19.42,-18.84]){
    box(m,"green",x,.49,19.305,.50,.57,.05);
    box(m,"copper",x,.65,19.345,.17,.045,.045);
  }
  box(m,"iron",-18.20,.99,18.96,.67,.07,.58);
  vessel(m,"copper",-18.22,1.02,18.98,.21,[[0,.8],[.22,1],[.24,1.06]]);
  strut(m,"ink",[-18.03,1.21,18.98],[-17.77,1.27,18.98],.045);
  box(m,"oak",-19.15,1.84,18.62,2.53,.09,.37);
  for(const [i,c] of ["fern","paper","pollen","copper"].entries()){
    vessel(m,c,-20.12+i*.38,1.885,18.66,.125,[[0,.70],[.05,.96],[.23,.88],[.28,.55]]);
  }
}

function bindery(m){
  table(m,-19.4,26.1,3.2,1.05,.89);
  // Screw press: paired uprights, a lifting platen, threaded spindle and sliding handle.
  const x=-19.35,z=26.0;
  box(m,"darkOak",x,.97,z,1.40,.15,.78);
  for(const side of [-1,1])box(m,"oak",x+side*.56,1.44,z,.14,.96,.63);
  box(m,"darkOak",x,1.94,z,1.47,.19,.65);
  box(m,"lightOak",x,1.28,z,1.08,.13,.66);
  for(let i=0;i<5;i++)box(m,i%2?"linen":"redCloth",x,1.06+i*.035,z,.76,.028,.5);
  box(m,"iron",x,1.74,z,.09,.80,.09);
  for(let i=0;i<6;i++)strut(m,"copper",[x-.056,1.41+i*.074,z-.054],[x+.056,1.46+i*.074,z-.054],.023);
  strut(m,"copper",[x-.38,2.09,z],[x+.38,2.09,z],.058);
  // An open sewn signature lies on the near edge beside the press.
  for(const side of [-1,1]){
    face(m,"paper",[[x+.99,.987,z-.49],[x+1.0+side*.23,.951,z-.49],
      [x+1.0+side*.23,.951,z-.13],[x+.99,.987,z-.13]]);
  }
  for(const offset of [.04,.12,.20,.28])box(m,"redCloth",x+.99,.998,z-.48+offset,.045,.024,.025);
  // Books rest on individual shelves, bound in cloth with a brass title rule.
  for(let row=0;row<3;row++){
    const y=.31+row*.56;
    box(m,"oak",-16.92,y,24.25,.64,.09,3.17);
    for(let j=0;j<13;j++){
      const cz=22.86+j*.22,ht=.30+((row*7+j)%4)*.045;
      const cloth=["redCloth","fern","blueCloth","ochreCloth"][(j+row)%4];
      box(m,cloth,-16.98,y+ht/2+.049,cz,.45,ht,.146);
      box(m,"gold",-17.21,y+ht*.69,cz,.014,.024,.125);
    }
  }
  for(const cz of [22.68,25.82])box(m,"darkOak",-16.92,1.0,cz,.66,2.0,.095);
  // Hanging sheets on clips catch the window light above the press.
  strut(m,"green",[-22.1,2.91,26.6],[-17.8,2.91,26.6],.035);
  for(let i=0;i<7;i++){
    const cx=-21.82+i*.55,calico=i%2?"linen":"paper";
    box(m,calico,cx,2.56,26.62,.42,.67,.025);
    box(m,"copper",cx,2.89,26.60,.045,.11,.041);
    for(let j=0;j<3;j++)box(m,"ochreCloth",cx,2.66-j*.088,26.601,.22-j*.025,.014,.012);
  }
}

function rails(m,a,b){
  const [x,y,z]=a,[xx,yy,zz]=b;
  const spans=Math.ceil(Math.hypot(xx-x,zz-z)/.65);
  strut(m,"darkOak",[x,y+.95,z],[xx,yy+.95,zz],.105);
  strut(m,"patina",[x,y+.36,z],[xx,yy+.36,zz],.055);
  for(let i=0;i<=spans;i++){
    const f=i/spans;
    box(m,"green",x+(xx-x)*f,y+(yy-y)*f+.46,z+(zz-z)*f,.056,.92,.056);
  }
}

function stairsAndBalcony(m){
  const rise=2.75,steps=18,length=6.5;
  for(let i=0;i<steps;i++){
    const top=rise*(i+.5)/steps,z=25-(i+.5)*length/steps;
    box(m,"oak",-24.35,top/2,z,2.29,top,length/steps);
    box(m,"lightOak",-24.35,top+.005,z+length/steps/2-.03,2.29,.011,.065);
  }
  rails(m,[-23.2,0,25],[-23.2,rise,18.5]);
  box(m,"darkOak",-20,rise-.12,17.25,11,.24,2.5);
  for(let i=0;i<10;i++)box(m,"oak",-20,rise-.018,16.125+i*.25,11,.036,.237);
  rails(m,[-23.2,rise,18.5],[-14.5,rise,18.5]);
  rails(m,[-14.5,rise,18.5],[-14.5,rise,16]);
  rails(m,[-14.5,rise,16],[-16.5,rise,16]);
  for(const z of [16.14,18.36])strut(m,"patina",[-16.5,1.65,z],[-14.72,2.57,z],.13);
}

export function bookbinderHouse(layout){
  const m=mesh("melbourne-bookbinders-house");
  for(const wall of layout.blocks.filter(b=>b.id.startsWith("binder-") && ["wall","partition"].includes(b.kind))){
    const {id,x,z,w,d,h}=wall;
    box(m,id==="binder-south"||id==="binder-east"?"brick":"cream",x,h/2,z,w,h,d);
    box(m,"fern",x,.25,z,w+.028,.5,d+.028);
    box(m,"lightOak",x,1.11,z,w+.034,.067,d+.034);
    box(m,"darkOak",x,h-.07,z,w+.10,.14,d+.10);
  }
  // The two jambs are the ends of the real walls: no decorative panel crosses either doorway.
  box(m,"oak",-16.5,3.57,20.2,.31,1.84,2.22);
  box(m,"darkOak",-16.46,2.65,20.2,.42,.13,2.25);
  for(const z of [19.1,21.3])box(m,"lightOak",-16.47,1.35,z,.40,2.70,.10);
  box(m,"lightOak",-19.15,3.03,21.9,2.72,.86,.20);
  box(m,"darkOak",-19.15,2.64,21.9,2.8,.11,.25);
  // A lean-to awning and book-shaped brass blade identify the house from the lane.
  face(m,"patina",[[-16.5,3.31,18.91],[-16.5,3.31,21.47],[-15.63,3.08,21.47],[-15.63,3.08,18.91]]);
  for(const z of [19.04,21.33])strut(m,"ink",[-16.51,2.72,z],[-15.71,3.07,z],.074);
  strut(m,"green",[-16.50,2.98,21.52],[-15.64,2.98,21.52],.064);
  box(m,"darkOak",-15.91,2.65,21.52,.47,.49,.10);
  for(const s of [-1,1]){
    face(m,"gold",[[-15.91,2.47,21.46],[-15.91+s*.18,2.52,21.46],
      [-15.91+s*.18,2.81,21.46],[-15.91,2.76,21.46]]);
  }
  // Above the workshop a short clerestory lights the binding frame. The
  // covered upper stair has its own tall roof; the gallery projects past it.
  box(m,"cream",-21,4.57,23.0,9.25,.15,8.45);
  box(m,"patina",-21,4.67,23.0,9.45,.09,8.58);
  box(m,"cream",-21,5.64,17.33,9.2,.15,2.76);
  for(const z of [22.7,24.05,25.4]){
    box(m,"lightOak",-16.322,2.74,z,.08,1.4,1.05);
    box(m,"skyPane",-16.273,2.74,z,.04,1.23,.90);
    box(m,"green",-16.242,2.74,z,.045,1.23,.047);
    box(m,"green",-16.241,2.78,z,.045,.05,.90);
  }
  box(m,"oak",-21,.006,21.5,8.7,.012,10.7);
  for(let j=0;j<22;j++)box(m,"darkOak",-21,.015,16.28+j*.49,8.7,.008,.013);
  kitchen(m);
  bindery(m);
  stairsAndBalcony(m);
  return m;
}
