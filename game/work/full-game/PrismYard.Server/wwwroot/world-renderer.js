import { isFirearm } from "./assets/loadout/ui/device-tiles.js";
import {crouchDrop, eyeHeight} from "./movement-stance.js";
import {usesGleamFeedback} from './catalog-use-feedback.js';
import {getAvatarModel, sampleAvatarPose} from "./avatar-model.js";
import {echoPoseForPlayer, equipAvatar, selectedProp, skinForPlayerDevice} from "./loadout-model.js";
import {createLongHandPose, frontFaceCenter, supportHandForSlot} from "./long-hand-pose.js";
import {poseStationRadioArm, sceneDrawsHand} from "./station-radio-arm.js";
import {applyExpansionArmPose, expansionFlightFaces} from "./expansion-action-view.js";
import {attachEmitterToPalm, bindEmitterGrain, emitterGrainMaterial, emitterGrainUV, gripCenterForSlot, remoteEmitterLight} from "./remote-emitter.js";
import {quantizeEmitterExposure} from "./loadout-material.js";
import {walkSurfaceHeight} from "./solo-camera.js";
import cityCatalog from "./assets/cities.json" with {type:"json"};

function mapArtwork(key, ground) {
  return {
    load: () => import(`./assets/worlds/${key}/scene.js`).then(module => module.worldScene),
    ground
  };
}

// Assigning either canvas dimension resets its backing store, even when
// unchanged. Shrink first so a portrait-to-landscape turn never allocates
// a temporary buffer with the larger width AND the larger height.
export function resizeSurface(canvas,width,height) {
  if (canvas.height>height) canvas.height=height;
  if (canvas.width!==width) canvas.width=width;
  if (canvas.height<height) canvas.height=height;
}

export const worldArt={
  ...Object.fromEntries(Object.entries(cityCatalog).map(([key, city]) => [key, mapArtwork(key, city.ground)])),
  "kestrel-cableway": mapArtwork("kestrel-cableway", ["#b5aa95", "#978a75", "#716757"]),
  "saffron-tideworks": mapArtwork("saffron-tideworks", ["#b2bfb9", "#a4967c", "#746e60"]),
  "cloudbell-conservatory": mapArtwork("cloudbell-conservatory", ["#a5b9bc", "#798e8c", "#4e6365"]),
  "opal-viaduct": mapArtwork("opal-viaduct", ["#bbcac8", "#929e9c", "#717f80"]),
  "cinder-library": mapArtwork("cinder-library", ["#c0aa92", "#9a8574", "#75685f"]),
  "kiln-arcade": mapArtwork("kiln-arcade", ["#a99885", "#958878", "#7c7469"]),
  "rain-gardens": mapArtwork("rain-gardens", ["#9faea0", "#879886", "#697e71"]),
  "salt-archive": mapArtwork("salt-archive", ["#d4cbbc", "#b4ac9e", "#969083"]),
  "tideglass-works": mapArtwork("tideglass-works", ["#a8bab7", "#8ba19f", "#708684"]),
  "reedline-conservatory": mapArtwork("reedline-conservatory", ["#b2b59c", "#989e84", "#7b856e"]),
  depot:{
    load:()=>import("./assets/depot/scene.js").then(module=>module.depotScene),
    skyline:new URL("./assets/depot/skyline.webp",import.meta.url).href,
    ground:["#a59e8c","#8f8a7b","#66675c"]
  },
  observatory:{
    load:()=>import("./assets/worlds/observatory/scene.js").then(module=>module.worldScene),
    skyline:new URL("./assets/worlds/observatory/skyline.webp",import.meta.url).href,
    ground:["#e5edf1","#cbd9e0","#b4c6d0"]
  },
  harbor:{
    load:()=>import("./assets/worlds/harbor/scene.js").then(module=>module.worldScene),
    skyline:new URL("./assets/worlds/harbor/skyline.webp",import.meta.url).href,
    ground:["#a3b7b6","#78a5a7","#547f88"]
  }
};

// Collect the flat, foot-height surfaces of the same scene drawn by both renderers.
// Work in mesh space so repeated instances share one set of floor polygons.
export function floorMaterialLookup(scene, walkSurfaces = []) {
  const floors = new Map();
  for (const mesh of scene.meshes) {
    if(mesh.decoration){floors.set(mesh.id,[]);continue;}
    // Coplanar artwork can subdivide a floor tile. Keep its original
    // material and continuous contact polygon beneath the artwork.
    const faces = mesh.floorFaces ?? mesh.faces;
    floors.set(mesh.id, faces.flatMap(({indices, material}) => {
      const points = indices.map(index => mesh.vertices[index]);
      const y = points[0][1];
      if (!points.every(p => Math.abs(p[1] - y) < 0.001)) return [];
      return [{points, y, material}];
    }));
  }
  const patches = [];
  for (const {mesh, position, scale, rotationY} of scene.instances) {
    const [px, py, pz] = position;
    const [sx, sy, sz] = scale;
    const c = Math.cos(rotationY), s = Math.sin(rotationY);
    for (const floor of floors.get(mesh)) {
      const y = py + sy * floor.y;
      if (y < -0.25 || y > 0.15) continue;
      const outline = floor.points.map(([x,,z]) => [px + c*x*sx + s*z*sz, pz - s*x*sx + c*z*sz]);
      const xs = outline.map(p => p[0]), zs = outline.map(p => p[1]);
      patches.push({outline, y, material:floor.material, left:Math.min(...xs), right:Math.max(...xs),
        near:Math.min(...zs), far:Math.max(...zs)});
    }
  }
  patches.sort((a,b) => b.y - a.y);
  // A boot shadow crosses a cell edge many times per frame. Index each
  // two-metre cell once, retaining the top-first order at paving seams.
  const columns = new Map();
  for (const patch of patches) {
    for(let i=Math.floor(patch.left/2);i<=Math.floor(patch.right/2);i++){
      if(!columns.has(i))columns.set(i,new Map());
      const column=columns.get(i);
      for(let j=Math.floor(patch.near/2);j<=Math.floor(patch.far/2);j++){
        if(!column.has(j))column.set(j,[]);
        column.get(j).push(patch);
      }
    }
  }
  const patchAt = (x,z) => {
    const nearby=columns.get(Math.floor(x/2))?.get(Math.floor(z/2));
    if(!nearby)return null;
    for (const patch of nearby) {
      if (x < patch.left || x > patch.right || z < patch.near || z > patch.far) continue;
      let inside = false;
      const points = patch.outline;
      for (let i=0, j=points.length-1; i<points.length; j=i++) {
        const [ax,az]=points[i], [bx,bz]=points[j];
        if ((az > z) !== (bz > z) && x < ax + (bx-ax)*(z-az)/(bz-az)) inside = !inside;
      }
      if (inside) return patch;
    }
    return null;
  };
  const materialAt = (x,z) => patchAt(x,z)?.material ?? null;
  const visualFloor = (x,z) => patchAt(x,z)?.y ?? 0;
  if (walkSurfaces?.length) {
    const supportAt = (x,z) => walkSurfaceHeight(walkSurfaces,x,z);
    materialAt.heightAt = (x,z) => supportAt(x,z) ?? visualFloor(x,z);
    materialAt.heightAt.supportAt = supportAt;
  } else {
    materialAt.heightAt = visualFloor;
  }
  return materialAt;
}

const mosaicColors = [[255,174,105], [255,221,157]];
const lunarColor = [178,220,255];
const tintColor = [240,142,195];
const shieldColor = [129,228,209];
const gleamColor = [230,250,255];

// Join two horizontal rings with quads, shared by the WebGL and software depth paths.
function ringBand(faces, x, z, y0, r0, y1, r1, sides, color, opacity=1) {
  const vertex = (angle,y,r) => [x+Math.cos(angle)*r,y,z+Math.sin(angle)*r];
  for (let i=0; i<sides; i++) {
    const a = i*2*Math.PI/sides, b = (i+1)*2*Math.PI/sides;
    faces.push({color,opacity,points:[vertex(a,y0,r0),vertex(b,y0,r0),vertex(b,y1,r1),vertex(a,y1,r1)]});
  }
}

function tintField(faces, effect, remaining, heightAt) {
  const {x,z,size:radius} = effect;
  if (!Number.isFinite(x) || !Number.isFinite(z) || !(radius>0)) return;
  const y = heightAt(x,z)+0.025;
  const fade = Math.min(1,remaining/700);
  ringBand(faces,x,z,y,0,y,radius*.95,32,tintColor,.46*fade);
  ringBand(faces,x,z,y,radius*.95,y,radius,32,[255,202,232],.9*fade);
}

function aegisShield(faces, target, remaining) {
  const {x,z,y=0} = target, fade = Math.min(1,remaining/450);
  ringBand(faces,x,z,y+.32,.40,y+.65,.65,8,shieldColor,.18*fade);
  ringBand(faces,x,z,y+.65,.65,y+1.53,.65,8,shieldColor,.18*fade);
  ringBand(faces,x,z,y+1.53,.65,y+1.77,.42,8,shieldColor,.25*fade);
  ringBand(faces,x,z,y+.65,.66,y+.69,.66,8,shieldColor,.9*fade);
  ringBand(faces,x,z,y+1.49,.66,y+1.53,.66,8,shieldColor,.9*fade);
}

// Both world paths depth-test these same faces against the scene and the crew.
export function worldEffectFaces(effects, ageMs, player, peers, yaw, heightAt, pings=[], pingAgeMs=0, view) {
  const faces = [];
  const beacons = [];
  let localLunarMs = 0;
  let localShieldMs = 0, localGleamMs = 0;
  for (const effect of effects ?? []) {
    const remaining = effect.remainingMs - ageMs;
    if (!(remaining > 0)) continue;
    if (effect.phase === "flight") {
      faces.push(...expansionFlightFaces(effect,ageMs,view));
    } else if (effect.weaponId === "tint-orb") {
      tintField(faces,effect,remaining,heightAt);
    } else if (effect.weaponId === "aegis-orb" || usesGleamFeedback(effect.weaponId)) {
      const shield = effect.weaponId === "aegis-orb";
      if (shield && !(effect.shieldPoints>0)) continue;
      if (effect.targetId === player.id) {
        if (shield) localShieldMs=Math.max(localShieldMs,remaining);
        else localGleamMs=Math.max(localGleamMs,remaining);
        continue;
      }
      const target = peers.find(peer => peer.id===effect.targetId);
      if (!target) continue;
      if (shield) aegisShield(faces,target,remaining);
      else {
        const y=(target.y??0)+2.05;
        ringBand(faces,target.x,target.z,y,0,y+.16,.12,4,gleamColor);
        ringBand(faces,target.x,target.z,y+.16,.12,y+.32,0,4,gleamColor);
      }
    } else if (effect.weaponId === "mosaic-halo") {
      const {x,z,size} = effect;
      if (!Number.isFinite(x) || !Number.isFinite(z) || !(size > 0)) continue;
      const half = size / 2, y = heightAt(x,z) + 0.015;
      for (let row=0; row<2; row++) {
        for (let col=0; col<2; col++) {
          const left = x + (col-1)*half, near = z + (row-1)*half;
          const gap = size*0.035;
          faces.push({color:mosaicColors[(row+col)%2], points:[
            [left+gap,y,near+gap], [left+half-gap,y,near+gap],
            [left+half-gap,y,near+half-gap], [left+gap,y,near+half-gap]
          ]});
        }
      }
    } else if (effect.weaponId === "lunar-shuttle") {
      if (effect.targetId === player.id) {
        localLunarMs = Math.max(localLunarMs, remaining);
        continue;
      }
      const target = peers.find(peer => peer.id === effect.targetId);
      if (!target) continue;
      const rightX = Math.cos(yaw), rightZ = -Math.sin(yaw);
      const point = (angle,radius) => {
        const u = Math.cos(angle)*radius;
        return [target.x+rightX*u, (target.y??0)+2.17+Math.sin(angle)*radius, target.z+rightZ*u];
      };
      const segments = 9, arc = Math.PI*(0.65+0.85*Math.min(1,remaining/500));
      for (let i=0; i<segments; i++) {
        const a = Math.PI+arc*(i/segments-0.5), b = a+arc/segments;
        faces.push({color:lunarColor, points:[point(a,0.21),point(b,0.21),point(b,0.12),point(a,0.12)]});
      }
    }
  }
  for (const ping of pings ?? []) {
    if (!(ping.remainingMs>pingAgeMs) || !Number.isFinite(ping.x) || !Number.isFinite(ping.z)) continue;
    const sender = ping.sourceId===player.id ? player : peers.find(peer=>peer.id===ping.sourceId);
    if (!sender || sender.team!==player.team) continue;
    const {x,z}=ping, y=heightAt(x,z), color=sender.team==="cyan"?[104,248,224]:[255,194,107];
    ringBand(faces,x,z,y+.03,.49,y+.03,.65,16,color);
    ringBand(faces,x,z,y+2.12,0,y+2.31,.15,4,color);
    ringBand(faces,x,z,y+2.31,.15,y+2.45,0,4,color);
    beacons.push({x,z,y:y+2.48});
  }
  return {faces,beacons,localLunarMs,localShieldMs,localGleamMs};
}

// Column-major rigid transforms, shared by the WebGL and Canvas character paths.
function jointTransform([x, y, z], [rx, ry, rz]) {
  const sx=Math.sin(rx), cx=Math.cos(rx), sy=Math.sin(ry), cy=Math.cos(ry);
  const sz=Math.sin(rz), cz=Math.cos(rz);
  return new Float32Array([
    cy*cz, cx*sz+sx*sy*cz, sx*sz-cx*sy*cz, 0,
    -cy*sz, cx*cz-sx*sy*sz, sx*cz+cx*sy*sz, 0,
    sy, -sx*cy, cx*cy, 0,
    x, y, z, 1
  ]);
}

function compose(parent, local) {
  const result=new Float32Array(16);
  for(let col=0;col<4;col++) {
    for(let row=0;row<4;row++) {
      const i=col*4;
      result[i+row]=parent[row]*local[i]+parent[4+row]*local[i+1]
        +parent[8+row]*local[i+2]+parent[12+row]*local[i+3];
    }
  }
  return result;
}

function transformPoint(matrix,[x,y,z]) {
  return [
    matrix[0]*x+matrix[4]*y+matrix[8]*z+matrix[12],
    matrix[1]*x+matrix[5]*y+matrix[9]*z+matrix[13],
    matrix[2]*x+matrix[6]*y+matrix[10]*z+matrix[14]
  ];
}

function faceNormal(a,b,c) {
  const ux=b[0]-a[0], uy=b[1]-a[1], uz=b[2]-a[2];
  const vx=c[0]-a[0], vy=c[1]-a[1], vz=c[2]-a[2];
  const x=uy*vz-uz*vy, y=uz*vx-ux*vz, z=ux*vy-uy*vx;
  const length=Math.hypot(x,y,z)||1;
  return [x/length,y/length,z/length];
}

const rigVertexFloats = 13;

function bootSole(vertices) {
  const y = Math.min(...vertices.map(point => point[1]));
  const bottom = vertices.filter(point => point[1] <= y + .002);
  const xs = bottom.map(point => point[0]), zs = bottom.map(point => point[2]);
  const left = Math.min(...xs), right = Math.max(...xs);
  const heel = Math.min(...zs), toe = Math.max(...zs);
  return {center:[(left+right)/2, y, (heel+toe)/2], width:right-left, length:toe-heel};
}

// The triangle fan size is known before packing. Write straight into the
// upload buffer so a new loadout never grows and copies a boxed number array.
function rigBuffer(model) {
  let triangles=0;
  for(const part of model.parts){
    for(const face of part.mesh.faces)triangles+=Math.max(0,face.indices.length-2);
  }
  return new Float32Array(triangles*3*rigVertexFloats);
}

function compileRig(model, poseOnly=false) {
  const data=poseOnly ? new Float32Array(0) : rigBuffer(model);
  let cursor=0;
  const parents=new Map();
  const joints=model.parts.map((part,i)=>{
    const first=cursor/rigVertexFloats;
    const vertices=part.mesh.vertices;
    const parent=parents.get(part.parent);
    parents.set(part.id,i);
    const sole = part.id === "footL" || part.id === "footR" ? bootSole(vertices) : null;
    if(poseOnly)return {id:part.id,pivot:part.pivot,parent,sole};
    const faces=part.mesh.faces.map(({indices,material})=>{
      const [a,b,c]=indices;
      const normal=faceNormal(vertices[a],vertices[b],vertices[c]);
      const {color:hex,emitterLight}=model.materials[material];
      const [ambient=0,diffuse=0,rim=0,grainChannel=0]=emitterLight ?? [];
      const grainMaterial=grainChannel ? emitterGrainMaterial(grainChannel) : null;
      const rgb=parseInt(hex.slice(1),16);
      const color=[rgb>>16,(rgb>>8)&255,rgb&255];
      const red=color[0]/255, green=color[1]/255, blue=color[2]/255;
      for(let k=1;k<indices.length-1;k++){
        for(let corner=0;corner<3;corner++){
          const v=vertices[corner===0 ? a : indices[k+corner-1]];
          data[cursor++]=v[0];data[cursor++]=v[1];data[cursor++]=v[2];
          data[cursor++]=red;data[cursor++]=green;data[cursor++]=blue;
          data[cursor++]=normal[0];data[cursor++]=normal[1];data[cursor++]=normal[2];
          data[cursor++]=ambient;data[cursor++]=diffuse;data[cursor++]=rim;data[cursor++]=grainChannel;
        }
      }
      return {indices,normal,color,emitterLight,grainMaterial};
    });
    const grainUVs=faces.some(face=>face.grainMaterial) ? vertices.map(emitterGrainUV) : null;
    return {id:part.id,pivot:part.pivot,parent,vertices,faces,grainUVs,sole,first,count:cursor/rigVertexFloats-first};
  });
  return {joints,data};
}

const baseRigs = new Map();
const outfitRigs = new WeakMap();
const reducedMotion = globalThis.matchMedia?.("(prefers-reduced-motion: reduce)");
function rigFor(rival, outfit) {
  // The same team and loadout can visit several sectors in a single tab.
  if (outfit && !outfitRigs.has(outfit)) outfitRigs.set(outfit,new Map());
  const rigs=outfit ? outfitRigs.get(outfit) : baseRigs;
  const id=rival.modelId ?? rival.model ?? "fitter";
  const skinId=skinForPlayerDevice(rival);
  const pose=echoPoseForPlayer(rival,reducedMotion?.matches?0:Date.now());
  const key=[id,rival.team,rival.activeSlot ?? 0,skinId,pose,Boolean(rival.echoTarget)].join("/");
  if (!rigs.has(key)) {
    const avatar=getAvatarModel(id,rival.team);
    const model=equipAvatar(outfit ? outfit(avatar) : avatar,rival.activeSlot,skinId,pose);
    // The lit border surrounds the original team symbol on both sides of the vest.
    const materials={...model.materials};
    if (rival.echoTarget) {
      for (const name of Object.keys(materials)) {
        if (name==="badgeBorder" || name.endsWith("-vestBorder")) materials[name]={color:"#ffb6dc"};
        if (name.endsWith("-vestPanel")) materials[name]={color:"#b04e86"};
      }
    }
    const rig=compileRig({...model,materials});
    attachHandPose(rig,rival.activeSlot);
    if (isFirearm(rival.activeSlot)) {
      const prop = selectedProp(rival.activeSlot, skinId);
      const tip = frontFaceCenter(prop.mesh.vertices);
      rig.weaponTip = gripCenterForSlot(rival.activeSlot)
        ? attachEmitterToPalm(rival.activeSlot,[tip])[0] : tip.map((n,i)=>n+prop.pivot[i]);
    }
    rigs.set(key,rig);
  }
  return rigs.get(key);
}

function attachHandPose(rig,slot){
  if(supportHandForSlot(slot)){
    rig.longHands=createLongHandPose(rig.joints,jointTransform,transformPoint,compose,slot,gripCenterForSlot(slot));
  }
}

// Pulse origins are needed even for actors outside the frustum. Attachments
// change the vest and hand meshes, but not joint pivots or the boot soles.
// Keep only the pose data here and let the visible actor path build its mesh.
const pulsePoses=new WeakMap();
function pulseRig(peer){
  const model=getAvatarModel(peer.modelId ?? peer.model ?? "fitter",peer.team);
  if(!pulsePoses.has(model))pulsePoses.set(model,new Map());
  const cache=pulsePoses.get(model);
  const grip=supportHandForSlot(peer.activeSlot) ? peer.activeSlot : null;
  if(!cache.has(grip)){
    const rig=compileRig(model,true);
    if(grip!==null)attachHandPose(rig,grip);
    cache.set(grip,rig);
  }
  return cache.get(grip);
}

function poseMatrices(rival,now,rig,heightAt) {
  // Server y already includes the walk surface. Legacy floors supply a small visual offset.
  const support = heightAt?.supportAt?.(rival.x,rival.z);
  const rootY = support === undefined ? (heightAt?.(rival.x,rival.z) ?? 0) + (rival.y ?? 0) : rival.y ?? support;
  const hipsY = rootY - (rival.crouching ? crouchDrop : 0);
  const root = jointTransform([rival.x, hipsY, rival.z], [0,rival.yaw,0]);
  const stride=rival.grounded===false?0:(rival.walkAmount??0);
  const walkPose=sampleAvatarPose(rival.modelId ?? rival.model ?? "fitter",now/1000,rival.walkPhase??0,stride,rival.radioInHand ? 0 : rival.activeSlot);
  const pose=(rival.radioInHand || reducedMotion?.matches) ? walkPose : applyExpansionArmPose(walkPose,rival);
  const ammo=rival.longAmmo;
  let reloadTilt=0;
  if(ammo?.reloading && !rival.radioInHand && !reducedMotion?.matches &&
     isFirearm(rival.activeSlot) && ammo.reloadRemainingMs>0 && ammo.reloadRemainingMs<ammo.reloadDurationMs){
    const progress=1-ammo.reloadRemainingMs/ammo.reloadDurationMs;
    reloadTilt=-.42*Math.sin(Math.PI*progress)**2;
    if(!rig.longHands)pose.upperArmR[0]+=reloadTilt;
  }
  if(rival.crouching){
    pose.torso[0]+=.15;
    pose.head[0]-=.12;
    for(const side of ["L","R"]){
      pose["thigh"+side][0]-=1;
      pose["shin"+side][0]+=2;
      pose["foot"+side][0]-=1;
    }
  }else if(rival.sprinting){
    pose.torso[0]+=.12*stride;
  }
  if(!reducedMotion?.matches && rival.longHitStrength>0){
    const [tilt,turn,roll]=pose.torso;
    // A brief shoulder dip reads from the front, even while the trace crosses the vest.
    const hit=rival.longHitStrength;
    pose.torso=[tilt-.16*hit,turn+.12*hit,roll+.28*hit];
  }
  const matrices=[];
  let supportGap=Infinity;
  const grounded=heightAt && rival.grounded!==false && (rival.y??support??0)<=(support??0)+1e-8;
  for(const joint of rig.joints){
    const local=jointTransform(joint.pivot,pose[joint.id]);
    const matrix=compose(matrices[joint.parent]??root,local);
    matrices.push(matrix);
    if(grounded && joint.sole){
      const [x,y,z]=transformPoint(matrix,joint.sole.center);
      supportGap=Math.min(supportGap,y-heightAt(x,z));
    }
  }
  if(rig.longHands && !rival.radioInHand){
    let torso=matrices[rig.longHands.torso];
    if(reloadTilt){
      // Rotate both grips together around the line between the shoulders.
      const [,y,z]=rig.joints.find(j=>j.id==="upperArmR").pivot;
      const turn=jointTransform([0,y,z],[reloadTilt,0,0]);
      torso=compose(torso,compose(turn,jointTransform([0,-y,-z],[0,0,0])));
    }
    for(const [index,local] of rig.longHands.arms)matrices[index]=compose(torso,local);
  }
  // The leg swing can lift both ankles. Keep the supporting sole planted during a grounded stride.
  if(Number.isFinite(supportGap))for(const matrix of matrices)matrix[13]-=supportGap;
  if(rival.radioInHand)poseStationRadioArm(rig.joints,matrices,rival.radioWrist,rival.yaw);
  return matrices;
}

// Called for an accepted Long use. Sample the same rig and ground adjustment
// that its observer sees, including torso motion and the attached hand.
export function longEmitterTip(player,now,heightAt) {
  if(!isFirearm(player?.activeSlot))return null;
  const rig=rigFor(player);
  const wrist=rig.joints.findIndex(joint=>joint.id==="handR");
  return transformPoint(poseMatrices(player,now,rig,heightAt)[wrist],rig.weaponTip);
}

// A brief ARDA ring at the animated hand is visible to the other player on a hit or miss.
export function catalogReleaseFaces(peers, now, heightAt) {
  const faces = [];
  for (const peer of peers) {
    if (!(peer.catalogUsePulse > 0) || peer.radioInHand) continue;
    const rig = pulseRig(peer);
    const hand = rig.joints.findIndex(joint => joint.id === "handR");
    if (hand < 0) continue;
    const wrist = poseMatrices(peer, now, rig, heightAt)[hand];
    const [x, y, z] = transformPoint(wrist, [0, .075, .10]);
    const radius = .12 + .10 * (1 - peer.catalogUsePulse);
    const color = peer.team === "amber" ? [255, 203, 137] : [156, 248, 234];
    ringBand(faces, x, z, y, radius, y + .045, radius, 12, color, peer.catalogUsePulse);
  }
  return faces;
}

const shadowOutline = Array.from({length:16}, (_, i) => {
  const angle = i * Math.PI / 8;
  return [Math.cos(angle), Math.sin(angle)];
});
const shadowColor = [31, 27, 25];

function appendBootShadow(faces, sole, matrix, heightAt) {
  const [x, y, z] = transformPoint(matrix, sole.center);
  const floor = heightAt(x,z);
  const lift = Math.max(0,y-floor);
  const contact = Math.max(0,1-lift/.65);
  if (!contact) return;

  // Project the animated boot's long axis onto the floor so each print follows its own step.
  const length = Math.hypot(matrix[8],matrix[10]) || 1;
  const forwardX = matrix[8]/length, forwardZ = matrix[10]/length;
  const outline = shadowOutline.map(([side,along]) => {
    const dx = side*(sole.width*.5+.15+lift*.12), dz = along*(sole.length*.5+.13+lift*.12);
    return [dx*forwardZ+dz*forwardX, -dx*forwardX+dz*forwardZ];
  });
  for (let layer=0; layer<6; layer++) {
    const scale = 1-layer*.13;
    const points = outline.map(([dx,dz]) => {
      const px = x+dx*scale, pz = z+dz*scale;
      return [px, heightAt(px,pz)+.002, pz];
    });
    faces.push({points, color:shadowColor, opacity:(.04+layer*.025)*contact});
  }
}

export class MechanicRenderer {
  constructor(gl,program) {
    this.gl=gl;
    this.position=gl.getAttribLocation(program,"position");
    this.color=gl.getAttribLocation(program,"color");
    this.normal=gl.getAttribLocation(program,"normal");
    this.emitterLight=gl.getAttribLocation(program,"emitterLight");
    this.uv=gl.getAttribLocation(program,"uv");
    this.transform=gl.getUniformLocation(program,"jointWorld");
    this.enabled=gl.getUniformLocation(program,"isMechanic");
    this.exposureGain=gl.getUniformLocation(program,"emitterExposureGain");
    bindEmitterGrain(gl,program);
    this.buffers=new Map();
  }

  draw(player,players,now,heightAt) {
    const gl=this.gl;
    const shadows=[];
    gl.uniform1i(this.enabled,1);
    gl.disableVertexAttribArray(this.uv);
    gl.vertexAttrib2f(this.uv,0,0);
    gl.enableVertexAttribArray(this.normal);
    if(this.emitterLight>=0)gl.enableVertexAttribArray(this.emitterLight);
    for(const rival of players){
      if(rival.id===player.id)continue;
      gl.uniform1f(this.exposureGain,deviceExposure(rival,this.exposure));
      const rig=rigFor(rival,this.crewOutfit);
      const matrices=poseMatrices(rival,now,rig,heightAt);
      if(!this.buffers.has(rig)){
        const buffer=gl.createBuffer();
        gl.bindBuffer(gl.ARRAY_BUFFER,buffer);
        gl.bufferData(gl.ARRAY_BUFFER,rig.data,gl.STATIC_DRAW);
        this.buffers.set(rig,buffer);
      }
      gl.bindBuffer(gl.ARRAY_BUFFER,this.buffers.get(rig));
      const stride=rigVertexFloats*Float32Array.BYTES_PER_ELEMENT;
      gl.vertexAttribPointer(this.position,3,gl.FLOAT,false,stride,0);
      gl.vertexAttribPointer(this.color,3,gl.FLOAT,false,stride,12);
      gl.vertexAttribPointer(this.normal,3,gl.FLOAT,false,stride,24);
      if(this.emitterLight>=0)gl.vertexAttribPointer(this.emitterLight,4,gl.FLOAT,false,stride,36);
      for(const [i,joint] of rig.joints.entries()){
        if(sceneDrawsHand(rival,joint))continue;
        if(!joint.count)continue;
        if(joint.sole && heightAt)appendBootShadow(shadows,joint.sole,matrices[i],heightAt);
        gl.uniformMatrix4fv(this.transform,false,matrices[i]);
        gl.drawArrays(gl.TRIANGLES,joint.first,joint.count);
      }
    }
    gl.disableVertexAttribArray(this.normal);
    if(this.emitterLight>=0)gl.disableVertexAttribArray(this.emitterLight);
    gl.enableVertexAttribArray(this.uv);
    gl.uniform1i(this.enabled,0);
    return shadows;
  }
}

// The six-metre envelope covers the full articulated rig, carried equipment,
// and its projected boot shadows, including a body straddling a screen edge.
export function actorInView(actor,camera,sine,cosine,tanX) {
  if(actor.id===camera.id)return false;
  const dx=actor.x-camera.x,dz=actor.z-camera.z;
  const depth=dx*sine+dz*cosine, side=dx*cosine-dz*sine;
  return depth>=-6 && depth<=206 && Math.abs(side)<=Math.max(0,depth)*tanX+6*(1+tanX);
}

const rgba=new Uint8ClampedArray(4);
function deviceExposure(rival,lookup){
  if(!lookup || !gripCenterForSlot(rival.activeSlot))return 1;
  return quantizeEmitterExposure(lookup(rival.x,rival.z,eyeHeight(rival)));
}

const pixel=new Uint32Array(rgba.buffer);
function opaqueColor(r,g,b) {
  rgba[0]=r;rgba[1]=g;rgba[2]=b;rgba[3]=255;
  return pixel[0];
}

// Prepare triangle runs and materials once per tray state during an inspection.
// Pixel buffers, camera keys and the drawing surface belong to the active view.
class SoftwareMesh {
  constructor(geometry) {
    this.faceMaterials=[];
    this.orientations=[];
    // Test a run of nearby faces against the frustum before projecting its vertices.
    this.runs=[];
    for(const batch of geometry.batches){
      const orientations=new Map();
      if(batch.finish)for(let vertex=batch.first;vertex<batch.first+batch.count;vertex+=3){
        const offset=vertex*3;
        const nx=geometry.normalData[offset],ny=geometry.normalData[offset+1],nz=geometry.normalData[offset+2];
        const key=nx+","+ny+","+nz;
        let material=orientations.get(key);
        if(!material){
          const [lx,ly,lz]=geometry.light,twice=2*(lx*nx+ly*ny+lz*nz);
          material={finish:batch.finish,normal:[0,0,0],reflection:[0,0,0],
            worldNormal:[nx,ny,nz],worldReflection:[twice*nx-lx,twice*ny-ly,twice*nz-lz]};
          orientations.set(key,material);this.orientations.push(material);
        }
        this.faceMaterials[vertex/3]=material;
      }
      for(let first=batch.first;first<batch.first+batch.count;first+=96){
        const end=Math.min(first+96,batch.first+batch.count)*8;
        let x0=Infinity,y0=Infinity,z0=Infinity,x1=-Infinity,y1=-Infinity,z1=-Infinity;
        for(let i=first*8;i<end;i+=8){
          const x=geometry.data[i],y=geometry.data[i+1],z=geometry.data[i+2];
          x0=Math.min(x0,x);y0=Math.min(y0,y);z0=Math.min(z0,z);
          x1=Math.max(x1,x);y1=Math.max(y1,y);z1=Math.max(z1,z);
        }
        this.runs.push({batch,first:first*8,end,x:(x0+x1)/2,y:(y0+y1)/2,z:(z0+z1)/2,
          rx:(x1-x0)/2,ry:(y1-y0)/2,rz:(z1-z0)/2});
      }
    }
    this.colors=new Uint32Array(geometry.data.length/24);
    for(let i=0;i<this.colors.length;i++){
      const n=i*24+3;
      this.colors[i]=opaqueColor(geometry.data[n]*255,geometry.data[n+1]*255,geometry.data[n+2]*255);
    }
  }
}

// Reciprocals of camera depth interpolate linearly in screen space. This lets the
// software path draw crew, buildings and thin railings into the same depth buffer.
export class SoftwareWorld {
  constructor(geometry, meshes) {
    this.surface=document.createElement("canvas");
    this.ctx=this.surface.getContext("2d");
    this.geometry=geometry.data;
    this.light=geometry.light;
    this.exposure=geometry.exposure;
    this.crewOutfit=geometry.crewOutfit;
    this.finishes=new Map();
    for(const batch of geometry.batches)if(batch.finish)this.finishes.set(batch,batch.finish.tile);
    // Projection is synchronous. Reuse one camera triangle and one flat
    // buffer for the projected corners of each convex face.
    this.triangle=[[0,0,0,0,0],[0,0,0,0,0],[0,0,0,0,0]];
    this.projected=new Float64Array(5*8);
    this.mesh=meshes?.get(geometry);
    if(!this.mesh){
      this.mesh=new SoftwareMesh(geometry);
      meshes?.set(geometry,this.mesh);
    }
  }

  cameraPoint(x,y,z) {
    const dx=x-this.x,dz=z-this.z;
    return [dx*this.cos-dz*this.sin,y-this.eye,dx*this.sin+dz*this.cos];
  }

  polygon(points,color,opacity=1,material=null,decal=false) {
    const near=.06;
    let behind=0;
    for(let i=0;i<points.length;i++)if(points[i][2]<near)behind++;
    if(behind===points.length)return;
    if(behind){
      const clipped=[];
      let a=points[points.length-1];
      for(const b of points){
        if((a[2]<near)!==(b[2]<near)){
          const t=(near-a[2])/(b[2]-a[2]);
          const cut=[a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1]),near];
          if(material)cut.push(a[3]+t*(b[3]-a[3]),a[4]+t*(b[4]-a[4]));
          clipped.push(cut);
        }
        if(b[2]>=near)clipped.push(b);
        a=b;
      }
      points=clipped;
    }
    let ymin=Infinity,ymax=-Infinity,xmin=Infinity,xmax=-Infinity;
    // Keep double precision for intersections that fall on sample boundaries.
    const length=points.length*5;
    if(this.projected.length<length)this.projected=new Float64Array(length);
    const screen=this.projected;
    for(let n=0,i=0;n<points.length;n++,i+=5){
      const point=points[n],d=1/point[2],px=this.w*.5+point[0]*this.f*d,py=this.h*.5-point[1]*this.f*d;
      ymin=Math.min(ymin,py);ymax=Math.max(ymax,py);xmin=Math.min(xmin,px);xmax=Math.max(xmax,px);
      screen[i]=px;screen[i+1]=py;screen[i+2]=d;
      if(material){screen[i+3]=point[3]*d;screen[i+4]=point[4]*d;}
    }
    if(xmax<=0||xmin>=this.w)return;
    const end=Math.min(this.h,Math.ceil(ymax-.5));
    for(let y=Math.max(0,Math.ceil(ymin-.5));y<end;y++){
      const line=y+.5;
      let left=Infinity,right=-Infinity,dl=0,dr=0,ul=0,ur=0,vl=0,vr=0;
      let a=length-5;
      for(let b=0;b<length;b+=5){
        if((screen[a+1]<=line)!==(screen[b+1]<=line)){
          const t=(line-screen[a+1])/(screen[b+1]-screen[a+1]);
          const x=screen[a]+t*(screen[b]-screen[a]),d=screen[a+2]+t*(screen[b+2]-screen[a+2]);
          const u=material?screen[a+3]+t*(screen[b+3]-screen[a+3]):0;
          const v=material?screen[a+4]+t*(screen[b+4]-screen[a+4]):0;
          if(x<left){left=x;dl=d;ul=u;vl=v;}
          if(x>right){right=x;dr=d;ur=u;vr=v;}
        }
        a=b;
      }
      if(right<=left)continue;
      // Keep the centre ray across the frame. Sample both sides as well in
      // the aiming area, where thin vertical gaps can fall between centres.
      const focus=this.focus, row=y*this.w;
      const extra=y>=focus.top && y<focus.bottom && right>focus.left && left<focus.right;
      const slope=(dr-dl)/(right-left);
      for(let sample=0;sample<=(extra?2:0);sample++){
        const shift=sample===0?0:sample===1?-1/3:1/3;
        const begin=Math.max(sample?focus.left:0,Math.ceil(left-.5-shift));
        const stop=Math.min(sample?focus.right:this.w,Math.ceil(right-.5-shift));
        if(begin>=stop)continue;
        const base=sample?focus.first+(y-focus.top)*focus.stride+(sample-1)*focus.width-focus.left:row;
        const step=begin+.5+shift-left;
        let depth=dl+step*slope;
        if(material){
          const du=(ur-ul)/(right-left),dv=(vr-vl)/(right-left);
          this.materialSpan(begin,stop,y,depth,slope,ul+step*du,du,vl+step*dv,dv,color,material,base,shift);
          continue;
        }
        for(let x=begin,idx=base+begin;x<stop;x++,idx++,depth+=slope){
          if(depth<=this.depth[idx])continue;
          if(opacity===1){
            // Flat paint follows the existing depth test but the cached
            // surface depth must still belong to the wall or pavement.
            if(!decal)this.depth[idx]=depth;
            this.pixels[idx]=color;
          }else{
            const dest=this.colours, offset=idx*4;
            const background=(1-opacity)*dest[offset+3]/255, alpha=opacity+background;
            dest[offset]=(opacity*(color&255)+background*dest[offset])/alpha;
            dest[offset+1]=(opacity*((color>>>8)&255)+background*dest[offset+1])/alpha;
            dest[offset+2]=(opacity*((color>>>16)&255)+background*dest[offset+2])/alpha;
            dest[offset+3]=alpha*255;
          }
        }
      }
    }
  }

  materialSpan(begin,end,y,depth,dd,u,du,v,dv,color,material,base,shift) {
    const {tile,finish,normal,reflection}=material;
    const r=color&255,g=(color>>>8)&255,b=(color>>>16)&255;
    const vy=(y+.5-this.h*.5)/this.f, rgba=this.colours;
    for(let start=begin;start<end;start+=8){
      // Preserve the original eight-pixel sampling grid and step depth and
      // texture coordinates identically when nearer geometry hides a span.
      const stop=Math.min(end,start+8);
      const index=base+start;
      if(depth<=this.depth[index]){
        let z=depth,x=start;
        while(x<stop && z<=this.depth[index+x-start]){z+=dd;x++;}
        if(x===stop){
          for(let j=start;j<stop;j++){u+=du;v+=dv;}
          depth=z;
          continue;
        }
      }
      let sheen=0;
      if(finish.specular && (!finish.inferred || finish.specular>.15)){
        // The packed address distinguishes both side samples from the
        // centre ray. Its length depends on the lens, never the material or yaw.
        const vx=(this.w*.5-start-.5-shift)/this.f;
        let norm=this.rayScale[index];
        if(!norm)this.rayScale[index]=norm=1/Math.hypot(vx,vy,1);
        const grazing=1-Math.min(1,Math.abs((normal[0]*vx+normal[1]*vy-normal[2])*norm));
        const highlight=(reflection[0]*vx+reflection[1]*vy-reflection[2])*norm;
        const specular=highlight>0 ? .36*Math.pow(highlight,68-63*finish.roughness) : 0;
        sheen=255*finish.specular*(specular+.15*grazing*grazing);
      }
      const footprint=Math.max(Math.abs(du*depth-u*dd),Math.abs(dv*depth-v*dd))/(depth*depth);
      const vertical=1/(Math.max(.0001,depth)*this.f*finish.metres);
      const level=Math.min(tile.length-1,Math.max(0,Math.round(Math.log2(tile[0].size*Math.max(footprint,vertical)))));
      const {size,values}=tile[level], mask=size-1;
      for(let x=start,index=base+x;x<stop;x++,index++,depth+=dd,u+=du,v+=dv){
        if(depth<=this.depth[index])continue;
        const tx=Math.floor(u/depth*size)&mask,ty=Math.floor(v/depth*size)&mask;
        const light=1+finish.strength*(values[ty*size+tx]/128-1);
        this.depth[index]=depth;
        const offset=index*4;
        rgba[offset]=r*light+.86*sheen;
        rgba[offset+1]=g*light+.91*sheen;
        rgba[offset+2]=b*light+.94*sheen;
        rgba[offset+3]=255;
      }
    }
  }

  resolveFocus() {
    // Resolve after all actors and effects. Uncovered rays retain sky alpha.
    const {top,bottom,left,width,first}=this.focus, rgba=this.colours, pixels=this.pixels;
    let edge=first;
    // Fade the two outer rays over the border to avoid a hard seam when panning.
    const feather=Math.max(1,width>>4);
    for(let y=top;y<bottom;y++,edge+=2*width){
      for(let x=0,mid=y*this.w+left;x<width;x++,mid++){
        const i=edge+x,j=i+width;
        if(pixels[mid]===pixels[i] && pixels[mid]===pixels[j])continue;
        const a=mid*4,b=i*4,c=j*4,
          weight=Math.min(feather,x+1,width-x,y-top+1,bottom-y)/feather,
          ta=rgba[a+3]*(3-2*weight),tb=rgba[b+3]*weight,tc=rgba[c+3]*weight,total=ta+tb+tc;
        if(!total)continue;
        for(let k=0;k<3;k++)rgba[a+k]=(rgba[a+k]*ta+rgba[b+k]*tb+rgba[c+k]*tc)/total;
        rgba[a+3]=total/3;
      }
    }
  }

  draw(ctx,player,players,yaw,now,focal,eye,effectFaces=[],heightAt) {
    const w=Math.min(640,ctx.canvas.width),h=Math.max(1,Math.round(ctx.canvas.height*w/ctx.canvas.width));
    if(this.w!==w||this.h!==h){
      resizeSurface(this.surface,w,h);
      this.w=w;this.h=h;
      // Pack the two extra planes after the colour and depth of the main
      // image. Their screen footprint scales with the shorter viewport axis.
      const size=Math.max(1,Math.round(Math.min(w,h)/4));
      const left=(w-size)>>1,top=(h-size)>>1;
      this.focus={left,top,right:left+size,bottom:top+size,width:size,stride:size*2,first:w*h};
      const count=w*h+size*size*2;
      this.pixels=new Uint32Array(count);
      this.colours=new Uint8ClampedArray(this.pixels.buffer);
      this.image=new ImageData(this.colours.subarray(0,w*h*4),w,h);
      this.depth=new Float32Array(count);
      this.rayScale=new Float64Array(count);
      this.staticDepth=new Float32Array(count);this.staticPixels=new Uint32Array(count);
      this.cameraKey=null;
    }
    // A scope or exploration zoom can change the lens without a resize.
    const lens=focal*w/ctx.canvas.width;
    if(this.f!==lens)this.rayScale.fill(0);
    this.f=lens;this.eye=eye;this.sin=Math.sin(yaw);this.cos=Math.cos(yaw);
    this.x=player.x;this.z=player.z;
    const cameraKey=[player.x,player.z,yaw,this.f,eye].join("/");
    for(const [batch,tile] of this.finishes){
      if(batch.finish.tile!==tile){this.finishes.set(batch,batch.finish.tile);this.cameraKey=null;}
    }
    if(this.cameraKey!==cameraKey){
      this.depth.fill(0);this.pixels.fill(0);
      const data=this.geometry;
      // Reuse both direction vectors for each surface orientation when panning.
      const toCamera=(out,v)=>{
        out[0]=v[0]*this.cos-v[2]*this.sin;
        out[1]=v[1];
        out[2]=v[0]*this.sin+v[2]*this.cos;
      };
      for(const material of this.mesh.orientations){
        toCamera(material.normal,material.worldNormal);
        toCamera(material.reflection,material.worldReflection);
        material.tile=material.finish.tile;
      }
      const cosAbs=Math.abs(this.cos),sinAbs=Math.abs(this.sin);
      const tanX=this.w/(2*this.f),tanY=this.h/(2*this.f);
      for(const run of this.mesh.runs){
        const {batch}=run;
        const dx=run.x-this.x,dz=run.z-this.z;
        const cx=dx*this.cos-dz*this.sin,cy=run.y-this.eye,cz=dx*this.sin+dz*this.cos;
        const far=cz+run.rx*sinAbs+run.rz*cosAbs;
        if(far<.06 || Math.abs(cx)>far*tanX+run.rx*cosAbs+run.rz*sinAbs || Math.abs(cy)>far*tanY+run.ry)continue;
        const finish=batch.finish;
        for(let i=run.first;i<run.end;i+=24){
          // Runs can cross large parts of a scene. Reject individual triangles only
          // when all three corners lie outside the same frustum plane.
          const ax=data[i]-this.x,az=data[i+2]-this.z,bx=data[i+8]-this.x,bz=data[i+10]-this.z,
            tx=data[i+16]-this.x,tz=data[i+18]-this.z;
          const za=ax*this.sin+az*this.cos,zb=bx*this.sin+bz*this.cos,zc=tx*this.sin+tz*this.cos;
          if(za<.06 && zb<.06 && zc<.06)continue;
          const xa=ax*this.cos-az*this.sin,xb=bx*this.cos-bz*this.sin,xc=tx*this.cos-tz*this.sin;
          if((xa>za*tanX && xb>zb*tanX && xc>zc*tanX) ||
            (xa<-za*tanX && xb<-zb*tanX && xc<-zc*tanX))continue;
          const ya=data[i+1]-eye,yb=data[i+9]-eye,yc=data[i+17]-eye;
          if((ya>za*tanY && yb>zb*tanY && yc>zc*tanY) ||
            (ya<-za*tanY && yb<-zb*tanY && yc<-zc*tanY))continue;
          const points=this.triangle,a=points[0],b=points[1],c=points[2];
          a[0]=xa;a[1]=ya;a[2]=za;
          b[0]=xb;b[1]=yb;b[2]=zb;
          c[0]=xc;c[1]=yc;c[2]=zc;
          if(finish){
            a[3]=data[i+6];a[4]=data[i+7];
            b[3]=data[i+14];b[4]=data[i+15];
            c[3]=data[i+22];c[4]=data[i+23];
          }
          this.polygon(points,this.mesh.colors[i/24],1,finish?this.mesh.faceMaterials[i/24]:null,batch.decal);
        }
      }
      this.staticDepth.set(this.depth);this.staticPixels.set(this.pixels);this.cameraKey=cameraKey;
    }else{
      this.depth.set(this.staticDepth);this.pixels.set(this.staticPixels);
    }
    for(const face of effectFaces){
      if (!(face.opacity<1)) this.polygon(face.points.map(point=>this.cameraPoint(...point)),opaqueColor(...face.color));
    }
    const shadows=[];
    for(const rival of players){
      if(!actorInView(rival,player,this.sin,this.cos,this.w/(2*this.f)))continue;
      const rig=rigFor(rival,this.crewOutfit);
      const matrices=poseMatrices(rival,now,rig,heightAt);
      const gain=deviceExposure(rival,this.exposure);
      for(const [i,joint] of rig.joints.entries()){
        if(sceneDrawsHand(rival,joint))continue;
        const matrix=matrices[i];
        if(joint.sole && heightAt)appendBootShadow(shadows,joint.sole,matrix,heightAt);
        const points=joint.vertices.map((v,index)=>{
          const point=this.cameraPoint(...transformPoint(matrix,v));
          if(joint.grainUVs)point.push(...joint.grainUVs[index]);
          return point;
        });
        for(const face of joint.faces){
          const [nx,ny,nz]=face.normal;
          const x=matrix[0]*nx+matrix[4]*ny+matrix[8]*nz;
          const y=matrix[1]*nx+matrix[5]*ny+matrix[9]*nz;
          const z=matrix[2]*nx+matrix[6]*ny+matrix[10]*nz;
          const incidence=-.51*x+.78*y-.36*z;
          let shade=.76+.31*Math.max(0,incidence);
          if(face.emitterLight){
            const [dx,dy,dz]=points[face.indices[0]];
            const facing=((x*this.cos-z*this.sin)*dx+y*dy+(x*this.sin+z*this.cos)*dz)/Math.max(.0001,Math.hypot(dx,dy,dz));
            shade=remoteEmitterLight(face.emitterLight,incidence,facing)*gain;
          }
          this.polygon(face.indices.map(n=>points[n]),opaqueColor(...face.color.map(c=>c*shade)),1,face.grainMaterial);
        }
      }
    }
    for(const face of shadows.concat(effectFaces)){
      if (face.opacity<1) this.polygon(face.points.map(point=>this.cameraPoint(...point)),opaqueColor(...face.color),face.opacity);
    }
    this.resolveFocus();
    this.ctx.putImageData(this.image,0,0);
    ctx.drawImage(this.surface,0,0,ctx.canvas.width,ctx.canvas.height);
  }
}
