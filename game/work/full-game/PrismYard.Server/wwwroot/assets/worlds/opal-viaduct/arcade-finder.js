import {box, face, instance, mesh, strut} from "../../depot/geometry.js";
import plan from "../../maps/opal-viaduct.json" with {type:"json"};

export function withArcadeFinder(scene) {
  const rail=plan.blocks.find(block=>block.id==="camera-viewing-rail");
  const frame=mesh("opal-north-arcade-finder");
  const {x,z,w,d,h}=rail;
  const stone=(paint,u,y,v,width,height,depth)=>box(frame,paint,x+u,y,z+v,width,height,depth);

  // Two limestone courses carry a narrow patinated sash. The view itself is open.
  stone("stoneShade",0,.09,0,w,.18,d);
  for(const side of [-1,1]) {
    stone("limestone",side*w/4,.58,0,w/2-.012,.80,d-.024);
    stone("slate",side*w/4,1.005,0,w/2-.014,.05,d+.012);
  }
  stone("springer",0,1.080,0,w,.10,d);
  const half=1.40, sill=h+.045, lintel=sill+1.56;
  for(const side of [-1,1]) {
    const u=side*(half+.038);
    stone("bronze",u,(sill+lintel)/2,0,.076,lintel-sill+.083,.099);
    stone("patina",u,(sill+lintel)/2,-.052,.037,lintel-sill,.012);
    for(const y of [sill+.09,lintel-.09]) {
      stone("finderBrass",u,y,-.062,.093,.128,.014);
      stone("iron",u,y,-.073,.026,.027,.011);
    }
  }
  for(const y of [sill,lintel]) {
    stone("bronze",0,y,0,2*half,.072,.095);
    stone("finderBrass",0,y,-.051,2*half,.018,.010);
  }
  // Engraved north elevation on a sloping panel below the opening.
  const onPanel=(u,v,lift=0)=>[x+u,.846+.74*v+.64*lift,z-.176+.64*v-.74*lift];
  const surface=(paint,width,height,lift)=>face(frame,paint,[
    onPanel(-width,-height,lift),onPanel(-width,height,lift),
    onPanel(width,height,lift),onPanel(width,-height,lift)]);
  surface("bronze",.97,.223,.071);
  surface("finderEnamel",.942,.198,.078);
  const line=(a,b,width,finish="nacre")=>strut(frame,finish,onPanel(...a,.086),onPanel(...b,.086),width);
  for(let bay=0;bay<4;bay++) {
    const center=-.586+bay*.306, radius=.133;
    line([center-radius,-.115],[center-radius,-.044],.014);
    for(let step=0;step<10;step++) {
      const arc=i=>[center+radius*Math.cos(i*Math.PI/10),-.044+.119*Math.sin(i*Math.PI/10)];
      line(arc(step),arc(step+1),.014);
    }
    line([center+radius,-.044],[center+radius,-.115],.014);
  }
  line([-.772,.119],[.521,.119],.016,"finderBrass");
  line([.627,-.088],[.627,.089],.018);
  line([.627,.089],[.774,-.088],.018);
  line([.774,-.088],[.774,.089],.018);
  for(const side of [-1,1]) {
    const u=side*.124, at=z-2.30;
    box(frame,"bronze",x+u,-.040,at,.101,.016,.275);
    box(frame,"finderBrass",x+u,-.028,at+.097,.081,.008,.049);
  }
  return {...scene,materials:{...scene.materials,finderBrass:{color:"#c9a567"},finderEnamel:{color:"#334e4e"}},
    meshes:[...scene.meshes,frame],instances:[...scene.instances,instance(frame.id,0,0,0)]};
}
