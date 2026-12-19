import {panel} from "../../depot/panel.js";
import {mesh} from "../../depot/geometry.js";

// The printers keep the winged proof, right down to its registration strip.
// Someone has taken a second copy and fitted a scanner across the reverse.
function lateEdition({rect,brace,disk}){
  const type="pressPaper", ink="pressInk", red="pressRed";
  rect(red,0,1.36,.304,.49,.14);
  // Hand-set INK masthead, with a pair of register marks.
  for(const x of [-.186,.186])disk("pressGold",x,1.36,.31,.017,8);
  for(const x of [-.115,-.047,.021,.065])rect(type,x,1.36,.309,.021,.098);
  for(const y of [1.32,1.4])rect(type,-.115,y,.309,.061,.017);
  brace(type,-.046,1.402,.019,1.317,.021,.31);
  for(const y of [1.316,1.404])brace(type,.067,1.36,.131,y,.022,.31);
  for(const sign of [-1,1]){
    for(let i=-1;i<=1;i++)brace(red,sign*.13,.948+.025*i,sign*.204,.95+.058*i,.012,.31);
    // Short staggered columns below the folded wings.
    for(let i=0;i<3;i++)rect(ink,sign*.114,.742-.021*i,.308,i===2?.135:.181,.011);
  }
}

function inspection({rect,band,disk}){
  const iron="flIron", steel="flSteel", black="flRubber", light="flGlow";
  for(const s of [-1,1]){
    rect(iron,.286*s,1.016,.308,.05,.728);
    for(const y of [.736,1.296])rect(steel,.286*s,y,.31,.076,.082);
    rect(black,.253*s,1.01,.312,.216,.166);
    rect(steel,.253*s,1.05,.315,.216,.033);
    rect("flLamp",.284*s,1.002,.317,.07,.021);
  }
  disk(iron,0,1.01,.309,.183,12);
  band(steel,0,1.01,.159,.116,.31,.316,12);
  disk(black,0,1.01,.317,.115,12);
  disk(light,0,1.01,.32,.074,12);
  disk(iron,0,1.01,.322,.038,10);
  rect(black,0,1.36,.304,.49,.14);
  for(let i=-3;i<=3;i++)rect(i===2?"flLamp":light,i*.06,1.36,.308,.034,i%2?.049:.084);
}

export function streetPress(m,{w,h,d}){
  for(const side of [-1,1]){
    const plate=panel(m,([x,y,z])=>[x/w,y/h,side*z/d],side);
    if(side<0)lateEdition(plate);
    else inspection(plate);
  }
  return m;
}

// A reader at the delivery gate repeats the scanner's broken pulse. Keep the
// ribs flush on all four sides so even a grazing approach sees the solid post.
export function gateReader(index){
  const m=mesh("frontline-screen-"+index);
  const corners=[[-.5,-.5],[-.5,.5],[.5,.5],[.5,-.5]];
  const ring=y=>corners.map(([x,z])=>[x,y,z]);
  // Adjacent colored bands and the caps share the same four corners at each height.
  m.vertices.push(...ring(0),...ring(1));
  m.faces.push({material:"flSteel",indices:[4,5,6,7]},
    {material:"flRubber",indices:[3,2,1,0]});
  let last=0;
  for(const [top,mat] of [[.14,"flIron"],[.17,"pressGold"],[.53,"flPaintSteel"],
      [.56,"pressGold"],[.6,"flIron"],[.63,"pressGold"],[.76,"flSteel"],
      [.81,"flIron"],[.855,"flGlow"],[.883,"flIron"],[.904,"flLamp"],
      [.932,"flIron"],[.977,"flGlow"],[1,"flSteel"]]){
    const next=top===1?4:m.vertices.length;
    if(top!==1)m.vertices.push(...ring(top));
    for(let i=0;i<4;i++){
      const j=(i+1)%4;
      m.faces.push({material:mat,indices:[last+i,last+j,next+j,next+i]});
    }
    last=next;
  }
  return m;
}
