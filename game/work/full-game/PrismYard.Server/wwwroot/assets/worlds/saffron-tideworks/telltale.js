import {box,mesh} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

const enamel="sfEnamel",rim="sfRim",iron="sfIron",ink="sfInk",brass="sfBrass",
  ivory="sfStripe",safety="sfPaint",latch="sfLatch",steel="sfSteel";

// The clinic has pulled the automatic stop. The double white bar on the
// dial matches the empty saddle on the wheel and the hoist by the ramp.
function handGauge(p){
  p.rect(ink,0,1.26,.438,.675,.776);
  p.rect(safety,0,1.26,.442,.626,.732);
  p.disk(iron,0,1.309,.447,.283,24);
  p.disk(brass,0,1.309,.452,.257,24);
  p.disk(ink,0,1.309,.458,.232,24);
  for(let i=-5;i<=5;i++){
    const a=i*.414,s=Math.sin(a),c=Math.cos(a),r=i%2 ? .178 : .145;
    p.brace(i>3?latch:ivory,r*s,1.309+r*c,.21*s,1.309+.21*c,.017,.465);
  }
  p.patch(brass,[[-.031,1.275,.471],[.018,1.339,.471],[.148,1.432,.471]]);
  p.disk(steel,0,1.309,.475,.043,10);
  for(const x of [-.066,.066])p.brace(ivory,x-.036,.942,x+.036,1.027,.064,.45);
  p.rect(ink,0,.58,.434,.536,.427);
  p.rect(steel,0,.58,.439,.446,.323);
  p.rect(ink,0,.58,.443,.326,.213);
  p.brace(latch,-.12,.493,.117,.66,.076,.46);
  p.disk(brass,-.12,.493,.47,.051,10);
  for(const x of [-.289,.289])for(const y of [.93,1.593])p.disk(ink,x,y,.449,.016,6);
}

function reader(p){
  p.rect(iron,0,1.338,.439,.64,.556);
  p.rect(ink,0,1.338,.445,.569,.479);
  p.disk(steel,0,1.34,.45,.214,18);
  p.disk(ink,0,1.34,.455,.18,18);
  p.disk(rim,0,1.34,.46,.138,16);
  p.disk(ink,0,1.34,.465,.083,14);
  p.disk(ivory,-.048,1.398,.47,.025,8);
  for(const x of [-.19,0,.19])p.rect(rim,x,1.013,.436,.134,.038);
}

// Author each face in metres and transform it into the cover box once.
// From the two starts the near edge shows the float against a striped scale.
export function telltale(block,index){
  const m=mesh("frontline-screen-"+index);
  const {d:width,w:depth,h:height}=block;
  box(m,iron,0,.5,0,.93,.98,.856);
  m.faces.splice(-2); // The sill and top cap enclose both ends of the iron backing.
  box(m,ink,0,.068,0,1,.136,1);
  box(m,safety,0,.956,0,1,.088,1);
  for(const side of [-1,1]){
    for(const end of [-1,1])box(m,steel,.473*end,.522,.456*side,.054,.79,.088);
    const p=panel(m,([x,y,z])=>[x/width,y/height,side*z],side);
    p.rect(enamel,0,.96,.431,.713,1.446);
    if(side===1)handGauge(p);
    else reader(p);
    const scale=panel(m,([x,y,z])=>[side*z,y/height,-side*x/depth],1);
    scale.rect(ink,0,.967,.469,.437,1.444);
    scale.rect(enamel,-.076,.964,.472,.118,1.286);
    scale.rect(rim,-.076,.665,.475,.081,.685);
    for(let i=0;i<11;i++){
      const w=i%2 ? .077 : .135;
      scale.rect(i>8?latch:ivory,.025+w/2,.391+i*.114,.474,w,.024);
    }
    scale.rect(brass,-.076,1.016,.482,.183,.093);
    scale.patch(brass,[[.008,.967,.483],[.087,1.016,.483],[.008,1.065,.483]]);
  }
  return m;
}
