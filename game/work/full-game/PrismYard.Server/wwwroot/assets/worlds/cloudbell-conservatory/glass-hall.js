import {face, mesh, strut} from "../../depot/geometry.js";

// WORLD-CLOUDBELL / UX/UI 04. Original geometry drawn for the eastward QA-57 view.
export const rainColours={
  film:"#a0b9af", filmShade:"#92a9a0", filmEdge:"#deece1", waterBead:"#bfd6c8",
  foldLit:"#c3ce8e", foldCool:"#6f9277", foldRib:"#dfd5a1",
  youngLeaf:"#9aad80", matureLeaf:"#68876a", leafBack:"#536e60",
  midrib:"#b4ba8b", petiole:"#77855a", wetSkin:"#52666a", wetSeam:"#839593"
};

function runnel(model,p,u,y,length,width,hand) {
  // A thin head feeds two bends and a pooled bead at the low end. Put both
  // edges on the same side of the glazing to avoid flicker on a moving camera.
  const track=[[0,0,.30],[.16,.018,.44],[.37,.080,.50],[.54,.067,.67],
    [.73,.12,.46],[.88,.10,.58],[1,.117,.82]];
  const at=([t,k,w],edge,depth)=>p(u+hand*(k*length+edge*w*width),y-t*length,depth);
  for(let i=1;i<track.length;i++) {
    const a=track[i-1],b=track[i];
    face(model,"filmShade",[at(a,-1,-.085),at(a,1,-.085),at(b,1,-.085),at(b,-1,-.085)]);
    face(model,"filmEdge",[at(a,-1,-.089),at(a,-.37,-.089),at(b,-.37,-.089),at(b,-1,-.089)]);
  }
  const end=u+hand*.117*length, base=y-length,rad=width*1.12;
  const rim=[[0,rad*1.42],[-rad*.85,rad*.32],[-rad,0],[-.68*rad,-.76*rad],
    [.25*rad,-rad],[rad,-.28*rad],[.74*rad,.47*rad]];
  const ridge=p(end-.21*rad,base-.21*rad,-.121);
  for(let i=0;i<rim.length;i++) {
    const a=rim[i],b=rim[(i+1)%rim.length];
    face(model,i<2?"filmEdge":i<5?"waterBead":"filmShade",
      [ridge,p(end+a[0],base+a[1],-.088),p(end+b[0],base+b[1],-.088)]);
  }
}

export function wetFrames(walls) {
  const rain=mesh("cloudbell-window-runnels"),stone=mesh("cloudbell-damp-stone-skins");
  for(const wall of walls) {
    const alongX=wall.w>wall.d, outward=Math.sign(alongX?wall.z:wall.x);
    const p=(u,y,v)=>alongX?[wall.x+u,y,wall.z+v*outward]:[wall.x+v*outward,y,wall.z+u];
    const length=alongX?wall.w:wall.d,bays=Math.ceil(length/2.6),span=length/bays;
    for(let bay=0;bay<bays;bay++) {
      const start=-length/2+bay*span+.10;
      const seed=bay+Math.abs(Math.round(wall.x+wall.z));
      // Alternating damp corners leave most of the clear sightline open.
      const hand=seed%2?1:-1,corner=start+(hand===1?.14:span-.34);
      const fall=.65+(seed%4)*.14;
      runnel(rain,p,corner,3.94-(seed%3)*.08,fall,.046,hand);
      if(seed%3===1)runnel(rain,p,corner+hand*.19,3.69,fall*.63,.031,-hand);
      if(seed%2===0){
        const beadU=corner+hand*.22, beadY=3.94-fall-.13;
        face(rain,"waterBead",[p(beadU,beadY+.056,-.09),p(beadU-.027,beadY,-.11),p(beadU,beadY-.027,-.11),p(beadU+.029,beadY,-.09)]);
      }
      // A broken wet margin accumulates above the lower glazing bead.
      const edge=[[0,.04],[.12,.13],[.29,.10],[.36,.16],[.51,.07],[.68,.08],[.82,.025],[1,0]];
      for(let k=1;k<edge.length;k++) {
        const [s,a]=edge[k-1],[t,b]=edge[k];
        const xa=corner+hand*s*.84,xb=corner+hand*t*.84;
        face(rain,"film",[p(xa,2.43,-.084),p(xb,2.43,-.084),p(xb,2.43+b,-.084),p(xa,2.43+a,-.084)]);
      }
      // Irregular damp fronts within individual upper-course stones. The dry
      // portion below keeps the boundary visible even in the collector's shade.
      const centre=start+span*.51,half=span*.33;
      const rim=[[-1,.89],[-.82,.88],[-.50,.84],[-.27,.85],[-.10,.75],
        [.07,.82],[.32,.81],[.54,.88],[.81,.87],[1,.94]];
      for(let j=1;j<rim.length;j++) {
        const [u0,h0]=rim[j-1],[u1,h1]=rim[j];
        const variation=.68+.37*(seed%3);
        const y0=1-(1-h0)*variation,y1=1-(1-h1)*variation;
        const a=centre+u0*half,b=centre+u1*half,v=-.236;
        face(stone,"wetSkin",[p(a,1.009,v),p(b,1.009,v),p(b,y1,v),p(a,y0,v)]);
        if(j%3===1)face(stone,"wetSeam",[p(a,y0,v-.004),p(b,y1,v-.004),p(b,y1+.014,v-.004),p(a,y0+.010,v-.004)]);
      }
    }
  }
  return [rain,stone];
}

// Four to six cross-sections describe each blade's changing width, crown,
// turn and drooping tip. Asymmetric halves show both surfaces from the aisle.
function blade(model,base,angle,length,width,rise,twist,pale) {
  const stations=[[0,.05,.03],[.16,.46,.33],[.37,.88,.67],[.60,1,.94],
    [.79,.74,1],[.94,.34,.91],[1,.018,.75]];
  const rings=stations.map(([t,w,h])=>{
    const heading=angle+twist*t, dx=Math.cos(heading),dz=Math.sin(heading);
    const x=base[0]+length*t*dx,z=base[2]+length*t*dz,y=base[1]+h*rise;
    const curl=.028*Math.sin(t*Math.PI)*Math.sign(twist);
    return [[x-dz*w*width,y+curl,z+dx*w*width],[x,y+.055*w,z],
      [x+dz*w*width*.83,y-curl-.025*w,z-dx*w*width*.83]];
  });
  for(let j=1;j<rings.length;j++) {
    const a=rings[j-1],b=rings[j];
    face(model,pale?"youngLeaf":"matureLeaf",[a[0],a[1],b[1],b[0]]);
    face(model,pale?"matureLeaf":"leafBack",[a[1],a[2],b[2],b[1]]);
  }
  // Slender midribs on the mature outer blades catch the slant light.
  if(pale)for(let j=1;j<rings.length-1;j++){
    const a=rings[j-1][1],b=rings[j][1];
    face(model,"midrib",[[a[0]-.009,a[1]+.004,a[2]],[a[0]+.009,a[1]+.004,a[2]],
      [b[0]+.006,b[1]+.004,b[2]],[b[0]-.006,b[1]+.004,b[2]]]);
  }
}

// The south tray's aisle-side plant is a broad-leafed seed specimen. A single
// raised fold turns towards the skylight. The far shoulder twists away and the
// tip falls back, leaving a gap over the next, younger plant.
function foldedSpecimen(model,x,z) {
  const foot=[x,1.07,z+.10], attachment=[x+.08,1.55,z+.18];
  strut(model,"petiole",foot,attachment,.035);
  const profile=[
    // stemwise offset, height above the attachment, half-width, ridge depth
    [0,0,.012,0],[.12,.16,.095,.045],[.30,.37,.20,.085],
    [.48,.55,.255,.11],[.71,.69,.225,.10],[.93,.73,.15,.075],
    [1.09,.69,.072,.035],[1.20,.57,.005,0]
  ];
  const sections=profile.map(([u,h,w,r])=>{
    const cx=attachment[0]+.29*u,cy=attachment[1]+h,cz=attachment[2]+.72*u;
    return [[cx+.55*w,cy+.49*w,cz-.83*w],[cx-r,cy+.13*w,cz],
      [cx+.26*w,cy-.65*w,cz+.61*w]];
  });
  for(let j=1;j<sections.length;j++) {
    const a=sections[j-1],b=sections[j];
    face(model,"foldLit",[a[0],a[1],b[1],b[0]]);
    face(model,"foldCool",[a[1],a[2],b[2],b[1]]);
    if(j<sections.length-1) {
      const ra=a[1],rb=b[1];
      face(model,"foldRib",[[ra[0]-.008,ra[1]+.007,ra[2]-.008],
        [ra[0]-.008,ra[1]-.005,ra[2]+.008],[rb[0]-.008,rb[1]-.004,rb[2]+.006],
        [rb[0]-.008,rb[1]+.005,rb[2]-.006]]);
    }
  }
  blade(model,[x,1.22,z+.04],-.60,.48,.105,.29,-.28,false);
  blade(model,[x,1.20,z],2.39,.37,.09,.26,.24,false);
}

export function nurseryPlant(model,x,z,slot,side) {
  if(side===-1 && slot===9) {
    foldedSpecimen(model,x,z);
    return;
  }
  if(side===-1 && slot===10) {
    // Rear seedlings sit below the front blade with clear air between crowns.
    const seedling=[x,1.17,z-.14];
    blade(model,seedling,2.62,.34,.085,.22,-.28,false);
    blade(model,seedling,-.62,.40,.10,.26,.21,false);
    blade(model,seedling,1.20,.22,.07,.32,-.24,false);
    return;
  }
  const phase=(slot*2.39996+side*.53), base=[x,1.07,z];
  const height=[.33,.55,.40,.67,.45][slot%5];
  const crown=[x+.06*Math.cos(phase),base[1]+height,z+.08*Math.sin(phase)];
  strut(model,"petiole",base,crown,.028);
  for(let j=0;j<5;j++) {
    const a=phase+j*2.39996, high=j%2===1;
    const start=[crown[0],1.09+height*(.31+j*.125),crown[2]];
    const length=(high?.40:.53)*(1+.12*Math.sin(a));
    const rise=(high?.44:.29)*(1+.15*Math.cos(phase));
    blade(model,start,a,length,high?.108:.139,rise,j%2?.26:-.33,(slot+j)%3===0);
  }
}
