import {hangFrieze} from "./quillfire.js";
import {markedKiln,stampRack} from "./rekindle.js";
import {box,face,mesh,strut} from "../../depot/geometry.js";

// Everything in this file is on the far side of the town boundary. Keep
// these meshes separate from the paving used for player contact and steps.
const steel="flSteel",snow="flFrost",coal="coalTuff",stone="carvedCharcoal",rose="roseTuff",slip="claySlip",
  blue="clayCeladon",gold="clayGold",lead="clayLead",wood="walnut",trim="walnutLight",
  iron="wrought",dark="recess",copper="clayWire",glass="oldGlass",lit="lampPane",ice="clayFuse";

function place(m,x,z,angle){
  const c=Math.cos(angle),s=Math.sin(angle);
  m.vertices=m.vertices.map(([u,y,v])=>[x+u*c+v*s,y,z+v*c-u*s]);
  return m;
}

function front(m,mat,x,b,z,w,h){
  const l=x-w/2,r=x+w/2;
  face(m,mat,[[l,b,z],[r,b,z],[r,b+h,z],[l,b+h,z]]);
}

// A low flared foot, thick belly, neck, contrasting lip and hollow mouth.
// Join each ring to the previous one before laying gold along the curved wall.
const ringDirections=Array.from({length:12},(_,j)=>{
  const a=j*Math.PI/6;
  return [Math.sin(a),Math.cos(a)];
});

function vessel(m,x,y,z,scale,glaze,tilt){
  const profile=[[0,.146],[.06,.162,lead],[.24,.263,glaze],[.38,.282,glaze],
    [.419,.277,slip],[.555,.208,glaze],[.625,.115,glaze],[.69,.113,lead],
    [.705,.151,glaze],[.746,.15,slip],[.747,.117,slip],[.672,.103,lead]];
  const point=(i,s,c,raise=0)=>{
    const [v,r]=profile[i];
    return [x+scale*(r+raise)*s,y+scale*v,z+scale*(r+raise)*c];
  };
  const rings=profile.map((_,i)=>ringDirections.map(([s,c])=>m.vertices.push(point(i,s,c))-1));
  for(let i=1;i<rings.length;i++){
    const row=rings[i],below=rings[i-1];
    for(let j=0;j<12;j++){
      const k=(j+1)%12;
      m.faces.push({material:profile[i][2],indices:[below[j],below[k],row[k],row[j]]});
    }
  }
  m.faces.push({material:dark,indices:rings.at(-1)});
  const seam=[-.22,-.13,.24,-.06,.02,-.28,.14,.02].map(a=>a*tilt);
  for(let i=1;i<seam.length;i++){
    const at=(row,d)=>{
      const a=seam[row]+d;
      return point(row,Math.sin(a),Math.cos(a),.007);
    };
    face(m,gold,[at(i-1,-.077),at(i-1,.077),at(i,.077),at(i,-.077)]);
  }
}

function dryingHouse(){
  const m=mesh("coalclay-rack");
  box(m,coal,0,.124,0,4.43,.31,1.2);
  box(m,dark,0,1.25,-.46,4.16,2.07,.12);
  for(let j=-8;j<=8;j++)front(m,j%3?wood:trim,j*.24,.27,-.39,.218,1.97);
  for(const y of [.36,1.32,2.16]){
    box(m,wood,0,y,.015,4.21,.126,1.02);
    front(m,trim,0,y+.018,.528,4.21,.038);
    for(const x of [-1.52,-.46,.65,1.41])front(m,snow,x,y+.048,.532,.41,.019);
  }
  for(const x of [-2,-.037,2]){
    box(m,trim,x,1.29,.552,.142,2.04,.138);
    for(const y of [.38,1.34,2.16]){
      box(m,iron,x,y,.56,.166,.131,.154);
      front(m,"brass",x,y-.019,.64,.038,.038);
    }
  }
  for(const side of [-1,1]){
    strut(m,wood,[2*side,1.8,.56],[1.53*side,2.17,.56],.09);
    // Shed roof slopes down toward the back alley.
    const a=2.38*side;
    face(m,"roofSlate",[[a,2.13,-.77],[a,2.42,.78],[a,2.52,.78],[a,2.24,-.77]]);
  }
  box(m,"roofDark",0,2.38,.746,4.78,.18,.089);
  face(m,snow,[[-2.41,2.24,-.8],[-2.41,2.53,.82],[2.41,2.53,.82],[2.41,2.24,-.8]]);
  box(m,snow,0,2.50,.79,4.84,.084,.13);
  for(const x of [-2.12,-2.04,-1.65,.41,.47,1.96]){
    face(m,snow,[[x,2.48,.832],[x+.021,2.25+.06*Math.cos(12*x),.833],[x+.048,2.48,.832]]);
  }
  // The two empty straw pads are the size of the van's rescued pair.
  for(const x of [-.94,.82]){
    for(const h of [.435,.469])box(m,"ochreWood",x,h,0,.49,.033,.43);
    front(m,wood,x,.446,.218,.37,.014);
    for(const dx of [-.174,.174])front(m,slip,x+dx,.418,.221,.035,.064);
  }
  for(const [x,h,size,mat] of [[-1.59,.423,.91,blue],[-.41,.423,.74,slip],
    [.365,.423,.68,"carvedRose"],[1.45,.423,1.03,blue],[-1.31,1.383,.9,"carvedRose"],
    [-.58,1.383,1.02,blue],[.52,1.383,.94,slip],[1.22,1.383,.78,blue]]){
    vessel(m,x,h,.098,size,mat,Math.sign(x));
  }
  face(m,"basaltFoot",[[-2.68,-.019,-.8],[-1.73,-.019,1.1],[2.61,-.019,1.1],[2.3,-.019,-.8]]);
  stampRack(m);
  return place(m,-30.21,-23.052,.882);
}

// Power feeder. Five insulators lead towards the charger. Three burnt
// copper ends hang clear of their sockets on the dark side of the cutout.
function substation(){
  const m=mesh("coalclay-feeder");
  box(m,stone,0,.27,-.15,6.64,.62,2.57);
  box(m,"wineTuff",0,1.7,-.42,6.15,2.45,1.8);
  box(m,"roofDark",0,2.97,-.44,6.79,.21,2.71);
  box(m,snow,0,3.102,-.44,6.83,.098,2.77);
  box(m,iron,0,2.55,.64,6.49,.12,.36);
  for(const x of [-2.96,.02,2.96])box(m,steel,x,1.62,.635,.105,2.13,.24);
  front(m,dark,1.52,.625,.50,2.68,1.79);
  for(let i=0;i<5;i++){
    const x=.51+i*.50;
    box(m,lead,x,1.51,.674,.362,1.53,.306);
    front(m,ice,x,.878,.838,.104,1.25);
    for(const y of [.786,2.209])box(m,"verdigris",x,y,.68,.405,.096,.35);
    box(m,copper,x,2.37,.66,.072,.25,.1);
    for(const y of [3.22,3.37,3.52])box(m,"windowPaint",x,y,0,.25,.109,.31);
    box(m,iron,x,3.372,0,.095,.54,.095);
  }
  for(const x of [-2.34,-1.48,-.62]){
    front(m,iron,x,.66,.495,.76,1.72);
    front(m,"clayShutter",x,.749,.504,.63,1.5);
    for(const y of [.92,1.083,1.246])front(m,steel,x,y,.51,.43,.059);
    box(m,iron,x,1.48,.56,.29,.22,.15);
    front(m,copper,x,1.446,.645,.177,.073);
    strut(m,copper,[x,2.54,.74],[x-.116,2.048,.74],.067);
    strut(m,copper,[x-.116,2.048,.74],[x+.096,1.839,.757],.067);
    front(m,slip,x+.09,1.825,.797,.085,.067);
  }
  for(const side of [-1,1]){
    const x=side*2.77;
    box(m,iron,x,3.71,-.19,.103,1.44,.114);
    box(m,iron,x,4.06,-.18,.9,.08,.16);
    for(const dx of [-.3,.3])box(m,"verdigris",x+dx,4.23,-.19,.113,.29,.135);
    strut(m,iron,[x,4.35,-.19],[x*2.42,3.8,-.6],.033);
    strut(m,iron,[x*2.42,3.8,-.6],[x*3.56,5.48,-.97],.033);
    box(m,wood,x*3.56,2.754,-.97,.164,5.56,.164);
    box(m,iron,x*3.56,5.16,-.97,.84,.13,.2);
    box(m,snow,x*3.56,5.54,-.97,.218,.088,.219);
  }
  face(m,"basaltFoot",[[-4,.002,-1.4],[-3.06,.002,1.68],[3.77,.002,1.68],[3.4,.002,-1.4]]);
  return place(m,-33.5,-8.91,Math.PI/2);
}

function rowHouse(x,z,yaw,w,h,material){
  const m=mesh("coalclay-row-"+x+"-"+z),r=w/2;
  box(m,material,0,h/2-.03,-2,w,h+.06,4);
  box(m,coal,0,.28,.025,w,.63,.15);
  box(m,wood,0,h,.025,w+.32,.205,.37);
  for(const side of [-1,1]){
    const edge=r*side;
    face(m,material,[[edge,h,0],[edge,h+1.18,-2],[edge,h,-4]]);
    box(m,"tuffTrim",edge*.965,h*.49,.06,.18,h-.18,.17);
  }
  for(const [end,y0,y1] of [[.33,h+.134,h+1.29],[-4.29,h+.134,h+1.29]]){
    const a=r+.21;
    const ridge=[[-a,y0,end],[a,y0,end],[a,y1,-2],[-a,y1,-2]];
    face(m,snow,end>0?ridge:ridge.reverse());
  }
  box(m,snow,0,h+.097,.275,w+.47,.095,.15);
  const stack=w*.243;
  box(m,coal,stack,h+1,-1.63,.59,1.91,.65);
  box(m,stone,stack,h+1.88,-1.63,.78,.195,.81);
  box(m,snow,stack,h+2.02,-1.63,.8,.092,.84);
  const count=Math.floor(w/1.82);
  for(let i=0;i<count;i++){
    const u=w*((i+.5)/count-.5);
    for(let y=h-2.29;y>.65;y-=2.58){
      front(m,stone,u,y-.09,.034,1.22,1.83);
      front(m,iron,u,y,.049,1,1.61);
      front(m,(i+Math.round(h+y))%4?glass:lit,u,y+.07,.057,.85,1.43);
      front(m,wood,u,y+.04,.064,.06,1.5);
      front(m,wood,u,y+.96,.067,.91,.064);
      box(m,snow,u,y-.032,.12,1.29,.083,.22);
    }
  }
  return place(m,x,z,yaw);
}

function wall(id,x,z,angle,w){
  const m=mesh("coalclay-fence-"+id);
  box(m,stone,0,.097,0,w,.28,.23);
  for(const h of [.311,.593])box(m,wood,0,h,0,w,.133,.101);
  box(m,snow,0,.674,0,w,.048,.117);
  const n=Math.ceil(w/2.26);
  for(let i=0;i<=n;i++){
    // Widen the bay opposite the rack. Keep the rails continuous between
    // posts so the empty pads are visible without suggesting a way through.
    const u=(i/n-.5)*(w-.15)-(id==="west" && i===14 ? .65 : 0);
    box(m,iron,u,.454,.064,.117,.899,.139);
    box(m,"clayWire",u,.742,.065,.125,.111,.151);
    box(m,snow,u,.919,.067,.175,.061,.187);
  }
  return place(m,x,z,angle);
}

export function dryingYard(limit){
  const m=mesh("coalclay-setts");
  function street(mat,x0,z0,x1,z1,y){
    face(m,mat,[[x0,y,z0],[x0,y,z1],[x1,y,z1],[x1,y,z0]]);
  }
  street("cobbles",-53,-53,-limit,53,-.032);
  street("cobbles",-limit,-53,limit,-limit,-.032);
  street("roadSetts",-51,-10.11,-limit,-6.2,-.018);
  for(const z of [-10.24,-6.08])street("curb",-51,z-.12,-limit,z+.12,-.007);
  // Scuffed patches catch under the eaves and behind the rail.
  for(const [x,z,w,d] of [[-27.28,-15,1.5,5.26],[-28.17,-23.57,.68,2.9],[-30,-20.3,1.26,1.94],
    [-27.15,-21,.53,2.56],[-29,-5.95,4.21,.96],[-31.3,-9.21,.94,5.21],[-17,-27.64,15,2.45]]){
    face(m,snow,[[x-w*.46,0,z-d*.32],[x-w*.48,0,z+d*.21],[x-w*.19,0,z+d*.5],
      [x+w*.5,0,z+d*.38],[x+w*.38,0,z-d*.48],[x,0,z-d*.5]]);
  }
  // Submit adjacent rows together so distant street fronts can be culled in one range.
  return [
    wall("west",-limit-.27,-7.2,Math.PI/2,38.37),
    substation(),
    m,
    rowHouse(-17,-32,0,11.83,5.64,"wineTuff"),
    rowHouse(-7,-34,0,7.98,3.21,rose),
    rowHouse(4,-35,0,12,5.69,coal),
    wall("north",-3.15,-limit-.27,0,45.86),
    rowHouse(-30,-32,0,8.17,4.08,stone),
    dryingHouse(),
    markedKiln(),
    hangFrieze(),
    rowHouse(-37,-22,Math.PI/2,8.5,5.7,rose),
    rowHouse(-37,-14,Math.PI/2,7.38,3.47,coal),
    rowHouse(-40,-4.6,Math.PI/2,11,5.65,stone),
    rowHouse(-35.8,6,Math.PI/2,9.4,4.31,rose)
  ];
}
