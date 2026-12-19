import {box, mesh} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

const iron="flIron", rim="flAluminium", steel="flSteel", ink="ltCoat";
const amber="ltAmber", red="ltGlove", snow="flFrost", gold="ltBrass", beam="flGlow";

// Each end plate uses the server cover transform. The shallowest plate is
// 126 mm deep, so even the fasteners and painted edges stay inside the box.
export function windbreak(block,index){
  const m=mesh("frontline-screen-"+index);
  const width=Math.max(block.w,block.d), height=block.h;
  const human=index===4 || index===5;
  const paint=human?red:ink, lens=human?amber:beam;
  box(m,iron,0,.5,0,1,1,.83);
  for(const x of [-.465,.465]){
    box(m,rim,x,.51,0,.07,.89,1);
    if(x<0)m.faces.splice(m.faces.length-2,1); // The sill encloses this rail foot.
  }
  box(m,steel,0,.046,0,1,.092,1);
  box(m,snow,0,.974,0,1,.052,1);
  for(const side of [-1,1]){
    const p=panel(m,([x,y,z])=>[side*x/width,y/height,side*z],side);
    p.rect(paint,0,1.025,.42,width*.9,1.42);
    p.rect(iron,0,1.324,.426,width*.771,.592);
    p.rect(ink,0,1.324,.433,width*.69,.524);
    if(human){
      // A hand-fitted lift line leads to the missing glove in the cabin.
      p.brace(snow,-.2,1.347,0,1.18,.049,.44);
      p.brace(snow,.2,1.347,0,1.18,.049,.44);
      p.brace(gold,0,1.185,0,1.47,.046,.446);
      p.disk(amber,0,1.461,.451,.086,12);
      p.disk(iron,0,1.461,.454,.044,12);
    }else{
      p.disk(rim,0,1.322,.44,.196,12);
      p.disk(iron,0,1.322,.445,.171,12);
      p.disk(beam,0,1.322,.45,.126,12);
      p.disk(ink,0,1.322,.455,.078,12);
      p.rect(snow,.032,1.362,.46,.04,.04);
    }
    // The transponder repeats the gondola's three marks. The crew have
    // interrupted the input cable on their side of the crossing.
    p.rect(iron,0,.81,.426,width*.77,.242);
    for(let j=-1;j<=1;j++)p.rect(lens,j*width*.215,.81,.437,width*.129,j===0 ? .167 : .091);
    for(const k of [-1,1]){
      p.brace(steel,.121*k,.679,.121*k,.542,.046,.429);
      p.brace(gold,.121*k,.548,(human ? .055:0)*k,.473,.039,.436);
      if(human || k===1)p.disk(human?gold:beam,human ? .055*k:0,.473,.443,.032,8);
      for(const y of [.361,1.69])p.disk(rim,k*width*.35,y,.431,.021,6);
    }
    p.rect(ink,0,.232,.425,width*.895,.136);
    for(let i=-1;i<=1;i++)p.brace(human?gold:rim,i*width*.25-.038,.177,i*width*.25+.038,.287,.056,.433);
  }
  return m;
}
