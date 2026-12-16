import {box, face, mesh, strut} from "../../depot/geometry.js";

// The map's wall pieces and door planes own the six clear spans and the loom footprint.
function floor(model, material, x0, z0, x1, z1, y) {
  face(model,material,[[x0,y,z0],[x0,y,z1],[x1,y,z1],[x1,y,z0]]);
}

function setFloor(model, west, east, south, north) {
  floor(model,"archShade",west,south,east,north,.005);
  const w=.52, d=.35;
  for(let row=0;south+row*d<north;row++) {
    const z=south+row*d, start=west-(row%2)*w/2;
    for(let col=0;start+col*w<east;col++) {
      const x=start+col*w;
      floor(model,(col+row*3)%7===1?"marketBrick":"paving",Math.max(west,x)+.007,z+.007,
        Math.min(east,x+w)-.007,Math.min(north,z+d)-.007,.013);
    }
  }
}

const letters = {
  A:[[[0,0],[0,.65],[.45,1],[.90,.65],[.90,0]],[[0,.38],[.90,.38]]],
  C:[[[.88,.91],[.65,1],[.17,1],[0,.78],[0,.20],[.19,0],[.69,0],[.88,.09]]],
  I:[[[0,1],[.67,1]],[[.33,1],[.33,0]],[[0,0],[.67,0]]],
  K:[[[0,0],[0,1]],[[.85,1],[.04,.42],[.86,0]]],
  O:[[[.18,0],[0,.20],[0,.80],[.18,1],[.69,1],[.88,.80],[.88,.20],[.69,0],[.18,0]]],
  P:[[[0,0],[0,1],[.64,1],[.83,.83],[.83,.62],[.65,.46],[0,.46]]],
  R:[[[0,0],[0,1],[.64,1],[.83,.83],[.83,.62],[.65,.46],[0,.46]],[[.37,.46],[.90,0]]],
  S:[[[.85,.90],[.69,1],[.16,1],[0,.82],[0,.62],[.18,.51],[.65,.47],[.85,.35],[.85,.16],[.68,0],[.18,0],[0,.11]]],
  T:[[[0,1],[.94,1]],[[.47,1],[.47,0]]],
  U:[[[0,1],[0,.19],[.17,0],[.68,0],[.85,.19],[.85,1]]]
};

function lettering(model, word, x, y, z, side, size) {
  const pitch=size*1.25, start=-(word.length-1)*pitch/2-size*.45;
  for (const [i,letter] of Array.from(word).entries()) {
    const at=([u,h])=>[x,y+h*size,z+side*(start+i*pitch+u*size)];
    for (const line of letters[letter]) for(let j=1;j<line.length;j++)
      strut(model,"warmWhite",at(line[j-1]),at(line[j]),size*.106);
  }
}

function lintel(model, door, side, outside, inside) {
  const {x,z,width,height}=door;
  box(model,"clay",x,(3.46+height)/2,z,.28,3.46-height,width);
  for(const look of [side,-side]) {
    const front=x+look*.18;
    for(const hand of [-1,1]) {
      const post=z+hand*(width/2+.096);
      box(model,"cedar",front,height/2,post,.12,height,.19);
      box(model,"warmWhite",front+look*.068,.18,post,.034,.30,.166);
      box(model,"honeyGlaze",front+look*.066,2.51,post,.040,.075,.166);
      box(model,"cedar",front,2.64,post,.146,.095,.21);
    }
    box(model,"cedar",front,height+.12,z,.14,.24,width+.39);
    box(model,"warmWhite",front+look*.072,height+.205,z,.027,.029,width+.34);
    const faceX=front+look*.12, label=look===side?outside:inside;
    box(model,side===look?"deepGlaze":"ink",faceX,2.856,z,.059,.29,1.50);
    for(const dy of [-.119,.119]) box(model,"honeyGlaze",faceX+look*.034,2.856+dy,z,.022,.024,1.45);
    lettering(model,label,faceX+look*.056,2.776,z,look,.168);
    for(const direction of [-1,1]) {
      const cornerZ=z+direction*(width/2+.08);
      box(model,"brass",front+look*.079,height+.103,cornerZ,.039,.05,.05);
    }
  }
  floor(model,"warmWhite",x-.25,z-width/2,x+.25,z+width/2,.021);
  for(const offset of [-.18,.18]) floor(model,"deepGlaze",x+offset-.021,z-width/2,x+offset+.021,z+width/2,.024);
}

function sampleCarpet(model,x,z) {
  const y=1.67, at=(u,h,d)=>[x+d,y+h,z+u];
  function motif(material,points,d) {
    face(model,material,points.map(([u,h])=>at(u,h,d)));
  }
  const panel=(material,u,h,d,w,t)=>box(model,material,...at(u,h,d),.024,t,w);
  box(model,"cedar",x+.04,y+.66,z,.17,.09,1.20);
  for(const u of [-.46,.46]) strut(model,"brass",at(u,.62,.07),at(u,.54,.14),.027);
  panel("indigo",0,0,.13,.99,1.12);
  for(const u of [-.443,.443]) panel("saffron",u,0,.15,.034,1.065);
  for(const h of [-.51,.51]) panel("linen",0,h,.15,.93,.035);
  for(let i=-4;i<=4;i++) for(const h of [-.415,.415])
    motif("linen",[[i*.093-.038,h],[i*.093,h+.041],[i*.093+.038,h],[i*.093,h-.041]],.166);
  motif("madder",[[-.37,0],[-.20,.12],[-.20,.19],[-.11,.19],[0,.31],[.11,.19],[.20,.19],[.20,.12],[.37,0],[.20,-.12],[.20,-.19],[.11,-.19],[0,-.31],[-.11,-.19],[-.20,-.19],[-.20,-.12]],.166);
  motif("linen",[[-.286,0],[0,.222],[.286,0],[0,-.222]],.172);
  motif("saffron",[[-.17,0],[0,.133],[.17,0],[0,-.133]],.178);
  motif("indigo",[[-.082,0],[0,.059],[.082,0],[0,-.059]],.184);
  for(let i=-7;i<=7;i++)
    strut(model,"linen",at(i*.061,-.56,.135),at(i*.061+(i%2)*.013,-.69+.018*(i%3),.14),.016);
}

function timberRoof(model, west, east, south, north) {
  const center=(west+east)/2, centerZ=(south+north)/2;
  const setback=east-2.55, height=4.90, slab=3.36;
  // A continuous ceiling spans the occupied room. The old west roof and its
  // southern return rise above the lower market-side shade.
  box(model,"cedar",center,slab+.08,centerZ,east-west,.16,north-south);
  box(model,"clay",(west+setback)/2,(height+slab+.16)/2,centerZ,setback-west,height-slab-.16,north-south);
  box(model,"clay",(setback+east)/2,(height+slab+.16)/2,(south-2.34)/2,east-setback,height-slab-.16,-2.34-south);
  for(const [x0,x1,z0,z1] of [[west,setback,south,north],[setback,east,south,-2.34]]) {
    box(model,"chalk",(x0+x1)/2,height-.10,(z0+z1)/2,x1-x0+.10,.14,z1-z0+.08);
    box(model,"sunEarth",(x0+x1)/2,height+.035,(z0+z1)/2,x1-x0+.13,.12,z1-z0+.1);
  }
  for(const side of [-1,1]) {
    const x=side<0?west:setback;
    for(const offset of [-.34,.34]) {
      box(model,"umber",x+side*.022,height-.96,centerZ+offset,.054,.70,.33);
      box(model,"cedar",x+side*.058,height-.96,centerZ+offset,.047,.70,.046);
    }
    box(model,"cedar",x+side*.094,height-.52,centerZ,.23,.12,1.23);
  }
  // Three cedar cross-ties and close individual soffit boards are visible from the loom.
  for(let i=0;i<20;i++) {
    const x=west+.18+(i+.5)*(east-west-.36)/20;
    box(model,i%5?"archShade":"sunEarth",x,slab+.016,centerZ,(east-west-.36)/20-.018,.032,north-south-.36);
  }
  for(const z of [south+.96,centerZ+.28,north-.79]) {
    box(model,"cedar",center,3.27,z,east-west-.12,.18,.16);
    for(const end of [west+.18,east-.18]) box(model,"cedar",end,3.225,z,.18,.09,.22);
  }
  // The raised sill returns as a parapet above the entrance. Cedar ends still project under its coping.
  box(model,"sunEarth",east-.10,3.62,(-2.34+north)/2,.26,.20,north+2.34);
  box(model,"chalk",east-.10,3.74,(-2.34+north)/2,.32,.075,north+2.41);
  for(const z of [-2.12,-.84,.82,north-.12]) {
    box(model,"cedar",(east+setback)/2,3.79,z,east-setback+.28,.15,.12);
    box(model,"cedar",east+.07,3.63,z,.13,.30,.12);
    box(model,"copper",east+.146,3.79,z,.024,.12,.10);
  }
}

export function buildLoomHouse(plan) {
  const model=mesh("marrakesh-loom-house");
  const wall=id=>plan.blocks.find(block=>block.id==="loom-"+id);
  const southWall=wall("south"), northWall=wall("north");
  const west=southWall.x-southWall.w/2, east=southWall.x+southWall.w/2;
  const south=southWall.z-southWall.d/2, north=northWall.z+northWall.d/2;
  const center=(west+east)/2, centerZ=(south+north)/2;
  const souk=plan.doors.find(d=>d.id==="loom-souk-door");
  const yard=plan.doors.find(d=>d.id==="loom-yard-door");
  for(const id of ["souk-south","souk-north","yard-south","yard-north","south","north"]) {
    const b=wall(id);
    box(model,"clay",b.x,1.73,b.z,b.w,3.46,b.d);
    const alongZ=id!=="south" && id!=="north";
    const sign=id.startsWith("souk")||id==="north"?-1:1;
    const x=b.x+(alongZ?sign*(b.w/2+.008):0);
    const z=b.z+(alongZ?0:sign*(b.d/2+.008));
    box(model,"lime",x,1.78,z,alongZ?.018:b.w,3.18,alongZ?b.d:.018);
    box(model,"seaGlaze",x, .294,z,alongZ?.039:b.w,.54,alongZ?b.d:.039);
    box(model,"warmWhite",x,.563,z,alongZ?.058:b.w,.047,alongZ?b.d:.058);
    box(model,"deepGlaze",x,.081,z,alongZ?.058:b.w,.11,alongZ?b.d:.058);
  }
  setFloor(model,west+.12,east-.12,south+.12,north-.12);
  lintel(model,souk,1,"TAPIS","SOUK");
  lintel(model,yard,-1,"TAPIS","COUR");
  sampleCarpet(model,east+.03,souk.z+souk.width/2+.80);
  timberRoof(model,west,east,south,north);
  // Painted comb bands follow the south wall. The pale north elevation frames the loom.
  for(const z of [south+.313,north-.313]) {
    box(model,"warmWhite",center,2.84,z,east-west-.50,.093,.037);
    box(model,"honeyGlaze",center,2.925,z,east-west-.51,.035,.038);
  }
  for(let i=0;i<16;i++) {
    const x=west+.56+i*.395, z=south+.32;
    face(model,i%4?"seaGlaze":"honeyGlaze",[[x-.095,2.844,z],[x,2.881,z],[x+.095,2.844,z],[x,2.807,z]].reverse());
  }
  box(model,"cedar",west-.068,3.12,centerZ,.155,.101,north-south-.31);
  return model;
}
