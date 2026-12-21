import {face,instance,mesh} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";
import lines from "../../frontlines.json" with {type:"json"};

const ink="twInk",mint="twEnamel",sea="twTeal",paper="twPaper",brass="twBrass",
  amber="twAlarm",seal="twSeal",copper="twCopper",blue="twWater",light="twLevel",water="twBasin",shade="twRipple",foam="twFoam";
const finishes={
  [ink]:{color:"#112433"},[mint]:{color:"#7dd6c1"},[sea]:{color:"#126265"},
  [paper]:{color:"#fff2c8"},[brass]:{color:"#dfa157"},[amber]:{color:"#ff692d"},
  [seal]:{color:"#ffca39"},[copper]:{color:"#984828"},[blue]:{color:"#12394c"},
  [light]:{color:"#58eaff"},[water]:{color:"#487e85"},[shade]:{color:"#245359"},
  [foam]:{color:"#a2d9cd"},twSling:{color:"#c56339"},twSplice:{color:"#fff0c6"},
  twJaw:{color:"#8edee2"},twTally:{color:"#ffbc45"}
};

// Flask seals, collars, hex bolts and hinge pins use the same paint profiles.
const circles=new Map();
for(const n of [6,7,12]){
  const points=Array.from({length:n},(_,i)=>{
    const a=i*2*Math.PI/n;
    return [Math.cos(a),Math.sin(a)];
  });
  circles.set(n,points);
}
function disk(p,mat,x,y,d,r,n){
  p.patch(mat,circles.get(n).map(([u,v])=>[x+r*u,y+r*v,d]));
}

// A single die stamps the crew's brass drop into every enamel face.
// Keep the silhouette convex for the two triangle fans used in the renderers.
const drop=[[0,.83],[.51,.125],[.49,-.222],[.29,-.474],[0,-.56],
  [-.29,-.474],[-.49,-.222],[-.51,.125]];
function mark(p,r,d){
  disk(p,ink,0,0,d,r,12);
  p.patch(seal,drop.map(([x,y])=>[x*r,y*r,d+.003]));
  p.brace(paper,-.23*r,-.066*r,-.12*r,-.247*r,.115*r,d+.006);
}

// A tarred carrying net beds each flask in a continuous U. The lighter
// marling shows where the crew whipped the cord to stop it unravelling.
function flaskSling(p,splice){
  const cord="twSling",twine="twSplice";
  const loop=[[-.212,.176],[-.207,-.070],[-.162,-.197],[-.086,-.222],
    [.086,-.222],[.162,-.197],[.207,-.070],[.212,.176]];
  for(let i=1;i<loop.length;i++)p.brace(cord,...loop[i-1],...loop[i],.031,.412);
  for(const hand of [-1,1]){
    for(const y of [.091,.133])p.brace(twine,hand*.226,y,hand*.196,y+.019,.013,.414);
    p.brace(twine,hand*.178,-.149,hand*.149,-.162,.014,.414);
  }
  if(splice){
    // A reeved eye at the foot of the centre bottle and two short loose ends.
    const eye=[[-.076,-.173],[-.053,-.132],[.009,-.159],[.067,-.129],[.080,-.166],
      [.008,-.204],[-.076,-.173]];
    for(let i=1;i<eye.length;i++)p.brace(twine,...eye[i-1],...eye[i],.023,.418);
    p.brace(cord,-.012,-.188,.062,-.222,.022,.420);
  }
}

// A worn die pressed into the wax. Keep the pale slit visible in the hollow.
// The nick and polished shoulder face the light on opposite sides of the cart.
function pressedWax(p,side){
  const edge=[[-.018,.032],[.018,.032],[.027,.019],[.027,-.018],
    [.014,-.032],[-.015,-.032],[-.027,-.018],[-.027,.019]];
  const at=([u,v],scale,d)=>[.134+side*u*scale,.149+v*scale,d];
  for(let i=0;i<edge.length;i++){
    const a=edge[i],b=edge[(i+1)%edge.length];
    const lip=i===0||i===7?brass:i===6?"twSling":ink;
    p.patch(lip,[at(a,1,.4056),at(b,1,.4056),at(b,.64,.4079),at(a,.64,.4079)]);
  }
  p.patch(paper,[[-.016,.030],[-.004,.030],[-.011,.024],[-.015,.024]]
    .map(point=>at(point,1,.4082)));
}

function flasks(m){
  for(const x of [.056,.228,.394]){
    // Apply brass to the cap and flask face without enlarging either
    // silhouette. The narrow spaces around the cap reveal moving actors.
    for(const side of [-1,1]){
      const finish=panel(m,([u,v,d])=>[x+u,v,side*d],side);
      finish.rect(brass,0,.898,.181,.089,.014);
      finish.rect(sea,0,.878,.359,.126,.019);
      const p=panel(m,([u,v,d])=>[x+u/3.5,.729+v/1.65,side*d],side);
      p.rect(ink,0,0,.388,.422,.438);
      p.rect(mint,0,0,.391,.386,.399);
      p.rect(sea,0,0,.394,.338,.364);
      p.rect(brass,0,0,.397,.402,.043);
      mark(p,.163,.401);
      p.rect(paper,-.176,.134,.405,.014,.11);
      p.rect(copper,.134,.148,.405,.063,.078);
      p.rect(paper,.134,.15,.407,.027,.017);
      pressedWax(p,side);
      // Inset the marling into the label. The old brass band and wax seal sit above it.
      const net=panel(m,([u,v,d])=>[x+.81*u/3.5,.729+.82*v/1.65,
        side*(.3941+(d-.412)*.012)],side);
      flaskSling(net,x===.228);
    }
  }
  // A five-bolt flange on the pump.
  for(const side of [-1,1]){
    const p=panel(m,([x,y,d])=>[-.267+x/3.5,.763+y/1.65,side*d],side);
    for(let j=0;j<5;j++){
      const a=(j+.25)*Math.PI*2/5;
      disk(p,paper,.241*Math.cos(a),.187*Math.sin(a),.472,.023,6);
    }
    p.rect(ink,0,0,.477,.17,.156);
    p.rect(brass,0,0,.481,.139,.048);
  }
}

// The collar on the drive joint has jammed halfway through its stroke. The
// amber lock bars repeat on the gate itself. Preserve the old fault graph.
function arm(m){
  for(const side of [-1,1]){
    const p=panel(m,([x,y,d])=>[.161+x/3.85,.725+y/2,side*d],side);
    disk(p,ink,0,0,.425,.164,12);
    disk(p,amber,0,0,.427,.141,12);
    disk(p,ink,0,0,.429,.118,12);
    for(const x of [-.047,.047])p.rect(amber,x,0,.431,.048,.142);
    // The stalled pincer caught a length of the same marled cord. A brass
    // flask-shaped tally hangs from it, stamped with the crew's water mark.
    const catchPlate=panel(m,([x,y,d])=>[.161+x/3.85,.59+y/2,side*d],side);
    catchPlate.brace("twSling",-.31,.083,-.103,.014,.032,.390);
    catchPlate.brace("twSling",-.103,.014,.079,.063,.032,.390);
    for(let i=0;i<3;i++)catchPlate.brace("twSplice",-.269+i*.049,.083-i*.016,
      -.256+i*.049,.052-i*.016,.012,.392);
    for(const hand of [-1,1]){
      catchPlate.brace("twJaw",hand*.313,.155,hand*.251,.092,.045,.425);
      catchPlate.brace("twJaw",hand*.251,.092,hand*.185,.065,.041,.425);
    }
    const tally=[[-.105,-.012],[-.053,.021],[-.053,.046],[.053,.046],
      [.053,.021],[.105,-.012],[.105,-.069],[.072,-.09],[-.072,-.09],[-.105,-.069]];
    catchPlate.patch("twTally",tally.map(([x,y])=>[x,y,.422]));
    catchPlate.patch(ink,drop.map(([x,y])=>[x*.071,-.041+y*.05,.424]));
    const strip=panel(m,([x,y,d])=>[x,y,side*d],side);
    for(const s of [-1,1]){
      for(let j=0;j<3;j++){
        const u=s*(.129+.051*j);
        strip.brace(j===1?mint:light,u-.012,.303,u+.012,.345,.01,.482);
      }
    }
  }
}

function wheel(m){
  // The clipped tag points to the original safe-level notch. A copper
  // binding on one spoke shows where the crew freed the manual wheel.
  for(const side of [-1,1]){
    const p=panel(m,([x,y,d])=>[x,y,side*d],side);
    p.rect(ink,-.117,.469,.432,.156,.105);
    p.patch(brass,[[-.191,.47,.442],[-.132,.507,.442],[-.132,.433,.442]]);
    p.rect(light,-.095,.47,.445,.067,.017);
    for(const y of [.632,.663,.694])p.rect(paper,.124,y,.49,.046,.013);
    p.rect(copper,.124,.661,.486,.038,.095);
    for(let i=0;i<3;i++)p.rect(brass,.311+i*.037,.261,.426,.021,.041);
  }
}

function passage(m){
  // The existing right leaf starts at 2.11 m. A rope float moves a
  // sealed flask below its lip. Use the sluice's own coordinates.
  const p=panel(m,v=>v,1);
  for(const x of [-4,4]){
    const bottom=x>0?2.11:.3;
    p.rect(ink,x,bottom+.326,-1.595,7.8,.538);
    for(let i=0;i<9;i++){
      const u=x-3.602+i*.822;
      p.brace(x>0?brass:mint,u,bottom+.124,u+.326,bottom+.52,.279,-1.56);
    }
    for(const s of [-1,1]){
      const u=x+s*2;
      p.rect(ink,u,bottom+3.848,-1.47,.714,1.182);
      p.rect(copper,u,bottom+4.065,-1.419,.433,.659);
      disk(p,paper,u,bottom+3.993,-1.406,.118,7);
    }
  }
  p.rect(ink,4,4.41,-1.513,2.47,2.077);
  p.rect(amber,4,4.41,-1.505,2.219,1.817);
  p.rect(ink,4,4.41,-1.49,1.935,1.535);
  for(const x of [3.639,4.361])p.rect(amber,x,4.41,-1.481,.36,1.082);
  // The waterline stays below the opening. The hull and the
  // two loose lengths of rope follow the cut-out in the gate.
  p.brace("flIron",.04,.76,1.62,.33,.1,-1.412);
  p.brace("flIron",6.38,.33,8,1.18,.1,-1.412);
  p.patch(ink,[[1.48,.468,-1.39],[6.52,.468,-1.39],[5.96,.046,-1.39],[2.04,.046,-1.39]]);
  p.rect(copper,4,.372,-1.372,4.65,.153);
  p.rect(light,3.91,.037,-1.356,5.61,.073);
  p.rect(sea,4,1.068,-1.349,1.463,1.286);
  p.rect(mint,4,1.092,-1.34,1.268,1.283);
  p.rect(brass,4,1.829,-1.34,.867,.219);
  p.rect(ink,4,1.969,-1.34,.771,.092);
  const tag=panel(m,([u,v,d])=>[4+u,1.088+v,d],1);
  mark(tag,.58,-1.296);
  // The float carries the same reeved sling under the raised lip.
  const floatNet=panel(m,([u,v,d])=>[4+2.83*u,1.12+2.75*v,-1.275+(d-.412)],1);
  flaskSling(floatNet,true);
  for(const s of [-1,1])p.rect(brass,4+s*.998,.587,-1.299,.203,.448);
  for(const s of [-1,1]){
    const x=s*10;
    p.rect(blue,x,6.1,-.701,1.54,8.827);
    for(let i=0;i<8;i++)p.rect(i===4?amber:i%2?light:mint,x,2.61+i,-.648,i===4?1.31:.734,.305);
  }
}

// Extend the water beyond the south quay. Its upper pool meets the
// raised gate and float at zero. The west channel lies below the weir.
function basin(m){
  const ripple=(material,x,z,w,d,y,offset=0)=>face(m,material,[
    [x-w/2,y,z-d/2],[x-w/2+offset,y,z+d/2],[x+w/2+offset,y,z+d/2],[x+w/2,y,z-d/2]
  ]);
  ripple(water,0,-71.08,96,45.9,0);
  for(const x of [-10.3,6.3]){
    ripple(shade,x,-69.3,3.5,5.34,.006);
    for(let i=0;i<7;i++){
      const z=-70.85+i*.72;
      ripple(i===3?brass:mint,x+.18*(i%3-1),z,.93-(i%2)*.36,.13,.013,.16);
      ripple(foam,x+1.79,z+.21,.35+(i%4)*.2,.086,.014,-.13);
    }
  }
  ripple(shade,-2.15,-71.39,13.19,2.47,.008);
  for(let i=0;i<7;i++){
    const x=1.32+.091*(i%3-1),z=-71.96+i*.34;
    ripple(i%2?sea:shade,x,z,3.68-.32*i,.233,.012,.14);
    ripple(i===2||i===3?brass:mint,x,z,.34+.18*(i%3),.118,.017,-.07);
  }
  for(let i=0;i<40;i++){
    const x=(i*17%47)-23,z=-51-(i*23%39);
    ripple(i%4?foam:shade,x,z,.61+(i%5)*.34,.064+(i%3)*.042,.011,.28);
  }
  // Bound adjacent batches to shorter strips across the width of the pool.
  const strips=m.faces.map(face=>{
    const sum=face.indices.reduce((total,i)=>total+m.vertices[i][0],0);
    return {face,x:sum/face.indices.length};
  });
  strips.sort((a,b)=>a.x-b.x);
  m.faces=strips.map(strip=>strip.face);
}

export function withFlasks(scene){
  const meshes=[...scene.meshes],instances=[...scene.instances];
  const [pump,machine,scale]=lines["tideglass-works"].cover;
  const equipment={};
  for(const [id,draw,{x,z,w,h,d}] of [["pump",flasks,pump],["arm",arm,machine],["wheel",wheel,scale]]){
    const m=mesh("tideglass-"+id);
    draw(m);
    meshes.push(m);
    equipment[id]=instance(m.id,x,0,z,w<d?Math.PI/2:0,[Math.max(w,d),h,Math.min(w,d)]);
  }
  const gate=mesh("tideglass-passage");
  passage(gate);
  meshes.push(gate);
  const gateSite=instance(gate.id,-2,0,-71,0,[.83,.83,.83]);
  const pool=mesh("tideglass-upper-pool");
  basin(pool);
  meshes.push(pool);
  const poolSite=instance(pool.id,0,0,0);
  // Put the gate, its reflection and the three instruments next to the quay
  // in the static geometry. The renderer can cull their material ranges together.
  const waterfront=instances.findIndex(site=>site.mesh==="tg-outer-waterfront");
  instances.splice(waterfront<0?instances.length:waterfront,0,
    equipment.arm,equipment.wheel,equipment.pump,gateSite,poolSite);
  return {...scene,meshes,instances,materials:{...scene.materials,...finishes}};
}
