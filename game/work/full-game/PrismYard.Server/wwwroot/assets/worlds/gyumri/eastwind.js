import {mesh} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

export const eastwindMaterials={
  eastwindHoney:{color:"#f5b354"},eastwindIvory:{color:"#ffedc4"},
  eastwindFault:{color:"#f2825c"},eastwindIce:{color:"#a4e1dc"},
  eastwindEnamel:{color:"#254c58"}
};

// Enamel sits between existing trim pieces. Its outermost layer is 6 mm thick.
function mount(model,x,y,z,facing){
  model.vertices=model.vertices.map(([u,v,depth])=>[x+facing*depth,y+v,z-facing*u]);
  return model;
}

function windBowl(){
  const m=mesh("eastwind-path"),p=panel(m,v=>v,1);
  const tile=(mat,points,depth)=>p.patch(mat,points.map(([x,y])=>[x,y,depth]));
  const border=(w,h)=>[[-w+.12,-h],[w-.12,-h],[w,-h+.12],[w,h-.12],[w-.12,h],[-w+.12,h],[-w,h-.12],[-w,-h+.12]];
  tile("eastwindHoney",border(1.44,.415),.002);
  tile("eastwindEnamel",border(1.395,.377),.003);
  // A slip-trailed bowl and a climbing flame, built from separate sweeps of glaze.
  tile("eastwindHoney",[[-.48,-.045],[.39,-.045],[.24,-.225],[-.12,-.285],[-.37,-.198]],.005);
  p.rect("eastwindIvory",-.045,-.026,.006,.92,.047);
  p.rect("eastwindHoney",-.04,-.296,.006,.33,.043);
  tile("eastwindFault",[[-.30,.03],[-.19,.18],[.15,.31],[.035,.18],[-.13,.05]],.005);
  tile("eastwindIvory",[[-.10,.04],[.07,.185],[.53,.28],[.32,.19],[.12,.06]],.005);
  for(const s of [-1,1]){
    // Graduated feather strokes point inward from either end of the fired tile.
    for(let i=0;i<3;i++){
      const x=s*(.68+i*.19),y=.095-i*.06;
      tile(i===1?"eastwindIvory":"eastwindHoney",[[x-.107,y-.079],[x+.011,y-.016],[x+.114,y+.087],[x-.016,y+.043]],.005);
    }
  }
  return mount(m,10.95,3.23,-23.4,1);
}

function severedFeeder(){
  const m=mesh("eastwind-feeder"),p=panel(m,v=>v,1);
  p.rect("eastwindIce",0,0,.002,5.84,.485);
  p.rect("eastwindEnamel",0,0,.003,5.76,.425);
  // Cold parallel bus lines terminate on either side of the missing contact.
  for(const side of [-1,1]){
    for(const y of [-.10,.10]){
      p.rect("eastwindIce",side*1.64,y,.004,2.05,.047);
      p.brace("eastwindIce",side*.62,y,side*.43,y*.42,.048,.004);
    }
    p.disk("eastwindFault",side*.39,0,.005,.083,8);
    for(let i=0;i<3;i++)p.rect("eastwindIce",side*(2.19+i*.17),0,.005,.046,.10);
  }
  p.brace("eastwindFault",-.22,-.155,-.03,.155,.093,.005);
  p.brace("eastwindFault",.045,-.155,.235,.155,.093,.005);
  return mount(m,43-.88*.52,.88*5.955,-24.1,-1);
}

export function eastwindMarks(){return [windBowl(),severedFeeder()];}
