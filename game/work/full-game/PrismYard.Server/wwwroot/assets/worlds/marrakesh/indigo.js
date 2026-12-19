import {panel} from "../../depot/panel.js";

const ink="dcInk",gold="dcOchre",linen="svCotton",jade="svPool",blue="dcFold";

function lozenge(p,x,y,d,r,mat){
  p.patch(mat,[[x-r,y,d],[x,y-.62*r,d],[x+r,y,d],[x,y+.62*r,d]]);
}

// Three diamonds in the shallows complete the six on either side of the bird.
// Repeat the same knots on the cloth tied over the third jar's contact.
function knots(p,y,d,r){
  for(const x of [-2.16*r,0,2.16*r]){
    lozenge(p,x,y,d,r,linen);
    lozenge(p,x,y,d+.002,r*.76,ink);
    lozenge(p,x,y,d+.004,r*.52,jade);
  }
}

export function embroiderPool(p){
  p.rect("dcGlaze",0,.433,.346,.61,.152);
  knots(p,.433,.348,.099);
  for(const s of [-1,1]){
    const x=s*.336;
    p.brace(gold,x,.506,x-s*.028,.711,.011,.35);
    p.brace(jade,x,.514,x+s*.046,.653,.017,.351);
    p.brace("dcSlip",x-s*.022,.665,x-s*.031,.759,.033,.352);
    for(let i=0;i<3;i++){
      p.rect(gold,s*(.142+i*.046),.557+i*.021,.353,.07,.009);
    }
  }
  for(let i=0;i<5;i++){
    const a=.73+i*.54;
    p.brace(gold,-.088+.244*Math.cos(a),1.193+.244*Math.sin(a),
      -.088+.283*Math.cos(a),1.193+.283*Math.sin(a),.017,.347);
  }
}

// The copper bands follow the facets of the thrown shoulder. The two intact
// seals face the alley. A piece of indigo replaces the last seal.
export function bindJar(p,hidden){
  for(const side of [-1,1]){
    const facet=(mat,u,v,d,w,h)=>{
      p.patch(mat,[[side*u,v,d],[side*(u+w),v,d-w*.57735],
        [side*(u+w),v+h,d-w*.57735],[side*u,v+h,d]]);
    };
    for(let i=0;i<3;i++){
      const u=.098+.042*i;
      facet(i===1?jade:gold,u,.595,.285-(u-.076)*.57735,.022,.105);
    }
    p.patch(gold,[[side*.045,1.13,.114],[side*.015,1.13,.114],
      [side*.015,1.045,.122],[side*.045,1.045,.122]]);
    p.patch("flCopper",[[side*.045,1.045,.122],[side*.015,1.045,.122],
      [side*.015,.922,.263],[side*.045,.922,.263]]);
    p.brace(gold,side*.048,.825,side*.156,.87,.014,.288);
  }
  if(hidden){
    p.rect(blue,0,.899,.291,.382,.129);
    for(const side of [-1,1]){
      p.rect(gold,0,.899+.057*side,.294,.38,.011);
      p.patch(blue,[[side*.153,.939,.288],[side*.221,.914,.241],
        [side*.244,.74,.249],[side*.18,.784,.289]]);
      p.brace(linen,side*.183,.797,side*.245,.753,.013,.292);
    }
    knots(p,.899,.295,.055);
  }else{
    p.disk(ink,0,.9,.29,.088,12);
    p.disk(gold,0,.9,.293,.076,12);
    p.disk(ink,0,.9,.296,.058,12);
    p.disk("svScan",0,.9,.299,.04,10);
  }
}
