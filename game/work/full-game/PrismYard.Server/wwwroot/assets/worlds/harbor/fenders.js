import {box,mesh} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

const tar="quayRubber", cream="quayEnamel", sea="quayChart", gold="quayPin";
const red="quayAlarm", cyan="quayLens", metal="quayCase", shade="quayRim";
export const fenderMaterials={
  [tar]:{color:"#14202a"},[cream]:{color:"#fff0c3"},[sea]:{color:"#105269"},
  [gold]:{color:"#ffb532"},[red]:{color:"#ff3d23"},[cyan]:{color:"#52f0ff"},
  [metal]:{color:"#697583"},[shade]:{color:"#273546"}
};

// Single shared boundary between the rubber, iron shoe and signal bands.
// The two faces inside each joint can never be seen.
export function dockFender(index){
  const m=mesh("frontline-screen-"+index);
  const bands=index===8
    ? [[.11,metal],[.24,tar],[.32,gold],[.36,tar],[.4,cream],[.7,sea],[.76,cream],[.81,tar],[.9,gold],[1,tar]]
    : [[.1,shade],[.21,metal],[.265,red],[.34,tar],[.72,shade],[.77,cyan],[.84,tar],[.94,red],[1,metal]];
  let bottom=0;
  for(const [top,mat] of bands){
    box(m,mat,0,(bottom+top)/2,0,1,top-bottom,1);
    if(top<1)m.faces.pop();
    if(bottom>0)m.faces.splice(top<1?-1:-2,1);
    bottom=top;
  }
  return m;
}

// Two hand-painted courses skirt the shoal. A tiny cutter in the centre
// of the life ring identifies the unmonitored route to the water pump.
export function paintCrossing(m,b){
  for(const side of [-1,1]){
    const p=panel(m,([x,y,z=.459])=>[side*x/b.w,y/b.h,side*z],1);
    const y=.544*b.h;
    p.disk(sea,0,y,.425,.215,20);
    p.patch(cream,[[-.143,y-.046],[.153,y-.046],[.094,y-.103],[-.082,y-.103]]);
    p.brace(gold,-.009,y-.05,-.009,y+.164,.013,.46);
    p.patch(cream,[[-.029,y+.14],[-.029,y-.022],[-.134,y-.022]]);
    p.patch(gold,[[.012,y+.109],[.114,y-.022],[.012,y-.022]]);
    for(const sign of [-1,1]){
      const x=sign*.5;
      p.rect(tar,x,y,.422,.151,.87);
      p.rect(sea,x,y,.43,.13,.844);
      const course=[[-.024,-.333],[.025,-.174],[-.022,-.02],[.026,.156],[-.017,.323]];
      for(let i=0;i<course.length;i++){
        const [u,v]=course[i];
        if(i){
          const [a,c]=course[i-1];
          p.brace(cream,x+sign*a,y+c,x+sign*u,y+v,.014,.44);
        }
        p.disk(i===0?cream:gold,x+sign*u,y+v,.449,i===4?.036:.025,8);
      }
      for(const v of [-.138,-.112])p.brace(cyan,sign*.079,y+v,sign*.015,y+v-.01,.012,.458);
    }
  }
  return m;
}

// The scanner is bolted to the west face of the north net locker.
// The pine wall ends at -1.18 m and the solid boundary is -1.20 m.
export function netWatch(){
  const m=mesh("harbor-net-watch");
  const p=panel(m,([x,y,z])=>[-z,y,x],1);
  const y=.928;
  p.rect(tar,0,y,1.181,.954,.824);
  p.rect(metal,0,y,1.183,.884,.748);
  p.rect(shade,0,y,1.185,.821,.68);
  for(const sign of [-1,1]){
    p.rect(tar,sign*.619,y,1.182,.205,.692);
    for(let j=-3;j<=3;j++)p.rect(j===2?red:metal,sign*.619,y+j*.084,1.185,.138,.042);
    for(const v of [-.312,.312])p.disk(cream,sign*.388,y+v,1.188,.021,8);
    p.brace(red,sign*.61,y-.352,sign*.61,.271,.027,1.19);
    p.brace(red,sign*.61,.271,sign*.304,.271,.027,1.19);
  }
  for(const [mat,r,z] of [[tar,.312,1.187],[metal,.262,1.189],[cyan,.213,1.191],
                          [sea,.173,1.193],[tar,.126,1.195],[red,.069,1.197]])
    p.disk(mat,0,y,z,r,20);
  p.disk(cream,-.074,y+.082,1.199,.031,10);
  p.rect(tar,0,.303,1.192,.617,.162);
  for(let i=0;i<13;i++)p.rect(i%4===0?red:cream,(i-6)*.041,.303,1.195,.021,i%3===1?.104:.064);
  return m;
}
