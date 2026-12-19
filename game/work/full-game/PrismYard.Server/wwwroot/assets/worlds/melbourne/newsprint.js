import {panel} from "../../depot/panel.js";
import {face,mesh} from "../../depot/geometry.js";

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

// The two end boards are the same size. On the west, the printers cut a
// walking route into a fan leaf. The scanner on the east lifts out its
// fork and files that piece under the grip.
function carbonLeaf(m,side,height,depth){
  const paper="pressPaper", gold="pressGold", bronze="pressBronze", red="pressRed";
  const scan=side>0,light=scan?"flGlow":paper,shade=scan?"flSteel":bronze;
  // All the ink lies on one plane, 1.8 mm above the original timber and
  // inside the lid. Work in metres along the board as seen from its curb.
  function print(mat,points){
    const area=points.reduce((sum,[u,v],i)=>{
      const [x,y]=points[(i+1)%points.length];
      return sum+u*y-x*v;
    },0);
    const vs=points.map(([u,v])=>[side*.499,v/height,-side*u/depth]);
    face(m,mat,area>0?vs:vs.reverse());
  }
  function line(mat,x,y,u,v,width){
    const half=width/(2*Math.hypot(u-x,v-y)),ds=(v-y)*half,dt=(x-u)*half;
    print(mat,[[x+ds,y+dt],[u+ds,v+dt],[u-ds,v-dt],[x-ds,y-dt]]);
  }

  const root=[-.025,1.218];
  const lobes=[[-.198,1.381],[-.202,1.421],[-.160,1.486],[-.098,1.508],
    [-.061,1.496],[-.023,1.441],[.012,1.506],[.080,1.521],[.152,1.490],
    [.195,1.44],[.204,1.388]];
  const inks=[shade,gold,light,gold,shade,light,gold,light,gold,shade];
  for(let i=0;i<inks.length;i++){
    if(scan && (i===4||i===5))continue;
    print(inks[i],[root,lobes[i],lobes[i+1]]);
  }
  print(scan?"flAluminium":red,[root,[-.058,1.151],[-.074,1.153],[-.049,1.203]]);
  if(scan){
    // The two missing wedges appear together in the sorting tray below.
    line("flGlow",-.022,1.278,-.022,1.410,.009);
    const remap=([x,y])=>[x+.12,y-.816];
    for(const i of [4,5])print(i===4?red:gold,[root,lobes[i],lobes[i+1]].map(remap));
    for(const x of [-.170,-.126,-.082])line("flAluminium",x,.379,x,.678,.014);
    line("flGlow",-.172,.714,-.078,.714,.017);
    line(shade,.038,.369,.160,.369,.016);
  }else{
    // Each reversed diamond is a printmaker's stop along the cut. The wood
    // between the neighbouring marks is the unprinted line of the route.
    line(gold,-.080,.355,-.020,.466,.025);
    line(gold,-.013,.482,.037,.566,.023);
    line(paper,.042,.584,.111,.677,.019);
    line(shade,.028,.570,-.103,.637,.020);
    for(const [x,y]of [[-.084,.348],[-.114,.643],[.120,.689]]){
      print(red,[[x-.030,y],[x,y+.028],[x+.030,y],[x,y-.028]]);
      print(paper,[[x-.017,y+.036],[x+.017,y+.036],[x,y+.051]]);
    }
  }
}

export function streetPress(m,{w,h,d}){
  for(const side of [-1,1]){
    const plate=panel(m,([x,y,z])=>[x/w,y/h,side*z/d],side);
    carbonLeaf(m,side,h,d);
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
