import {box,face,instance,mesh} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";
import lines from "../../frontlines.json" with {type:"json"};

const colours={
  tpInk:"#0c2334",tpBlue:"#163f57",tpGreen:"#08736f",tpTurquoise:"#23baac",
  tpIce:"#fffae1",tpLamp:"#a0ffe1",tpOchre:"#cd751c",tpGold:"#ffcd57",
  tpRed:"#ff4c28",tpRust:"#913126",tpIron:"#426575",tpCopper:"#df9860"
};
const finishes=Object.fromEntries(Object.entries(colours).map(([k,color])=>[k,{color}]));

// Keep the twin diagonal strokes used on the clinic vane and hand winch.
function stripes(p,u,y,w,h,d){
  for(const s of [-1,1]){
    const x=u+s*w*.245;
    p.brace("tpIce",x-w*.115,y-h/2,x+w*.115,y+h/2,w*.205,d);
  }
}

function trapMarks(m,trap){
  const {x,z,w,d}=trap;
  // Each face sits just off the glass. Keep the seams, feet and collars clear.
  const stamp=p=>{
    p.rect("tpInk",0,1.54,.00018,.167,.265);
    p.rect("tpRed",0,1.54,.00031,.15,.237);
    stripes(p,0,1.54,.143,.149,.00049);
    p.rect("tpInk",0,.93,.00018,.138,.49);
    p.rect("tpGreen",0,.93,.00031,.111,.457);
    for(let i=0;i<5;i++)p.rect(i<3?"tpLamp":"tpIron",0,.75+i*.055,.00047,.079,.031);
    p.disk("tpGold",0,1.06,.00049,.039,12);
    p.patch("tpGold",[[-.038,1.069,.00049],[.038,1.069,.00049],[0,1.138,.00049]]);
    p.rect("tpInk",0,.327,.00019,.164,.186);
    for(const s of [-1,1])p.brace("tpGold",s*.064,.364,0,.284,.029,.00038);
  };
  stamp(panel(m,([u,y,t])=>[x-u,y,z-d/2-t],1));
  for(const s of [-1,1])stamp(panel(m,([u,y,t])=>[x+s*(w/2+t),y,z-s*u],1));
}

function header(m,locker){
  for(const s of [-1,1]){
    const p=panel(m,([u,y,t])=>[locker.x+u,y,locker.z+s*(locker.d*.495+t)],s);
    // A warning sent along the track on the reverse. On the street face
    // the medics have painted over the alarm with their two white strokes.
    p.rect("tpInk",.07,1.768,.00024,3.42,.118);
    for(const side of [-1,1])for(let i=0;i<4;i++){
      const x=.07+side*(.56+i*.287);
      p.rect(i===3?"tpOchre":"tpIron",x,1.768,.00052,.229,.065);
    }
    if(s<0){
      for(const x of [-.1,.07,.24])p.rect("tpTurquoise",x,1.768,.00052,.106,.059);
      stripes(p,1.54,1.768,.287,.066,.00069);
    }else{
      p.rect("tpRed",.07,1.768,.00052,.625,.038);
      p.disk("tpGold",.07,1.768,.00077,.05,12);
    }
  }
}

function cargo(p,u,clinic){
  p.rect("tpInk",u,.607,.00285,.794,.722);
  p.rect(clinic?"tpGold":"tpCopper",u,.607,.0031,.756,.675);
  p.rect(clinic?"tpGreen":"tpBlue",u,.607,.00336,.672,.582);
  for(const s of [-1,1]){
    p.rect("tpIron",u+s*.293,.607,.00362,.038,.58);
    for(const y of [.36,.851])p.rect("tpIce",u+s*.293,y,.00391,.024,.04);
  }
  if(clinic){
    p.rect("tpTurquoise",u,.607,.00376,.498,.465);
    stripes(p,u,.607,.435,.30,.00411);
  }else{
    for(const s of [-1,1])p.brace("tpRed",u-.165,.607+s*.164,u+.165,.607-s*.164,.092,.00384);
  }
}

function approaches(m,surfaces){
  for(const r of surfaces){
    if(r.startY===r.endY)continue;
    // Two painted steps, inset from the crest and between existing diamonds.
    const sign=Math.sign(r.endY-r.startY),pitch=r.depth/7;
    const p=panel(m,([x,v,t])=>[r.x+x,r.startY+(r.endY-r.startY)*(.5-v/r.depth)+t,r.z-v],1);
    for(const v of [-sign*pitch,-sign*pitch*2]){
      p.rect("tpInk",0,v,.009,.399,.295);
      p.rect("tpGreen",0,v,.0097,.362,.245);
      stripes(p,0,v,.29,.114,.0105);
    }
  }
}

function conveyor(m,deck){
  // Fit each stencil to one of the two centre tread plates. Keep the
  // paint within 0.25 mm of the steel so boots still hide it.
  for(const s of [-1,1]){
    const top=panel(m,([u,v,t])=>[deck.x+u,deck.startY+.0041+t,deck.z-s*.223-v*(.352/.527)],1);
    top.rect("tpInk",0,0,0,1.41,.527);
    for(const f of [-1,1]){
      top.rect("tpRed",f*.546,0,.000075,.182,.421);
      top.rect("tpGold",f*.546,0,.00015,.052,.27);
    }
    stripes(top,0,0,.68,.271,.00014);
  }
  for(const side of [-1,1]){
    const x=deck.x+side*deck.width/2;
    const p=panel(m,([u,y,t])=>[x+side*t,y,deck.z-side*u],1);
    // Keep the existing 2 mm truss paint visible as a frame at the edges.
    p.rect("tpInk",0,.714,.00222,3.114,1.186);
    p.rect("tpIron",0,.704,.00245,3.048,1.095);
    p.rect("tpBlue",0,.754,.00264,2.993,.973);
    p.rect("tpInk",0,.201,.00268,2.995,.109);
    for(let n=-7;n<=7;n++)p.rect("tpCopper",n*.192,.204,.00293,.122,.046);
    for(const n of [-1,0,1])cargo(p,n*.953,n===0);
    // Red automatic jaws have caught the centre case. The line below
    // runs through to the hand winch that is bolted to the west landing.
    p.rect("tpRust",0,1.087,.003,2.877,.086);
    p.rect("tpRed",0,1.087,.00325,2.826,.021);
    p.rect("tpInk",0,1.101,.00355,.652,.26);
    p.rect("tpRed",0,1.101,.00385,.568,.191);
    for(const s of [-1,1]){
      p.brace("tpRed",s*.245,1.10,s*.451,.954,.064,.00426);
      p.brace("tpRed",s*.452,.968,s*.452,.752,.064,.00426);
      p.rect("tpGold",s*.42,.752,.00455,.132,.066);
      p.rect("tpIce",s*.202,1.107,.00412,.067,.025);
    }
    p.disk("tpInk",0,1.098,.00415,.101,16);
    p.disk("tpGold",0,1.098,.0044,.061,16);
    for(const s of [-1,1]){
      // Receding chevrons follow the slope well below the walking surface.
      for(let j=0;j<5;j++){
        const u=s*(1.905+j*.351),h=.85-j*.127;
        p.brace("tpRust",u,.10,u+s*.192,h,.14,.00027);
        p.brace(j===0?"tpRed":"tpGold",u,.129,u+s*.192,h-.04,.074,.00051);
      }
    }
  }
}

// The same brass seal caps both silver locker ends. It sits on the
// aluminium (.4925 of the locker width from its centre), above the latch.
function supplySeal(m,b,side){
  const p=panel(m,([u,y,d])=>[b.x+side*(b.w*.4925+d),y,b.z-side*u],1);
  const h=1.432;
  for(const s of [-1,1]){
    const u=s*.272;
    p.rect("tpCopper",u,1.076,.00047,.024,1.013);
    p.rect("tpInk",u,1.018,.00083,.009,.64);
    for(const v of [.581,1.234,1.559]){
      p.disk("tpInk",u,v,.00092,.027,8);
      p.disk("tpGold",u,v,.00133,.015,8);
    }
    for(const v of [h-.086,h+.086])p.rect("tpCopper",s*.186,v,.00052,.16,.022);
  }
  p.disk("tpInk",0,h,.0008,.185,28);
  p.disk("tpCopper",0,h,.00113,.17,28);
  p.disk("tpGold",0,h,.00143,.156,28);
  p.disk("tpGreen",0,h,.00178,.138,28);
  p.disk("tpIce",0,h-.025,.00213,.076,18);
  p.patch("tpIce",[[-.069,h+.005,.00216],[0,h+.113,.00216],[.069,h+.005,.00216]]);
  p.rect("tpRed",0,h-.021,.00254,.189,.077);
  stripes(p,0,h-.021,.112,.058,.003);
  p.rect("tpInk",0,.576,.00062,.559,.137);
  p.rect("tpGold",0,.576,.00098,.53,.108);
  p.rect("tpBlue",0,.576,.00135,.497,.084);
  for(const s of [-1,1])p.rect("tpLamp",s*.154,.576,.00175,.112,.018);
  stripes(p,0,.576,.103,.061,.0018);
}

// Wrap the two 64 mm clinic strokes across the aluminium fold. Cut the
// colour into the two existing planes so a grazing view gets no extra lip.
// Distance along the unfolded metal increases towards the circular seal.
function paintLocker(m,b,index){
  const side=index===0 ? 1 : -1;
  const field=index===0 ? "tpGreen" : "tpBlue";
  const undercoat=index===0 ? "tpTurquoise" : "tpCopper";
  const original=m.faces;
  m.faces=[];
  for(const f of original){
    const points=f.indices.map(i=>m.vertices[i]);
    const end=points.every(([x])=>Math.abs(x*side-.4925)<1e-8);
    const fold=points.every(([x,,z])=>x*side>0 && Math.abs(z*side+.486)<1e-8);
    if(f.material!=="flAluminium"||(!end&&!fold)){
      m.faces.push(f);
      continue;
    }
    const axis=end?2:0;
    const coords=points.map(p=>p[axis]),heights=points.map(p=>p[1]);
    const low=Math.min(...heights),high=Math.max(...heights);
    const start=side>0?Math.min(...coords):Math.max(...coords);
    const finish=side>0?Math.max(...coords):Math.min(...coords);
    // One uninterrupted rim joins the corner to the centre of the seal.
    // The sea-green case climbs towards it, the blue case descends.
    const boundaries=end?[start,0,finish]:[start,finish];
    const contour=u=>[
      [low,"flAluminium"],[(1.257+u)/b.h,"tpInk"],[(1.269+u)/b.h,"tpGold"],
      [(1.28+u)/b.h,field],[(1.312+u)/b.h,"tpInk"],[(1.322+u)/b.h,"tpRed"],
      [(1.35+u)/b.h,"tpIce"],[(1.414+u)/b.h,"tpRed"],
      [(1.45+u)/b.h,"tpIce"],[(1.514+u)/b.h,"tpRed"],[(1.542+u)/b.h,"tpInk"],
      [(1.552+u)/b.h,field],[(1.584+u)/b.h,undercoat],[(1.598+u)/b.h,"tpInk"],
      [(1.61+u)/b.h,"flAluminium"],[high]
    ];
    const shifts=end?[-side*.032,0,0]:[-side*.060,-side*.032];
    const at=(v,y)=>end?[points[0][0],y,v]:[v,y,points[0][2]];
    for(let i=0;i<boundaries.length-1;i++){
      const l=boundaries[i],r=boundaries[i+1];
      const a=contour(shifts[i]),c=contour(shifts[i+1]);
      for(let k=0;k<a.length-1;k++){
        const mat=end&&i===1?"flAluminium":a[k][1];
        const strip=[at(l,a[k][0]),at(r,c[k][0]),at(r,c[k+1][0]),at(l,a[k+1][0])];
        face(m,mat,strip.reverse());
      }
    }
  }
  return m;
}

export function withTideprint(scene,plan){
  const m=mesh("tideprint-cues"),site=lines["saffron-tideworks"];
  m.decoration=true;
  trapMarks(m,plan.blocks.find(b=>b.id==="locker-drip-trap"));
  header(m,site.cover[2]);
  approaches(m,site.walkSurfaces);
  conveyor(m,site.walkSurfaces.find(s=>s.startY===s.endY));
  // Small copper ferrules on the two exposed returns of the locker run.
  const [,,near,far]=site.cover;
  for(const y of [1.165,1.25])
    box(m,"tpCopper",near.x+near.w/2-.0145,y,near.z-near.d/2+.0385,.029,.002,.016);
  for(const y of [1.219,1.25])
    box(m,"tpCopper",far.x-far.w/2+.027,y,far.z+far.d/2-.0055,.007,.002,.011);
  supplySeal(m,near,1);
  supplySeal(m,far,-1);
  // The dispatch yard calls fitPostmark after building both locker meshes.
  return {...scene,fitPostmark(models){
      paintLocker(models.find(part=>part.id==="frontline-screen-0"),near,0);
      paintLocker(models.find(part=>part.id==="frontline-screen-1"),far,1);
    },
    materials:{...scene.materials,...finishes},meshes:[...scene.meshes,m],
    instances:[...scene.instances,instance(m.id,0,0,0)]};
}
