// Private study. Local dimensions in millimetres. Fold the blue material
// around each end of the crate, leaving both controls clear.
import {box as seamBox} from "../../depot/geometry.js";
function cornerSeams(m){
  for(const front of [-1,1]){
    for(const end of [-1,1]){
      const width=end<0?107:214;
      const x=end*(1049-width/2);
      const band=(material,y,h,n)=>{
        seamBox(m,material,x/2100,y/1850,front*443/950,(width-2*n)/2100,h/1850,(62-2*n)/950);
      };
      band("apShadow",995,544,0);
      band("apNickel",1273,20,1);
      // Copper return tabs echo the hardware beside the side handles.
      const tabs=end<0?[991]:[894,998];
      for(const u of tabs){
        const points=[[u-12,1233],[u+3,1233],[u+20,1200],[u+5,1200]]
          .map(([x,y])=>[end*x/2100,y/1850,front*474.9/950]);
        face(m,"apBrass",front===end?points.reverse():points);
      }
    }
  }
}
