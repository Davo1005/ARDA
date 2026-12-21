import {box,face,instance,mesh,strut} from "../../depot/geometry.js";
import layout from "../../frontlines.json" with {type:"json"};
import {fitErrata,errataMaterials} from "./errata.js";
import {panel} from "../../depot/panel.js";

const ink="foInk",paper="bmPaper",gold="bmRibbon",cloth="bmCloth",live="bmLive";
const wine="foWine",brass="foBrass",vacant="bmGap",patch="bmRepair",wire="bmSplice";
const colours={
  [paper]:{color:"#fff1cc"},[gold]:{color:"#ffc424"},[cloth]:{color:"#087673"},
  [live]:{color:"#6efafb"},[vacant]:{color:"#ff6731"},[patch]:{color:"#d49a59"},
  [wire]:{color:"#ec9434"}
};

// A schedule folded open at the tuning marks. The forked end of the ribbon
// protrudes below the page on both the field case and the window ledge.
function schedule(p,x,y,z,r){
  const at=(u,v,d)=>[x+u*r,y+v*r,z+d];
  for(const s of [-1,1]){
    const leaf=(mat,w,h,d)=>p.patch(mat,[at(0,-h,d),at(s*w,.106-h,d),
      at(s*w,h+.105,d),at(0,h,d)]);
    leaf(wine,.56,.343,0);
    leaf("clOchre",.521,.307,.002);
    leaf(paper,.494,.279,.004);
    for(let i=0;i<3;i++){
      const a=.141-i*.115;
      p.brace(i===0?wine:ink,x+s*.084*r,y+a*r,x+s*(i===2?.282:.408)*r,
        y+(a+(i===2?.044:.082))*r,(i===0?.047:.023)*r,z+.006);
    }
  }
  p.rect("clOak",x,y,z+.007,.019*r,.559*r);
  const tab=(a,b,c,d)=>p.patch(gold,[at(...a,.009),at(...b,.009),at(...c,.009),at(...d,.009)]);
  tab([.246,.36],[.366,.387],[.366,-.364],[.246,-.364]);
  for(const u of [.246,.366])
    p.patch(gold,[at(.306,-.364,.009),at(u,-.364,.009),at(u,-.479,.009)]);
}

function fieldCase(p){
  p.rect(ink,-.739,1.348,.52,1.107,.836);
  schedule(p,-.739,1.339,.537,.918);
  // The binders folded the side of the ribbon back and sewed it in place.
  const ribbon=(u,v,d)=>[-.739+u*.918,1.339+v*.918,.537+d];
  const fold=(mat,d,pts)=>p.patch(mat,pts.map(([u,v])=>ribbon(u,v,d)));
  fold("clOchre",.010,[[.246,-.359],[.284,-.359],[.284,.361],[.246,.354]]);
  fold(wine,.011,[[.250,-.354],[.277,-.354],[.277,.355],[.250,.349]]);
  for(let i=0;i<9;i++){
    const v=i*.079-.327;
    fold(paper,.012,[[.256,v],[.268,v+.005],[.272,v+.043],[.260,v+.038]]);
  }
  fold(paper,.010,[[.346,-.312],[.355,-.334],[.355,.368],[.346,.362]]);

  for(const u of [-1.21,-.268]){
    p.rect("flRubber",u,1.632,.535,.087,.298);
    p.disk(brass,u,1.541,.538,.027,8);
  }
  // The three presets on the radio carry the same uneven intervals as
  // the inked rows on the open pages.
  for(const x of [.124,.33,.742]){
    p.band(brass,x,1.169,.078,.064,.467,.469,12);
    p.brace(paper,x,1.169,x+.024,1.218,.014,.471);
  }
}

function bindings(p,side){
  // The straps of the middle bay stay in front of this shelf. The empty
  // recess is on the viewer's right, also on the reverse face.
  p.rect(ink,0,1.458,.348,.72,.435);
  for(let i=0;i<4;i++){
    const x=-side*(i-2)*.139,y=1.444+.017*(i%2);
    p.rect(cloth,x,y,.352,.098,.367);
    for(const k of [-1,1])p.rect(brass,x,y+.141*k,.354,.098,.022);
    p.rect(paper,x,y+.049,.355,.077,.086);
    p.rect(ink,x,y+.053,.356,.057,.013);
  }
  const x=-side*.278;
  p.rect("clOak",x,1.278,.354,.125,.039);
  p.rect(vacant,x,1.282,.356,.09,.021);
}

function reader(p,side){
  // Leave the live waveform above the inset and retain the fault diagram
  // in the lower service panel.
  p.rect("flSteel",0,.871,.491,1.573,.371);
  p.rect(ink,0,.871,.494,1.525,.341);
  for(let i=0;i<5;i++){
    const x=-side*(i-2)*.285;
    if(i===4){
      for(const k of [-1,1]){
        p.rect(vacant,x+k*.101,.87,.497,.021,.246);
        p.rect(vacant,x,.87+k*.117,.497,.218,.019);
      }
    }else{
      p.rect(live,x,.87,.497,.198,.252);
      p.rect(ink,x,.921,.501,.142,.047);
      p.rect(ink,x,.79,.501,.194,.021);
    }
  }
}

function hall(m){
  const p=panel(m,([u,v,d])=>[2+u,v,-10.2-d],-1);
  box(m,"clOak",2,.631,-10.28,2.528,.154,.275);
  box(m,ink,2,.725,-10.301,1.444,.051,.202);
  m.faces.splice(m.faces.length-2,1); // The oak ledge encloses the bottom of the ink tray.
  schedule(p,0,1.08,.215,1.184);
  for(const s of [-1,1]){
    p.rect(patch,s*1.058,1.379,.086,.113,1.312);
    for(const y of [.838,1.56,1.931])p.disk(ink,s*1.058,y,.091,.037,8);
  }
  // Two field repairs flank the sagging lead. The leaning mast and all
  // original aerial bars retain their outlines.
  const at=t=>[-8.92+9.27*t,8.589-.577*t-1.671*Math.sin(Math.PI*t),-6.9+.775*t];
  for(const t of [.125,.792]){
    strut(m,wire,at(t-.033),at(t+.033),.164);
    strut(m,ink,at(t-.009),at(t+.009),.18);
  }
  box(m,wire,-8.962,8.195,-6.93,.316,.267,.304);
}

// Flush courtyard paving. Keep the continuous ash surface as the support
// for footsteps, projectiles and the base of each ramp.
function forecourt(){
  const m=mesh("cl-reading-hall-forecourt");
  m.decoration=true;
  // Successive inlay layers sit 1Ã¢â‚¬â€œ3 mm above the ash bed, below the
  // existing ground markings. All rail approaches keep their floor height.
  function slab(mat,x,z,w,d,y=-.0739){
    face(m,mat,[[x,y,z],[x,y,z+d],[x+w,y,z+d],[x+w,y,z]]);
  }
  const stone=["clStone","clPlaster","clStone","clStone","clSage","clStone","clPlaster"];
  for(let i=0;i<10;i++){
    const z=-25.2+1.5*i;
    for(let j=0;j<12;j++){
      const x=-15+2*j;
      slab(stone[(i*3+j*5+i*j)%7],x+.019,z+.017,1.962,1.465);
    }
  }
  for(const s of [-1,1]){
    const x=-6+s*1.88;
    slab("clGreen",x-.174,-25.18,.348,14.974,-.0729);
    slab("clOchre",x-.023,-25.18,.046,14.974,-.0722);
    slab("clBrick",x+s*.269-.042,-25.18,.084,14.974,-.0729);
  }
  // The brass seam runs out of the hall's court to the east crossing.
  // Pale stone shoulders outline both ground exits without raising a curb.
  for(let i=0;i<6;i++){
    for(let j=0;j<3;j++)
      slab((i+j)%4?"clStone":"clPlaster",9.02+i*1.34,-15.43+1.5*j,1.307,1.46);
  }
  for(const s of [-1,1]){
    const x=19.5+s*1.97;
    slab("clBrick",x-.218,-30.6,.436,12.2,-.0729);
    slab("clOchre",x-.036,-30.6,.072,12.2,-.0722);
    slab("clGreen",9.01,-13.275+s*1.87,8.01,.17,-.0729);
  }
  for(const side of [-1,1]){
    const z=side<0?-29.28:-19.72;
    for(let i=0;i<6;i++){
      for(let j=0;j<3;j++)
        slab((i+j)%3?"clStone":"clPlaster",17.04+j*1.655,
          z+side*(i+.5)*1.48-.726,1.624,1.452);
    }
  }
  for(const [x,z] of [[-6,-22.21],[-6,-17.69],[-6,-13.19],[19.5,-13.19],[19.5,-35.81]]){
    for(let i=0;i<8;i++){
      const at=(t,r)=>[x+Math.cos(t*Math.PI/4)*r,-.0722,z+Math.sin(t*Math.PI/4)*r];
      face(m,i%2?"clClay":"clGreen",[at(i,.24),at(i+.5,.449),at(i,1.163),at(i-.5,.449)]);
    }
  }
  // Keep each paving column in one run from the hall out to the yard.
  m.faces.sort((a,b)=>{
    const left=m.vertices[a.indices[0]],right=m.vertices[b.indices[0]];
    return left[0]-right[0] || right[2]-left[2];
  });
  return m;
}

function fitBookmark(m,models){
  const index=models.find(model=>model.id==="frontline-foundry");
  const cabinet=index.faces.splice(0); // Submit the two index panels together before their housing.
  const surface=(id,w,h,d,s)=>panel(models.find(model=>model.id===id),([x,y,z])=>[x/w,y/h,s*z/d],s);
  for(const s of [-1,1]){
    fieldCase(surface("frontline-salvage",2.75,1.85,1.15,s));
    bindings(surface("frontline-screen-1",3.8,1.85,.75,s),s);
    reader(surface("frontline-foundry",3.1,1.3,1.15,s),s);
  }
  index.faces.push(...cabinet);
  fitErrata(models,layout["cinder-library"].cover);
  hall(m);
}

export function withBookmark(scene){
  const tiles=forecourt();
  return {...scene,fitBookmark,materials:{...scene.materials,...colours,...errataMaterials},
    meshes:[...scene.meshes,tiles],instances:[...scene.instances,instance(tiles.id,0,0,0)]};
}
