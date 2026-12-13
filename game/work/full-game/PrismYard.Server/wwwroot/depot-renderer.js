import {MechanicRenderer} from "./world-renderer.js";
import {emitterGrainAxes} from "./remote-emitter.js";
import {sceneSurfaces,createSceneLightLookup} from "./world-surfaces.js";

// Atlas cells are ordered left to right, top to bottom. Repeat lengths are in metres.
const surfaces = [
  {metres: 1.9, strength: .62, materials: ["mortar","tuffRose","tuffPeach","tuffDusk","tuffGrey","tuffLight","basalt","basaltLight","basaltDark"]},
  {metres: 3.6, strength: .57, materials: ["concrete","concreteShade","skylightFloor","frameShadow","oilyFloor"]},
  {metres: 1.65, strength: .48, materials: ["tramRed","tramShade","tramIvory","tramRoof"]},
  {metres: 1.1, strength: .42, materials: ["steel","lattice","railWeb","railHead","millScale","zinc","brass"]}
];

// Geometry is supplied in metres by the depot scene. Bake its static transforms once.
export function worldTriangles(scene,world) {
  const meshes = new Map(scene.meshes.map(mesh => [mesh.id, mesh]));
  const flatGroup = surfaces.length;
  const groups = Array.from({length: flatGroup+1}, () => []);
  const authored=sceneSurfaces(scene);
  const finishes=[];
  const normals=[];
  const materialGroups = new Map(surfaces.flatMap((surface, i) => surface.materials.map(id => [id, i])));
  for(const [id,finish] of authored){
    const index=groups.length;
    materialGroups.set(id,index);finishes[index]=finish;groups.push([]);normals[index]=[];
  }
  const exposure=createSceneLightLookup(scene);
  const light = scene.lighting.direction;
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
    for (const {indices, material} of mesh.faces) {
      const a=points[indices[0]], b=points[indices[1]], d=points[indices[2]];
      const ux=b[0]-a[0], uy=b[1]-a[1], uz=b[2]-a[2];
      const vx=d[0]-a[0], vy=d[1]-a[1], vz=d[2]-a[2];
      const nx=uy*vz-uz*vy, ny=uz*vx-ux*vz, nz=ux*vy-uy*vx;
      const normalLength=Math.hypot(nx, ny, nz);
      if (!normalLength) continue;
      const diffuse=Math.max(0,(nx*light[0]+ny*light[1]+nz*light[2])/normalLength);
      const shade=0.76+0.31*diffuse;
      const rgb=parseInt(scene.materials[material].color.slice(1), 16);
      const color=[rgb>>16,(rgb>>8)&255,rgb&255].map((channel,i) =>
        channel*(world==="depot"?shade:.12+.65*ambient[i]+.36*diffuse*sun[i])/255);
      const group=materialGroups.get(material) ?? flatGroup;
      const finish=finishes[group];
      const metres=finish?.metres ?? surfaces[group]?.metres ?? 1;
      const normal=[nx/normalLength,ny/normalLength,nz/normalLength];
      // Project along the dominant world-space normal. Adjacent coplanar faces share UVs.
      const horizontal=Math.abs(ny)>=Math.max(Math.abs(nx),Math.abs(nz));
      const side=Math.abs(nx)>Math.abs(nz);
      for (let i=1; i<indices.length-1; i++) {
        for (const index of [indices[0],indices[i],indices[i+1]]) {
          const [x,y,z]=points[index];
          const u=horizontal || !side ? x : z;
          const v=horizontal ? z : -y;
          if(finish){
            const visibility=.58+.42*exposure(x+normal[0]*.06,z+normal[2]*.06,y+normal[1]*.06);
            groups[group].push(x,y,z,...color.map(c=>c*visibility),u/metres,v/metres);
            normals[group].push(...normal);
          }else groups[group].push(x,y,z,...color,u/metres,v/metres);
        }
      }
    }
  }
  const data=new Float32Array(groups.reduce((length,group) => length+group.length,0));
  let offset=0;
  const normalData=authored.size ? new Float32Array(data.length/8*3) : null;
  const batches=groups.map((group,index) => {
    const first=offset/8;
    data.set(group,offset);
    if(finishes[index])normalData.set(normals[index],first*3);
    offset+=group.length;
    return {first,count:group.length/8,finish:finishes[index]};
  });
  return {data,batches,normalData,light,exposure};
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
  varying float emitterChannel;
  void main() {
    vec3 world = isMechanic ? (jointWorld * vec4(position,1.0)).xyz : position;
    vec3 delta = world - camera;
    surfaceView = -delta;
    surfaceNormal = normal;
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
  precision mediump float;
  uniform sampler2D colorMap;
  uniform sampler2D emitterGrainMap;
  uniform bool textured;
  uniform bool translucentEffect;
  uniform vec3 surfaceMean;
  uniform float surfaceStrength;
  uniform vec2 finishResponse;
  uniform vec3 surfaceSun;
  varying vec3 surfaceView;
  varying vec3 surfaceNormal;
  varying vec3 tint;
  varying vec2 texCoord;
  varying float emitterChannel;
  void main() {
    if (translucentEffect) {
      gl_FragColor = vec4(tint, texCoord.x);
    } else if (emitterChannel > 0.5) {
      vec3 grain = texture2D(emitterGrainMap, texCoord).rgb;
      float tone = emitterChannel < 1.5 ? grain.r : emitterChannel < 2.5 ? grain.g : grain.b;
      gl_FragColor = vec4(tint * tone * (255.0/128.0), 1.0);
    } else if (textured) {
      vec4 pixel = texture2D(colorMap, texCoord);
      if (pixel.a < 0.5) discard;
      gl_FragColor = vec4(pixel.rgb, 1.0);
    } else {
      vec3 grain = texture2D(colorMap, texCoord).rgb / max(surfaceMean, vec3(0.08));
      vec3 base = tint * mix(vec3(1.0), clamp(grain,0.40,1.75), surfaceStrength);
      if (finishResponse.y > 0.0) {
        vec3 n=normalize(surfaceNormal), v=normalize(surfaceView);
        float gloss=pow(max(0.0,dot(reflect(-surfaceSun,n),v)),mix(68.0,5.0,finishResponse.x));
        float edge=1.0-abs(dot(n,v));
        base+=vec3(.86,.91,.94)*finishResponse.y*(.36*gloss+.15*edge*edge);
      }
      gl_FragColor = vec4(base,1.0);
    }
  }`;

function linkProgram(gl) {
  const program = gl.createProgram();
  for (const [kind, source] of [[gl.VERTEX_SHADER, vertexSource],[gl.FRAGMENT_SHADER, fragmentSource]]) {
    const shader = gl.createShader(kind);
    gl.shaderSource(shader, source);
    gl.compileShader(shader);
    if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(shader));
    gl.attachShader(program, shader);
    gl.deleteShader(shader);
  }
  gl.linkProgram(program);
  if (!gl.getProgramParameter(program, gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(program));
  return program;
}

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

export class DepotRenderer {
  constructor(scene,world) {
    this.surface = document.createElement("canvas");
    const gl = this.surface.getContext("webgl", {alpha:true, antialias:true, premultipliedAlpha:true});
    if (!gl) throw Error("WebGL unavailable for depot geometry");
    this.gl = gl;
    this.scene=scene;this.world=world;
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
    const program = linkProgram(gl);
    gl.useProgram(program);
    this.attributes = ["position","color","uv"].map(name => gl.getAttribLocation(program,name));
    for (const location of this.attributes) gl.enableVertexAttribArray(location);
    this.uniforms = Object.fromEntries(["camera","heading","projection","textured","surfaceMean","surfaceStrength","translucentEffect","finishResponse","surfaceSun"].map(name => [name,gl.getUniformLocation(program,name)]));
    this.surfaceNormal=gl.getAttribLocation(program,"normal");
    this.normalBuffer=gl.createBuffer();
    this.worldTiles=new Map();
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

  setScene(scene,world) {
    this.scene=scene;this.world=world;
    const gl=this.gl;
    if(gl.isContextLost())return;
    for(const texture of this.worldTiles.values())gl.deleteTexture(texture);
    this.worldTiles.clear();
    const geometry=worldTriangles(scene,world);
    this.mechanics.exposure=geometry.exposure;
    this.count=geometry.data.length/8;
    this.batches=geometry.batches;
    gl.bindBuffer(gl.ARRAY_BUFFER,this.staticBuffer);
    gl.bufferData(gl.ARRAY_BUFFER,geometry.data,gl.STATIC_DRAW);
    if(geometry.normalData){
      gl.bindBuffer(gl.ARRAY_BUFFER,this.normalBuffer);
      gl.bufferData(gl.ARRAY_BUFFER,geometry.normalData,gl.STATIC_DRAW);
    }
    this.hasWorldNormals=Boolean(geometry.normalData);
    const length=Math.hypot(...geometry.light)||1;
    gl.uniform3fv(this.uniforms.surfaceSun,geometry.light.map(n=>n/length));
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
    this.worldTiles.set(tile,texture);
    return texture;
  }

  drawEffects(faces, translucent=false) {
    if (!faces.length) return;
    const data = [];
    for (const {points,color,opacity=1} of faces) {
      if ((opacity<1)!==translucent) continue;
      const rgb = color.map(channel => channel/255);
      for (let i=1;i<points.length-1;i++) {
        for (const point of [points[0],points[i],points[i+1]]) data.push(...point,...rgb,opacity,0);
      }
    }
    if (!data.length) return;
    const gl = this.gl;
    this.bind(this.effectBuffer);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(data), gl.STREAM_DRAW);
    if (translucent) {
      gl.uniform1i(this.uniforms.translucentEffect,1);
      gl.enable(gl.BLEND);
      gl.blendFuncSeparate(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA,gl.ONE,gl.ONE_MINUS_SRC_ALPHA);
      gl.depthMask(false);
    }
    gl.drawArrays(gl.TRIANGLES, 0, data.length/8);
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
    if (this.surface.width!==width || this.surface.height!==height) {
      this.surface.width=width; this.surface.height=height;
    }
    gl.viewport(0,0,width,height);
    gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    const sine=Math.sin(yaw), cosine=Math.cos(yaw);
    gl.uniform3f(this.uniforms.camera,player.x,eye,player.z);
    gl.uniform2f(this.uniforms.heading,sine,cosine);
    gl.uniform2f(this.uniforms.projection,2*focal/width,2*focal/height);
    gl.uniform1i(this.uniforms.textured,0);
    this.bind(this.staticBuffer);
    if(this.hasWorldNormals){
      gl.bindBuffer(gl.ARRAY_BUFFER,this.normalBuffer);
      gl.enableVertexAttribArray(this.surfaceNormal);
      gl.vertexAttribPointer(this.surfaceNormal,3,gl.FLOAT,false,0,0);
    }
    for (let i=0;i<this.batches.length;i++) {
      const {first,count,finish}=this.batches[i];
      if(!count)continue;
      if(finish){
        gl.bindTexture(gl.TEXTURE_2D,this.worldTexture(finish.tile));
        gl.uniform3f(this.uniforms.surfaceMean,128/255,128/255,128/255);
        gl.uniform1f(this.uniforms.surfaceStrength,finish.strength);
        gl.uniform2f(this.uniforms.finishResponse,finish.roughness,finish.specular);
        gl.drawArrays(gl.TRIANGLES,first,count);
        continue;
      }
      gl.uniform2f(this.uniforms.finishResponse,0,0);
      const surface=(this.world==="depot" && this.surfaceTiles[i]) || this.plainSurface;
      gl.bindTexture(gl.TEXTURE_2D,surface.texture);
      gl.uniform3fv(this.uniforms.surfaceMean,surface.mean);
      gl.uniform1f(this.uniforms.surfaceStrength,surface.strength);
      gl.drawArrays(gl.TRIANGLES,first,count);
    }

    if(this.hasWorldNormals)gl.disableVertexAttribArray(this.surfaceNormal);
    gl.uniform2f(this.uniforms.finishResponse,0,0);
    gl.bindTexture(gl.TEXTURE_2D,this.plainSurface.texture);
    gl.uniform3fv(this.uniforms.surfaceMean,this.plainSurface.mean);
    gl.uniform1f(this.uniforms.surfaceStrength,0);
    this.drawEffects(effectFaces);
    const shadows = this.mechanics.draw(player,players,now,heightAt);
    this.drawEffects(shadows.concat(effectFaces),true);
    ctx.drawImage(this.surface,0,0);
    return true;
  }
}
