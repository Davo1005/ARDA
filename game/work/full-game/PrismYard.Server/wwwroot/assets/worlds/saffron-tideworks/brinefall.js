import {box,instance,mesh} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

const ink="bfInk",sea="bfSea",bay="bfBay",tide="bfTide",mist="bfMist",foam="bfFoam";
const red="bfRed",orange="bfOrange",sun="bfSun",brass="bfBrass",screen="bfScreen";
const lights="bfLights",flag="bfFlag",beam="bfBeam",echo="bfEcho",alert="bfAlert";
const colours={
  [ink]:"#122838",[sea]:"#164755",[bay]:"#266976",[tide]:"#30a69d",[mist]:"#a3d4bc",
  [foam]:"#ffe8af",[red]:"#bd3941",[orange]:"#ff813a",[sun]:"#ffd363",[brass]:"#c48140",
  [screen]:"#0b2330",[lights]:"#ffe6a1",[flag]:"#ff5d39",[beam]:"#56e4d5",
  [echo]:"#9cfff1",[alert]:"#ff7350",bfGlass:"#9ae9c7",bfCap:"#f3b23c"
};
const materials=Object.fromEntries(Object.entries(colours).map(([id,color])=>[id,{color}]));

// A rescue sail, painted in the colours of the clinic's emergency lamp.
function crossing(p){
  const polygon=(mat,z,points)=>p.patch(mat,points.map(([x,y])=>[x,y,z]));
  p.rect(bay,0,.93,.455,3.19,1.184);
  p.rect(tide,0,.862,.456,3.19,.61);
  p.disk(sun,-.71,1.1,.457,.326,28);
  for(const [x,y,w] of [[-1.19,1.3,.58],[-1.04,1.25,.37],[.88,1.365,.55],[1.1,1.315,.44]])
    p.rect(foam,x,y,.458,w,.016);
  for(const [x,y,w] of [[-1.28,1.043,.63],[-.87,.909,.8],[1.16,1.031,.83],[.85,.956,.79]])
    polygon(sea,.459,[[Math.max(-1.595,x-w/2),.78],[x,y],[x+w/2,.78]]);
  p.rect(sea,0,.565,.46,3.19,.45);
  for(let i=0;i<6;i++){
    const w=.45-.05*i;
    p.rect(i%2?orange:sun,-.76+.04*Math.sin(i*4),.748-.062*i,.461,w,.021);
    p.rect(i%2?bay:tide,1.115-.068*(i%3),.72-.061*i,.461,.65-.071*i,.018);
  }
  // A lateen sail behind the mast and a smaller, pale foresail.
  polygon(ink,.462,[[-.51,.813],[.027,1.438],[.027,.8]]);
  polygon(orange,.463,[[-.458,.848],[-.006,1.378],[-.006,.843]]);
  polygon(red,.464,[[-.458,.848],[-.006,1.159],[-.006,.843]]);
  polygon(foam,.463,[[.071,.815],[.071,1.298],[.46,.835]]);
  polygon(mist,.464,[[.071,.815],[.071,.963],[.46,.835]]);
  p.rect(ink,.05,1.116,.466,.033,.752);
  polygon(flag,.467,[[.031,1.488],[-.21,1.436],[.031,1.383]]);
  polygon(ink,.465,[[-.52,.779],[.618,.795],[.414,.546],[-.353,.546]]);
  polygon(brass,.466,[[-.466,.739],[.536,.754],[.488,.7],[-.439,.695]]);
  for(const x of [-.22,0,.22])p.disk(lights,x,.644,.468,.035,10);
  for(const y of [.42,.504])for(let i=0;i<4;i++){
    const x=-.48+i*.235+(y>.46?.1:0);
    p.brace(mist,x,y,x+.101,y+.033,.019,.467);
    p.brace(mist,x+.101,y+.033,x+.205,y,.019,.467);
  }
  // The breakwater beacon is lit for the returning crew.
  polygon(ink,.462,[[1.166,.777],[1.202,1.159],[1.29,1.159],[1.331,.777]]);
  p.rect(foam,1.248,1.132,.464,.082,.092);
  p.rect(red,1.248,1.201,.464,.154,.04);
  p.rect(red,1.248,.912,.464,.125,.061);
}

// The machine plots two signals and marks the missing third in red.
function tracker(p){
  p.rect(screen,0,.93,.455,3.19,1.184);
  for(let i=-5;i<=5;i++)p.rect(sea,i*.26,.93,.456,.008,1.11);
  for(let i=-3;i<=3;i++)p.rect(sea,0,.93+i*.161,.456,3.11,.008);
  for(const r of [.21,.379,.53])p.band(tide,0,.93,r,r-.012,.458,.458,40);
  for(let i=0;i<24;i++){
    const a=i*Math.PI/12,c=Math.cos(a),s=Math.sin(a);
    p.brace(mist,.534*c,.93+.534*s,.57*c,.93+.57*s,i%6?.009:.022,.459);
  }
  p.patch(bay,[[0,.93,.46],[.288,1.353,.46],[.462,1.135,.46]]);
  p.brace(beam,0,.93,.46,1.136,.017,.462);
  p.disk(foam,0,.93,.464,.031,10);
  for(const [x,y] of [[-.268,1.084],[.241,.771]]){
    p.disk(ink,x,y,.462,.071,12);
    p.disk(echo,x,y,.464,.044,12);
  }
  for(const side of [-1,1]){
    const x=side*1.05;
    p.rect(ink,x,.93,.458,.75,.88);
    p.rect(bay,x,1.324,.459,.676,.026);
    p.rect(bay,x,.537,.459,.676,.026);
    for(let i=0;i<3;i++){
      const y=1.185-i*.253;
      if(side<0){
        p.rect(sea,x,y,.46,.657,.19);
        p.rect(i===2?red:tide,x-.235,y,.462,.102,.12);
        p.rect(i===2?brass:mist,x+.036,y+.03,.462,.32,.023);
        p.rect(bay,x-.031,y-.033,.462,.186,.022);
      }else{
        p.rect(sea,x,y,.46,.64,.1);
        if(i===2){
          for(const k of [-1,1])p.brace(alert,x-.075,y+k*.075,x+.075,y-k*.075,.041,.465);
        }else for(let j=0;j<7-i*2;j++)p.rect(beam,x-.248+j*.081,y,.463,.052,.054);
      }
    }
  }
}

export function lockerFace(m,b,side){
  const p=panel(m,([x,y,z])=>[-side*x/b.w,y/b.h,side*z],side);
  p.rect(ink,0,.93,.451,3.37,1.305);
  p.rect(brass,0,.93,.453,3.26,1.24);
  (side<0?crossing:tracker)(p);
  for(const x of [-1.655,1.655])for(const y of [.342,.927,1.521])p.disk("flSteel",x,y,.47,.019,8);
}

// Use the server block as a single square-cornered drip trap. Each collar
// replaces its section of the casing and stays within the tested foot margin.
export function withBrinefall(scene,plan){
  const {x,z,w,h,d}=plan.blocks.find(r=>r.id==="locker-drip-trap");
  const trap=mesh("locker-drip-trap");
  let bottom=0;
  for(const [top,mat] of [[.134,ink],[.193,brass],[.47,sea],[.53,ink],[.58,"bfCap"],
                         [.654,ink],[1.21,"bfGlass"],[1.305,ink],[1.36,"bfCap"],
                         [1.74,sea],[1.811,brass],[h,ink]]){
    box(trap,mat,0,(bottom+top)/2,0,w,top-bottom,d);
    bottom=top;
  }
  return {...scene,lockerFace,materials:{...scene.materials,...materials},
    meshes:[...scene.meshes,trap],instances:[...scene.instances,instance(trap.id,x,0,z)]};
}
