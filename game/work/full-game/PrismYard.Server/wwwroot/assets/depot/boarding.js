import line from "./boarding.json" with {type:"json"};
import lines from "../frontlines.json" with {type:"json"};
import {mesh,face,instance} from "./geometry.js";
import {panel} from "./panel.js";

const dark="foInk", rim="flAluminium", enamel="yardGuard", brass="yardClip",
  ivory="yardWrench", lens="yardSensor", cord="yardLead", stripe="yardStripe";

export const repairMaterials={
  [enamel]:{color:"#247f76"}, [brass]:{color:"#ffbf52"}, [ivory]:{color:"#ffefd1"},
  [lens]:{color:"#ff6246"}, [cord]:{color:"#faa44c"}, [stripe]:{color:"#eabc63"}
};

function frame(p){
  // Bolted into the first window bay. A folded corner and mounting clips
  // leave the original red sill and the lower ventilation slots clear.
  function plate(mat,z,w,h){
    const y=1.204;
    p.patch(mat,[[-w,y-h,z],[w,y-h,z],[w,y+h-.10,z],[w-.10,y+h,z],[-w,y+h,z]]);
  }
  plate(dark,.487,.464,.453);
  plate(rim,.489,.438,.427);
  plate(enamel,.491,.416,.406);
  for(const s of [-1,1]){
    for(const y of [.933,1.465]){
      p.rect(dark,s*.39,y,.492,.134,.102);
      p.rect(brass,s*.39,y,.494,.114,.073);
      p.disk(dark,s*.373,y,.496,.019,6);
    }
  }
  p.rect(dark,0,.857,.493,.548,.070);
  for(let i=-2;i<=2;i++)p.brace(brass,i*.101-.014,.83,i*.101+.014,.885,.048,.495);
}

function crew(p){
  // The cut-out in the open jaw and the dark centre in the ring keep the
  // spanner readable against the enamel at the other end of the platform.
  p.brace(ivory,-.153,1.063,.141,1.357,.092,.493);
  p.disk(ivory,-.162,1.054,.494,.097);
  p.disk(enamel,-.162,1.054,.496,.042,6);
  p.disk(ivory,.133,1.349,.494,.14,12);
  p.brace(enamel,.118,1.334,.253,1.469,.121,.496);
  p.brace(dark,-.084,1.132,.072,1.288,.021,.496);
  p.brace(brass,-.264,1.306,-.175,1.306,.028,.493);
  p.brace(brass,-.219,1.26,-.219,1.352,.028,.494);
}

function machine(p){
  // The crane's disconnected eye faces into the yard. The leads end on
  // opposite sides of the casing, with a visible gap between their tips.
  p.disk(dark,0,1.30,.493,.248,12);
  p.band(rim,0,1.30,.227,.201,.494,.495,12);
  p.disk(lens,0,1.30,.495,.134,12);
  p.rect(dark,0,1.30,.496,.196,.054);
  p.rect(ivory,-.046,1.367,.497,.048,.025);
  for(const s of [-1,1]){
    p.brace(cord,s*.205,1.17,s*.208,1.015,.037,.495);
    p.brace(cord,s*.21,1.023,s*.078,1.002+s*.033,.037,.496);
    p.brace(ivory,s*.091,1.005+s*.033,s*.048,.999+s*.033,.02,.497);
  }
}

export function fitShields(models){
  // Both old tram sides retain the exact same boundary, facing and depth.
  for(const [index,outward] of [[0,-1],[3,1]]){
    const model=models.find(m=>m.id==="frontline-screen-"+index);
    const block=lines.depot.cover[index+2];
    // Submit the platform-facing spanner before the yard-facing sensor on both trams.
    for(const side of [outward,-outward]){
      // The old diagonal repair strip ends at depth .494. Use only
      // the last half percent of the cover for the enamel layers.
      const p=panel(model,([x,y,d])=>[-.30+side*x/block.w,y/block.h,side*(.495+(d-.487)*.49)],side);
      frame(p);
      if(side===outward)crew(p);else machine(p);
    }
  }
}

export function withBoardingMarks(scene){
  const paint=mesh("platform-paint");
  // Leave the traction line and the drain grates unpainted. The two
  // teams use the same marks mirrored across the middle of the yard.
  for(const s of [-1,1])for(const z of [8,13]){
    const patch=(x,a,w,h)=>{
      const pts=[[x,a],[x,a+h],[x+w,a+h],[x+w,a]].map(([u,v])=>[line.x+u,-.017,s*(z+v)]);
      face(paint,stripe,s>0?pts:pts.reverse());
    };
    for(const t of [-1,1]){
      patch(t*.46-.032,-.49,.064,.342);
      patch(t*.342-.136,-.49,.272,.064);
      patch(t*.46-.032,.17,.064,.281);
    }
    for(let j=0;j<(z===8?1:2);j++)patch(-.132,-.755-j*.154,.264,.073);
  }
  return {...scene,meshes:[...scene.meshes,paint],instances:[...scene.instances,instance(paint.id,0,0,0)]};
}
