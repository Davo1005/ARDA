import {actorInView,MechanicRenderer} from "./world-renderer.js";
import {emitterGrainAxes} from "./remote-emitter.js";
import {sceneSurfaces,createSceneLightLookup} from "./world-surfaces.js";
import {WorldSunlight, sampleSunlight, shaderProgram} from "./world-sunlight.js";

// Atlas cells are ordered left to right, top to bottom. Repeat lengths are in metres.
const surfaces = [
  {metres: 1.9, strength: .62, materials: ["mortar","tuffRose","tuffPeach","tuffDusk","tuffGrey","tuffLight","basalt","basaltLight","basaltDark"]},
  {metres: 3.6, strength: .57, materials: ["concrete","concreteShade","skylightFloor","frameShadow","oilyFloor"]},
  {metres: 1.65, strength: .48, materials: ["tramRed","tramShade","tramIvory","tramRoof"]},
  {metres: 1.1, strength: .42, materials: ["steel","lattice","railWeb","railHead","millScale","zinc","brass"]}
];

// Static surfaces sample the sun in mesh order. For the same unmodified tray
// scene, one bit per ray records which samples received the common shade level.
function trayLighting(mask,exposure){
  let next=0;
  if(mask.bits)return ()=>{
    const i=next++;
    return (mask.bits[i>>>5] & (1<<(i&31))) ? mask.shade : 1;
  };
  const bits=[];
  let shade,uniform=true;
  function sample(x,z,y){
    const i=next++,level=exposure(x,z,y);
    if(level!==1){
      shade??=level;
      if(level!==shade)uniform=false;
      bits[i>>>5]|=1<<(i&31);
    }
    return level;
  }
  sample.finish=()=>{
    if(!uniform)return;
    mask.shade=shade;
    mask.bits=new Uint32Array(Math.ceil(next/32));
    mask.bits.set(bits);
  };
  return sample;
}

// Geometry is supplied in metres by the depot scene. Bake its static transforms once.
export function worldTriangles(scene,world,shoots) {
  const meshes = new Map(scene.meshes.map(mesh => [mesh.id, mesh]));
  const flatGroup = surfaces.length;
  const groups = Array.from({length: flatGroup+1}, () => []);
  const finishes=[];
  const normals=groups.map(()=>[]);
  const materialGroups = new Map(surfaces.flatMap((surface, i) => surface.materials.map(id => [id, i])));
  const sharedFinishes=new Map();
  for(const [id,finish] of sceneSurfaces(scene,world==="depot"?materialGroups:null)){
    if(sharedFinishes.has(finish)){
      materialGroups.set(id,sharedFinishes.get(finish));
      continue;
    }
    const index=groups.length;
    sharedFinishes.set(finish,index);
    materialGroups.set(id,index);finishes[index]=finish;groups.push([]);normals[index]=[];
  }
  let glowGroup=-1;
  for(const id of ["flLamp","flSignal","flGlow"]){
    if(!scene.materials[id])continue;
    if(glowGroup<0){glowGroup=groups.length;groups.push([]);normals.push([]);}
    materialGroups.set(id,glowGroup);
  }
  // Painted markings form the last, flat-colour batch. Preserve their layer
  // order and let the supporting surface provide depth for the actor pass.
  const decalGroup=groups.length;
  const exposure=createSceneLightLookup(scene);
  const incident=shoots?.lighting ? trayLighting(shoots.lighting,exposure) : exposure;
  const light = scene.lighting.direction;
  const underShoots=shoots && shootShadow(scene,meshes,light);
  const channelValues=hex=>[1,3,5].map(start=>parseInt(hex.slice(start,start+2),16)/255);
  const sun=channelValues(scene.lighting.color);
  const ambient=channelValues(scene.lighting.ambient);
  for (const instance of scene.instances) {
    const mesh = meshes.get(instance.mesh);
    const [sx, sy, sz] = instance.scale;
    const [tx, ty, tz] = instance.position;
    const c = Math.cos(instance.rotationY), s = Math.sin(instance.rotationY);
    const points = mesh.vertices.map(([x, y, z]) => [
      tx + c*x*sx + s*z*sz, ty + y*sy, tz - s*x*sx + c*z*sz
    ]);
    const leaves=shoots && mesh.shootFaces;
    for (const face of mesh.faces) {
      const {indices, material, decal}=face;
      const a=points[indices[0]], b=points[indices[1]], d=points[indices[2]];
      const ux=b[0]-a[0], uy=b[1]-a[1], uz=b[2]-a[2];
      const vx=d[0]-a[0], vy=d[1]-a[1], vz=d[2]-a[2];
      const nx=uy*vz-uz*vy, ny=uz*vx-ux*vz, nz=ux*vy-uy*vx;
      const normalLength=Math.hypot(nx, ny, nz);
      if (!normalLength) continue;
      const diffuse=Math.max(0,(nx*light[0]+ny*light[1]+nz*light[2])/normalLength);
      const shade=0.76+0.31*diffuse;
      const rgb=parseInt(scene.materials[material].color.slice(1), 16);
      if(decal && !groups[decalGroup]){groups.push([]);normals.push([]);}
      const assigned=decal ? decalGroup : materialGroups.get(material) ?? flatGroup;
      // Tiny fasteners and lettering keep their painted colour. Their physical
      // footprint cannot resolve an architectural grain repeat at walking scale.
      const group=finishes[assigned]?.inferred && normalLength<.12 ? flatGroup : assigned;
      if(leaves?.has(face)){
        const spans=shoots[group]??=[];
        spans.push([groups[group].length/8,3*(indices.length-2)]);
      }
      const color=[rgb>>16,(rgb>>8)&255,rgb&255].map((channel,i) =>
        channel*(group===glowGroup?1:world==="depot"?shade:.12+.65*ambient[i]+.36*diffuse*sun[i])/255);
      const finish=finishes[group];
      const metres=finish?.metres ?? surfaces[group]?.metres ?? 1;
      const normal=[nx/normalLength,ny/normalLength,nz/normalLength];
      // Project along the dominant world-space normal. Adjacent coplanar faces share UVs.
      const horizontal=Math.abs(ny)>=Math.max(Math.abs(nx),Math.abs(nz));
      const side=Math.abs(nx)>Math.abs(nz);
      // The tray mask records each face corner once. In a triangle fan the
      // first and previous outer corners already have the same normal offset.
      let firstVisibility, lastVisibility;
      for (let i=1; i<indices.length-1; i++) {
        for (let corner=0; corner<3; corner++) {
          const index=indices[corner===0 ? 0 : i+corner-1];
          const [x,y,z]=points[index];
          const u=horizontal || !side ? x : z;
          const v=horizontal ? z : -y;
          if(finish && !finish.inferred){
            const px=x+normal[0]*.06,pz=z+normal[2]*.06,py=y+normal[1]*.06;
            const visibility=shoots && i>1 && corner<2
              ? (corner===0 ? firstVisibility : lastVisibility)
              : .58+.42*incident(px,pz,py);
            if(corner===0)firstVisibility=visibility;
            if(corner===2)lastVisibility=visibility;
            // Every emitted vertex still needs its own index in the bare tray.
            if(visibility<1 && underShoots?.(px,pz,py)){
              (shoots.receivers[group]??=[]).push({at:groups[group].length/8,px,pz,py,color});
            }
            groups[group].push(x,y,z,color[0]*visibility,color[1]*visibility,color[2]*visibility,u/metres,v/metres);
          }else groups[group].push(x,y,z,color[0],color[1],color[2],u/metres,v/metres);
          normals[group].push(normal[0],normal[1],normal[2]);
        }
      }
    }
  }
  const data=new Float32Array(groups.reduce((length,group) => length+group.length,0));
  let offset=0;
  const normalData=new Float32Array(data.length/8*3);
  const batches=groups.map((group,index) => {
    const first=offset/8;
    data.set(group,offset);
    normalData.set(normals[index],first*3);
    let left=Infinity,right=-Infinity,near=Infinity,far=-Infinity;
    for(let i=0;i<group.length;i+=8){
      left=Math.min(left,group[i]);right=Math.max(right,group[i]);
      near=Math.min(near,group[i+2]);far=Math.max(far,group[i+2]);
    }
    offset+=group.length;
    return {first,count:group.length/8,finish:finishes[index],emissive:index===glowGroup,decal:index===decalGroup,x:(left+right)/2,z:(near+far)/2,
      radiusX:(right-left)/2,radiusZ:(far-near)/2};
  });
  incident.finish?.();
  return {data,batches,normalData,light,exposure,crewOutfit:scene.crewOutfit};
}

// Project the young leaves along the same rays as createSceneLightLookup. Only
// shaded vertices under this patch can gain light when the shoots disappear.
function shootShadow(scene,meshes,[dx,dy,dz]){
  let left=Infinity,right=-Infinity,near=Infinity,far=-Infinity;
  for(const {mesh,position:[x,y,z],scale:[sx,sy,sz],rotationY} of scene.instances){
    const model=meshes.get(mesh);
    if(!model.shootFaces)continue;
    const c=Math.cos(rotationY),s=Math.sin(rotationY);
    for(const face of model.shootFaces)for(const i of face.indices){
      const [a,b,d]=model.vertices[i],h=y+sy*b;
      const u=x+c*a*sx+s*d*sz-h*dx/dy,v=z-s*a*sx+c*d*sz-h*dz/dy;
      left=Math.min(left,u);right=Math.max(right,u);
      near=Math.min(near,v);far=Math.max(far,v);
    }
  }
  return (x,z,h)=>{
    const u=x-h*dx/dy,v=z-h*dz/dy;
    return u>=left && u<=right && v>=near && v<=far;
  };
}

// An inspection owns one baked world. For the repaired bowl, omit just the leaf
// spans from each material and leave every other vertex in the original order.
export function trayInspection(scene,world,lighting){
  const shoots=[];
  shoots.lighting=lighting;
  shoots.receivers=[];
  let ordinary,joined,bare;
  return current=>{
    if(!ordinary)ordinary=worldTriangles(scene,world,shoots);
    if(current===scene)return ordinary;
    joined??=scene.joinedTrayScene();
    if(current!==joined)return worldTriangles(current,world);
    if(bare)return bare;
    const omitted=shoots.flat().reduce((n,[,count])=>n+count,0);
    if(!omitted)return bare=worldTriangles(joined,world);
    const data=new Float32Array(ordinary.data.length-8*omitted);
    const normalData=new Float32Array(ordinary.normalData.length-3*omitted);
    const exposure=createSceneLightLookup(joined);
    let cursor=0;
    const batches=ordinary.batches.map((batch,index)=>{
      const first=cursor;
      let source=batch.first;
      function copy(end){
        data.set(ordinary.data.subarray(8*source,8*end),8*cursor);
        normalData.set(ordinary.normalData.subarray(3*source,3*end),3*cursor);
        cursor+=end-source;
      }
      for(const [start,count] of shoots[index]??[]){
        copy(batch.first+start);
        source=batch.first+start+count;
      }
      copy(batch.first+batch.count);
      for(const {at,px,pz,py,color} of shoots.receivers[index]??[]){
        let vertex=first+at;
        for(const [start,count] of shoots[index]??[])if(start<at)vertex-=count;
        const visibility=.58+.42*exposure(px,pz,py);
        for(let k=0;k<3;k++)data[8*vertex+3+k]=color[k]*visibility;
      }
      return {...batch,first,count:cursor-first};
    });
    return bare={...ordinary,data,normalData,batches,exposure};
  };
}

// Preserve triangle order for coplanar decals. Large materials can span several
// buildings, so test smaller runs against the camera before submitting them.
function cameraBatches({data,batches}) {
  const ranges=[];
  for(const [slot,batch] of batches.entries()){
    if(!batch.count)continue;
    const {first,count,finish,emissive}=batch;
    const step=count<768 || emissive ? count : 192;
    for(let start=first;start<first+count;start+=step){
      const end=Math.min(start+step,first+count);
      let x0=Infinity,y0=Infinity,z0=Infinity,x1=-Infinity,y1=-Infinity,z1=-Infinity;
      for(let p=start*8;p<end*8;p+=8){
        x0=Math.min(x0,data[p]);x1=Math.max(x1,data[p]);
        y0=Math.min(y0,data[p+1]);y1=Math.max(y1,data[p+1]);
        z0=Math.min(z0,data[p+2]);z1=Math.max(z1,data[p+2]);
      }
      ranges.push({slot,first:start,count:end-start,finish,emissive,decal:batch.decal,drawnTile:null,
        x:(x0+x1)/2,y:(y0+y1)/2,z:(z0+z1)/2,
        radiusX:(x1-x0)/2,radiusY:(y1-y0)/2,radiusZ:(z1-z0)/2});
    }
  }
  return ranges;
}

// UV scale and tint are already in the vertex buffer. Only merge neighbouring
// material slots when all remaining shader inputs match, including the live
// tile. A loading atlas can replace its fallback between two frames.
function sameSurface(a,b){
  if(a.slot===b.slot)return true;
  const f=a.finish,g=b.finish;
  return f && g && a.drawnTile===b.drawnTile && f.strength===g.strength &&
    f.roughness===g.roughness && f.specular===g.specular;
}

const vertexSource = `
  attribute vec3 position;
  attribute vec3 color;
  attribute vec2 uv;
  attribute vec3 normal;
  attribute vec4 emitterLight;
  uniform bool isMechanic;
  uniform float emitterExposureGain;
  uniform mat4 jointWorld;
  uniform vec3 camera;
  uniform vec2 heading;
  uniform vec2 projection;
  varying vec3 tint;
  varying vec2 texCoord;
  varying vec3 surfaceView;
  varying vec3 surfaceNormal;
  varying vec3 shadowCoord;
  varying vec3 terrainPoint;
  uniform vec4 shadowExtent;
  uniform mediump vec4 shadowLight;
  varying float emitterChannel;
  void main() {
    vec3 world = isMechanic ? (jointWorld * vec4(position,1.0)).xyz : position;
    vec3 delta = world - camera;
    surfaceView = -delta;
    surfaceNormal = normal;
    terrainPoint = world;
    shadowCoord = vec3((world.xz-world.y*shadowLight.xy-shadowExtent.xy)*shadowExtent.zw,
                       (world.y-shadowLight.z)*shadowLight.w);
    float right = dot(delta.xz, vec2(heading.y, -heading.x));
    float depth = dot(delta.xz, heading);
    // Perspective depth for a near plane of 0.06 m and a far plane of 200 m.
    gl_Position = vec4(right * projection.x, delta.y * projection.y, 1.0006 * depth - 0.120036, depth);
    tint = color;
    texCoord = uv;
    emitterChannel = 0.0;
    if (isMechanic) {
      vec3 n = mat3(jointWorld) * normal;
      float incidence = dot(n,vec3(-0.51,0.78,-0.36));
      if (emitterLight.x > 0.0) {
        float facing = dot(n,delta) / max(length(delta),0.0001);
        float rim = 1.0 - min(1.0,abs(facing));
        float wrap = 0.5 + 0.5 * clamp(incidence,-1.0,1.0);
        tint *= dot(emitterLight.xyz,vec3(1.0,wrap,rim*rim)) * emitterExposureGain;
        emitterChannel = emitterLight.w;
        texCoord = vec2(dot(position, vec3(${emitterGrainAxes[0].join(",")})),
                        dot(position, vec3(${emitterGrainAxes[1].join(",")})));
      } else {
        tint *= 0.76 + 0.31 * max(0.0,incidence);
      }
    }
  }`;
const fragmentSource = `
  #ifdef GL_FRAGMENT_PRECISION_HIGH
    precision highp float;
  #else
    precision mediump float;
  #endif
  uniform sampler2D colorMap;
  uniform sampler2D emitterGrainMap;
  uniform bool translucentEffect;
  uniform vec3 surfaceMean;
  uniform float surfaceStrength;
  uniform vec2 finishResponse;
  uniform vec3 surfaceSun;
  uniform bool environment;
  uniform float environmentDetail;
  uniform vec4 atmosphere;
  uniform vec4 reliefFootprint;
  uniform vec4 machineFootprint;
  uniform vec3 wetAccent;
  ${sampleSunlight}
  varying vec3 surfaceView;
  varying vec3 surfaceNormal;
  varying vec3 shadowCoord;
  varying vec3 terrainPoint;
  varying vec3 tint;
  varying vec2 texCoord;
  varying float emitterChannel;
  float groundDistanceSquared(vec4 footprint) {
    vec2 gap=max(abs(terrainPoint.xz-footprint.xy)-footprint.zw,vec2(0.0));
    return dot(gap,gap);
  }
  void main() {
    if (translucentEffect) {
      gl_FragColor = vec4(tint, texCoord.x);
    } else if (emitterChannel > 0.5) {
      vec3 grain = texture2D(emitterGrainMap, texCoord).rgb;
      float tone = emitterChannel < 1.5 ? grain.r : emitterChannel < 2.5 ? grain.g : grain.b;
      gl_FragColor = vec4(tint * tone * (255.0/128.0), 1.0);
    } else {
      vec3 grain = texture2D(colorMap, texCoord).rgb / max(surfaceMean, vec3(0.08));
      vec3 base = tint * mix(vec3(1.0), clamp(grain,0.40,1.75), surfaceStrength);
      vec3 n = surfaceNormal;
      vec3 v = normalize(surfaceView);
      vec2 occlusion = vec2(0.0);
      if(environment && environmentDetail>0.0){
        occlusion=shadeAt(shadowCoord,n)*environmentDetail;
        // Compare the true receiver and occluder heights. Close contacts retain
        // less scattered sky light than an opening under a distant canopy.
        base*=vec3(1.0)-vec3(.30,.265,.22)*occlusion.x-.075*occlusion.y;
        // Two known equipment plinths meet the pavement. Limit their contact
        // shadows and reflected lamp colour to nearby upward-facing surfaces.
        if(n.y>.65 && terrainPoint.y<.65){
          float relief=groundDistanceSquared(reliefFootprint);
          float machine=groundDistanceSquared(machineFootprint);
          float floorWeight=(1.0-smoothstep(.10,.65,abs(terrainPoint.y)))*environmentDetail;
          float contact=1.0-smoothstep(0.0,.78,min(relief,machine));
          base*=1.0-.25*contact*floorWeight;
          base+=wetAccent*(1.0-smoothstep(.05,6.4,machine))*floorWeight*(.60+.40*abs(v.z));
        }
        if(surfaceStrength>0.0){
          float broad=texture2D(colorMap,texCoord*.213+vec2(.31,.17)).g/max(surfaceMean.g,.08)-1.0;
          base*=1.0+clamp(broad,-.35,.35)*surfaceStrength*.39*environmentDetail;
        }
      }
      if (finishResponse.y > 0.0) {
        vec3 halfVector=normalize(surfaceSun+v);
        float gloss=pow(max(0.0,dot(n,halfVector)),mix(130.0,12.0,finishResponse.x));
        float edge=1.0-min(1.0,abs(dot(n,v)));
        base+=finishResponse.y*(vec3(1.0,.93,.78)*.40*gloss*(1.0-occlusion.x)
                              +vec3(.77,.89,.98)*.19*edge*edge);
      }
      if(environment)base=mix(base,atmosphere.rgb,atmosphere.a*environmentDetail*smoothstep(12.0,96.0,length(surfaceView)));
      gl_FragColor = vec4(base,1.0);
    }
  }`;

function uploadSurfaces(gl, atlas) {
  // Independent repeatable tiles prevent filtering across material borders in distant mips.
  const tile=document.createElement("canvas");
  const cellWidth=atlas.naturalWidth/2, cellHeight=atlas.naturalHeight/2;
  tile.width=tile.height=2 ** Math.floor(Math.log2(Math.min(cellWidth,cellHeight)));
  const ctx=tile.getContext("2d",{willReadFrequently:true});
  return surfaces.map((surface,i) => {
    ctx.drawImage(atlas,(i%2)*cellWidth,Math.floor(i/2)*cellHeight,cellWidth,cellHeight,0,0,tile.width,tile.height);
    const pixels=ctx.getImageData(0,0,tile.width,tile.height).data;
    const mean=[0,0,0];
    for(let p=0;p<pixels.length;p+=4) {
      mean[0]+=pixels[p]; mean[1]+=pixels[p+1]; mean[2]+=pixels[p+2];
    }
    const texture=gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D,texture);
    gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,tile);
    gl.generateMipmap(gl.TEXTURE_2D);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
    return {texture,mean:mean.map(value=>value/(tile.width*tile.height*255)),strength:surface.strength};
  });
}

// Both the live frame and the cached transparent layer use the same filter.
// Leave sky, scope and HUD drawing in the destination's original coordinates.
function compositeGeometry(ctx,surface){
  const {width,height}=ctx.canvas;
  if(surface.height===height){
    ctx.drawImage(surface,0,0);
    return;
  }
  ctx.save();
  ctx.imageSmoothingEnabled=true;
  ctx.imageSmoothingQuality="medium";
  ctx.drawImage(surface,0,0,width,height);
  ctx.restore();
}

export class DepotRenderer {
  constructor(scene,world,tray) {
    this.tray=tray;
    this.surface = document.createElement("canvas");
    const gl = this.surface.getContext("webgl", {alpha:true, antialias:true, premultipliedAlpha:true});
    if (!gl) throw Error("WebGL unavailable for depot geometry");
    this.gl = gl;
    this.scene=scene;this.world=world;
    this.environmentDetail=1;
    this.smoothSmallScreens=false;
    this.surface.addEventListener("webglcontextlost", event => event.preventDefault());
    this.surface.addEventListener("webglcontextrestored", () => this.initialize());
    this.initialize();
  }

  loadDepotAtlas() {
    if(this.atlasRequested || this.world!=="depot")return;
    this.atlasRequested=true;
    const gl=this.gl;
    const atlas=new Image();
    atlas.onload=()=>{
      this.atlas=atlas;
      if(!gl.isContextLost())this.surfaceTiles=uploadSurfaces(gl,atlas);
    };
    atlas.src=new URL("./assets/depot/surfaces.webp",import.meta.url).href;
  }

  initialize() {
    const gl = this.gl;
    const program = shaderProgram(gl,vertexSource,fragmentSource);
    this.program=program;
    gl.useProgram(program);
    this.attributes = ["position","color","uv"].map(name => gl.getAttribLocation(program,name));
    for (const location of this.attributes) gl.enableVertexAttribArray(location);
    this.uniforms = Object.fromEntries(["camera","heading","projection","surfaceMean","surfaceStrength","translucentEffect","finishResponse","surfaceSun","shadowLight","shadowExtent","shadowMap","environment","environmentDetail","atmosphere","reliefFootprint","machineFootprint","wetAccent"].map(name => [name,gl.getUniformLocation(program,name)]));
    this.sunlight=new WorldSunlight(gl);
    this.surfaceNormal=gl.getAttribLocation(program,"normal");
    this.normalBuffer=gl.createBuffer();
    this.worldTiles=new Map();
    this.anisotropy=gl.getExtension("EXT_texture_filter_anisotropic");
    this.multiDraw=gl.getExtension("WEBGL_multi_draw");
    this.staticBuffer = gl.createBuffer();
    this.effectBuffer = gl.createBuffer();
    this.mechanics = new MechanicRenderer(gl,program);
    this.plainSurface={texture:gl.createTexture(),mean:[1,1,1],strength:0};
    gl.bindTexture(gl.TEXTURE_2D,this.plainSurface.texture);
    gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,1,1,0,gl.RGBA,gl.UNSIGNED_BYTE,new Uint8Array([255,255,255,255]));
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.NEAREST);
    this.surfaceTiles=this.atlas ? uploadSurfaces(gl,this.atlas) : [];
    gl.enable(gl.DEPTH_TEST);
    gl.clearColor(0,0,0,0);
    this.setScene(this.scene,this.world);
  }

  setScene(scene,world,resumeTray=false) {
    const bound=resumeTray && this.tray && this.scene===scene && this.world===world;
    this.scene=scene;this.world=world;
    this.lastView=null;
    this.stillReady=false;
    const gl=this.gl;
    if(gl.isContextLost())return;
    // An ordinary close already restored the planted scene on this context.
    // Rebuild the visit's CPU copy here so the first repair stays responsive.
    if(bound){
      this.tray(scene);
      return;
    }
    for(const texture of this.worldTiles.values())gl.deleteTexture(texture);
    this.worldTiles.clear();
    const geometry=this.tray ? this.tray(scene) : worldTriangles(scene,world);
    this.mechanics.exposure=geometry.exposure;
    this.mechanics.crewOutfit=geometry.crewOutfit;
    this.count=geometry.data.length/8;
    this.batches=cameraBatches(geometry);
    // Disjoint visible ranges reuse these two lists for every material and frame.
    this.rangeStarts=new Int32Array(this.batches.length);
    this.rangeCounts=new Int32Array(this.batches.length);
    // Split a draw only if it skips roughly one material's worth of geometry.
    // Keep the threshold between two and 32 chunks, including on sparse maps.
    const materials=geometry.batches.filter(batch=>batch.count).length;
    this.splitThreshold=Math.min(6144,Math.max(384,this.count/Math.max(1,materials)));
    gl.bindBuffer(gl.ARRAY_BUFFER,this.staticBuffer);
    gl.bufferData(gl.ARRAY_BUFFER,geometry.data,gl.STATIC_DRAW);
    if(geometry.normalData){
      gl.bindBuffer(gl.ARRAY_BUFFER,this.normalBuffer);
      gl.bufferData(gl.ARRAY_BUFFER,geometry.normalData,gl.STATIC_DRAW);
    }
    this.hasWorldNormals=Boolean(geometry.normalData);
    const length=Math.hypot(...geometry.light)||1;
    gl.uniform3fv(this.uniforms.surfaceSun,geometry.light.map(n=>n/length));
    this.sunlight.bake(this.staticBuffer,geometry,this.program,this.attributes);
    gl.activeTexture(gl.TEXTURE2);
    gl.bindTexture(gl.TEXTURE_2D,this.sunlight.texture);
    gl.activeTexture(gl.TEXTURE0);
    gl.uniform1i(this.uniforms.shadowMap,2);
    gl.uniform4fv(this.uniforms.shadowLight,this.sunlight.light);
    gl.uniform4fv(this.uniforms.shadowExtent,this.sunlight.extent);
    const mist=scene.atmosphere?.hazeColor ?? scene.lighting.ambient;
    const haze=Math.min(.35,Math.max(0,scene.atmosphere?.hazeStrength ?? .23));
    gl.uniform4fv(this.uniforms.atmosphere,[...[1,3,5].map(i=>parseInt(mist.slice(i,i+2),16)/255),haze]);
    const footprint=block=>block ? [block.x,block.z,block.w/2,block.d/2] : [0,0,-1000,-1000];
    const cover=scene.frontline?.cover ?? [];
    gl.uniform4fv(this.uniforms.reliefFootprint,footprint(cover[0]));
    gl.uniform4fv(this.uniforms.machineFootprint,footprint(cover[1]));
    const lamp=scene.atmosphere?.glow ?? "#ffffff";
    const bounce=scene.atmosphere?.weather==="rain" ? .060 : 0;
    gl.uniform3fv(this.uniforms.wetAccent,[1,3,5].map(i=>bounce*parseInt(lamp.slice(i,i+2),16)/255));
    this.loadDepotAtlas();
  }

  bind(buffer) {
    const gl=this.gl;
    gl.bindBuffer(gl.ARRAY_BUFFER,buffer);
    for (const [i, size, offset] of [[0,3,0],[1,3,12],[2,2,24]]) {
      gl.vertexAttribPointer(this.attributes[i],size,gl.FLOAT,false,32,offset);
    }
  }

  worldTexture(tile) {
    if(this.worldTiles.has(tile))return this.worldTiles.get(tile);
    const gl=this.gl, texture=gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D,texture);
    gl.pixelStorei(gl.UNPACK_ALIGNMENT,1);
    tile.forEach(({size,values},level)=>gl.texImage2D(gl.TEXTURE_2D,level,gl.LUMINANCE,size,size,0,gl.LUMINANCE,gl.UNSIGNED_BYTE,values));
    gl.pixelStorei(gl.UNPACK_ALIGNMENT,4);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
    if(this.anisotropy){
      gl.texParameterf(gl.TEXTURE_2D,this.anisotropy.TEXTURE_MAX_ANISOTROPY_EXT,
        Math.min(4,gl.getParameter(this.anisotropy.MAX_TEXTURE_MAX_ANISOTROPY_EXT)));
    }
    this.worldTiles.set(tile,texture);
    return texture;
  }

  drawRanges(length) {
    const {gl,rangeStarts,rangeCounts}=this;
    if(length===1)gl.drawArrays(gl.TRIANGLES,rangeStarts[0],rangeCounts[0]);
    else this.multiDraw.multiDrawArraysWEBGL(gl.TRIANGLES,rangeStarts,0,rangeCounts,0,length);
  }

  drawEffects(faces, translucent=false) {
    if (!faces.length) return;
    // Foot shadows alone can emit thousands of vertices in a full room.
    // Reuse the upload buffer and preserve the translucent triangle order.
    let size=0;
    for(const {points,opacity=1} of faces){
      if((opacity<1)===translucent && points.length>=3)size+=(points.length-2)*24;
    }
    if(!size)return;
    if(!this.effectData || this.effectData.length<size){
      this.effectData=new Float32Array(2**Math.ceil(Math.log2(size)));
    }
    const data=this.effectData;
    let cursor=0;
    for(const {points,color,opacity=1} of faces){
      if((opacity<1)!==translucent)continue;
      const r=color[0]/255,g=color[1]/255,b=color[2]/255;
      for(let i=1;i<points.length-1;i++){
        for(let corner=0;corner<3;corner++){
          const p=points[corner===0?0:i+corner-1];
          data[cursor++]=p[0];data[cursor++]=p[1];data[cursor++]=p[2];
          data[cursor++]=r;data[cursor++]=g;data[cursor++]=b;
          data[cursor++]=opacity;data[cursor++]=0;
        }
      }
    }
    const gl = this.gl;
    this.bind(this.effectBuffer);
    gl.bufferData(gl.ARRAY_BUFFER, data.subarray(0,cursor), gl.STREAM_DRAW);
    if (translucent) {
      gl.uniform1i(this.uniforms.translucentEffect,1);
      gl.enable(gl.BLEND);
      gl.blendFuncSeparate(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA,gl.ONE,gl.ONE_MINUS_SRC_ALPHA);
      gl.depthMask(false);
    }
    gl.drawArrays(gl.TRIANGLES, 0, cursor/8);
    if (translucent) {
      gl.depthMask(true);
      gl.disable(gl.BLEND);
      gl.uniform1i(this.uniforms.translucentEffect,0);
    }
  }

  draw(ctx, player, players, yaw, now, focal, eye, effectFaces=[], heightAt) {
    const gl=this.gl;
    if (gl.isContextLost()) return false;
    const {width,height}=ctx.canvas;
    const sine=Math.sin(yaw), cosine=Math.cos(yaw), tanX=width/(2*focal);
    const visible=players.filter(peer=>actorInView(peer,player,sine,cosine,tanX));
    // The upright edge of Ink Junction's press can hide a whole crouched
    // silhouette between columns. Sample both axes there, keeping the
    // original projection, depth test and final canvas coordinates.
    const smooth=this.smoothSmallScreens && width<=480 && height<=1024;
    // At 360 px, 720 columns still lose the crouched +340 mm angle.
    // 828 columns preserve that angle and the rest of the tested lane.
    const inkLandscape=smooth && this.world==="melbourne" && width>=height;
    const rasterWidth=inkLandscape ? Math.round(width*23/10) : width;
    const rasterHeight=smooth ? height*2 : height;
    const solo=!effectFaces.length && !visible.length;
    const last=this.lastView;
    const steady=solo && last && last.x===player.x && last.z===player.z && last.eye===eye && last.yaw===yaw &&
      last.focal===focal && last.width===width && last.height===height &&
      last.rasterWidth===rasterWidth && last.rasterHeight===rasterHeight &&
      last.detail===this.environmentDetail &&
      last.surfaces===this.surfaceTiles && this.batches.every(batch=>!batch.drawnTile || batch.drawnTile===batch.finish.tile);
    if(steady && this.stillReady){
      ctx.drawImage(this.stillCanvas,0,0);
      return true;
    }
    if(this.surface.width!==rasterWidth)this.surface.width=rasterWidth;
    if(this.surface.height!==rasterHeight)this.surface.height=rasterHeight;
    gl.viewport(0,0,rasterWidth,rasterHeight);
    gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    gl.uniform3f(this.uniforms.camera,player.x,eye,player.z);
    gl.uniform2f(this.uniforms.heading,sine,cosine);
    gl.uniform2f(this.uniforms.projection,2*focal/width,2*focal/height);
    gl.uniform1i(this.uniforms.environment,1);
    gl.uniform1f(this.uniforms.environmentDetail,this.environmentDetail);
    this.bind(this.staticBuffer);
    if(this.hasWorldNormals){
      gl.bindBuffer(gl.ARRAY_BUFFER,this.normalBuffer);
      gl.enableVertexAttribArray(this.surfaceNormal);
      gl.vertexAttribPointer(this.surfaceNormal,3,gl.FLOAT,false,0,0);
    }
    const absSin=Math.abs(sine),absCos=Math.abs(cosine),tanY=height/(2*focal);
    // Project each box onto each side plane directly. Its widest horizontal
    // point and its furthest point need not occupy the same corner.
    const rightX=Math.abs(cosine-sine*tanX),rightZ=Math.abs(sine+cosine*tanX);
    const leftX=Math.abs(cosine+sine*tanX),leftZ=Math.abs(sine-cosine*tanX);
    const {rangeStarts,rangeCounts,multiDraw}=this;
    // The extension can skip longer gaps without a new CPU submission.
    const bridge=multiDraw?Math.min(768,this.splitThreshold):this.splitThreshold;
    let run=null,end=0,length=0;
    for(const batch of this.batches){
      batch.drawnTile=null;
      const {first,count,finish,x,y,z,radiusX,radiusY,radiusZ}=batch;
      const dx=x-player.x,dz=z-player.z;
      const depth=dx*sine+dz*cosine, projectedRadius=radiusX*absSin+radiusZ*absCos;
      const far=depth+projectedRadius+.001;
      const side=dx*cosine-dz*sine, edge=depth*tanX+.001;
      if(far<.06 || depth-projectedRadius>200.1 ||
         side>edge+radiusX*rightX+radiusZ*rightZ ||
         -side>edge+radiusX*leftX+radiusZ*leftZ ||
         Math.abs(y-eye)>far*tanY+radiusY)continue;
      if(finish)batch.drawnTile=finish.tile;
      if(run && sameSurface(run,batch)){
        const gap=first-end;
        // Keep short gaps in one contiguous range. A larger hidden interval
        // can be omitted without changing material or reordering triangles.
        if(!gap || (run.slot===batch.slot && gap<=bridge)){
          rangeCounts[length-1]+=gap+count;
          end=first+count;
          continue;
        }
        if(multiDraw){
          rangeStarts[length]=first;
          rangeCounts[length++]=count;
          end=first+count;
          continue;
        }
      }
      if(length)this.drawRanges(length);
      if(batch.decal)gl.depthMask(false);
      run=batch;
      rangeStarts[0]=first;
      rangeCounts[0]=count;
      length=1;
      end=first+count;
      gl.uniform1i(this.uniforms.environment,batch.emissive?0:1);
      if(finish){
        gl.bindTexture(gl.TEXTURE_2D,this.worldTexture(batch.drawnTile));
        gl.uniform3f(this.uniforms.surfaceMean,128/255,128/255,128/255);
        gl.uniform1f(this.uniforms.surfaceStrength,finish.strength);
        gl.uniform2f(this.uniforms.finishResponse,finish.roughness,finish.specular);
        continue;
      }
      gl.uniform2f(this.uniforms.finishResponse,0,0);
      const surface=(this.world==="depot" && this.surfaceTiles[batch.slot]) || this.plainSurface;
      gl.bindTexture(gl.TEXTURE_2D,surface.texture);
      gl.uniform3fv(this.uniforms.surfaceMean,surface.mean);
      gl.uniform1f(this.uniforms.surfaceStrength,surface.strength);
    }
    if(length)this.drawRanges(length);
    if(run?.decal)gl.depthMask(true);

    if(this.hasWorldNormals)gl.disableVertexAttribArray(this.surfaceNormal);
    gl.uniform1i(this.uniforms.environment,0);
    gl.uniform2f(this.uniforms.finishResponse,0,0);
    gl.bindTexture(gl.TEXTURE_2D,this.plainSurface.texture);
    gl.uniform3fv(this.uniforms.surfaceMean,this.plainSurface.mean);
    gl.uniform1f(this.uniforms.surfaceStrength,0);
    this.drawEffects(effectFaces);
    const shadows = this.mechanics.draw(player,visible,now,heightAt);
    this.drawEffects(shadows.concat(effectFaces),true);
    compositeGeometry(ctx,this.surface);
    // Store only the transparent geometry layer after a camera has settled.
    // Sky animation and canvas overlays continue to be composed by ArenaView.
    this.stillReady=false;
    if(steady){
      this.stillCanvas??=document.createElement("canvas");
      if(this.stillCanvas.width!==width)this.stillCanvas.width=width;
      if(this.stillCanvas.height!==height)this.stillCanvas.height=height;
      const layer=this.stillCanvas.getContext("2d");
      layer.globalCompositeOperation="copy";
      compositeGeometry(layer,this.surface);
      this.stillReady=true;
    }
    this.lastView=solo ? {x:player.x,z:player.z,eye,yaw,focal,width,height,rasterWidth,rasterHeight,detail:this.environmentDetail,surfaces:this.surfaceTiles} : null;
    return true;
  }
}
