import {box,face,instance,mesh,strut} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

const sail="svCotton",yarn="svThread",sensor="svReadout",cargo="svCanvas",webbing="svRope";
const iron="flIron",rubber="flRubber",alloy="flAluminium",cyan="flGlow",amber="flLamp";
const colours={
  [sail]:{color:"#fff4ce"},[yarn]:{color:"#ffad39"},[sensor]:{color:"#a6ffe5"},
  [cargo]:{color:"#146274"},[webbing]:{color:"#bb7746"},svHem:{color:"#063949"},
  svSalt:{color:"#c4b694"},svIvory:{color:"#fffaed"},svWet:{color:"#58666a"},svSlate:{color:"#7b8789"}
};

// The scanner accepts the same two uneven triangles as a load of spare canvas.
function sails(p,cloth,x,y,z,r){
  const at=(u,v)=>[x+u*r,y+v*r,z];
  p.patch(cloth,[at(-.46,-.21),at(-.064,.43),at(-.064,-.21)]);
  p.patch(cloth,[at(.063,-.21),at(.063,.262),at(.46,-.21)]);
}

// A folded canvas sleeve slips over the diagonal steel stay on each face.
// Its outer edge meets the sack. The stitched inset sits clear of the stay.
function disguise(p,x){
  const z=.546;
  for(const s of [-1,1]){
    const l=x+s*.177,r=x+s*.191;
    const top=1.354+s*.183,fold=1.354+s*.193;
    p.patch(s<0?"svSlate":"svHem",[[l,1.171,z],[l,1.537,z],[r,1.547,.498],[r,1.161,.498]]);
    p.patch(s<0?"svHem":"svSlate",[[x-.177,top,z],[x+.177,top,z],[x+.191,fold,.498],[x-.191,fold,.498]]);
  }
  p.rect("svHem",x,1.354,z,.354,.366);
  p.rect(cargo,x,1.354,z+.002,.326,.32);
  sails(p,sail,x,1.347,z+.006,.315);
  p.rect(yarn,x,1.248,z+.006,.274,.024);
  for(const side of [-1,1]){
    for(let i=0;i<5;i++){
      const u=(i-2)*.072;
      p.rect(yarn,x+u,1.354+side*.161,z+.007,.042,.014);
      p.rect(yarn,x+side*.162,1.354+u,z+.007,.014,.043);
    }
    p.brace(webbing,x+side*.125,1.552,x+side*.108,1.598,.024,.509);
  }
  // Leather loops secure the two upper corners. A brass eye and dark
  // centre pick up the same hardware as the crew's cutting table.
  for(const s of [-1,1]){
    const u=x+s*.119;
    p.rect(webbing,u,1.496,z+.004,.036,.06);
    p.patch(webbing,[[u-.018,1.526,z+.004],[u+.018,1.526,z+.004],
      [u+.018,1.552,.509],[u-.018,1.552,.509]]);
    p.disk(yarn,u,1.466,z+.012,.023,10);
    p.disk(rubber,u,1.466,z+.014,.011,8);
  }
  p.rect(rubber,x,1.598,.504,.138,.037);
  p.rect(alloy,x,1.603,.509,.082,.019);
}

function receiver(m){
  for(const s of [-1,1]){
    const p=panel(m,([x,y,z])=>[x/3.1,y/1.3,s*z/1.4],s);
    // Preserve the hoist trace on the half of the screen next to the scan.
    for(let j=-4;j<=4;j++){
      const height=[.095,.158,.08,.207,.304,.207,.08,.158,.095][j+4];
      p.rect(cyan,.441+j*.109,.952,.522,.046,height);
    }
    p.rect(iron,-.561,.953,.516,.744,.427);
    p.rect(rubber,-.561,.953,.519,.698,.375);
    sails(p,sensor,-.573,.953,.524,.408);
    for(const k of [-1,1]){
      p.rect(cyan,-.562+k*.313,.953,.525,.022,.276);
      for(const j of [-1,1])p.rect(cyan,-.562+k*.279,.953+j*.132,.527,.069,.017);
    }
    p.rect(amber,-.566,.819,.525,.399,.024);
    p.brace(sensor,-.218,.917,-.158,.859,.041,.534);
    p.brace(sensor,-.158,.859,-.043,1.05,.041,.534);
  }
}

function carrier(m){
  // Refit the suspended container between its existing hoist ropes.
  for(const s of [-1,1]){
    const p=panel(m,([x,y,z])=>[4+x,9+y,s*z],s);
    p.rect(cargo,0,0,1.062,3.974,2.03);
    p.rect("svIvory",0,0,1.073,4.028,.434);
    p.rect("svHem",0,0,1.084,2.01,1.887);
    sails(p,"svIvory",0,-.021,1.105,1.98);
    p.rect(amber,0,-.612,1.121,1.469,.117);
    for(const k of [-1,1]){
      p.rect(rubber,k*1.562,0,1.089,.241,2.071);
      p.rect(webbing,k*1.562,0,1.1,.145,2.071);
      p.rect(alloy,k*1.562,-.34,1.118,.284,.243);
      p.rect(rubber,k*1.562,-.34,1.127,.166,.104);
      p.rect(iron,0,k*.973,1.12,4.188,.138);
      p.rect(amber,k*1.84,.785,1.125,.215,.2);
    }
    const end=panel(m,([x,y,z])=>[4+s*z,9+y,-s*x],1);
    end.rect(cargo,0,0,2.067,2.01,2.038);
    end.rect("svIvory",0,0,2.079,2.011,.434);
    for(const k of [-1,1])end.rect(iron,k*.874,0,2.093,.149,2.066);
    box(m,iron,4+s*1.5,10.24,0,.48,.52,.7);
    m.faces.splice(m.faces.length-2,1); // The load encloses the foot of each hoist bracket.
    box(m,amber,4+s*1.5,10.32,0,.519,.13,.728);
    box(m,iron,4,7.958,s*.86,4.21,.177,.29);
    for(const k of [-1,1]){
      strut(m,iron,[4+s*1.5,10.48,0],[4+s*1.545,10.063,k*1.014],.093);
      m.faces.splice(m.faces.length-6,1); // The brace begins inside the bracket.
    }
  }
}

function fittings(models){
  const packs=models.find(m=>m.id==="frontline-salvage");
  for(const s of [-1,1]){
    const p=panel(packs,([x,y,z])=>[x/2.75,y/1.85,s*z/1.4],s);
    for(const centre of [.056,.228,.394])disguise(p,centre*2.75);
  }
  carrier(models.find(m=>m.id==="frontline-horizon"));
}

// Old loading lanes follow the level apron. Leave the timber span and the
// graded streets outside the tiled area. Drainage joints run toward the sea.
function paving(){
  const m=mesh("spindle-apron");
  m.decoration=true;
  const slab=(mat,x,z,w,d,y)=>face(m,mat,[[x,y,z],[x,y,z+d],[x+w,y,z+d],[x+w,y,z]]);
  const x=10,z=-25,n=11,h=12;
  for(let i=0;i<n;i++)for(let j=0;j<h;j++){
    const u=x+2*i,v=z+2*j;
    if(u>=14 && u<26 && v>=-7 && v<-3)continue;
    slab((i+3*j)%8?"svSlate":"svWet",u,v,1.973,1.971,.002);
  }
  for(const k of [1,n-1]){
    for(let j=0;j<h;j++)slab("svSalt",x+2*k-.08,z+2*j+.089,.136,1.53,.004);
  }
  return m;
}

export function withSelvedge(scene){
  const quay=paving();
  return {...scene,fitSails:fittings,fitReceiver:receiver,
    materials:{...scene.materials,...colours},meshes:[...scene.meshes,quay],
    instances:[...scene.instances,instance(quay.id,0,0,0)]};
}
