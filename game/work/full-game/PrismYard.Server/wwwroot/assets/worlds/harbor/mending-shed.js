import {box,face,mesh,strut} from "../../depot/geometry.js";

const finishes={
  shedTar:"#42595a", shedHull:"#527678", shedBoard:"#679092", shedEdge:"#8faaa3",
  shedOchre:"#cc9d60", shedWood:"#ac8d6c", shedPine:"#beab8c", shedInk:"#435859",
  shedLime:"#ecdfbc", shedRed:"#c26e52", shedRoof:"#758b8b", shedSeam:"#92a39e"
};
export const mendingShedMaterials=Object.fromEntries(Object.entries(finishes).map(([id,color])=>[id,{color}]));

function shuttle(model,material,point) {
  // The forked tip and wound twine form the same little tool as the one on the display wall.
  const shape=points=>face(model,material,points.map(([u,v])=>point(u,v)));
  for(const side of [-1,1]) {
    shape([[side*.075,-.58],[side*.117,-.42],[side*.186,.39],[side*.104,.58],[side*.100,.32]]);
  }
  for(let j=0;j<4;j++) {
    const y=-.39+j*.138;
    shape([[-.132,y],[-.139,y+.068],[.140,y+.177],[.134,y+.110]]);
  }
  shape([[-.075,-.58],[0,-.68],[.075,-.58],[0,-.48]]);
}

const letters={
  N:["1001","1101","1001","1011","1001"],E:["111","100","110","100","111"],
  T:["111","010","010","010","010"],S:["011","100","010","001","110"]
};
function fascia(model,point) {
  let start=-.363;
  for (const ch of "NETS") {
    const pitch=.046;
    for (const [row,line] of letters[ch].entries()) for (const run of line.matchAll(/1+/g)){
      const l=start+run.index*pitch,r=l+run[0].length*pitch,t=(2.5-row)*pitch;
      face(model,"shedLime",[[l,t],[r,t],[r,t-pitch],[l,t-pitch]].map(([u,y])=>point(u,y)));
    }
    start+=(letters[ch][0].length+1)*pitch;
  }
}

function endWall(model,left,right,side) {
  // The two openings are the actual gap between the south/north wall pairs in the authoritative plan.
  const z=left.z, x0=left.x+left.w/2,x1=right.x-right.w/2,cx=(x0+x1)/2,width=x1-x0;
  const point=(x,y,out)=>[x,y,z+side*out];
  const part=(mat,x,y,d,w,h,t)=>box(model,mat,...point(x,y,d),w,h,t);
  for(const b of [left,right]) {
    part("shedTar",b.x,b.h/2,0,b.w,b.h,b.d-.026);
    const n=Math.ceil(b.w/.235);
    for(let i=0;i<n;i++){
      const x=b.x-b.w/2+(i+.5)*b.w/n;
      part(i%4===1?"shedBoard":"shedHull",x,1.40,b.d/2-.013,b.w/n-.009,2.785,.026);
      part(i%3?"shedPine":"shedWood",x,1.4,-b.d/2+.015,b.w/n-.009,2.78,.029);
    }
    for(const y of [.14,2.69])part("shedOchre",b.x,y,b.d/2+.004,b.w,.121,.021);
  }
  const lintel=2.40;
  part("shedPine",cx,(lintel+2.80)/2,0,width,2.80-lintel,.18);
  for(const x of [x0-.038,x1+.038]){
    part("shedWood",x,lintel/2,0,.076,lintel,.21);
    for(const plane of [-1,1])part("shedLime",x,1.33,.111*plane,.052,2.13,.014);
  }
  for(const plane of [-1,1]) {
    const v=plane*.107;
    part("shedTar",cx,2.596,v,width+.17,.349,.038);
    part("shedOchre",cx,2.744,v+plane*.021,width+.12,.016,.011);
    fascia(model,(u,y)=>point(cx-side*plane*u,2.586+y,plane*.132));
  }
  // Large shipyard stencil on the wide pier-facing panel, visible from the quarter deck.
  const sx=right.x;
  part("shedTar",sx,1.55,.101,1.36,1.43,.030);
  part("shedOchre",sx,1.55,.123,1.29,1.35,.017);
  part("shedHull",sx,1.55,.135,1.22,1.28,.014);
  const stamp=(u,v)=>point(sx-side*u,v+1.55,.145);
  shuttle(model,"shedLime",stamp);
  for(const u of [-.27,.27]) for(const h of [-.4,-.17,.06,.29]){
    face(model,"shedOchre",[[u-.033,h],[u,h+.065],[u+.033,h],[u,h-.065]].map(([a,b])=>stamp(a,b)));
  }
}

function longWalls(model,west,east) {
  const length=west.d,depth=west.w;
  // Continuous upper sash admits the pier light while the timber panelling protects the work surface.
  box(model,"shedTar",west.x,.92,west.z,depth-.025,1.84,length);
  const boards=Math.ceil(length/.265);
  for(let i=0;i<boards;i++) {
    const z=west.z-length/2+(i+.5)*length/boards;
    box(model,i%4===1?"shedBoard":"shedHull",west.x-depth/2+.011,.95,z,.024,1.90,length/boards-.009);
    box(model,i%4===2?"shedWood":"shedPine",west.x+depth/2-.011,.94,z,.024,1.88,length/boards-.011);
  }
  for(const h of [.10,1.91,2.72])box(model,"shedOchre",west.x,h,west.z,depth+.020,.105,length);
  const sashes=9, spacing=length/sashes;
  for(let i=0;i<sashes;i++) {
    const z=west.z-length/2+(i+.5)*spacing;
    box(model,i%3===1?"shedEdge":"glass",west.x,2.309,z,.024,.706,spacing-.043);
    box(model,"shedTar",west.x,2.302,z-spacing/2+.019,.142,.693,.038);
    box(model,"shedPine",west.x,2.32,z,.052,.029,spacing-.044);
  }
  // Lacquered panel backs hang inside the wider collider. Keep its entire upper inner recess clear.
  const edge=east.x+east.w/2, thickness=.048;
  box(model,"shedPine",edge-.007-thickness/2,east.h/2,east.z,thickness,east.h,east.d);
  for(let i=0;i<boards;i++){
    const z=east.z-east.d/2+(i+.5)*east.d/boards;
    box(model,i%4===2?"shedBoard":"shedHull",edge-.005,east.h/2,z,.010,east.h-.025,east.d/boards-.012);
  }
  box(model,"shedTar",east.x,.076,east.z,east.w,.152,east.d);
  box(model,"shedOchre",edge-.045,east.h-.093,east.z,.105,.143,east.d);
}

function roof(model,west,east) {
  const left=west.x-west.w/2-.18,right=east.x+east.w/2+.16,ridge=10.68;
  const south=-west.d/2-.205,north=west.d/2+.205,high=3.65;
  for(const [x,y] of [[left,west.h],[right,east.h]]){
    const eave=y+.025;
    const panels=17,pitch=(north-south)/panels;
    for(let i=0;i<panels;i++) {
      const a=south+i*pitch,b=a+pitch;
      const corners=[[x,eave,a],[x,eave,b],[ridge,high,b],[ridge,high,a]];
      face(model,i%5===3?"shedSeam":"shedRoof",x<ridge?corners:corners.slice().reverse());
      strut(model,"shedSeam",[x,eave+.022,a],[ridge,high+.022,a],.035);
    }
    face(model,"shedPine",[[x,eave-.063,south],[ridge,high-.063,south],[ridge,high-.063,north],[x,eave-.063,north]]);
    for(const z of [-3.58,-1.77,0,1.77,3.58]){
      strut(model,"shedWood",[x,eave-.112,z],[ridge,high-.112,z],.11);
    }
    for(const z of [-3.60,3.60]){
      const bottom=Math.min(west.h,east.h);
      const p=[[ridge,bottom,z],[ridge,high-.050,z],[x,eave-.060,z]];
      face(model,"shedHull",p);
      if (eave-.06>bottom+.04) face(model,"shedHull",[[x,bottom,z],[ridge,bottom,z],[x,eave-.060,z]]);
    }
  }
  strut(model,"shedTar",[ridge,high+.012,south],[ridge,high+.012,north],.10);
}

function quayMarks(model) {
  // The original quay planks continue through both ends. Paint sits just proud of their grain.
  for (const side of [-1,1]) for (const [x,z,s] of [[8.31,7.18,.44],[9.35,6.25,.34],[10,4.43,.33]]) {
    const angle=x<9.5?-.72*side:0,c=Math.cos(angle),sn=Math.sin(angle);
    const p=(u,v,h)=>[x+s*(u*c-v*sn),h,side*z+s*side*(u*sn+v*c)];
    const shape=(mat,points,h)=>face(model,mat,points.map(([u,v])=>p(u,v,h)));
    shape("shedInk",[[-.32,-.66],[-.21,-.88],[.21,-.88],[.32,-.66],[.32,.61],[.18,.84],[-.18,.84],[-.32,.61]],.002);
    shape("shedLime",[[-.23,-.63],[-.15,-.78],[.15,-.78],[.23,-.63],[.23,.57],[.13,.74],[-.13,.74],[-.23,.57]],.004);
    shape("shedRed",[[-.23,-.36],[.23,-.36],[.23,.18],[-.23,.18]],.006);
    shape("shedInk",[[-.09,.34],[0,.53],[.09,.34],[0,.26]],.007);
  }
}

export function buildMendingShed(plan) {
  const model=mesh("harbor-net-mending-shed");
  const byId=Object.fromEntries(plan.blocks.map(b=>[b.id,b]));
  for(const [side,label] of [[-1,"south"],[1,"north"]]) {
    endWall(model,byId["mending-"+label+"-left"],byId["mending-"+label+"-right"],side);
  }
  const west=byId["mending-west-wall"],east=byId["mending-display-wall"];
  longWalls(model,west,east);
  roof(model,west,east);
  quayMarks(model);
  return model;
}
