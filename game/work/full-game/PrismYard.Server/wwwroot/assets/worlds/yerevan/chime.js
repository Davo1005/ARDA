import {fourfoldKey,fourfoldMaterials} from "./fourfold.js";
import {mesh,instance} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";
import lines from "../../frontlines.json" with {type:"json"};

const ink="flRubber",iron="flSteel",steel="flAluminium",copper="flCopper",jade="flGlazedDark",
  gold="flChalk",light="flGlow",red="flLamp",ivory="flSignal";

// The porters' radio and the sorting arm hold matching brass clock tokens.
// Use metres for the dial so the long faces of both housings keep it round.
// Local X runs right to left on the positive face.
function clockToken(m,rims,side,block,x,y,z,r){
  const project=([u,v,d])=>[x-side*u*r/block.d,y+v*r/block.h,side*d];
  const p=panel(m,project,side),rim=panel(rims,project,side);
  rim.band(ink,0,0,1.1,1.02,z-.018,z,12);
  rim.band(copper,0,0,1.02,.88,z,z+.008,12);
  p.disk(gold,0,0,z+.009,.88,12);
  p.disk(ink,0,0,z+.012,.75,12);
  for(const sign of [-1,1])p.rect(ivory,.62*sign,0,z+.015,.14,.1);
  p.rect(ivory,0,.26,z+.016,.145,.77);
  p.brace(red,0,0,.46,-.266,.19,z+.017);
  p.disk(gold,0,0,z+.02,.136,6);
}

function keyFace(m,side,block,x,y,z,radius,kind){
  const p=panel(m,([u,v])=>[x-side*u*radius/block.d,y+v*radius/block.h,side*z],side);
  fourfoldKey((mat,points)=>p.patch(mat,points),kind);
}

function receiver(m,rims,side,block){
  const p=panel(m,([x,y,d])=>[x,y,side*d],side);
  // The key is engraved inside the original radio glass, beside the three bands.
  keyFace(m,side,block,.046,.798,.39685,.081,"crew");
  // The duplicate on the lower red chest reads beside the clock in the crouched inspection.
  keyFace(m,side,block,.22+side*.148,.403,.45135,.112,"crew");
  // A leather strap holds the clock token between the two packing straps.
  p.rect(ink,-.27,.768,.44,.196,.252);
  p.rect(jade,-.27,.768,.444,.181,.231);
  p.rect(copper,-.27,.871,.448,.049,.091);
  p.rect(gold,-.27,.88,.452,.026,.022);
  clockToken(m,rims,side,block,-.27,.746,.461,.186);

  p.rect(ink,.146,.633,.403,.312,.09);
  // Leave the three lit bands alone. A slack lead splices the two outer
  // terminals below the centre jack, with a white tape repair by the knot.
  const cable=[[-.237,.662],[-.2,.607],[-.125,.593],[-.063,.656],[.045,.63],
    [.072,.587],[.19,.579],[.241,.594],[.27,.63]];
  for(const [colour,w,z] of [[ink,.028,.45],[copper,.018,.455],[gold,.007,.458]]){
    for(let i=1;i<cable.length;i++)p.brace(colour,...cable[i-1],...cable[i],w,z);
  }
  for(const x of [.045,.12,.27]){
    p.disk(iron,x,.632,.462,.031,8);
    p.disk(x===.12?steel:gold,x,.632,.467,.023,8);
    p.rect(ink,x,.632,.469,.021,.009);
  }
  p.brace(ivory,-.111,.593,-.093,.628,.019,.464);
  for(const x of [.014,.286])p.rect(steel,x,.777,.402,.008,.125);
}

function sorter(m,rims,side,block){
  const p=panel(m,([x,y,d])=>[x,y,side*d],side);
  // The separated fourth petal hangs over the original solid gearbox face.
  keyFace(m,side,block,-.035,.651,.26385,.143,"seized");
  // The arm stalls above the orange bed. Keep the original pivot and the
  // trace on the plinth exposed, with a second, interrupted trace on the arm.
  p.patch(ink,[[-.112,.891,.408],[.093,.791,.408],[.075,.689,.408],[-.13,.789,.408]]);
  for(const [x,y] of [[-.095,.82],[-.067,.806],[-.039,.792],[.017,.765],[.045,.751],[.073,.737]])
    p.brace(light,x-.004,y-.022,x+.004,y+.022,.012,.415);
  p.brace(red,-.019,.78,-.004,.772,.009,.419);
  p.disk(ink,.161,.725,.428,.041,10);
  p.disk(iron,.161,.725,.431,.032,8);
  p.rect(light,.161,.725,.434,.029,.014);
  for(const sign of [-1,1]){
    const x=.162+sign*.09;
    p.brace(steel,.162+sign*.028,.694,x,.636,.022,.426);
    p.brace(gold,x,.636,.162+sign*.049,.577,.02,.43);
    p.rect(ink,x,.636,.434,.023,.037);
    p.rect(red,x,.636,.436,.015,.019);
  }
  clockToken(m,rims,side,block,.162,.607,.441,.15);
}

export function withClockSignal(scene){
  const meshes=[...scene.meshes],instances=[...scene.instances];
  const fittings=[];
  for(const [i,name,install] of [[0,"radio",receiver],[1,"sorter",sorter]]){
    const block=lines.yerevan.cover[i],{x,z,d,w,h}=block,m=mesh("rosevault-"+name),rims=mesh(m.id+"-bezels");
    for(const side of [-1,1])install(m,rims,side,block);
    meshes.push(m,rims);
    fittings.push(instance(m.id,x,0,z,Math.PI/2,[d,h,w]),instance(rims.id,x,0,z,Math.PI/2,[d,h,w]));
  }
  const [radio,receiverBezels,sortingArm,armBezels]=fittings;
  // Keep the small brass profiles near their surrounding station geometry in the vertex buffer.
  function beside(mesh,...parts){
    const index=instances.findIndex(site=>site.mesh===mesh);
    instances.splice(index<0?instances.length:index,0,...parts);
  }
  beside("rose-stone-arcade",radio);
  beside("yerevan-station-street",sortingArm);
  beside("shut-carriage-and-passengers",receiverBezels);
  beside("yerevan-clockmakers-room",armBezels);
  return {...scene,materials:{...scene.materials,...fourfoldMaterials},meshes,instances};
}
