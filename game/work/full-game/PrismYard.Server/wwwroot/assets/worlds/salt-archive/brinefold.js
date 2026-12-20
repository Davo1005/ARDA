import lines from "../../frontlines.json" with {type:"json"};
import {face,instance,mesh} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

// Each paper fox carries the same rust seam as the middle core.
// The machine marks the other files with a cold blue shutter.
const pigments={
  bfNight:"#161c37",bfBlue:"#253761",bfSlate:"#385989",bfWater:"#227b91",
  bfMint:"#5bd3c4",bfIce:"#a2fbff",bfSalt:"#fff9dc",bfFold:"#ffc992",
  bfViolet:"#846495",bfWine:"#78284a",bfClay:"#d84125",bfFlare:"#ff7543",bfSun:"#ffcb4f"
};
const finishes=Object.fromEntries(Object.entries(pigments).map(([k,color])=>[k,{color}]));

// u runs from the viewer's left to right. Case trim is inset from
// the collision face, so anchor the printing on the actual metal.
function plane(m,x,z,axis,s,step=.00046){
  return panel(m,([u,y,t])=>axis==="x"
    ?[x+s*t*step,y,z+s*u]:[x-s*u,y,z+s*t*step],-1);
}

function foldedFace(p,x,y,r,t){
  const triangle=(color,level,...pts)=>p.patch(color,
    pts.map(([u,v])=>[x+u*r,y+v*r,t+level]));
  for(const k of [-1,1]){
    triangle("bfFlare",0,[k*.88,.22],[k*.97,.98],[k*.17,.37]);
    triangle("bfWine",1,[k*.75,.22],[k*.88,.75],[k*.34,.32]);
    triangle(k>0?"bfFold":"bfSalt",2,[0,-.92],[k*1.05,.21],[0,.51]);
    triangle("bfFlare",3,[k*.04,-.71],[k*.62,.334],[0,.51]);
    triangle("bfNight",4,[k*.21,-.24],[k*.55,.06],[k*.28,-.006]);
  }
  triangle("bfNight",5,[-.173,-.681],[.173,-.681],[0,-.932]);
}

function crystal(p,x,y,r,t){
  for(let i=0;i<6;i++){
    const a=(i+.5)*Math.PI/3;
    const point=(h,w)=>[x+r*(h*Math.cos(a)-w*Math.sin(a)),y+r*(h*Math.sin(a)+w*Math.cos(a)),t];
    for(const k of [-1,1]){
      p.patch(k>0?"bfSalt":"bfSun",[point(.032,0),point(.42,k*.222),point(1,0)]);
      p.brace("bfSalt",...point(.51,0).slice(0,2),...point(.745,.27*k).slice(0,2),r*.088,t+.42);
    }
  }
}

function shutter(p,x,y,r,t){
  for(const k of [-1,1]){
    p.brace("bfIce",x-k*r,y,x,y+r*.481,r*.101,t);
    p.brace("bfIce",x-k*r,y,x,y-r*.481,r*.101,t);
  }
  for(const [i,c] of ["bfNight","bfMint","bfNight","bfIce"].entries())
    p.disk(c,x,y,t+1+i,r*[.54,.45,.278,.107][i],16);
}

// The red binding has a shallow pocket. Keep every foil layer inside
// it, including the tip of the fox's nose.
function redSeal(m,b){
  const p=plane(m,b.x+b.w/2-.0055,b.z,"x",1,.00051);
  p.rect("bfNight",0,.744,1,.533,.653);
  p.rect("bfSun",0,.744,2,.482,.598);
  p.rect("bfWine",0,.744,3,.445,.552);
  foldedFace(p,0,.776,.192,4);
  for(let i=-1;i<=1;i++)p.rect("bfFold",i*.094,.531,5,.065,.029);
}

// The exposed steel beneath the end rib is set back by 0.25% of the
// unbound cabinet width. Print between the concrete foot and the corner clip.
function strip(m,b,width,s,fox){
  const x=b.x+s*(b.w/2-width*.0025);
  const p=plane(m,x,b.z,"x",s);
  p.rect("bfNight",0,.335,1,.634,.128);
  for(const k of [-1,1]){
    p.rect(fox?"bfFlare":"bfMint",k*.209,.335,2,.168,.082);
    for(let i=0;i<3;i++)p.rect("bfNight",k*(.155+i*.052),.335,3,.027,.054);
  }
  if(fox)foldedFace(p,0,.336,.059,3);
  else shutter(p,0,.335,.098,3);
}

function drawer(m,b,width,fox){
  const center=b.x+(width-b.w)/2;
  for(const s of [-1,1]){
    if(fox && s>0)redSeal(m,b);
    else strip(m,b,width,s,fox);
    const rail=plane(m,center,b.z+s*b.d*.491,"z",s);
    // Keep the old folded copy and the brass vertical stops exposed.
    for(const k of [-1,1]){
      const x=k*width*.284;
      rail.rect("bfNight",x,1.759,2,width*.233,.118);
      for(let i=-2;i<=2;i++){
        const u=x+i*width*.044;
        rail.rect(fox?"bfFlare":"bfMint",u,1.759,3,.096,.067);
        rail.rect("bfNight",u,1.759,4,.056,.036);
      }
    }
    if(!fox){
      rail.rect("bfBlue",0,1.759,2,1.094,.118);
      for(let i=-5;i<=5;i++)rail.disk(i?"bfIce":"bfSun",i*.096,1.759,3,.039,4);
    }
    const foot=plane(m,center,b.z+s*b.d/2,"z",s);
    foot.rect("bfNight",0,.129,2,width-.136,.186);
    foot.rect(fox?"bfClay":"bfWater",0,.129,3,width-.209,.117);
    for(let i=-5;i<=5;i++){
      const x=i*width*.081;
      foot.brace(fox?"bfFold":"bfIce",x-.06,.086,x+.074,.177,.032,4);
    }
  }
}

function crossing(m,deck){
  // The existing western side paint projects two millimetres from the slab.
  const p=plane(m,deck.x-deck.width/2-.002,deck.z,"x",-1,.00038);
  p.rect("bfNight",0,.613,2,3.912,.853);
  p.rect("bfSun",0,.613,3,3.835,.777);
  p.rect("bfBlue",0,.613,4,3.784,.729);
  for(const s of [-1,1]){
    for(const [i,color] of ["bfMint","bfFlare","bfIce"].entries()){
      const y=.406+i*.212;
      p.rect(color,s*1.077,y,5,1.489,i===1?.14:.062);
      for(let j=0;j<3;j++)p.rect("bfBlue",s*(.673+j*.439),y,6,.054,.16);
    }
    p.brace("bfSalt",s*.543,.536,s*.389,.617,.051,7);
    p.brace("bfSalt",s*.543,.698,s*.389,.617,.051,7);
  }
  p.disk("bfNight",0,.616,6,.347,6);
  foldedFace(p,0,.618,.261,7);
}

// The clerk folds a copy of the survey into a running fox. Its tail
// breaks the scanner beam above the stepped pans at sunset.
function relief(p){
  const patch=(color,t,...pts)=>p.patch(color,pts.map(([x,y])=>[x,y,t]));
  p.rect("bfNight",0,1.56,1,6.086,2.382);
  p.rect("bfSun",0,1.56,2,5.974,2.282);
  p.rect("bfBlue",0,1.56,3,5.91,2.218);
  p.rect("bfViolet",0,1.442,4,5.895,1.112);
  p.rect("bfFlare",0,1.313,5,5.891,.61);
  p.disk("bfSun",.75,1.692,6,.871,44);
  p.disk("bfFold",.75,1.692,7,.712,40);
  for(const s of [-1,1]){
    for(let j=0;j<5;j++){
      const w=.331+j*.39,y=1.782-j*.149;
      p.rect("bfWine",s*(2.942-w/2),y,8,w,.149);
      p.rect("bfFold",s*(2.942-w/2),y+.06,9,w,.029);
    }
    for(let i=0;i<3;i++)p.rect("bfSalt",s*(2.44-i*.36),2.532-i*.105,7,.462,.024);
  }
  p.rect("bfWater",0,.79,10,5.893,.645);
  for(let i=0;i<4;i++)for(let j=0;j<8;j++){
    const x=-2.459+j*.698+(i%2)*.156;
    p.rect(j===4||j===5?"bfSun":i%2?"bfMint":"bfSlate",x,.559+i*.14,11,.251+.09*((i*3+j*5)%4),.032);
  }
  // Machine shutter and the broken beam.
  p.brace("bfIce",-2.086,2.032,-1.339,1.184,.05,12);
  p.brace("bfIce",-2.086,2.032,-1.056,1.748,.047,12);
  p.disk("bfNight",-2.086,2.032,13,.49,6);
  shutter(p,-2.086,2.032,.648,14);
  for(let i=0;i<4;i++)p.rect("bfIce",-2.374+i*.137,1.494-i*.042,14,.056,.09);
  // White paper tip, red underside and three angular folds in the tail.
  patch("bfWine",14,[-.388,1.222],[-1.23,1.295],[-1.603,1.956]);
  patch("bfSalt",15,[-1.603,1.956],[-1.059,2.377],[-1.134,1.659]);
  patch("bfFlare",16,[-1.059,2.377],[-.733,1.853],[-1.134,1.659]);
  patch("bfFold",17,[-1.134,1.659],[-.733,1.853],[-.252,1.218]);
  patch("bfClay",18,[-1.134,1.659],[-.252,1.218],[-.739,1.314]);
  // Far legs, near legs and the crease between the shoulders.
  patch("bfWine",14,[-.328,1.575],[-.28,.806],[.011,1.164]);
  patch("bfWine",14,[.639,1.654],[1.057,.828],[1.129,1.119]);
  patch("bfFlare",15,[-.497,1.329],[-1.052,.773],[-.47,.928]);
  patch("bfSalt",16,[-1.052,.773],[-1.245,.766],[-.959,.902]);
  patch("bfClay",15,[.49,1.505],[.34,.809],[.731,1.165]);
  patch("bfSalt",16,[.34,.809],[.565,.783],[.443,.942]);
  patch("bfFlare",16,[-.693,1.309],[-.178,1.933],[.607,1.786]);
  patch("bfSalt",17,[-.693,1.309],[.607,1.786],[.673,1.111]);
  patch("bfFold",18,[-.693,1.309],[.208,1.415],[.673,1.111]);
  patch("bfClay",18,[.607,1.786],[.958,1.605],[.673,1.111]);
  foldedFace(p,.976,1.842,.616,19);
  // The stolen survey and its six-point seal.
  patch("bfNight",13,[1.624,1.227],[2.299,1.227],[2.62,1.509],[2.62,2.253],[1.624,2.253]);
  patch("bfSalt",14,[1.672,1.279],[2.263,1.279],[2.572,1.537],[2.572,2.203],[1.672,2.203]);
  patch("bfClay",15,[2.263,1.279],[2.572,1.537],[2.26,1.539]);
  p.disk("bfWine",2.116,1.813,15,.355,16);
  crystal(p,2.116,1.813,.312,16);
  for(let i=0;i<3;i++)p.rect("bfWine",1.901-i*.022,1.483-.065*i,16,.344-.043*i,.028);
}

// The porters hide a second copy on cabinet 19. Cut the rubber end and
// both steel returns 6 mm deep. Keep the original edges, clips and outline.
function pocket(m,material,match,project,bounds,corner=0){
  const index=m.faces.findIndex(f=>f.material===material && f.indices.every(i=>match(...m.vertices[i])));
  if(index<0)throw Error("Missing archive post face");
  const outer=m.faces.splice(index,1)[0].indices.map(i=>m.vertices[i]);
  // The back of a box starts at the lower right when seen from outside.
  outer.push(...outer.splice(0,corner));
  const inner=bounds.map(([x,y])=>project(x,y,-.006));
  for(let i=0;i<4;i++){
    const j=(i+1)%4;
    face(m,material,[outer[i],outer[j],inner[j],inner[i]]);
  }
  face(m,material,inner);
  return (color,h,points)=>face(m,color,points.map(([x,y])=>project(x,y,(h-5)*.001)));
}

function foilmark(m,b){
  const print=pocket(m,"flRubber",x=>x===-.5,
    (u,y,t)=>[-.5-t/b.d,y/b.h,u/b.w],
    [[-.261,.55],[.261,.55],[.261,1.364],[-.261,1.364]]);
  const paper="bfSalt", ink="bfNight", stamp="bfMint", mask="bfFlare";
  const strip=(color,h,x,y,w,d)=>print(color,h,[[x,y],[x+w,y],[x+w,y+d],[x,y+d]]);
  strip("bfFold",0,-.213,.633,.435,.671);
  print(paper,1,[[-.19,.662],[.19,.662],[.19,1.18],[.08,1.29],[-.19,1.29]]);
  print("bfClay",2,[[.08,1.18],[.19,1.18],[.08,1.29]]);
  strip(ink,2,-.16,1.19,.2,.041);
  for(let i=0;i<6;i++)strip(ink,2,-.155+i*.055,.71,.024,.083);
  for(let i=0;i<6;i++){
    const p=(a,r)=>[r*Math.cos(a),1.008+r*Math.sin(a)], t=i*Math.PI/3;
    print(i%2?stamp:"bfBlue",2,[p(t,0),p(t,.151),p(t+Math.PI/3,.151)]);
  }
  strip(mask,3,-.225,.86,.45,.047);
  strip(ink,4,-.064,.86,.067,.047);
  for(const x of [-.17,.14])strip("flAluminium",4,x,1.26,.042,.08);

  // The broken scanner band wraps onto both returns. The clipped paper
  // corner and alternating facets still identify the copy seen edge-on.
  for(const s of [-1,1]){
    const tab=pocket(m,"flSteel",(x,y,z)=>x<-.43 && z===s*.4905,
      (u,y,t)=>[-.466+s*u/b.d,y/b.h,s*(.4905+t/b.w)],
      [[-.116,.52],[.116,.52],[.116,1.354],[-.116,1.354]],s<0?3:0);
    tab(ink,0,[[-.109,.651],[.109,.651],[.109,1.30],[-.109,1.30]]);
    tab("bfFold",1,[[-.084,.69],[.084,.69],[.084,1.167],[.018,1.233],[-.084,1.233]]);
    tab("bfClay",2,[[.018,1.167],[.084,1.167],[.018,1.233]]);
    tab("bfBlue",2,[[0,.915],[.076,.994],[0,1.085],[-.076,.994]]);
    tab(stamp,3,[[0,.915],[.076,.994],[0,1.085]]);
    tab(mask,3,[[-.109,.86],[.109,.86],[.109,.907],[-.109,.907]]);
    tab(ink,4,[[-.033,.86],[.005,.86],[.005,.907],[-.033,.907]]);
    for(const x of [-.058,-.012,.034])tab(ink,2,[[x,.733],[x+.024,.733],[x+.024,.796],[x,.796]]);
  }
  return m;
}

export function withBrinefold(scene,layout){
  const m=mesh("brinefold-cues");
  m.decoration=true;
  const {cover,walkSurfaces}=lines["salt-archive"];
  drawer(m,cover[2],3.8,false);
  drawer(m,cover[6],3.35,true);
  redSeal(m,cover[3]);
  crossing(m,walkSurfaces[1]);
  const b=layout.blocks.find(block=>block.id==="east-center");
  relief(plane(m,b.x+b.w/2,b.z,"x",1,.00136));
  return {...scene,foilmark,materials:{...scene.materials,...finishes},
    meshes:[...scene.meshes,m],instances:[...scene.instances,instance(m.id,0,0,0)]};
}
