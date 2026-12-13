import {box, face, instance, mesh, strut} from "../../depot/geometry.js";

// World units are metres. +X looks across the promenade towards Guanabara.
const colours = {
  coral:"#bc7059", chalk:"#eadbb9", shade:"#bcae94", teal:"#356568", shutter:"#467a75",
  blue:"#356787", enamel:"#e4ddbd", celadon:"#80a29b", grout:"#afaa91",
  clay:"#b86948", clayLight:"#cf9167", terracotta:"#a75c48", limestone:"#d2bd9c",
  oak:"#936a45", woodLight:"#bc916b", endgrain:"#76563e", iron:"#435759",
  dark:"#534d40", brass:"#bf9c63", flax:"#cfb88a", twine:"#9a8663",
  green:"#74804d", citrus:"#d7aa42", red:"#b6533e", cream:"#ebd6a6", deep:"#386171"
};
const materials = Object.fromEntries(Object.entries(colours).map(([name, color]) => ["net-house-"+name, {color}]));
for (const name of ["blue","celadon","enamel"]) {
  materials["net-house-"+name].surface = {kind:"wet-tile", metres:.55, cell:1, strength:.14};
}
const material = name => "net-house-"+name;

// Group detail around an item footprint so the furnishings can follow the
// collision map without scaling the people-sized handles, pans and net mesh.
function workshopAt(model, x, floor, z, rotation = 0) {
  const cos = Math.cos(rotation), sin = Math.sin(rotation);
  const point = ([u,v,w]) => [x + u*cos - w*sin, floor + v, z + u*sin + w*cos];
  return {
    panel(name, corners) { face(model, material(name), corners.map(point)); },
    rail(name, a, b, width, depth=width) { strut(model, material(name), point(a), point(b), width, depth); },
    cuboid(name, u,v,w, width,height,depth) {
      const centre = point([u,v,w]);
      box(model, material(name), ...centre, Math.abs(cos)*width+Math.abs(sin)*depth,
        height, Math.abs(cos)*depth+Math.abs(sin)*width);
    }
  };
}

function pottery(g, x, y, z, profile, sides=12) {
  for (let level=1; level<profile.length; level++) {
    const [bottom,r0] = profile[level-1], [top,r1,name] = profile[level];
    for (let i=0; i<sides; i++) {
      const a=i*2*Math.PI/sides, b=(i+1)*2*Math.PI/sides;
      g.panel(name, [[x+r0*Math.cos(a),y+bottom,z+r0*Math.sin(a)],
        [x+r1*Math.cos(a),y+top,z+r1*Math.sin(a)],
        [x+r1*Math.cos(b),y+top,z+r1*Math.sin(b)],
        [x+r0*Math.cos(b),y+bottom,z+r0*Math.sin(b)]]);
    }
  }
}

function seat(g, x, z, withBack) {
  const h=.43, w=.38;
  for(const sx of [-1,1]) for (const sz of [-1,1]) {
    g.rail("endgrain",[x+sx*.175,.025,z+sz*.177],[x+sx*.144,h,z+sz*.142],.043);
  }
  g.cuboid("woodLight",x,h,z,w,.052,w);
  for(const offset of [-.115,0,.115]) g.cuboid("oak",x+offset,h+.027,z,.009,.003,w-.02);
  if(withBack) {
    const side=Math.sign(z)||1;
    for(const sx of [-1,1]) g.rail("oak",[x+sx*.149,h,z+side*.16],
      [x+sx*.149,.85,z+side*.204],.039);
    g.cuboid("teal",x,.76,z+side*.193,.34,.105,.045);
  }
}

function kitchenTable(g) {
  for(const x of [-.53,.53]) for(const z of [-.28,.28])
    g.cuboid("teal",x,.37,z,.065,.72,.065);
  g.cuboid("shutter",0,.67,0,1.14,.14,.62);
  for(let i=0;i<4;i++) g.cuboid(i%2?"woodLight":"oak",0,.765,(i-1.5)*.183,1.32,.07,.179);
  seat(g,-.12,-.53,true); seat(g,.15,.55,true);
  pottery(g,.19,.8,0,[[0,.08],[.018,.10,"clay"],[.10,.18,"celadon"],[.115,.18,"enamel"],[.028,.039,"teal"]]);
  for(const [x,z,r] of [[.14,-.03,.053],[.23,-.025,.059],[.19,.04,.05]]) {
    pottery(g,x,.855,z,[[0,.01],[r*.65,r,"green"],[1.25*r,r*.83,"citrus"],[1.75*r,.012,"citrus"]],8);
  }
  g.cuboid("cream",-.36,.806,.09,.25,.013,.28);
  for(const off of [-.075,-.047]) g.cuboid("red",-.36,.814,.09+off,.25,.003,.012);
}

// Wall is on the local -Z side. The front of the counter faces the room.
function kitchenCounter(g) {
  g.cuboid("teal",0,.43,0,2.32,.81,.52);
  for (const x of [-.85,-.29,.29,.85]) {
    g.cuboid("shutter",x,.44,.274,.515,.65,.034);
    g.cuboid("brass",x+.16,.65,.309,.095,.024,.034);
  }
  g.cuboid("limestone",0,.862,0,2.42,.085,.61);
  g.cuboid("dark",-.52,.91,0,.67,.024,.42);
  for(const x of [-.87,-.17])g.cuboid("enamel",x,.93,0,.065,.066,.49);
  for(const z of [-.215,.215])g.cuboid("enamel",-.52,.93,z,.68,.066,.06);
  g.rail("brass",[-.52,.92,-.217],[-.52,1.18,-.217],.032);
  g.rail("brass",[-.52,1.18,-.217],[-.52,1.18,-.05],.032);
  g.rail("brass",[-.52,1.18,-.05],[-.52,1.12,-.05],.035);
  g.cuboid("iron",.65,.919,0,.68,.032,.49);
  pottery(g,.66,.938,0,[[0,.12],[.034,.153,"dark"],[.195,.145,"clay"],[.21,.153,"iron"],[.231,.04,"clayLight"],[.27,.02,"dark"]]);
  for(const s of [-1,1])g.cuboid("iron",.66+s*.16,1.09,0,.073,.033,.07);
  g.cuboid("grout",0,1.44,-.306,2.43,1.03,.041);
  for (let c=0;c<10;c++) for(let r=0;r<4;r++){
    const x=(c-4.5)*.239, y=1.075+r*.242, z=-.281;
    g.cuboid("enamel",x,y,z,.232,.234,.018);
    const motif=(dx,dy,s)=>g.panel("blue",[[x+dx,y+dy+s,z+.012],[x+dx-s,y+dy,z+.012],
      [x+dx,y+dy-s,z+.012],[x+dx+s,y+dy,z+.012]]);
    motif(0,0,.043);
    for(const dx of [-.08,.08])for(const dy of [-.08,.08])motif(dx,dy,.024);
  }
  g.cuboid("oak",.10,1.981,-.19,2.1,.058,.30);
  for(const [x,h,r] of [[-.68,.20,.088],[-.43,.15,.065],[.51,.25,.08],[.73,.18,.07]]) {
    pottery(g,x,2.011,-.16,[[0,r*.68],[.025,r,"clay"],[h*.65,r*1.05,"celadon"],
      [h*.86,r*.65,"celadon"],[h,r*.70,"enamel"]]);
  }
}

function netFrame(g) {
  for(const x of [-1.05,1.05]) {
    g.cuboid("oak",x,.97,0,.086,1.94,.09);
    g.cuboid("endgrain",x,.075,0,.14,.10,.63);
    g.rail("oak",[x,.11,.24],[x,.57,0],.049);
  }
  g.cuboid("woodLight",0,1.84,0,2.22,.085,.09);
  g.cuboid("endgrain",0,.41,0,2.12,.055,.072);
  const rowCount=9, count=15, dx=.133;
  function knot(column,row) {
    const x=(column-7)*dx+(row%2)*dx/2, t=(x+1)/2;
    return [x,1.76-row*.145-.12*Math.sin(t*Math.PI)*(1-row*.055),
      .065+.055*Math.sin(3.4*t+row*.30)];
  }
  for(let row=0;row<rowCount-1;row++)for(let col=0;col<count;col++){
    const start=knot(col,row);
    // A tapered gap at the lower right shows where the hand shuttle is working.
    if(row>=4&&col>=11-(row-4))continue;
    const next=[col,col+(row%2?1:-1)];
    for(const n of next)if(n>=0&&n<count)g.rail(col%4===0?"twine":"flax",start,knot(n,row+1),.014);
    if(row===0&&col%3===0){
      const [x,y,z]=start;g.rail("twine",[x,1.84,0],[x,y,z],.017);
      g.cuboid("clayLight",x,y+.035,z,.061,.036,.045);
    }
  }
  g.rail("cream",knot(9,5),[.68,.62,.16],.018);
  g.rail("woodLight",[.58,.61,.14],[.86,.64,.19],.037,.074);
  g.rail("twine",[.63,.628,.184],[.79,.646,.202],.034);
  seat(g,.19,.58,false);
}

function coil(g,x,y,z,r,turns=2) {
  const count=turns*14;
  for(let i=0;i<count;i++){
    const p=index=>{
      const a=index*Math.PI/7,radius=r*(.49+.51*index/count);
      return [x+radius*Math.cos(a),y+.016+.0018*index,z+radius*Math.sin(a)];
    };
    g.rail("flax",p(i),p(i+1),.027);
  }
}

// The shell is the one address at frontage index 8. Its adjoining workshop
// and ochre neighbour keep their existing facade geometry. The old cast
// shadow belongs on the promenade and stays in the parent scene.
function openCoralAddress(model) {
  if(model.id !== "rio-waterfront-frontage") return model;
  const faces = model.faces.filter(patch => {
    const points = patch.indices.map(i=>model.vertices[i]);
    const x = points.reduce((n,p)=>n+p[0],0)/points.length;
    const z = points.reduce((n,p)=>n+p[2],0)/points.length;
    return !(x>=-18.88 && x<=-9.75 && z>=18.79 && z<=24.81 &&
      points.some(p=>p[1]>.035));
  });
  return {...model,faces};
}

function roomShell(g) {
  const front=-10.95, back=-18.65, south=18.95, north=24.65, upper=2.75;
  function masonry(name,x1,x2,y1,y2,z1,z2) {
    g.cuboid(name,(x1+x2)/2,(y1+y2)/2,(z1+z2)/2,x2-x1,y2-y1,z2-z1);
  }
  // Two finishes share an actual opening: the visible jamb is wall thickness.
  function frontWall(z1,z2,y1,y2) {
    masonry("coral",front-.19,front,y1,y2,z1,z2);
    masonry("chalk",front-.212,front-.19,y1,y2,z1,z2);
  }
  frontWall(south,20.90,0,2.45);frontWall(22.70,north,0,2.45);
  frontWall(south,north,2.45,upper);
  frontWall(south,19.54,upper,5.85); frontWall(21.37,22.76,upper,5.85);
  frontWall(19.54,21.37,upper,3.57);frontWall(19.54,21.37,5.05,5.85);
  frontWall(24.40,north,upper,5.85);frontWall(22.76,24.40,5.07,5.85);
  for(const z of [south,north]){
    g.cuboid("coral",-14.80,3.15,z,7.70,6.30,.17);
    const inner=z===south?z+.10:z-.10;
    g.cuboid("chalk",-14.82,2.89,inner,7.36,5.78,.025);
    g.cuboid("teal",-14.80,.16,inner+(z===south?.018:-.018),7.5,.32,.026);
  }
  g.cuboid("shade",back,3.11,21.8,.19,6.22,5.65);
  g.cuboid("chalk",-14.8,6.26,21.8,7.94,.20,5.93);
  g.cuboid("clay",-14.80,6.39,21.8,7.78,.09,5.76);
  for(const x of [-17.89,-16.20,-14.55,-12.90,-11.42])g.cuboid("oak",x,6.12,21.8,.09,.15,5.5);
  // Recessed painted door leaves are folded against the flanks.
  for(const s of [-1,1]){
    const z=21.8+s*.938;
    g.cuboid("cream",front+.018,1.225,z,.205,2.45,.068);
    g.cuboid("teal",front-.50,1.13,z+s*.01,.66,2.26,.045);
    for(const y of [.55,1.55])g.cuboid("shutter",front-.51,y,z-s*.024,.47,.70,.025);
    g.cuboid("brass",front-.76,1.03,z-s*.056,.084,.036,.045);
  }
  g.cuboid("cream",front+.019,2.50,21.8,.22,.09,1.97);
  // Horizontal slabs leave headroom above the entire rising stair.
  for(const [x0,x1,z0,z1] of [[-18.57,-16.5,23.125,24.625],
    [-16.5,-14,20.875,24.625],[-14,-11,22.75,24.625],[-11,-10,22.75,24.625]]) {
    masonry("endgrain",x0,x1,upper-.15,upper-.008,z0,z1);
    const boardCount=Math.ceil((z1-z0)/.24);
    for(let i=0;i<boardCount;i++){
      const lo=z0+(z1-z0)*i/boardCount,hi=z0+(z1-z0)*(i+1)/boardCount;
      masonry(i%3?"oak":"woodLight",x0,x1,upper-.009,upper,lo+.003,hi-.003);
    }
  }
  // Broad floor flags carry a small border of green inset squares.
  for(let row=0;row<8;row++)for(let col=0;col<10;col++){
    const x=back+.38+col*.77,z=south+.355+row*.71;
    g.cuboid((row+col)%3?"limestone":"cream",x,.006,z,.762,.012,.704);
    if(col===1||row===0)g.panel("teal",[[x-.061,.015,z],[x,.015,z+.061],
      [x+.061,.015,z],[x,.015,z-.061]]);
  }
  const steps=13,rise=upper/steps,run=3.25/steps;
  for(let i=0;i<steps;i++){
    const z=19.875+(i+.5)*run,top=(i+1)*rise;
    g.cuboid("oak",-17.50,top-.065,z,1.91,.13,run+.008);
    g.cuboid("woodLight",-17.50,top-.018,z-run*.45,1.94,.036,.052);
    g.cuboid("endgrain",-17.50,top-rise*.53,z-run*.46,1.87,rise*.93,.041);
  }
  for(const x of [-18.32,-16.65]){
    g.rail("endgrain",[x,.035,19.88],[x,2.65,23.12],.095,.15);
    if(x < -18) {
      g.rail("oak",[x,.86,19.88],[x,3.61,23.12],.07);
      for(const f of [.08,.48,.89])g.rail("teal",[x,upper*f,19.875+3.25*f],
        [x,upper*f+.85,19.875+3.25*f],.046);
    }
  }
  function railEdge(x1,z1,x2,z2,level,thickness) {
    const count=Math.ceil(Math.hypot(x2-x1,z2-z1)/.32);
    for(let j=0;j<=count;j++){
      const f=j/count;
      g.cuboid("iron",x1+(x2-x1)*f,level+.47,z1+(z2-z1)*f,thickness,.92,thickness);
    }
    for(const h of [.21,.90])g.rail(h>.8?"teal":"iron",[x1,level+h,z1],[x2,level+h,z2],.050);
  }
  railEdge(-10.03,22.78,-10.03,24.59,upper,.034);
  railEdge(-10.98,22.78,-10.03,22.78,upper,.032);
  railEdge(-10.98,24.59,-10.03,24.59,upper,.032);
  railEdge(-13.96,22.77,-11.18,22.77,upper,.030);
  railEdge(-14.03,20.91,-14.03,22.74,upper,.030);
  g.cuboid("woodLight",front,3.58,20.456,.43,.094,2.01);
  for(const [z,side] of [[19.50,-1],[21.41,1]]){
    const outside=z+side*.265;
    g.cuboid("shutter",front+.055,4.29,outside,.107,1.47,.46);
    for(let i=0;i<8;i++)g.cuboid("teal",front+.122,3.71+i*.16,outside,.045,.075,.37);
  }
  for(const z of [22.74,24.42])g.cuboid("teal",front,3.92,z,.16,2.32,.057);
  g.cuboid("teal",front,5.08,23.58,.16,.078,1.76);
  // The same red/ivory canopy identifies the house in reverse from the balcony.
  const awningStart=19.71,awningEnd=23.18,panels=11;
  for(let i=0;i<panels;i++){
    const a=awningStart+i*(awningEnd-awningStart)/panels,b=a+(awningEnd-awningStart)/panels;
    const tone=i%2?"cream":"red",end=front+1.28;
    const sq=[[front,2.67,a],[front,2.67,b],[end,2.26,b],[end,2.26,a]];
    g.panel(tone,sq);g.panel(tone,[...sq].reverse());
    g.cuboid(tone,end,2.207,(a+b)/2,.032,.106,b-a);
  }
  for(const z of [19.78,23.10])g.rail("iron",[front,1.91,z],[front+1.19,2.27,z],.032);
}

export function withNetmakersHouse(base) {
  const model=mesh("rio-netmakers-house");
  roomShell(workshopAt(model,0,0,0));
  kitchenTable(workshopAt(model,-12.15,0,20.00));
  kitchenCounter(workshopAt(model,-15.11,0,21.60,-Math.PI/2));
  netFrame(workshopAt(model,-15.20,2.75,21.28));
  const loft=workshopAt(model,-15.20,2.75,21.28);
  coil(loft,-.61,.02,.36,.20);
  pottery(loft,.87,.015,.40,[[0,.12],[.11,.17,"clay"],[.31,.16,"clayLight"],[.35,.14,"flax"],[.30,.11,"dark"]]);
  return {...base,materials:{...base.materials,...materials},
    meshes:[...base.meshes.map(openCoralAddress),model],
    instances:[...base.instances,instance(model.id,0,0,0)]};
}
