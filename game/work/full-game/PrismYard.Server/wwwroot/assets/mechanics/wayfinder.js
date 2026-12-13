// Prism Yard / EXP-CHAR-UX05. Original Wayfinder geometry by UX/UI 05.
// Model space is in metres, ground Y=0, forward +Z, with the existing crew joint IDs.
import {box, face, mesh, strut} from "../depot/geometry.js";

const colors = {
  hood:"#596f58", fold:"#465d4b", mantle:"#8e9b75", hem:"#c2bf90", lining:"#37483e",
  coat:"#495b62", seam:"#6c8384", breeches:"#4e5866", gaiter:"#786b52", leather:"#66513e",
  sole:"#343432", boot:"#52473c", metal:"#c29c63", map:"#e3d4af", endpaper:"#9d845d",
  glass:"#81aaa5", hair:"#33262b", face:"#aa7158", skinLight:"#c18a70", lips:"#865852",
  eyes:"#302a2c", badgeBorder:"#24323b"
};

// Rows run from bottom to top: height, X radius, Z radius, Z offset, X offset.
function sections(part, material, rows, sides=12) {
  const rings = rows.map(([y,rx,rz,z=0,x=0])=>{
    const ring=[];
    for (let i=0;i<sides;i++) {
      const angle=(i+.5)*2*Math.PI/sides;
      ring.push(part.vertices.length);
      part.vertices.push([x+rx*Math.sin(angle),y,z+rz*Math.cos(angle)]);
    }
    return ring;
  });
  part.faces.push({material,indices:[...rings[0]].reverse()});
  for (let row=1;row<rings.length;row++) for (let i=0;i<sides;i++) {
    const j=(i+1)%sides;
    part.faces.push({material,indices:[rings[row-1][i],rings[row-1][j],rings[row][j],rings[row][i]]});
  }
  part.faces.push({material,indices:rings.at(-1)});
}

// The chart case and compass use true axial sections so their end profiles read side-on.
function cylinder(part, material, from, to, radius, sides=12) {
  const axis=to.map((v,i)=>v-from[i]);
  const magnitude=Math.hypot(...axis);
  const normal=axis.map(v=>v/magnitude);
  const across=Math.hypot(normal[0],normal[1]);
  const u=across ? [-normal[1]/across,normal[0]/across,0] : [1,0,0];
  const v=[normal[1]*u[2]-normal[2]*u[1],normal[2]*u[0]-normal[0]*u[2],normal[0]*u[1]-normal[1]*u[0]];
  const ring=p=>Array.from({length:sides},(_,i)=>{
    const a=2*Math.PI*i/sides;
    return p.map((value,j)=>value+radius*(Math.cos(a)*u[j]+Math.sin(a)*v[j]));
  });
  const bottom=ring(from),top=ring(to);
  face(part,material,[...bottom].reverse()); face(part,material,top);
  for (let i=0;i<sides;i++) {
    const j=(i+1)%sides;
    face(part,material,[bottom[i],bottom[j],top[j],top[i]]);
  }
}

function sewMantle(part, team) {
  // The map-reading side drapes past the elbow. The right side is cut high above the hand.
  const count=16;
  const neckline=[],shoulders=[],edge=[],binding=[];
  for (let i=0;i<count;i++) {
    const a=(i+.5)*2*Math.PI/count,side=Math.sin(a),front=Math.cos(a);
    neckline.push([side*.099,.494,front*.081]);
    shoulders.push([side*(side<0 ? .298 : .268),.400-.026*Math.abs(side),front*.165]);
    const y=.300+.115*side-.066*Math.max(0,-front);
    const x=side*(side<0 ? .335 : .252);
    const z=front*(front>0 ? .183 : .19);
    edge.push([x,y,z]); binding.push([x*.994,y+.022,z*.994]);
  }
  for (let i=0;i<count;i++) {
    const j=(i+1)%count;
    face(part,"mantle",[shoulders[i],shoulders[j],neckline[j],neckline[i]]);
    // Independent triangles define folded cloth across its uneven hem.
    const shade=i%4===0 ? "hood" : "mantle";
    face(part,shade,[binding[i],binding[j],shoulders[j]]);
    face(part,shade,[binding[i],shoulders[j],shoulders[i]]);
    face(part,"hem",[edge[i],edge[j],binding[j],binding[i]]);
  }
  const badge=(front,y)=>{
    if (!team) return;
    const outline=team==="cyan" ? [[0,1],[-1,0],[0,-1],[1,0]] : [[0,1],[-1,-.78],[1,-.78]];
    for(const [material,size,depth] of [["badgeBorder",.081,.204],["teamInk",.061,.207]]) {
      const corners=outline.map(([x,dy])=>[x*size,y+dy*size,depth*front]);
      face(part,material,front>0 ? corners : corners.reverse());
    }
  };
  badge(1,.365); badge(-1,.32);
  // The compass is a permanent part of this character's clasp, including the neutral preview.
  cylinder(part,"metal",[-.157,.414,.129],[-.157,.414,.150],.040);
  cylinder(part,"glass",[-.157,.414,.150],[-.157,.414,.153],.032);
  face(part,"map",[[-.181,.393,.155],[-.152,.421,.155],[-.14,.439,.155],[-.16,.419,.155]]);
}

function addMapCase(part) {
  // The case hangs from the left shoulder, clear of the team patch on the back.
  const start=[-.146,.067,-.158],end=[-.299,.603,-.193];
  const along=t=>start.map((v,i)=>v+(end[i]-v)*t);
  cylinder(part,"leather",start,end,.056);
  for(const t of [.04,.26,.79,.95]) cylinder(part,"metal",along(t),along(t+.028),.059);
  cylinder(part,"map",along(1),along(1.075),.046);
  cylinder(part,"endpaper",along(1.075),along(1.079),.031);
  cylinder(part,"map",along(1.079),along(1.084),.018);
  strut(part,"leather",[.149,.458,.103],[-.150,.112,.142],.043,.018);
  box(part,"metal",-.119,.148,.157,.042,.026,.013);
}

function makeHood(part) {
  sections(part,"face",[[-.012,.057,.060],[.054,.070,.071]]);
  sections(part,"face",[[.035,.053,.071,.018],[.067,.082,.085,.017],[.115,.096,.093,.011],
    [.167,.098,.092],[.222,.086,.081],[.243,.063,.063]],16);
  for(const sign of [-1,1]) {
    box(part,"hair",sign*.043,.158,.095,.043,.009,.010);
    box(part,"eyes",sign*.041,.142,.100,.029,.008,.008);
  }
  sections(part,"skinLight",[[.093,.015,.011,.105],[.104,.023,.018,.110],[.148,.010,.010,.096]],8);
  box(part,"lips",0,.077,.095,.044,.007,.009);
  // Five open rings: forwards through the face opening, then a rearward crown.
  const cut=.72, segments=12;
  const rows=[[-.014,.128,.118,-.018],[.100,.138,.133,-.013],[.194,.140,.131,-.010],
    [.256,.116,.124,-.025],[.298,.056,.094,-.066]];
  const rims=rows.map(([y,x,z,offset])=>Array.from({length:segments+1},(_,i)=>{
    const angle=cut+(2*Math.PI-2*cut)*i/segments;
    return [x*Math.sin(angle),y,offset+z*Math.cos(angle)];
  }));
  for(let row=1;row<rims.length;row++) for(let i=0;i<segments;i++) {
    face(part,i%5===0?"fold":"hood",[rims[row-1][i],rims[row-1][i+1],rims[row][i+1],rims[row][i]]);
  }
  face(part,"hood",rims.at(-1));
  for (const edge of [0,segments]) {
    for(let i=1;i<rims.length-1;i++) strut(part,"hem",rims[i-1][edge],rims[i][edge],.016,.013);
  }
  // The peak projects beyond the brow and the rolled scarf closes the bottom of the hood.
  const peak=[0,.222,.154];
  face(part,"hem",[rims[2][segments],peak,rims[2][0]]);
  face(part,"hood",[rims[2][segments],rims[3][segments],peak]);
  face(part,"hood",[peak,rims[3][0],rims[2][0]]);
  face(part,"mantle",[rims[3][segments],rims[3][0],peak]);
  face(part,"hood",[rims[3][0],rims[3][segments],rims[4][segments],rims[4][0]]);
  sections(part,"fold",[[-.024,.108,.091],[-.003,.124,.110],[.034,.110,.098],[.049,.099,.085]]);
}

function makeArm(add, side, team) {
  const suffix=side<0?"L":"R";
  const arm=add("upperArm"+suffix,"torso",[side*.226,.399,0]);
  sections(arm,"coat",[[-.268,.060,.061],[-.156,.071,.070],[-.034,.083,.083],[.036,.061,.066]]);
  sections(arm,team?"teamInk":"hem",[[-.155,.072,.074],[-.112,.075,.077]]);
  const lower=add("forearm"+suffix,"upperArm"+suffix,[0,-.265,0]);
  sections(lower,"seam",[[-.227,.044,.049],[-.156,.052,.056],[-.067,.062,.066],[.014,.061,.063]]);
  sections(lower,"leather",[[-.229,.046,.051],[-.167,.052,.059]]);
  const hand=add("hand"+suffix,"forearm"+suffix,[0,-.224,0]);
  sections(hand,"skinLight",[[-.094,.028,.038,.011],[-.065,.042,.049,.008],[-.027,.045,.048],[.009,.040,.044]]);
  sections(hand,"leather",[[-.049,.045,.049,.005],[-.010,.047,.05],[.013,.042,.046]]);
  sections(hand,"skinLight",[[-.068,.015,.017,.044,-side*.029],[-.032,.022,.022,.032,-side*.029]],8);
}

function makeLeg(add, side) {
  const suffix=side<0?"L":"R";
  const thigh=add("thigh"+suffix,"root",[side*.102,0,0]);
  sections(thigh,"breeches",[[-.453,.072,.082],[-.301,.079,.088],[-.110,.097,.109],[.030,.090,.101]]);
  const shin=add("shin"+suffix,"thigh"+suffix,[0,-.448,0]);
  sections(shin,"breeches",[[-.379,.061,.065],[-.168,.076,.08,-.006],[.016,.072,.079]]);
  sections(shin,"gaiter",[[-.400,.060,.068],[-.270,.067,.075],[-.145,.077,.086],[-.124,.075,.084]]);
  for(const y of [-.310,-.186]) box(shin,"leather",0,y,.076,.088,.018,.012);
  const foot=add("foot"+suffix,"shin"+suffix,[0,-.407,0]);
  sections(foot,"boot",[[-.088,.072,.141,.046],[-.060,.073,.143,.046],[-.027,.067,.116,.034],
    [.018,.061,.076],[.066,.059,.066]]);
  sections(foot,"sole",[[-.103,.071,.141,.046],[-.084,.074,.144,.046]]);
}

function makeWayfinder(team) {
  const palette=team ? {...colors,teamInk:team==="cyan"?"#55f1e5":"#ffb140"} : colors;
  const materials=Object.fromEntries(Object.entries(palette).map(([id,color])=>[id,{color}]));
  const parts=[];
  function add(id,parent,pivot) {
    const part=mesh("wayfinder-"+id);
    parts.push({id,parent,pivot,mesh:part});
    return part;
  }
  const hips=add("root",null,[0,.958,0]);
  sections(hips,"breeches",[[-.057,.148,.103],[.025,.169,.116],[.091,.154,.106]]);
  const torso=add("torso","root",[0,.045,0]);
  sections(torso,"coat",[[-.092,.185,.124],[.025,.174,.120],[.097,.167,.119],
    [.25,.207,.137],[.388,.222,.123],[.461,.132,.094]]);
  sections(torso,"leather",[[.046,.175,.124],[.077,.174,.126]]);
  box(torso,"leather",-.169,.044,.043,.064,.098,.076);
  sewMantle(torso,team); addMapCase(torso);
  makeHood(add("head","torso",[0,.493,0]));
  for(const side of [-1,1]) { makeArm(add,side,team); makeLeg(add,side); }
  return {modelId:"wayfinder",team,materials,parts};
}

const outfits=new Map([null,"cyan","amber"].map(team=>[team,makeWayfinder(team)]));
export function getWayfinderModel(team=null) {
  return outfits.get(team);
}
