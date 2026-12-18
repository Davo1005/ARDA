import {face,instance,mesh} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

const brass="apBrass",needle="apNeedle",glass="apNight",trim="apNickel";
const beam="apBeam",mark="apMarker",ice="apFacet",iron="flIron",rubber="flRubber";
const finishes={
  [brass]:{color:"#ffb637"},[needle]:{color:"#fff2b9"},[glass]:{color:"#0b233b"},
  [trim]:{color:"#a7bfca"},[beam]:{color:"#6cf6fe"},[mark]:{color:"#f6a533"},
  [ice]:{color:"#c6faff"},apShadow:{color:"#324764"},apPath:{color:"#cc872a"}
};

// The chart's original hand points thirty degrees clockwise from noon.
// Carry its single missing sector across all three instruments.
function instrument(m,project){
  const p=panel(m,project,-1);
  p.scale=(x,y,z,r)=>{
    const point=(tick,rad,d=z)=>{
      const a=tick*Math.PI/12;
      return [x+Math.sin(a)*r*rad,y+Math.cos(a)*r*rad,d];
    };
    // Each brass sector shares its two radial endpoints with the next.
    const edge=tick=>{
      const first=m.vertices.length;
      m.vertices.push(project(point(tick,.88)),project(point(tick,1)));
      return first;
    };
    const reversed=project([1,0,0])[0]>project([0,0,0])[0];
    let first=edge(3);
    for(let j=3;j<25;j++){
      const next=edge(j+1),indices=[first,next,next+1,first+1];
      if(reversed)indices.reverse();
      m.faces.push({material:brass,indices});
      first=next;
      if(j%3===0){
        const [u,v]=point(j,.71),[a,b]=point(j,.86);
        p.brace(trim,u,v,a,b,r*.049,z+.001);
      }
    }
    for(const j of [1,3]){
      const [u,v]=point(j,.95);
      p.disk(needle,u,v,z+.002,r*.073,8);
    }
  };
  return p;
}

function pointer(p,x,y,z,r){
  const tip=[x+.51*r,y+.883*r,z],l=[x-.055*r,y+.032*r,z],h=[x+.055*r,y-.032*r,z];
  p.patch(needle,[l,h,tip]);
  p.disk(brass,x,y,z+.002,.137*r,12);
  p.disk(rubber,x,y,z+.004,.066*r,8);
}

function fieldRadio(m){
  for(const side of [-1,1]){
    const p=panel(m,([x,y,z])=>[x/2.1,y/1.85,side*z/.95],side);
    const x=.225,y=1.37;
    p.disk(rubber,x,y,.356,.284,24);
    p.band(trim,x,y,.276,.249,.357,.365,24);
    p.disk(glass,x,y,.366,.248,24);
    // Keep the dial readable from either face of the radio case.
    const dial=instrument(m,([u,v,d])=>[(x-side*u)/2.1,(y+v)/1.85,side*d/.95]);
    dial.scale(0,0,.37,.226);
    pointer(dial,0,0,.374,.218);
    p.rect(rubber,.618,1.442,.363,.245,.21);
    for(const k of [-1,0,1])p.rect(beam,.615,1.44+.054*k,.368,k?.138:.201,.022);
    for(const u of [.55,.704]){
      p.disk(iron,u,1.208,.369,.063,12);
      p.brace(needle,u,1.208,u+.022,1.246,.017,.373);
    }
  }
}

function sensor(m){
  for(const side of [-1,1]){
    const p=instrument(m,([u,v,d])=>[-side*u/2.45,v/1.3,side*d/.95]);
    p.band(rubber,0,.949,.345,.258,.412,.427,32);
    p.scale(0,.949,.438,.324);
    // The three scan traces on each cheek cut out next to the lens.
    for(const k of [-1,1]){
      p.rect(rubber,k*.598,.934,.361,.445,.308);
      for(const j of [-1,0,1]){
        p.brace(beam,k*.786,.939+j*.111,k*.466,.939+j*.04,.024,.366);
        p.rect(needle,k*.797,.939+j*.111,.369,.035,.041);
      }
      p.rect(trim,k*.393,.94,.365,.025,.196);
    }
  }
}

function mirrors(m){
  const unit=3.585*.91/3;
  for(const side of [-1,1]){
    const p=panel(m,([x,y,z])=>[x/3.585,y/1.85,side*z/.75],side);
    for(const i of [-1,0,1]){
      const x=i*unit;
      p.rect(glass,x,1.48,.36,.433,.187);
      p.patch(mark,[[x-.151,1.421,.364],[x+.151,1.421,.364],[x,1.558,.364]]);
      // Cold specular facets and two alignment scratches in the glass.
      p.patch(ice,[[x-.23,.942,.358],[x-.137,1.12,.358],[x+.053,1.12,.358]]);
      p.brace(ice,x-.108,.866,x+.152,1.034,.022,.36);
      p.brace(ice,x+.013,.854,x+.189,.97,.012,.36);
      for(const k of [-1,1])p.rect(brass,x+k*.265,.952,.362,.073,.034);
    }
  }
}

function alignment(){
  const m=mesh("parallax-alignment");
  m.decoration=true;
  const p=instrument(m,([x,y,z])=>[x+5.5,1.77+y,-3.65-z]);
  p.scale(0,0,.211,.654);
  pointer(p,0,0,.223,.669);
  // Extend the calibrated ring onto the old chart without covering its stars.
  for(let i=0;i<3;i++)p.rect(beam,-.088+i*.087,-.366,.227,.05,.022);
  // Small enamel arrows let the crew follow the ploughed lane in the snow.
  const route=[[-.59,-2.19],[-.59,-3.25],[-.59,-4.32],[.58,-4.32],
    [1.73,-4.32],[2.88,-4.32],[4.03,-4.32]];
  // Assemble the markers from the chart back to the approach lane.
  for(let i=route.length-1;i>=0;i--){
    const [x,z]=route[i];
    const at=(u,v,d)=>i<2?[x+u,d,z-v]:[x+v,d,z+u];
    const ring=(r,d)=>Array.from({length:6},(_,j)=>at(Math.cos(j*Math.PI/3)*r,Math.sin(j*Math.PI/3)*r,d));
    face(m,"apShadow",ring(.24,-.009));
    face(m,"apPath",ring(.201,-.007));
    face(m,needle,[at(-.131,-.083,-.005),at(.131,-.083,-.005),at(0,.149,-.005)]);
  }
  return m;
}

function fitSweep(models){
  sensor(models.find(m=>m.id==="frontline-foundry"));
  mirrors(models.find(m=>m.id==="frontline-screen-2"));
}

export function withAperture(scene){
  const chart=alignment();
  return {...scene,fitFieldRadio:fieldRadio,fitSweep,materials:{...scene.materials,...finishes},
    meshes:[...scene.meshes,chart],instances:[...scene.instances,instance(chart.id,0,0,0)]};
}
