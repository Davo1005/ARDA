import {box, instance, mesh, strut} from "../../depot/geometry.js";
import lines from "../../frontlines.json" with {type:"json"};

// Dockside impact guard for the receiver. The outer edge of the folded steel
// follows the southwest corner of the existing cover, including at torso height.
export function withFender(scene) {
  const m=mesh("spindle-fender");
  m.decoration=true;
  const {x,z,w,d,h}=lines["cape-town"].cover[1];
  const west=x-w/2, south=z-d/2;
  const at=(dx,y,dz)=>[west+dx,y,south+dz];
  const plate=(mat,x0,y0,z0,x1,y1,z1)=>
    box(m,mat,...at((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),x1-x0,y1-y0,z1-z0);
  const shell="capeArt-rail", trim="capeArt-dustyIron", rubber="tmNight";
  const amber="tmGold", bolt="capeArt-saltPatina";

  // A foot on the lower ledge and a diagonal stay back to the sloping case.
  plate(rubber,.003,.454,.003,.146,.578,.151);
  plate(trim,.002,.535,.002,.147,.554,.152);
  strut(m,shell,at(.061,1.115,.061),at(.305,1.058,.317),.068,.083);
  strut(m,trim,at(.063,1.151,.063),at(.302,1.095,.316),.044,.016);
  plate(shell,0,.564,0,.082,h-.038,.082);
  plate(trim,0,h-.038,0,.092,h,.092);

  // The corner stays flush. Stripes and bolt heads sit inboard of the two
  // limiting planes so they cannot reduce the clear approach on either side.
  for(const westSide of [true,false]){
    const band=(mat,u0,y0,v0,u1,y1,v1)=>westSide
      ? plate(mat,v0,y0,u0,v1,y1,u1) : plate(mat,u0,y0,v0,u1,y1,v1);
    band(trim,.077,.59,.012,.102,1.238,.08);
    band(rubber,.086,.616,.009,.126,1.222,.036);
    for(const y of [.66,.97,1.18])band(bolt,.095,y,.006,.114,y+.019,.012);
    for(const y of [.721,.82,1.062])band(amber,.087,y,.005,.128,y+.051,.04);
  }
  return {...scene,meshes:[...scene.meshes,m],instances:[...scene.instances,instance(m.id,0,0,0)]};
}
