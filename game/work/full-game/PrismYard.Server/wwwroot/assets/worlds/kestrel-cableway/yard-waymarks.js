import {box, face, instance, mesh, strut} from "../../depot/geometry.js";

// Viewed from inside the hall, the cabin lies to the left of the east doorway.
function carrierSign(model) {
  const x=8.70, z=6.42, y=1.86;
  box(model,"iron",x+.036,y,z,.084,.86,1.66);
  box(model,"kestrelSignCream",x-.013,y,z,.032,.80,1.60);
  box(model,"kestrelSignBlue",x-.035,y,z,.021,.735,1.534);
  const at=(u,v)=>[x-.057,y+v,z-u];
  const stroke=(u,v,a,b,width)=>strut(model,"kestrelSignCream",at(u,v),at(a,b),width,.018);
  // An inspection car hanging from two rollers, beside the diagonal exit arrow.
  for (const u of [-.51,-.25]) {
    box(model,"kestrelSignGold",x-.059,y+.212,z-u,.026,.085,.094);
    stroke(u,.18,-.38,.063,.028);
  }
  stroke(-.616,.263,-.134,.263,.022);
  stroke(-.60,.064,-.16,.064,.049);
  stroke(-.576,.046,-.555,-.17,.041);
  stroke(-.18,.046,-.199,-.17,.041);
  stroke(-.56,-.17,-.198,-.17,.05);
  stroke(-.55,-.045,-.204,-.045,.029);
  stroke(-.377,.049,-.377,-.042,.023);
  stroke(.542,-.211,.196,.18,.072);
  stroke(.195,.18,.192,-.046,.070);
  stroke(.195,.18,.414,.185,.070);
  for(const u of [-.718,.718]) for(const v of [-.305,.305])
    box(model,"pin",x-.051,y+v,z-u,.018,.029,.029);
}

function yardArrow(model,x,z,heading) {
  const sin=Math.sin(heading), cos=Math.cos(heading);
  const at=(u,v,y)=>[x+u*cos+v*sin,y,z-u*sin+v*cos];
  const surface=(paint,outline,y)=>face(model,paint,outline.map(([u,v])=>at(u,v,y)));
  const cut=(w,h,c)=>[[-w+c,-h],[-w,-h+c],[-w,h-c],[-w+c,h],[w-c,h],[w,h-c],[w,-h+c],[w-c,-h]];
  // Metal plates let the paint sit flat across the loose scree.
  surface("iron",cut(.38,.52,.065),-.019);
  surface("kestrelSignBlue",cut(.354,.492,.062),-.015);
  surface("kestrelSignCream",[[-.184,.052],[0,.354],[.184,.052]],-.010);
  surface("kestrelSignCream",[[-.063,-.185],[-.063,.056],[.063,.056],[.063,-.185]],-.010);
  surface("kestrelSignGold",[[-.19,-.350],[-.19,-.297],[.19,-.297],[.19,-.350]],-.010);
}

export function withYardWaymarks(scene) {
  const marks=mesh("kestrel-carrier-yard-waymarks");
  carrierSign(marks);
  const path=[[12.8,3.0],[16.65,3.45],[20.55,4.55],[24.05,6.48],[26.64,8.54],[28.1,10.7]];
  for(let i=0;i<path.length-1;i++) {
    const [x,z]=path[i], [nextX,nextZ]=path[i+1];
    yardArrow(marks,x,z,Math.atan2(nextX-x,nextZ-z));
  }
  const materials={...scene.materials,kestrelSignBlue:{color:"#284e56"},
    kestrelSignCream:{color:"#f4e4bf"},kestrelSignGold:{color:"#e1a849"}};
  return {...scene,materials,meshes:[...scene.meshes,marks],instances:[...scene.instances,instance(marks.id,0,0,0)]};
}
