import {mesh, instance, box} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";
import lines from "../../frontlines.json" with {type:"json"};
import {fourfoldKey} from "./fourfold.js";

// Two counter faces share the petals of the clockmaker's key. The outline is
// clipped like a stamped plate, with an exposed screw at each folded corner.
const ink="flRubber", iron="flSteel", copper="flCopper", brass="ffBrass",
  ivory="ffIvory", green="clock-deepgreen", red="clock-lacquer", cream="clock-enamel";

function plate(p,y,w,h){
  const cut=(mat,layer,width,height)=>{
    const a=width/2,b=height/2,d=.035;
    p.patch(mat,[[-a+d,y-b],[a-d,y-b],[a,y-b+d],[a,y+b-d],
      [a-d,y+b],[-a+d,y+b],[-a,y+b-d],[-a,y-b+d]].map(([u,v])=>[u,v,layer]));
  };
  cut(ink,0,w,h);
  cut(copper,1,w-.012,h-.012);
  cut(brass,2,w-.035,h-.035);
  cut(green,3,w-.045,h-.045);
  for(const i of [-1,1])for(const j of [-1,1]){
    const u=i*(w/2-.052),v=y+j*(h/2-.052);
    p.disk(ink,u,v,4,.019,8);
    p.disk(brass,u,v,5,.014,8);
    p.brace(ink,u-.008,v-.005,u+.008,v+.005,.006,6);
  }
}

function relayEnd(m,b){
  const north=b.z+b.d/2;
  // The slip counter above the lip has its own movement in the tour.
  // Leave its whole middle free of static plates, screws and piping.
  const p=panel(m,([u,v,d])=>[b.x-u,v,north-.018+d*.001],1);
  plate(p,.87,.54,.612);
  p.disk(ink,0,.87,4,.216,24);
  p.band(copper,0,.87,.209,.194,5,7,24);
  p.disk(cream,0,.87,6,.19,20);
  p.disk(green,0,.87,7,.18,20);
  // The red stud points to four, where the fourth petal belongs.
  for(let i=0;i<12;i++){
    const a=i*Math.PI/6;
    p.disk(i===4?"flLamp":ivory,.164*Math.sin(a),.87+.164*Math.cos(a),9,i===4?.016:.006,8);
  }
  fourfoldKey((mat,points)=>p.patch(mat,points.map(([u,v])=>[u*.132,.87+v*.132,10])),"keyway");
  for(const k of [-1,1]){
    const x=k*.236;
    p.rect(ink,x,1.409,1,.045,.341);
    p.rect(brass,x,1.409,3,.03,.338);
    for(const y of [1.262,1.55])p.disk(iron,x,y,5,.012,8);
    p.rect(copper,x,1.409,5,.016,.181);
  }
}

function punchEnd(m,b){
  const west=b.x-b.w/2;
  const p=panel(m,([u,v,d])=>[west+.0078-d*.00054,v,b.z-u],1);
  // A duplicate ticket hangs from a brass crimp. Its fourth punched eye
  // is the same warm signal as the fourth short pulse on the long panel.
  plate(p,.862,.487,.591);
  p.rect(ink,0,.873,4,.298,.463);
  p.rect(cream,0,.879,5,.268,.424);
  for(let i=0;i<8;i++){
    const x=-.134+i*.0335;
    p.patch(cream,[[x,.668,5],[x+.016,.641,5],[x+.034,.668,5]]);
  }
  p.rect(copper,0,1.098,6,.316,.045);
  p.rect(brass,0,1.11,7,.34,.018);
  p.rect(red,0,1.032,6,.234,.027);
  p.disk(green,0,.892,6,.117,18);
  fourfoldKey((mat,points)=>p.patch(mat,points.map(([u,v])=>[u*.096,.892+v*.096,9])),"keyway");
  for(let i=0;i<4;i++){
    const u=-.093+i*.062;
    p.disk(i===3?red:copper,u,.717,6,.026,10);
    p.disk(i===3?"flLamp":ink,u,.717,7,.017,10);
  }
  // Hinged die and its short pressing lever above the ticket.
  plate(p,1.447,.466,.39);
  p.disk(ink,0,1.447,4,.126,16);
  p.disk(copper,0,1.447,5,.112,16);
  p.disk(iron,0,1.447,6,.089,12);
  p.brace(ink,-.071,1.505,.112,1.361,.071,7);
  p.brace(brass,-.071,1.505,.112,1.361,.047,8);
  p.brace(red,.048,1.411,.112,1.361,.052,9);
  p.disk(ink,-.071,1.505,9,.027,8);
  p.disk(ivory,-.071,1.505,10,.014,8);
}

export function withPorterPlates(scene){
  const m=mesh("rosevault-bellflower");
  m.decoration=true;
  const [punch,relay]=lines.yerevan.cover.slice(5,7);
  // The retaining strips follow the actual edges at pulse height. Only
  // the narrow rim crosses the dial. Keep the hour hand and the key free.
  for(const side of [-1,1]){
    box(m,iron,relay.x+side*(relay.w/2-.025),1.21,relay.z,.05,.006,relay.d);
    box(m,iron,punch.x+side*(punch.w/2-.018),1.21,punch.z,.036,.006,punch.d);
  }
  box(m,brass,relay.x,1.21,relay.z+relay.d/2-.01,relay.w-.10,.006,.02);
  relayEnd(m,relay);
  punchEnd(m,punch);
  return {...scene,meshes:[...scene.meshes,m],instances:[...scene.instances,instance(m.id,0,0,0)]};
}
