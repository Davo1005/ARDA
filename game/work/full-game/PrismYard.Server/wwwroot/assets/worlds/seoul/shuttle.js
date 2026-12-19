import {box,mesh} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

const white="seedPorcelain",blue="seedCobalt",gold="seedLacquer",leaf="seedVein";
const black="flRubber",red="seedFault",steel="flSteel",jade="flGlazedJade";

// A paper bird carries the last seeds through the inspection hatch.
// Fold lines and the split tail point back toward the growing shed.
function courier(p){
  p.rect(blue,0,1.545,.433,1.20,.185);
  p.patch(white,[[-.23,1.541],[-.066,1.553],[.038,1.49]]);
  p.patch(white,[[-.066,1.553],[.041,1.619],[.038,1.49]]);
  p.patch(white,[[.018,1.551],[.128,1.58],[.126,1.543],[.038,1.49]]);
  p.patch(gold,[[.128,1.58],[.197,1.551],[.126,1.543]]);
  p.patch("seedSlip",[[-.102,1.534],[-.185,1.474],[.038,1.49]]);
  p.brace(blue,-.066,1.553,.038,1.49,.009,.444);
  p.brace(blue,.018,1.551,.038,1.49,.009,.444);
  p.disk(black,.127,1.563,.448,.008,7);
  for(const s of [-1,1]){
    p.brace(gold,s*.272,1.547,s*.51,1.547,.012,.442);
    p.disk(white,s*.55,1.547,.443,.018,8);
    const x=s*.554;
    p.rect(blue,x,.934,.432,.206,.788);
    p.brace(leaf,x,.741,x,1.106,.016,.438);
    for(const k of [-1,1]){
      const y=.952+.072*k;
      p.patch(leaf,[[x,y],[x+k*.075,y+.095],[x+k*.066,y+.021]]);
    }
    p.patch(white,[[x-.083,.827],[x+.083,.827],[x+.049,.694],[x-.049,.694]]);
    p.brace(gold,x-.033,.827,x+.025,.69,.016,.451);
    for(const y of [1.165,1.235])p.disk(gold,x,y,.443,.021,8);
  }
}

// The sorter sees a fault at the gold repair. Its jaws and red slash
// echo the broken bowls on the belt at the other end of the lane.
function reject(p){
  p.rect(black,0,1.545,.433,1.2,.185);
  p.disk("seedSlip",0,1.545,.44,.079,16);
  p.disk(blue,0,1.545,.445,.054,16);
  p.disk(black,0,1.545,.45,.027,10);
  p.disk(white,-.016,1.568,.455,.013,8);
  for(const s of [-1,1]){
    const x=s*.55;
    for(let i=0;i<6;i++)p.rect(i===5?red:steel,s*(.158+.075*i),1.546,.44,.038,.109);
    p.rect(steel,x,.946,.432,.217,.803);
    p.rect(black,x,.946,.439,.172,.746);
    for(const k of [-1,1]){
      p.rect("flAluminium",x,.944+k*.212,.444,.121,.085);
      p.rect(white,x,.945+k*.144,.449,.056,.081);
      p.brace(red,x-.067,.945+k*.083,x+.067,.945-k*.083,.028,.459);
    }
    p.rect(red,x,1.259,.446,.12,.028);
  }
}

export function paperShuttle(m,b){
  for(const side of [-1,1]){
    const p=panel(m,([x,y,z=.44])=>[side*x/b.w,y/b.h,side*z],1);
    if(side<0)courier(p);
    else reject(p);
  }
  return m;
}

// The narrow upright closes the slit at the western end of the kiln.
// Each porcelain band meets its neighbour at the full collision outline.
export function kilnPost(index){
  const m=mesh("frontline-screen-"+index);
  const bands=[[.14,steel],[.19,white],[.28,blue],[.31,gold],[.69,jade],
               [.72,gold],[.81,blue],[.86,white],[.95,steel],[1,gold]];
  let base=0;
  for(const [top,material] of bands){
    box(m,material,0,(base+top)/2,0,1,top-base,1);
    if(top<1)m.faces.pop();
    if(base>0)m.faces.splice(top<1?-1:-2,1);
    base=top;
  }
  return m;
}
