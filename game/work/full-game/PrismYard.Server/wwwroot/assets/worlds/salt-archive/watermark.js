import {panel} from "../../depot/panel.js";

export const watermarkFinishes={
  wmCarbon:{color:"#bd3923"},wmSheet:{color:"#fff1c6"},wmCrystal:{color:"#e9a14c"},
  wmJaw:{color:"#d1fff2"},wmPrism:{color:"#c997e8"}
};

// A dry emboss gives the paper a six-rayed salt crystal. Each arm has a lit
// facet and a compressed shadow. The turned corner shows the sheet underneath.
function crystal(p,half){
  for(let i=0;i<6;i++){
    const a=(i+.5)*Math.PI/3,n=[Math.cos(a),Math.sin(a)];
    if(half && n[0]*half<-.01)continue;
    const pt=(r,offset,z)=>[n[0]*r-n[1]*offset,n[1]*r+n[0]*offset,z];
    const bright=half?"wmJaw":"wmCrystal",dark=half?"wmPrism":"wmCarbon";
    p.patch(bright,[pt(.018,0,.54),pt(.108,.058,.61),pt(.272,0,.71)]);
    p.patch(dark,[pt(.018,0,.54),pt(.272,0,.71),pt(.106,-.054,.61)]);
    for(const s of [-1,1]){
      p.patch(bright,[pt(.137,s*.030,.61),pt(.173,s*.038,.62),
                      pt(.232,s*.092,.65),pt(.192,s*.086,.62)]);
    }
  }
}

export function foldedCopy(m,project,facing,crystalWidth){
  const p=panel(m,project,facing);
  p.patch("wmCarbon",[[-.53,-.31,.08],[.29,-.34,.08],[.52,-.12,.08],[.5,.30,.08],[-.48,.35,.08]]);
  p.patch("wmSheet",[[-.44,-.26,.23],[.28,-.288,.26],[.47,-.12,.32],[.45,.27,.26],[-.43,.31,.21]]);
  p.patch("lgOchre",[[.28,-.288,.26],[.47,-.12,.32],[.269,-.105,.8]]);
  for(const s of [-1,1]){
    p.rect("lgInk",s*.338,.104,.43,.099,.019);
    p.rect("wmCrystal",s*.338,.059,.46,.06,.016);
  }
  const emboss=panel(m,([u,v,d])=>project([u*crystalWidth,v,d]),facing);
  crystal(emboss,0);
}

export function scanningDie(m,project,facing,half){
  const p=panel(m,project,facing);
  // Opposed readers press the left and right halves separately. The edge
  // around the original dark, missing return stays open.
  p.patch("lgInk",[[half*.46,-.33,.1],[-half*.32,-.33,.1],[-half*.46,0,.1],[-half*.32,.33,.1],[half*.46,.33,.1]]);
  p.rect("wmPrism",half*.343,0,.39,.113,.60);
  for(const y of [-.211,.211])p.rect("wmJaw",half*.243,y,.45,.171,.057);
  crystal(p,half);
}
