import {box, face, instance, mesh, strut} from "../../depot/geometry.js";

// The plate faces the deck. West is on the visitor's right when looking south.
export function addPanDial(scene) {
  const dial = mesh("saffron-sluice-orientation-plate");
  const x = -29.50, z = -13.80;
  const point = (u,v,layer=0) => [x-u, 3.28+v*.88+layer*.47, z-v*.47+layer*.88];
  const patch = (paint,points,layer) => face(dial,paint,points.map(([u,v])=>point(u,v,layer)));
  const rect = (paint,l,b,r,t,layer) => patch(paint,[[l,b],[l,t],[r,t],[r,b]],layer);
  const line = (paint,a,b,width,layer) => strut(dial,paint,point(...a,layer),point(...b,layer),width);
  function rim(w,h,r) {
    return [[-w+r,-h],[-w,-h+r],[-w,h-r],[-w+r,h],[w-r,h],[w,h-r],[w,-h+r],[w-r,-h]];
  }
  for (const offset of [-.51,.51]) {
    box(dial,"bronzeDark",x+offset,3.09,z,.082,.18,.18);
    strut(dial,"copper",[x+offset,3.06,z+.072],point(-offset,.14,-.037),.047);
  }
  const edge = rim(.79,.35,.074);
  for (let i=0;i<edge.length;i++) {
    const a=edge[i], b=edge[(i+1)%edge.length];
    face(dial,"bronzeDark",[point(...a,-.048),point(...b,-.048),point(...b),point(...a)]);
  }
  patch("copper",edge,0);
  patch("bottle",rim(.759,.319,.061),.004);
  // A raised plan of the deck crossing brine pans, with the western gate line and a brass locator.
  rect("ivory",-.652,-.220,.188,.219,.009);
  for (let i=0;i<5;i++) {
    const u=-.627+i*.164;
    patch(i%2?"gaugeWater":"deepGlaze",[[u,-.193],[u+.034,.191],[u+.151,.191],[u+.122,-.193]],.014);
  }
  rect("bronzeDark",-.661,-.041,.215,.041,.017);
  rect("sunEdge",-.661,-.019,.215,.019,.022);
  for (const u of [-.608,-.494,-.149,-.037,.115]) rect("ivory",u,-.035,u+.011,.035,.025);
  patch("saffron",[[-.376,.001],[-.299,.079],[-.222,.001],[-.299,-.077]],.029);
  rect("nickel",.209,-.209,.235,.201,.016);
  for (const v of [-.147,0,.147]) {
    rect("bronzeDark",.188,v-.040,.255,v+.039,.022);
    rect("sunEdge",.179,v+.023,.264,v+.044,.025);
  }
  const letter=[[.34,.189],[.377,.059],[.427,.138],[.471,.059],[.511,.189]];
  for (let n=1;n<letter.length;n++) line("ivory",letter[n-1],letter[n],.024,.021);
  rect("sunEdge",.326,-.085,.531,-.046,.020);
  patch("saffron",[[.524,.001],[.640,-.066],[.524,-.131]],.025);
  for (const u of [-.706,.707]) for (const v of [-.253,.254]) {
    patch("nickel",[[u-.014,v-.012],[u-.014,v+.012],[u+.014,v+.012],[u+.014,v-.012]],.019);
  }
  return {...scene, meshes:[...scene.meshes,dial],instances:[...scene.instances,instance(dial.id,0,0,0)]};
}
