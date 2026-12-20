import {springEdges,springSeal} from "./springseal.js";
import {box,face} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

// File a duplicate of the missing drawer slip in the six-bay cabinet.
// The clerk seals it by hand. The reverse reader rejects punch three.
function stub(m,side){
  const centre=-.425+(side<0?1.48:2.48)*.85/6;
  const p=panel(m,([x,y,z])=>[centre+x/3.8,.508+y/1.85,side*z],side);
  const ink="lgInk",red="lgRed",gold="lgLatch",salt="lgSalt";
  p.rect(ink,0,0,.442,.479,1.24);
  for(const k of [-1,1]){
    p.rect(gold,k*.221,0,.446,.013,1.19);
    p.rect(gold,0,k*.582,.446,.44,.017);
  }
  if(side<0){
    p.rect("lgFold",0,.051,.451,.37,.818);
    p.rect(salt,0,.096,.455,.35,.7);
    for(let i=-3;i<4;i++){
      const x=i*.052;
      p.patch("lgFold",[[x-.026,-.356,.455],[x,-.399,.455],[x+.026,-.356,.455]]);
    }
    for(const k of [-1,1]){
      const x=k*.077;
      p.patch("lgOchre",[[x-.076,.225,.46],[x,.375,.46],[x+.076,.225,.46]]);
      p.patch(ink,[[x,.375,.464],[x+.076,.225,.464],[x+.038,.225,.464]]);
      p.brace(red,0,-.105,k*.088,-.338,.052,.46);
    }
    for(let i=0;i<3;i++)p.rect(ink,0,.153-i*.051,.46,.259-i*.027,.015);
    p.disk("cfSeal",0,-.111,.468,.117,16);
    p.band(gold,0,-.111,.081,.092,.471,.472,16);
    p.brace(salt,-.047,-.123,.047,-.095,.023,.477);
  }else{
    p.disk("lgGlass",0,.245,.451,.19,16);
    p.band("lgRead",0,.245,.132,.154,.458,.462,16);
    p.disk(ink,0,.245,.465,.097,12);
    p.disk("cfLens",0,.245,.472,.056,12);
    p.rect("lgGlass",0,-.222,.45,.387,.391);
    for(let i=0;i<4;i++){
      // On the far face, -X goes to the viewer's right.
      const x=(1.5-i)*.091;
      p.rect(ink,x,-.222,.454,.078,.344);
      if(i===2){
        for(const k of [-1,1])p.brace("cfReject",x-.033,-.222+k*.084,x+.033,-.222-k*.084,.024,.469);
      }else p.rect("cfPunch",x,-.222,.469,.049,.242);
    }
  }
}

function keepWidth(m,ratio){
  for(const v of m.vertices)v[0]=(v[0]+.5)*ratio-.5;
}

// Each binding is a solid continuation of its collision box. Partition
// the end face into flush strips so even grazing views see the real edge.
export function bindCase(build,key,block,index){
  const width=index===1?3.8:3.35;
  const m=build(key,{...block,w:width},index);
  if(index===1)for(const side of [-1,1])stub(m,side);
  const ratio=width/block.w;
  keepWidth(m,ratio);
  box(m,"lgRed",ratio/2,.5,0,1-ratio,1,1);
  m.faces.splice(-3,1);
  if(index===4){
    // Replace only the two broad sides of this binding with inset prints.
    m.faces.splice(-5,2);
    springEdges(m,block,ratio);
  }
  let y=0;
  for(const [top,mat] of [[.134,"lgInk"],[.19,"lgLatch"],[.61,"lgRed"],[.66,"lgSalt"],
                         [.71,"lgRed"],[.76,"lgSalt"],[.89,"lgRed"],[.92,"lgLatch"],[1,"lgInk"]]){
    if(index===4 && top>.61 && top<=.89){
      if(top===.89)springSeal(m,block,.61,top);
      y=top;
      continue;
    }
    // Recess the fox print behind the rolled lip. Keep the full outside
    // rectangle on the original plane so a grazing shot sees the same edge.
    if(mat==="lgRed" && top===.61){
      const x=.5-.0055/block.w;
      const at=(u,h,d=.5)=>[d,h,u];
      const outer=[at(-.5,y),at(-.5,top),at(.5,top),at(.5,y)];
      const inner=[at(-.373,.212,x),at(-.373,.594,x),at(.373,.594,x),at(.373,.212,x)];
      for(let i=0;i<4;i++){
        const j=(i+1)%4;
        face(m,mat,[outer[i],outer[j],inner[j],inner[i]]);
      }
      face(m,mat,inner);
    }else{
      face(m,mat,[[.5,y,-.5],[.5,top,-.5],[.5,top,.5],[.5,y,.5]]);
    }
    y=top;
  }
  return m;
}

export function fitDrawer(m,width){
  keepWidth(m,3.35/width);
}
