// Private cross-section trial. All dimensions in millimetres.
import {box as seamBox} from "../../depot/geometry.js";
function cornerSeams(m){
  const section=(material,x,y,z,w,h,d)=>
    seamBox(m,material,x/2100,y/1850,z/950,w/2100,h/1850,d/950);

  // A slim centre web connects the parcel to the receiver behind its dial.
  section("flIron",-113,1184,0,28,274,610);
  for(const front of [-1,1]){
    // Recess the right web behind the last knob. At its outer edge the web
    // overlaps the return by 7 mm and the receiver by 8 mm.
    section("flIron",803,1174,front*362,78,254,64);
    for(const end of [-1,1]){
      const width=end<0?107:214;
      const x=end*(1049-width/2);
      section("apShadow",x,995,front*431,width,544,86);
      section("apNickel",x,1273,front*431,width-2,20,84);
      // Flush outer fold. The recessed face keeps its tiny brass inlays.
      section("flSteel",end*1045,994,front*430,10,542,90);
      for(const u of end<0?[991]:[894,998]){
        const points=[[u-12,1233],[u+3,1233],[u+20,1200],[u+5,1200]]
          .map(([x,y])=>[end*x/2100,y/1850,front*474.9/950]);
        face(m,"apBrass",front===end?points.reverse():points);
      }
    }
  }
}
