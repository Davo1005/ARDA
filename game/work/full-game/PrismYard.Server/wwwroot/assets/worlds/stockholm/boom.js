import {box,mesh} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

const ink="boomIron",rope="boomCord",chalk="boomLinen",rust="boomFloat",
  gold="boomLight",blue="boomSail",cloth="boomPatch",signal="boomSignal",alloy="boomAlloy";
export const boomMaterials=Object.fromEntries(Object.entries({
  [ink]:"#142637",[rope]:"#d6a663",[chalk]:"#fff3c7",[rust]:"#ee4d20",[gold]:"#ffda57",
  [blue]:"#145062",[cloth]:"#327984",[signal]:"#66f7f4",[alloy]:"#49657a"
}).map(([name,color])=>[name,{color}]));

// A lashed ring buoy on the crew side. Four linen bindings cross the orange rim.
function lifering(p){
  const y=1.055;
  p.disk(ink,0,y,.194,.749,20);
  p.disk(rope,0,y,.20,.701,20);
  p.disk(blue,0,y,.203,.659,20);
  p.band(rust,0,y,.357,.568,.212,.262,20);
  for(const s of [-1,1]){
    p.rect(chalk,0,y+s*.474,.267,.182,.208);
    p.rect(chalk,s*.474,y,.267,.208,.182);
    for(const h of [-1,1]){
      p.brace(rope,s*.38,y+h*.38,s*.477,y+h*.477,.048,.273);
      p.disk(chalk,s*.41,y+h*.41,.276,.039,6);
    }
  }
}

function patchedSail(p,m){
  p.rect(blue,0,.975,.14,7.4,2.33);
  for(const s of [-1,1]){
    p.rect(cloth,s*2.43,.97,.147,2.12,2.14);
    p.brace(blue,s*1.36,.16,s*3.48,1.83,.093,.15);
    p.brace(rope,s*3.49,1.97,s*1.39,.27,.032,.156);
    for(let i=0;i<6;i++){
      const y=.22+i*.303;
      p.brace(chalk,s*1.19,y,s*1.41,y+.079,.035,.168);
    }
    if(s<0)continue;
    p.rect(chalk,s*2.41,1.014,.171,1.003,.65);
    p.rect(blue,s*2.41,1.014,.174,.91,.567);
    // A repair patch pinned through the diagonal tear.
    for(let i=-1;i<=1;i++)p.brace(rope,s*2.41+i*.25-.068,.823,s*2.41+i*.25+.068,1.2,.087,.178);
  }
  // The tide gauge stands in front of the middle bay from the western start.
  // Hang the ring in the end bay by the ramp and lash the canvas at the centre.
  lifering(panel(m,([u,y,d])=>[-d,y,-18.45+u],1));
  for(const s of [-1,1]){
    p.brace(rope,s*.92,.254,-s*.92,1.871,.039,.17);
    for(const y of [.254,1.871]){
      p.disk(ink,s*.92,y,.173,.098,8);
      p.disk(rope,s*.92,y,.175,.053,8);
    }
  }
  p.disk(ink,0,1.06,.18,.18);
  p.disk(rust,0,1.06,.184,.125);
  p.disk(chalk,0,1.06,.186,.047);
}

// The receiver repeats the three lock pulses over a striped closing bar.
function interlock(p){
  p.rect(alloy,0,.973,.14,7.4,2.33);
  for(const s of [-1,1]){
    p.rect(ink,s*2.45,.974,.148,2.10,2.05);
    for(let i=0;i<7;i++)p.rect(alloy,s*2.45,.21+i*.253,.156,1.82,.105);
    for(const d of [-1,1]){
      const x=s*2.45+d*.32;
      p.brace(ink,x-.18*s,.608,x+.18*s,.978,.16,.166);
      p.brace(ink,x+.18*s,.978,x-.18*s,1.348,.16,.166);
      p.brace(signal,x-.18*s,.608,x+.18*s,.978,.081,.172);
      p.brace(signal,x+.18*s,.978,x-.18*s,1.348,.081,.172);
    }
  }
  p.rect(ink,0,1.01,.161,2.21,1.78);
  p.disk(alloy,0,1.123,.174,.677,12);
  p.disk(ink,0,1.123,.179,.559,12);
  for(let i=-1;i<=1;i++)p.rect(signal,i*.26,1.18,.186,.153,.35);
  p.rect(rust,0,.51,.204,1.91,.217);
  for(let i=-2;i<=2;i++)p.brace(chalk,i*.37-.062,.405,i*.37+.062,.61,.107,.208);
}

export function ferryBoom(){
  // The complete pontoon sits over the existing canal, back from the deck at z = -20.
  const m=mesh("ferry-boom"),z=-16.02;
  box(m,ink,0,-.464,z,1.13,.661,7.54);
  box(m,rust,0,-.302,z,1.174,.139,7.51);
  const backing=m.faces.length;
  box(m,ink,0,.962,z,.264,2.37,7.41);
  // The end posts enclose both end faces; the crossbar encloses the top.
  m.faces.splice(backing,2);
  m.faces.pop();
  for(const side of [-1,1]){
    const p=panel(m,([u,y,d])=>[side*d,y,z+u],-side);
    if(side<0)patchedSail(p,m);
    else interlock(p);
    for(const u of [-2.44,0,2.44]){
      p.patch(rope,[[u-.096,.135,.135],[u-.044,.135,.135],[u+.026,-.143,.6],[u-.026,-.143,.6]]);
      p.rect(rope,u,-.2,.604,.052,.132);
      p.disk(ink,u,-.44,.621,.221,10);
      p.disk(alloy,u,-.44,.634,.135,10);
      p.disk(ink,u,-.44,.637,.087,10);
    }
  }
  for(const offset of [-3.65,-1.12,1.12,3.65]){
    box(m,ink,0,1,z+offset,.411,2.52,.127);
    box(m,rope,0,1.975,z+offset,.439,.162,.149);
    box(m,ink,0,-.404,z+offset,1.25,.698,.227);
    if(Math.abs(offset)>3){
      box(m,gold,0,2.35,z+offset,.212,.272,.211);
      box(m,ink,0,2.508,z+offset,.254,.066,.26);
    }
  }
  box(m,ink,0,2.158,z,.352,.095,7.53);
  return m;
}
