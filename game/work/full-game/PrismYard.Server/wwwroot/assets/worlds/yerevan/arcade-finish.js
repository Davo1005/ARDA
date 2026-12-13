// UX/UI 02 · Yerevan. Original tuff finishing and reflections of the opposite platform.
import {face} from "../../depot/geometry.js";

const tuffTile = new URL("./arcade-tuff.webp", import.meta.url).href;
const bays = Array.from({length:7}, (_,i) => -19+6.6*i);
const glassX = -9.865; // In front of the deepest lit glaze, behind all glazing bars.
const radius = 1.81, spring = 2.72, sill = .77;
const clamp = (v,lo,hi) => Math.max(lo,Math.min(hi,v));
const noise = value => { const h=Math.sin(value*15.493+31.71)*41532.61; return h-Math.floor(h); };

// Split individual faces along a broken bedding seam. The face beneath the crust
// recedes into the block. A narrow facet catches the side light at the broken edge.
function cutWeatheredFaces(original) {
  const result={...original, vertices:[...original.vertices], faces:[]};
  for(const f of original.faces) {
    const p=f.indices.map(i=>original.vertices[i]);
    if(p.length!==5 || !f.material.startsWith("arcade") || !p.every(q=>q[0]===p[0][0])) {
      result.faces.push(f);
      continue;
    }
    const [x,bottom,left]=p[0], top=p[2][1], right=p[3][2], width=right-left;
    const seed=left*9.81+bottom*6.45;
    const damp=clamp(1-bottom/1.9,0,1);
    if(noise(seed+1)>.14+.69*damp || width<.22) {
      result.faces.push(f);
      continue;
    }
    const height=top-bottom, extent=(.15+.70*noise(seed+8))*(.5+.5*damp);
    const depth=.014+.042*noise(seed+4);
    const chipCentre=.18+.64*noise(seed+7);
    const chipWidth=.19+.33*noise(seed+6);
    const base=[], seam=[], lip=[], upper=[];
    // Include the original cut corner to preserve the silhouette and its mortar joint.
    const corner=(p[2][2]-left)/width;
    const samples=[0,corner,...[.13,.26,.40,.53,.65,.78,.90].filter(t=>t>corner+.025),1];
    for (const [i,t] of samples.entries()) {
      const z=left+width*t;
      const bulge=Math.max(.012,1-Math.abs(t-chipCentre)/chipWidth);
      const y=bottom+height*(.018+bulge*extent*(.60+.4*noise(seed+3*i)));
      const atTop=i===0?p[1][1]:top;
      const recess=depth*(.30+.70*bulge);
      base.push([x-recess,bottom,z]); seam.push([x-recess*.7,y,z]);
      lip.push([x,y+.006+recess*.22,z]); upper.push([x,atTop,z]);
    }
    const exposed=damp>.6 ? "arcadeBaseRind" : "arcadeFracture";
    for(let i=1;i<samples.length;i++) {
      const j=i-1;
      face(result,exposed,[base[j],seam[j],seam[i],base[i]]);
      face(result,"arcadeLip",[seam[j],lip[j],lip[i],seam[i]]);
      face(result,f.material,[lip[j],upper[j],upper[i],lip[i]]);
    }
  }
  return result;
}

export function applyArcadeFinish(scene) {
  const materials={...scene.materials};
  for(const [id,mat] of Object.entries(materials)) {
    if(!id.startsWith("arcade") || mat.surface?.kind!=="limestone") continue;
    materials[id]={...mat,surface:{...mat.surface,tileUrl:tuffTile,metres:1.85+mat.surface.metres*.48,strength:.91}};
  }
  const base=materials.arcadeReturn.surface;
  materials.arcadeBaseRind={color:"#837167",surface:{...base,metres:2.35}};
  materials.arcadeFracture={color:"#af8f79",surface:{...base,metres:2.04}};
  materials.arcadeLip={color:"#cfad90",surface:{...base,metres:1.92}};
  return {...scene,materials,meshes:scene.meshes.map(m=>m.id==="yerevan-tuff-arcade"?cutWeatheredFaces(m):m)};
}

// Precompute feathered ambient occlusion where the real masonry and column feet
// meet the paving. Transparent bands retain the slab texture and its mortar seams.
function contactShadows() {
  const patches=[], tint=[45,36,39];
  function patch(points,opacity) { patches.push({points,color:tint,opacity}); }
  const wall=-8.92;
  for(const [width,opacity] of [[.54,.08],[.34,.12],[.20,.17],[.10,.21]]) {
    const steps=42;
    for(let i=0;i<steps;i++) {
      const z=-24.93+i*49.86/steps, next=-24.93+(i+1)*49.86/steps;
      const edge=s=>wall+width*(.88+.18*Math.sin(s*.78)+.07*Math.sin(s*1.71));
      patch([[wall,.008,z],[wall,.008,next],[edge(next),.008,next],[edge(z),.008,z]],opacity);
    }
  }
  function foot(x,z,halfX,halfZ) {
    for(const [reach,opacity] of [[.49,.07],[.33,.11],[.20,.15],[.095,.22]]) {
      const points=[];
      for(let i=0;i<16;i++) {
        const a=-i*Math.PI/8, c=Math.cos(a),s=Math.sin(a);
        points.push([x+.075*reach+Math.sign(c)*Math.pow(Math.abs(c),.55)*(halfX+reach),
          .010,z+.17*reach+Math.sign(s)*Math.pow(Math.abs(s),.55)*(halfZ+reach*.86)]);
      }
      patch(points,opacity);
    }
  }
  for(const z of bays) for(const side of [-1,1]) foot(-8.73,z+side*2.045,.22,.20);
  for(const z of [-22,-15,-9,-3,4,11,18]) foot(-7.58,z,.24,.26);
  return patches;
}
const contacts=contactShadows();

// Window mirror geometry uses the station's real east-side window, roof, post and lamp positions.
// Project the virtual object onto the recessed glass and clip each band to the arched pane.
const coachWindows=[[-15.65,2.4],[-12.35,2.4],[-9.05,2.4],[-5.75,2.4],[-2.58,2.12],
  [4.06,1.54],[7,2.78],[10.35,2.44],[13.06,1.68],[18.42,1.52]];
const mirrors=[
  {x:6.4,z0:-18,z1:20,y0:.74,y1:3.19,c:[79,121,118],a:.64},
  {x:6.23,z0:-18,z1:20,y0:3.17,y1:3.55,c:[142,165,160],a:.65},
  {x:6.24,z0:-18,z1:20,y0:.90,y1:1.02,c:[214,177,115],a:.78},
  ...coachWindows.map(([z,w])=>({x:6.30,z0:z-w/2,z1:z+w/2,y0:1.19,y1:2.57,c:[41,63,71],a:1})),
  ...[-22,-15,-9,-3,4,11,18].map(z=>({x:4.1,z0:z-.14,z1:z+.14,y0:.08,y1:4.67,c:[38,55,59],a:.96})),
  ...[-19,-11,-3,5,13].map(z=>({x:.9,z0:z-.24,z1:z+.24,y0:3.66,y1:3.90,c:[250,212,151],a:1.65}))
];

export function arcadeGlassFaces(camera, eye=1.33) {
  const faces=contacts.slice();
  const distance=camera.x-glassX;
  if(distance<.06 || distance>30)return faces;
  const projected=mirrors.map(o=>{
    const ratio=distance/(distance+o.x-glassX);
    return {...o, z0:camera.z+(o.z0-camera.z)*ratio,z1:camera.z+(o.z1-camera.z)*ratio,
      y0:eye+(o.y0-eye)*ratio,y1:eye+(o.y1-eye)*ratio};
  });
  for(const bay of bays) {
    const grazing=1-distance/Math.hypot(distance,bay-camera.z);
    const opacity=.26+.34*grazing;
    function strip(from,to,bottom,top,color,alpha) {
      const left=Math.max(bay-radius,from),right=Math.min(bay+radius,to),low=Math.max(sill,bottom);
      if(right<=left || top<=low)return;
      // Split above the spring line only where the arch silhouette clips the reflection.
      const count=top>spring?Math.ceil((right-left)/.21):1;
      const head=z=>Math.min(top,spring+Math.sqrt(Math.max(0,radius**2-(z-bay)**2)));
      for(let i=0;i<count;i++) {
        const a=left+(right-left)*i/count,b=left+(right-left)*(i+1)/count;
        const ha=head(a),hb=head(b);
        if(Math.min(ha,hb)<=low)continue;
        faces.push({color,opacity:Math.min(.8,alpha*opacity),points:[
          [glassX,low,a],[glassX,ha,a],[glassX,hb,b],[glassX,low,b]]});
      }
    }
    // Cool daylight above the carriage and warmer reflected masonry below its sill.
    strip(bay-radius,bay+radius,sill,3.85,[117,148,160],.56);
    for(const item of projected) strip(item.z0,item.z1,item.y0,item.y1,item.c,item.a);
  }
  return faces;
}
