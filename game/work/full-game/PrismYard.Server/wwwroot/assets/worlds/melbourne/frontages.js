import {box, face, mesh, strut} from "../../depot/geometry.js";
import {sign} from "./arcade.js";

// A window sits behind the face of the wall. Its glass, sill and soffit occupy
// different planes, so their apparent thickness changes as a player passes.
function recessedWindow(model, x, z, side, width, sill, top, panes) {
  const depth=.32, back=z-side*depth;
  const left=x-width/2, right=x+width/2;
  face(model,"jambShade",[[left,sill,z],[left,sill,back],[left,top,back],[left,top,z]]);
  face(model,"jambSun",[[right,sill,back],[right,sill,z],[right,top,z],[right,top,back]]);
  face(model,"jambShade",[[left,top,z],[left,top,back],[right,top,back],[right,top,z]]);
  box(model,"sandstone",x,sill-.06,z-side*.10,width+.13,.12,.47);
  for(let i=0;i<panes;i++) {
    const span=width/panes, cx=left+(i+.5)*span;
    box(model,i%2===0?"bluePane":"shopGlass",cx,(sill+top)/2,back,span,top-sill,.04);
    const edge=cx-span/2, barY=sill+(top-sill)*.68, glassZ=back+side*.030;
    // The plane of upper glass picks up sky; the lower area reads as a dark interior.
    face(model,"skyPane",[[edge,barY,glassZ],[edge,top,glassZ],
      [edge+span,top,glassZ],[edge+span,barY+.15,glassZ]]);
    box(model,"green",edge+.025,(top+sill)/2,back+side*.073,.05,top-sill,.085);
  }
  box(model,"patina",x,sill+(top-sill)*.68,back+side*.074,width,.058,.10);
}

// These two wings are part of the original collision blocks. Their recessed
// glazing never extends into the six-metre centre door.
export function arcadeFront(model, b, side) {
  const end=b.z+side*b.d/2, outer=end+side*.035;
  const centred=(material,cx,y,offset,w,h,d)=>box(model,material,cx,y,end+side*offset,w,h,d);
  const bay=b.w/2;
  centred("blueTile",b.x,.33,-.17,b.w,.66,.38);
  centred("sandstone",b.x,.72,-.07,b.w,.16,.51);
  for(let i=0;i<2;i++) {
    const middle=b.x+(i-.5)*bay;
    const window=bay-.45;
    recessedWindow(model,middle,outer,side,window,.82,3.03,3);
    centred("sandstone",middle,3.14,-.15,bay,.23,.47);
    centred("brick",middle,4.35,-.24,bay,2.18,.41);
    const friezeWidth=bay-.38, shoulder=middle-friezeWidth/2;
    for(let tile=0;tile<7;tile++) {
      const cx=shoulder+(tile+.5)*friezeWidth/7;
      const y=3.62+.26*Math.sin((tile+.5)*Math.PI/7);
      centred("sandstone",cx,y,.006,friezeWidth/7-.024,.23,.19);
    }
  }
  for(const dx of [-b.w/2+.15,0,b.w/2-.15]) {
    const cx=b.x+dx;
    centred("brick",cx,2.97,-.17,.36,5.22,.44);
    centred("sandstone",cx,.39,-.055,.46,.75,.56);
    centred("jambSun",cx,1.02,-.05,.39,.11,.55);
    centred("sandstone",cx,3.22,.035,.51,.18,.59);
  }
  centred("cornice",b.x,5.14,-.03,b.w+.10,.26,.46);
  centred("sandstone",b.x,5.36,.05,b.w+.18,.12,.52);
  centred("copper",b.x,5.48,.10,b.w+.24,.07,.56);
  // Cantilevered street awning with a dark underside and a turned copper lip.
  const outerZ=end+side*1.37;
  const left=b.x-b.w/2,right=b.x+b.w/2;
  const canopy=[[left,3.47,end],[right,3.47,end],[right,3.29,outerZ],[left,3.29,outerZ]];
  face(model,"patina",canopy);
  face(model,"verandaShade",canopy.toReversed().map(([x,y,z])=>[x,y-.075,z]));
  box(model,"copper",b.x,3.25,outerZ,b.w+.08,.12,.10);
  for(const dx of [-b.w*.37,b.w*.37]) {
    const cx=b.x+dx;
    strut(model,"ink",[cx,2.66,end],[cx,3.22,outerZ-side*.12],.085);
    strut(model,"patina",[cx,3.06,end],[cx,3.26,outerZ-side*.48],.06);
  }
  if(b.id==="arcade-east" && side===-1){
    // From the tram square only the east shop wing is straight ahead.
    // Its hanging enamel sign points left, under the neighbouring arch.
    const x=b.x+.61, z=outerZ+.17, y=2.84;
    for(const dx of [-.81,.81])strut(model,"patina",[x+dx,y+.23,z],[x+dx,3.31,z],.036);
    box(model,"green",x,y,z,2.37,.42,.07);
    sign(model,"ARCADE",.058,(u,v)=>[x+.25+u,y+v,z-.041]);
    const arrow=[[-1.06,0],[-.83,.13],[-.83,-.13]];
    face(model,"gold",arrow.map(([u,v])=>[x+u,y+v,z-.046]));
    box(model,"gold",x-.7,y,z-.046,.29,.10,.014);
  }
}

// Viewed across the raised gallery, these are open clerestory bays through
// the east shop wing. The lower masonry stays on the collision footprint.
export function galleryShopWing(model, b) {
  const street=b.x+b.w/2, hall=b.x-b.w/2, width=b.d/6;
  box(model,"blueTile",b.x,.52,b.z,b.w,1.04,b.d-.84);
  box(model,"sandstone",b.x,b.h-.27,b.z,b.w,.54,b.d-.84);
  for(const side of [-1,1]){
    box(model,"brick",b.x,b.h/2,b.z+side*(b.d/2-.58),b.w,b.h,.32);
  }
  for(let bay=0;bay<6;bay++){
    const z=b.z-b.d/2+(bay+.5)*width, seam=z-width/2;
    // Deep side jambs and the full-height central party wall make the
    // perspective legible at a shallow angle or straight across the street.
    if(bay>0){
      box(model,"brick",street-.30,2.91,seam,.60,4.12,.32);
      box(model,"cornice",street-.15,3.61,seam,.38,.15,.47);
      box(model,"sandstone",hall+.12,4.44,seam,.24,1.39,.16);
      if(bay===3)box(model,"sandstone",b.x,2.54,seam,b.w-.28,3,.18);
    }
    box(model,"sandstone",street-.08,1.11,z,.47,.16,width-.04);
    box(model,"patina",street-.10,3.65,z,.38,.13,width-.10);
    box(model,"jambShade",street-.30,4.98,z,.60,.16,width);
    // Toplights tilt into the shops, leaving long sightlines beneath the glass.
    const inner=street-.39, outer=street-.15, lead=z-width/2+.19, trail=z+width/2-.19;
    face(model,"skyPane",[[inner,4.97,lead],[inner,4.97,trail],
      [outer,4.67,trail],[outer,4.67,lead]]);
    strut(model,"patina",[outer,4.67,lead],[outer,4.67,trail],.052);
    if(bay%2===0)box(model,"green",street-.29,3.00,z,.11,3.78,.047);
    // The work benches sit behind the opening; their brass task lamps and
    // folded paper repeat the book, tea and print colours of the arcade.
    const counter=street-1.36;
    box(model,"green",counter,1.42,z,.70,.65,width-.83);
    box(model,"sandstone",counter,1.78,z,.88,.095,width-.65);
    for(let stack=0;stack<3;stack++) {
      const n=2+(bay+stack)%3, cz=z+(stack-1)*.58;
      for(let sheet=0;sheet<n;sheet++)box(model,sheet===n-1?["jade","plum","coral"][bay%3]:"chalk",
        counter+.14,1.855+sheet*.048,cz,.53,.045,.41);
    }
    const lampZ=z+.84;
    strut(model,"patina",[counter,1.82,lampZ],[counter,2.44,lampZ],.055);
    strut(model,"patina",[counter,2.41,lampZ],[counter+.27,2.66,lampZ],.05);
    box(model,"gold",counter+.28,2.60,lampZ,.31,.13,.34);
    if(bay===1||bay===4){
      // Enamel blades turn the names perpendicular to the corridor. A clear
      // bay beside each blade still lets the player see the actual hall ribs.
      const name=bay===1?"TEA":"INK", back=street-2.06;
      strut(model,"green",[back,5.12,z],[back,4.62,z],.075);
      box(model,"green",back,4.41,z,.11,.46,1.28);
      sign(model,name,.064,(u,v)=>[back+.062,4.41+v,z+u]);
    }
    box(model,"patina",hall+.12,4.87,z,.24,.12,width);
  }
}

function fanlight(model,x,z,width,spring,rise) {
  // Segmental brick arch with separate intrados and voussoirs around an inset fanlight.
  const outer=.29, segments=15;
  const point=(a,r,h,depth)=>[x+r*Math.cos(a),spring+h*Math.sin(a),z+depth];
  const center=[x,spring,z+.24];
  for(let i=0;i<segments;i++){
    const a=Math.PI*i/segments,b=Math.PI*(i+1)/segments;
    face(model,"skyPane",[center,point(a,width/2,rise,.24),point(b,width/2,rise,.24)]);
    const arch=[point(a,width/2,rise,0),point(b,width/2,rise,0),
      point(b,width/2+outer,rise+outer,0),point(a,width/2+outer,rise+outer,0)];
    face(model,i%3===0?"sandstone":"jambSun",arch);
    face(model,"jambShade",[arch[0],arch[1],point(b,width/2,rise,.25),point(a,width/2,rise,.25)]);
    if(i%3===0) strut(model,"green",center,point(a,width/2,rise,.19),.06);
  }
}

function pressHouse(model,x,front,width,height) {
  // A narrow street-facing workshop. The sawtooth roof and three press-room windows
  // line up with the arcade exit, with two smaller neighbours closing the street edge.
  const depth=5.5, back=front+depth;
  box(model,"brick",x,height/2,front+depth/2+.24,width,height,depth-.48);
  box(model,"blueTile",x,.4,front+.05,width,.80,.25);
  const bay=width/3;
  for(let i=0;i<3;i++) {
    const cx=x+(i-1)*bay,w=bay-.53;
    recessedWindow(model,cx,front,-1,w,.88,3.17,3);
    box(model,"brick",cx,3.56,front+.14,bay,.68,.29);
    recessedWindow(model,cx,front,-1,w,4.01,5.61,3);
    fanlight(model,cx,front-.09,w,5.61,.79);
    for(const edge of [-1,1]) {
      box(model,"umber",cx+edge*(bay/2-.13),3.57,front+.04,.27,6.54,.40);
    }
  }
  box(model,"sandstone",x,3.88,front-.035,width+.21,.19,.51);
  box(model,"green",x,3.52,front-.06,4.4,.50,.18);
  sign(model,"PRESS",.068,(u,v)=>[x+u,3.52+v,front-.156]);
  // A platen, rollers and a belt wheel sit on a footed press bed in the display.
  box(model,"green",x,1.09,front+.06,2.62,.14,.21);
  for(const dx of [-.99,.99])box(model,"ink",x+dx,.96,front+.07,.16,.22,.17);
  for(const dx of [-.29,.29])strut(model,"patina",[x+dx,1.15,front+.03],[x,1.96,front+.03],.105);
  strut(model,"copper",[x+.14,1.72,front+.01],[x+1.02,1.43,front+.01],.08);
  box(model,"ink",x+.87,1.58,front+.04,.85,.22,.19);
  box(model,"chalk",x+.91,1.71,front+.04,.65,.045,.16);
  const hub=[x,1.96,front+.07];
  for(let i=0;i<16;i++){
    const rim=j=>[x+.65*Math.cos(j*Math.PI/8),1.96+.65*Math.sin(j*Math.PI/8),hub[2]];
    strut(model,"copper",rim(i),rim(i+1),.080);
    if(i%2===0) strut(model,"patina",hub,rim(i),.055);
  }
  box(model,"gold",x,1.96,hub[2]-.02,.18,.18,.10);
  box(model,"cornice",x,height-.26,front-.07,width+.27,.32,.49);
  box(model,"copper",x,height-.045,front-.13,width+.40,.12,.52);
  for(let i=0;i<3;i++) {
    const left=x-width/2+i*bay+.015,right=left+bay-.03;
    const a=[left,height,front+.14],b=[right,height+1.18,front+.14],c=[right,height,front+.14];
    face(model,"brick",[a,b,c]);
    face(model,"patina",[a,[left,height,back],[right,height+1.18,back],b]);
    face(model,"skyPane",[b,[right,height+1.18,back],[right,height,back],c]);
    strut(model,"sandstone",a,b,.12);
  }
}

function cornerBuilding(model,x,front,width,height,stone) {
  box(model,stone,x,height/2,front+2.95,width,height,5);
  const bays=Math.floor(width/2.7),w=width/bays;
  for(let i=0;i<bays;i++) {
    const cx=x-width/2+(i+.5)*w;
    recessedWindow(model,cx,front,-1,w-.4,.72,2.87,2);
    box(model,"cornice",cx,3.1,front+.04,w,.37,.49);
    recessedWindow(model,cx,front,-1,w-.64,3.57,height-.69,2);
    box(model,stone,cx-w/2+.13,height/2,front+.04,.32,height,.5);
  }
  box(model,"sandstone",x,height-.23,front-.09,width+.16,.21,.5);
  box(model,"patina",x,height-.06,front-.13,width+.22,.11,.55);
  box(model,"blueTile",x,.29,front+.02,width,.58,.41);
}

export function oppositeStreet() {
  const model=mesh("melbourne-letterpress-terrace");
  pressHouse(model,-8.8,29.18,11.4,7.04);
  cornerBuilding(model,-19.63,29.58,9.94,6.04,"sandstone");
  cornerBuilding(model,.85,29.71,7.30,5.50,"umber");
  cornerBuilding(model,10.65,31.2,10.7,6.13,"sandstone");
  // The delivery curb belongs to the new frontage, outside the movement boundary.
  box(model,"bluestone",-8.4,.08,28.48,33,.16,1.42);
  box(model,"sandstone",-8.4,.105,27.82,33,.15,.13);
  return model;
}
