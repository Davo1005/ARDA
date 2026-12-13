import {box, face, mesh} from "../../depot/geometry.js";

// UX/UI 04 · Local finish study for the Cloudbell walls, courts and rain sump.
// Deterministic mineral inclusions are built once per course, in metres.
export const finishPalette={
  basaltCool:"#4c6467", basaltOxide:"#61615b", feldspar:"#82918b", basaltPore:"#34484c",
  wetEdge:"#7d9999", wetCore:"#4c696d", windowPutty:"#90a59c", rebate:"#344d4d",
  condensation:"#c8dace", slateShadow:"#45595a", turfShade:"#9b9f8b",
  tilePenumbra:"#b3b29a", tileShade:"#a6a991", agedBrass:"#ad976b"
};

function noise(seed) {
  let state=seed>>>0;
  return ()=>{
    state=(Math.imul(state,1664525)+1013904223)>>>0;
    return state/4294967296;
  };
}

export function stoneFinish(model,x0,x1,z0,z1,index,seed) {
  const next=noise(seed);
  const top=-.044;
  // A ground-down arris and flecks of feldspar leave wet and dry stones
  // different at a grazing angle, including in the software fallback.
  const notch=.12+next()*.35;
  face(model,"basaltCool",[[x0,top,z0],[x0+notch,top,z0+.034],[x1-.09,top,z0+.022],[x1,top,z0]]);
  for(let n=0;n<12;n++) {
    const x=x0+.07+next()*Math.max(0,x1-x0-.18), z=z0+.06+next()*(z1-z0-.18);
    const w=.024+next()*.105,d=.013+next()*.045;
    const material=n%6===0?"feldspar":n%3===0?"basaltPore":"basaltCool";
    face(model,material,[[x-w,top,z],[x-w*.43,top,z+d],[x+w,top,z+d*.32],[x+w*.21,top,z-d]]);
  }
  if(index===0 && x1-x0>1.8) {
    const cx=(x0+x1)*.5, cz=(z0+z1)*.5;
    face(model,"wetCore",[[x0+.14,top,cz],[cx-.24,top,cz+.34],[x1-.11,top,cz+.19],
      [x1-.18,top,cz-.17],[cx-.05,top,cz-.26]]);
    face(model,"wetEdge",[[cx-.26,top+.004,cz+.28],[cx-.04,top+.004,cz+.29],
      [x1-.15,top+.004,cz+.16],[x1-.35,top+.004,cz+.15]]);
  }
}

export function glassAndStoneDetails(walls) {
  const details=mesh("cloudbell-glazing-rebates-and-rock-courses");
  for(const wall of walls) {
    const alongX=wall.w>wall.d,length=alongX?wall.w:wall.d;
    const outward=alongX?Math.sign(wall.z):Math.sign(wall.x);
    const p=(u,y,v)=>alongX?[wall.x+u,y,wall.z+v*outward]:[wall.x+v*outward,y,wall.z+u];
    const bar=(mat,u,y,v,w,h,d)=>box(details,mat,...p(u,y,v),alongX?w:d,h,alongX?d:w);
    for(const side of [-1,1]) {
      // Masonry is coursed on both faces; paired tones reveal the reveal depth.
      for(let row=0;row<3;row++) {
        const count=Math.ceil(length/2.1);
        const span=length/count, stagger=row%2*.44*span;
        for(let n=-1;n<count;n++) {
          const lo=Math.max(-length/2,-length/2+n*span+stagger)+.025;
          const hi=Math.min(length/2,-length/2+(n+1)*span+stagger)-.025;
          if(hi<=lo)continue;
          const material=["wetBasalt","basaltCool","basalt","basaltOxide"][(n+row*3+9)%4];
          bar(material,(lo+hi)/2,.17+row*.34,.205*side,hi-lo,.307,.024);
          bar("basaltEdge",(lo+hi)/2,.307+row*.34,.222*side,hi-lo-.008,.018,.012);
        }
      }
      bar("rebate",0,1.125,.125*side,length,.075,.095);
      bar("windowPutty",0,1.158,.17*side,length,.018,.04);
    }
    const count=Math.ceil(length/2.6),span=length/count;
    for(let bay=0;bay<count;bay++) {
      const start=-length/2+bay*span+.085, end=start+span-.17;
      // Two spaced glazing beads give parallax along the face of a clear pane.
      bar("windowPutty",start,2.74,-.092,.045,3.15,.045);
      bar("rebate",start,2.74,.097,.073,3.15,.045);
      bar("glassEdge",start+.043,2.75,.11,.022,3.08,.019);
      if(bay%3===1) {
        face(details,"condensation",[p(start+.02,2.12,.101),p(start+.17,2.25,.101),
          p(end-.12,2.30,.101),p(end-.21,2.27,.101),p(start+.21,2.18,.101)]);
      }
      const fastener=(start+end)/2;
      for(const u of [fastener-.12,fastener+.12])bar("brass",u,1.055,-.232,.055,.055,.027);
    }
  }
  return details;
}

export function drainageSump() {
  const sump=mesh("cloudbell-flush-drain-and-shadows");
  function ellipse(mat,cx,cz,rx,rz,y) {
    const points=[];
    for(let i=0;i<40;i++){
      const t=-i*2*Math.PI/40;
      points.push([cx+rx*Math.cos(t),y,cz+rz*Math.sin(t)]);
    }
    face(sump,mat,points);
  }
  // Diffuse skylight casts a wide, low-contrast print below the suspended bell.
  // Contact shadows are tight at the actual drain rim and the wall brackets.
  ellipse("tilePenumbra",.82,-.54,2.16,1.72,.003);
  ellipse("tileShade",.82,-.54,1.80,1.38,.005);
  ellipse("slateShadow",0,0,1.05,.999,.008);
  ellipse("agedBrass",0,0,.992,.944,.010);
  ellipse("basaltPore",0,0,.87,.835,.012);
  for(let i=-4;i<=4;i++) {
    const z=i*.15,halfChord=Math.sqrt(.77*.77-z*z);
    box(sump,"agedBrass",0,.019,z,2*halfChord,.009,.042);
  }
  for(const z of [-8.52,8.52])for(const x of [-6.3,6.3]) {
    ellipse("tilePenumbra",x,z,4.25,.59,.004);
    ellipse("tileShade",x,z,4.1,.42,.006);
  }
  return sump;
}
