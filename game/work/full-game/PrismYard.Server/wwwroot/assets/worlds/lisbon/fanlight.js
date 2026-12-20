import {box,mesh,strut} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

// Follow the 44 cm stone foot up the four edges of the existing stop.
// Keep the glass and the two street emblems clear, even when the lamp lights.
export function fanlight(x,z){
  const frame=mesh("fanlight-frame");
  frame.decoration=true;
  const iron="hlSling",gold="hoistBrass",blue="hoistGlaze",red="hlLock";
  for(const i of [-1,1])for(const j of [-1,1]){
    const u=x+i*.21,v=z+j*.21;
    box(frame,i<0?"hlCut":red,u,1.76,v,.014,2.8,.014);
    box(frame,gold,u,.421,v,.019,.122,.019);
    box(frame,gold,u,3.116,v,.019,.105,.019);
    strut(frame,iron,[u,3.16,v],[x+i*.14,3.225,z+j*.14],.018);
  }
  for(const [a,b] of [[1,0],[0,1],[-1,0],[0,-1]]){
    const at=(u,y,d)=>[x+a*u+b*d,y,z+b*u-a*d];
    const trim=panel(frame,([u,y,k])=>at(u,y,.211+k*.001),-1);
    const accent=b===1?red:gold;
    for(const [y,h,mat] of [[.49,.036,"hlCut"],[1.8,.014,gold],[2.025,.025,iron],[3.14,.032,"hlCut"]]){
      box(frame,mat,...at(0,y,.21),a?.408:.012,h,a?.012:.408);
    }
    for(const sign of [-1,1]){
      // Short diamond at the shoe and a fluted fan above the sight line.
      const u=sign*.206;
      trim.brace(iron,u,.5,0,.87,.021,1);
      trim.brace(gold,u,.7,0,.87,.012,2);
      trim.brace(iron,u,2.65,0,2.94,.021,1);
      trim.brace(gold,u,2.83,0,2.94,.012,2);
      for(let i=0;i<2;i++){
        const l=i*sign*.1,r=l+sign*.095;
        trim.patch(i?iron:blue,[[0,2.94,1],[l,3.13,1],[r,3.13,1]]);
        trim.brace(accent,0,2.94,r,3.13,.013,3);
      }
    }
    for(const y of [.87,2.94]){
      trim.disk(blue,0,y,4,.052,4);
      trim.disk(accent,0,y,5,.037,4);
      trim.disk("hoistBone",0,y,6,.012,4);
    }
  }
  // Porters mark the blocked lines with blue enamel. The narrow return
  // strip catches the lower sight line without closing the glass.
  box(frame,blue,x,1.979,z-.21,.408,.008,.006);
  box(frame,blue,x,1.21,z+.21,.408,.008,.006);
  box(frame,blue,x,1.212,z-.21,.408,.012,.006);
  // Porters join the south rails below the signal. The wider right
  // upright stays visible on the walk along the clinic wall.
  box(frame,blue,x-.163,1.891,z-.21,.014,.168,.006);
  box(frame,blue,x+.163,1.891,z-.21,.016,.168,.006);
  return frame;
}
