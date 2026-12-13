// WORLD-KESTREL-CARRIER · UX/UI 02. Empty suspended goods basket for the eastern yard.
import {mesh, strut} from "../../depot/geometry.js";

export function freightBasket(spanStart,spanEnd) {
  const model=mesh("kestrel-suspended-freight-basket");
  const axis=spanEnd.map((v,i)=>v-spanStart[i]);
  const run=Math.hypot(axis[0],axis[2]),ux=axis[0]/run,uz=axis[2]/run;
  const centre=spanStart.map((v,i)=>v+axis[i]*.22);
  const point=(u,y,v)=>[centre[0]+u*ux-v*uz,y,centre[2]+u*uz+v*ux];
  const bar=(material,a,b,width,depth=width)=>strut(model,material,point(...a),point(...b),width,depth);

  // The two grips follow the slope of this exact cable segment above the basket.
  for(const end of [-1,1]){
    const u=end*.25,y=centre[1]+axis[1]*u/run;
    bar("iron",[u,y+.07,-.09],[u,y+.07,.09],.16);
    bar("cable",[u,y,0],[u,centre[1]-.34,0],.09);
  }
  bar("pin",[-.34,centre[1]-.34,0],[.34,centre[1]-.34,0],.11);
  const yoke=4.06,lip=3.30,bed=2.23;
  bar("cable",[0,centre[1]-.34,0],[0,yoke+.075,0],.075);
  bar("iron",[-.77,yoke,0],[.77,yoke,0],.10);

  // The basket tapers below its rolled rim. Keep the side panels and the top open.
  for(const end of [-1,1]) {
    bar("iron",[end,bed-.01,-.52],[end,bed-.01,.52],.11);
    bar("cable",[end*1.12,lip,-.69],[end*1.12,lip,.69],.095);
    bar("carrierWear",[end*1.173,lip+.012,-.61],[end*1.173,lip+.012,.40],.040,.077);
    for(const side of [-1,1]) {
      bar("iron",[end,bed,side*.52],[end*1.12,lip,side*.69],.105);
      bar("pin",[end*.70,yoke,0],[end*1.08,lip,side*.65],.055);
    }
    // A diagonal brace on each end leaves the broad sides open to the light.
    bar("iron",[end,bed,-.51],[end*1.12,lip,.64],.063);
  }
  for(const side of [-1,1]) {
    bar("iron",[-1,bed,side*.52],[1,bed,side*.52],.14);
    bar("cable",[-1.12,lip,side*.69],[1.12,lip,side*.69],.13);
    bar("pin",[-1.06,bed+.43,side*.59],[1.06,bed+.43,side*.59],.060);
    for(const u of [-.53,0,.53])bar("iron",[u,bed,side*.52],[u*1.12,lip,side*.69],.072);
    // Paint is polished away in separate bands where crates drag over the lip.
    for(const [lo,hi] of [[-1.09,-.55],[-.40,.19],[.33,1.09]])
      bar("carrierWear",[lo,lip+.014,side*.76],[hi,lip+.014,side*.76],.046,.087);
  }
  for(let i=0;i<5;i++) {
    const v=(i-2)*.216;
    bar("agedOak",[-.99,bed+.008,v],[.99,bed+.008,v],.163,.068);
  }
  return model;
}
