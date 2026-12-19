import {box, face, mesh} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

// The roof is flush with the top of the receiver. Even the calibration
// marks are inlaid so a player above the 1.30 m sight line stays visible.
export function receiverBaffle(){
  const m=mesh("parallax-baffle");
  const iron="apNight",steel="apShadow",rim="apNickel",brass="apBrass",light="apBeam";
  const half=1.225,depth=.475,top=1.30;
  const part=(material,...args)=>box(m,material,...args);
  part(iron,0,.918,0,2*half-.104,.72,.537);
  // The roof underside closes the backing at y = 1.278.
  m.faces.pop();
  // An open-bottomed hood with two folded ends surrounds the optical sweep.
  // The apron stops just above the brass dial. Its glass stays uncovered.
  const edge=1.278;
  for(const side of [-1,1]){
    const x=side*(half-.026);
    const foot=.126*top;
    part(steel,x,(edge+foot)/2,0,.052,edge-foot,2*depth);
    // Fold a narrow return around the existing foot at each corner.
    for(const sign of [-1,1])part(iron,x,foot/2,sign*depth*.995,.052,foot,depth*.01);
    const z=side*depth, end=side*half;
    face(m,rim,[[-end,edge,z],[end,edge,z],[end,top,z],[-end,top,z]]);
    const p=panel(m,([u,y,d])=>[side*u,y,side*d],side);
    // One cheek still scans. A copper shunt on the other cuts its three
    // traces short, matching the missing segment in the crew's dial.
    for(const k of [-1,1]){
      p.rect(steel,k*1.093,.959,.344,.176,.544);
      p.rect(iron,k*1.093,.962,.349,.138,.449);
      for(const j of [-1,0,1]){
        const y=.96+j*.113;
        p.rect(k===side?light:brass,k*1.093,y,.355,.104,.027);
      }
      for(const y of [.721,1.197])p.disk(rim,k*1.093,y,.356,.018,6);
    }
    const u=-side*1.093;
    p.brace(brass,u-.053,.797,u+.053,1.123,.033,.36);
    for(const j of [-1,1])p.disk("apNeedle",u+j*.053,.96+j*.163,.362,.024,8);
  }

  // Cap and underside. Split the top into non-overlapping enamel strips.
  const cap=(material,a,b)=>face(m,material,[[a,top,-depth],[a,top,depth],[b,top,depth],[b,top,-depth]]);
  let start=-half;
  for(const x of [-1.09,-.99,.99,1.09]){
    cap(steel,start,x-.019);
    cap(x<0?brass:rim,x-.019,x+.019);
    start=x+.019;
  }
  cap(steel,start,half);
  face(m,iron,[[-half,edge,-depth],[half,edge,-depth],[half,edge,depth],[-half,edge,depth]]);
  for(const k of [-1,1]){
    const x=k*half, z=k*depth;
    face(m,rim,[[x,edge,z],[x,edge,-z],[x,top,-z],[x,top,z]]);
  }
  return m;
}
