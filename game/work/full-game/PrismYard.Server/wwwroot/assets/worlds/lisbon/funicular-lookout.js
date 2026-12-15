import {box, face, instance, mesh, strut} from "../../depot/geometry.js";

const lookout = mesh("lisbon-ascensor-shelter");
const green = "ascensorEnamel", copper = "ascensorCopper", cream = "ascensorIvory";
const amber = "ascensorOchre", wood = "ascensorWood", navy = "ascensorInk";
const xWest = -2.35, xEast = 2.35, zFront = -2.95, zBack = 2.95;

// Local origin is the level upper platform at the head of the inclined rails.
function timber(color, x,y,z, w,h,d) {
  box(lookout, color, x,y,z, w,h,d);
}
function bar(color, a,b,w,d=w) {
  strut(lookout,color,a,b,w,d);
}
function polygon(color, points) {
  face(lookout,color,points);
}
function pennant(x,z,side) {
  for(let i=0;i<3;i++){
    const a=i*Math.PI/6,b=(i+1)*Math.PI/6;
    const p=t=>[x+side*(.09+.67*(1-Math.cos(t))),2.39+.67*Math.sin(t),z];
    bar(green,p(a),p(b),.052);
  }
  bar(copper,[x+side*.13,2.66,z],[x+side*.35,3.09,z],.034);
}
for(const x of [xWest,xEast]) for(const z of [zFront,zBack]){
  timber("granite",x,.105,z,.34,.21,.34);
  timber(green,x,.31,z,.23,.30,.23);
  timber(green,x,1.77,z,.154,2.8,.154);
  for(const y of [.49,2.63,2.97])timber(copper,x,y,z,.204,.06,.204);
  timber(green,x,3.08,z,.32,.17,.32);
  pennant(x,z,x<0?1:-1);
}
// Twin pitches with a lined soffit; the faded copper ridge stands proud of the seams.
const eave = 3.19, ridge = 3.84, reach = 2.72, depth = 3.3;
for(const sign of [-1,1]){
  const edge=sign*reach;
  polygon("ascensorSoffit",[[edge,eave,-depth],[0,ridge,-depth],[0,ridge,depth],[edge,eave,depth]]);
  polygon(green,[[edge,eave+.065,depth],[0,ridge+.065,depth],[0,ridge+.065,-depth],[edge,eave+.065,-depth]]);
  for(let i=0;i<8;i++){
    const z=-depth+i*(depth*2/7);
    bar(copper,[edge,eave+.08,z],[0,ridge+.08,z],.035);
  }
  timber(green,edge,eave,0,.095,.16,depth*2+.09);
  bar(cream,[edge,eave-.028,-depth],[0,ridge-.028,-depth],.082);
  bar(green,[edge,eave,-depth],[0,ridge,-depth],.135);
  bar(green,[edge,eave,depth],[0,ridge,depth],.14);
}
bar(copper,[0,ridge+.10,-depth-.08],[0,ridge+.10,depth+.08],.11);
for(const z of [zFront,0,zBack]){
  timber("ascensorSoffit",0,3.06,z,4.83,.15,.14);
  for(const sign of [-1,1])bar(green,[sign*1.97,3.11,z],[0,3.70,z],.105);
}
for(const x of [xWest,xEast])timber(green,x,3.09,0,.14,.16,5.94);

const glyphs={
  A:["00 25 40","13 33"],B:["00 05 25 44 43 22 02","22 41 40 00"],
  C:["44 35 15 04 01 10 30 41"],D:["00 05 25 44 41 20 00"],
  E:["45 05 00 40","03 33"],I:["05 45","25 20","00 40"],
  J:["15 45","35 31 20 10 01"],N:["00 05 40 45"],O:["10 01 04 15 35 44 41 30 10"],
  P:["00 05 35 44 43 32 02"],R:["00 05 35 44 43 32 02","22 40"],
  S:["44 35 15 04 03 42 41 30 10 01"],T:["05 45","25 20"],
  X:["05 40","45 00"],0:["10 01 04 15 35 44 41 30 10"],1:["13 25 20","10 30"],
  2:["04 15 35 44 43 00 40"],4:["45 02 42","35 30"],
  5:["45 05 03 33 42 41 30 10 01"],8:["10 01 02 34 35 15 04 03 41 40 10"],
  ":":["23 24","21 22"]
};
// Each brush mark is a flat tapered quad on the painted panel, readable in both renderers.
function printLine(text,center,y,z,height,color,back=false){
  const cell=height/5,spacing=cell*5.7,start=center-(text.length*spacing-cell*1.7)/2;
  for(const [i,ch] of [...text].entries())for(const stroke of glyphs[ch]){
    const pts=stroke.split(" ").map(pair=>[start+i*spacing+Number(pair[0])*cell,y+Number(pair[1])*cell]);
    for(let n=1;n<pts.length;n++){
      const [a,b]=[pts[n-1],pts[n]],dx=b[0]-a[0],dy=b[1]-a[1];
      const size=cell*.30/Math.hypot(dx,dy),sx=-dy*size,sy=dx*size;
      const points=[[a[0]-sx,a[1]-sy,z],[a[0]+sx,a[1]+sy,z],[b[0]+sx,b[1]+sy,z],[b[0]-sx,b[1]-sy,z]];
      polygon(color,back?points.map(([x,y,z])=>[2*center-x,y,z]):points);
    }
  }
}
timber(copper,0,3.05,-3.04,3.47,.44,.15);
timber(green,0,3.05,-3.127,3.36,.35,.045);
printLine("ASCENSOR",0,2.948,-3.154,.208,cream);

timber(green,0,3.05,-2.86,3.36,.35,.042);
printLine("TEJO",0,2.961,-2.833,.18,cream,true);

// The clock hangs below the down-hill gable, clear of the square-side doorway.
const clockX=1.61,clockY=2.57,clockZ=-3.12;
function clockFace(side){
  const faceZ=d=>clockZ+side*d;
  function dial(color,r,d){
    const ring=[];
    for(let i=19;i>=0;i--){
      const a=i*Math.PI/10;
      ring.push([clockX+Math.cos(a)*r,clockY+Math.sin(a)*r,faceZ(d)]);
    }
    polygon(color,side<0?ring:ring.reverse());
  }
  dial(copper,.326,.039);
  dial(navy,.297,.047);
  dial(cream,.272,.053);
  for(let i=0;i<12;i++){
    const a=i*Math.PI/6;
    const mark=r=>[clockX+Math.sin(a)*r,clockY+Math.cos(a)*r,faceZ(.061)];
    bar(navy,mark(i%3===0?.195:.222),mark(.250),i%3===0?.021:.014);
  }
  bar(navy,[clockX,clockY,faceZ(.07)],[clockX+side*.107,clockY-.056,faceZ(.07)],.029);
  bar(navy,[clockX,clockY,faceZ(.073)],[clockX-side*.165,clockY+.094,faceZ(.073)],.019);
  dial(copper,.030,.08);
}
bar(copper,[clockX,2.77,clockZ],[clockX,3.04,clockZ],.061);
clockFace(-1);
clockFace(1);

// Porter's enamel departure board with a little ochre carriage on an incline.
const boardX=-.67,boardZ=2.86;
for(const x of [-2.08,.74]){
  timber(green,x,1.23,boardZ,.135,2.46,.15);
  timber(copper,x,.1,boardZ,.23,.2,.24);
}
timber(wood,boardX,1.64,boardZ,3.11,1.83,.145);
timber(copper,boardX,1.64,2.78,3.02,1.75,.045);
timber(cream,boardX,1.64,2.75,2.92,1.65,.036);
timber(navy,boardX,2.14,2.722,2.84,.53,.038);
printLine("PARTIDAS",-.54,2.045,2.698,.205,cream);
const carX=-1.84,carY=2.115,carZ=2.694;
const plaque=(color,points,offset=0)=>polygon(color,points.map(([x,y])=>[carX+x,carY+y,carZ-offset]));
plaque(amber,[[-.16,-.078],[-.16,.098],[.14,.098],[.14,-.025]]);
for(const x of [-.13,-.052,.026,.104]){
  plaque(navy,[[x,.015],[x,.075],[x+.042,.075],[x+.042,.020]],.003);
}
plaque(cream,[[-.18,.096],[-.14,.134],[.13,.134],[.17,.096]],.004);
plaque(cream,[[-.193,-.135],[-.193,-.111],[.185,-.045],[.185,-.069]],.002);
for(const [i,time] of ["8:10","8:25","8:40"].entries()){
  const y=1.60-i*.287;
  timber("ascensorRule",boardX,y-.078,2.724,2.70,.014,.01);
  printLine("BAIXA",-1.20,y,2.718,.143,navy);
  printLine(time,.14,y,2.718,.148,navy);
}
for(const x of [-2.04,.70])for(const y of [.876,2.40])timber(copper,x,y,2.692,.045,.045,.022);
// Thin wrought iron along the west edge leaves a clear view down the tracks.
for(const h of [.24,.90])bar(green,[xWest,h,zFront],[xWest,h,zBack],.057);
for(let n=1;n<12;n++)timber(green,xWest,.55,zFront+n*5.9/12,.037,.68,.037);
for(const z of [-1.64,.35]){
  timber(green,-2.10,.25,z,.060,.49,.075);
  timber(green,-1.66,.25,z,.065,.49,.075);
  bar(green,[-2.11,.26,z],[-1.64,.44,z],.078);
  bar(green,[-2.12,.42,z],[-2.24,.96,z],.065);
  bar(copper,[-2.16,.69,z],[-1.67,.69,z],.054);
  timber(green,-1.68,.55,z,.05,.24,.06);
}
for(const x of [-2.06,-1.91,-1.76,-1.61])timber(wood,x,.458,-.66,.128,.067,2.42);
for(const h of [.64,.82,.98])timber(wood,-2.1-(h-.64)*.23,h,-.66,.065,.126,2.42);

for(const x of [-.72,.72]) {
  timber("iron",x,.029,-3.36,.095,.012,2.40);
  timber("brass",x,.037,-3.36,.041,.003,2.40);
}
for(const side of [-1,1]){
  timber("basalt",side*1.50,.027,-.06,.14,.015,5.53);
  for(let i=0;i<19;i++)timber("paleStone",side*1.50,.038,-2.68+i*.291,.108,.008,.130);
}

export function funicularLookout(scene){
  const colors={ascensorEnamel:"#265749",ascensorCopper:"#b88749",ascensorIvory:"#f4e6bf",
    ascensorOchre:"#dca44b",ascensorWood:"#934e32",ascensorInk:"#254349",ascensorRule:"#a0b1a3",ascensorSoffit:"#b79a76"};
  const materials={...scene.materials};
  for(const [id,color] of Object.entries(colors))materials[id]={color};
  return {...scene,materials,
    meshes:[...scene.meshes,lookout],instances:[...scene.instances,instance(lookout.id,-18,3.6,21.55)],
    explorePlace:{name:"Miradouro do Ascensor",x:-18,z:15.45,yaw:0}
  };
}
