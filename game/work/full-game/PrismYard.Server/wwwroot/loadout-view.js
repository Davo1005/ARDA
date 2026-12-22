import { supportHandForSlot } from "./long-hand-pose.js";
import { heldBlade } from "./assets/arda/devices/held-blade.js";
import { isAcceptedLongUse } from "./long-emitter-feedback.js";
import { clearQueuedReload, heldFirearm, supportForGrip } from "./assets/arda/devices/held-firearm.js";
import { defaultWeaponSlot, isFirearm, knifeSlot, playableTiles } from "./assets/loadout/ui/device-tiles.js";
import { getAvatarModel } from './avatar-model.js';
import { devicePoseForPlayer, selectedProp, skinForPlayerDevice } from './loadout-model.js';
import { colorRamp, emitterSurfaceLight, heldTexture, quantizeEmitterExposure, textureSize } from './loadout-material.js';
import { expansionHandPose, projectHeldPoint } from './expansion-action-view.js';
import { hasHeldEmitterArt, heldEmitterSprite, prepareHeldEmitterArt } from './held-emitter-art.js';
import { studyPoseOverlay } from './held-study-pose.js';
import { acceptedLongUse, drawLongCell, firearmHandPose, longUseOffset } from './long-emitter-view.js';

const sprites = new Map();
const handSprites = new Map();
// Keep the most common switches first. Prepare the remaining firearms in
// catalogue order so the first switch to a less common gun can reuse its art.
const handPriority = new Set([19,35,18,33,27,24,26,30,25]);
for (const {slot} of playableTiles) if (isFirearm(slot)) handPriority.add(slot);

// The glove and grip overlap. Interpolate depth across each convex face so
// the visible surface at the wrist does not depend on a whole face's midpoint.
function drawHeldFaces(ctx, polygons, left, top, scale) {
  const { width, height } = ctx.canvas;
  const image = ctx.createImageData(width, height);
  const pixels = new Uint32Array(image.data.buffer);
  const depths = new Float32Array(width * height).fill(Infinity);
  const originX = Math.round(left * scale), originY = -Math.round(top * scale);
  const mask = textureSize - 1;
  for (const { corners, color, texture } of polygons) {
    const points = corners.map(([x, y, z]) => [(x - left) * scale, (top - y) * scale, z]);
    const rows = points.map(point => point[1]);
    const firstRow = Math.max(0, Math.ceil(Math.min(...rows) - 0.5));
    const endRow = Math.min(height, Math.ceil(Math.max(...rows) - 0.5));
    const rgba = new Uint32Array(Uint8ClampedArray.from(color).buffer)[0];
    const ramp = texture && colorRamp(color);
    for (let y = firstRow; y < endRow; y++) {
      const textureRow = ((originY + y) & mask) * textureSize;
      const line = y + 0.5;
      let leftX = Infinity, rightX = -Infinity, leftDepth = 0, rightDepth = 0;
      let a = points.at(-1);
      for (const b of points) {
        if ((a[1] <= line) !== (b[1] <= line)) {
          const t = (line - a[1]) / (b[1] - a[1]);
          const x = a[0] + t * (b[0] - a[0]);
          const z = a[2] + t * (b[2] - a[2]);
          if (x < leftX) { leftX = x; leftDepth = z; }
          if (x > rightX) { rightX = x; rightDepth = z; }
        }
        a = b;
      }
      if (rightX <= leftX) continue;
      const first = Math.max(0, Math.ceil(leftX - 0.5));
      const end = Math.min(width, Math.ceil(rightX - 0.5));
      const slope = (rightDepth - leftDepth) / (rightX - leftX);
      let depth = leftDepth + (first + 0.5 - leftX) * slope;
      for (let x = first; x < end; x++, depth += slope) {
        const index = y * width + x;
        if (depth > depths[index] + 1e-6) continue;
        depths[index] = depth;
        pixels[index] = texture ? ramp[16 + texture[textureRow + ((originX + x) & mask)]] : rgba;
      }
    }
  }
  ctx.putImageData(image, 0, 0);
}

const handScale=unit=>unit<400 ? 512 : 720;
const handKey=(scale,team,slot,skin)=>[scale,team,slot,skin].join("/");

function retainHand(key) {
  const sprite=handSprites.get(key);
  if (!sprite) return false;
  handSprites.delete(key);
  handSprites.set(key,sprite);
  return true;
}

function cacheHand(key,sprite) {
  if (handSprites.size>=playableTiles.length) {
    const oldest=handSprites.keys().next().value;
    handSprites.get(oldest).retireReload?.();
    handSprites.delete(oldest);
  }
  handSprites.set(key,sprite);
}

function heldSprite(player, pose, directLight, unit) {
  const skinId = skinForPlayerDevice(player);
  const isEmitter = hasHeldEmitterArt(player.activeSlot);
  const exposure = isEmitter ? quantizeEmitterExposure(directLight) : 1;
  if (isEmitter) {
    const study = heldEmitterSprite(player.activeSlot, skinId, exposure);
    if (study) return study;
  }
  const gun = isFirearm(player.activeSlot);
  const blade = player.activeSlot >= knifeSlot;
  // Small canvases can reuse a lighter image. Keep the large hand views
  // separate so cosmetic changes cannot evict the other equipment.
  const resolution = handScale(unit);
  const cache = gun || blade ? handSprites : sprites;
  // The foreground weapon meshes are static. All motion is applied at draw time.
  const key = gun || blade ? handKey(resolution,player.team,player.activeSlot,skinId)
    : [player.modelId,player.team,player.activeSlot,skinId,pose,exposure].join('/');
  if (cache.has(key)) return cache.get(key);
  const tool = selectedProp(player.activeSlot,skinId,pose);
  if (!tool) return null;
  if (gun || blade) {
    const render = blade ? heldBlade : heldFirearm;
    const sprite = render(tool, player.activeSlot, player.team, resolution);
    // A full rotation through all equipped items should fit in one pass.
    cacheHand(key,sprite);
    return sprite;
  }
  const model = getAvatarModel(player.modelId, player.team);
  const polygons = [];
  function add(mesh, materials, transform, device = false) {
    const emitter = device && isEmitter;
    const detail = device && (emitter || tool.frontSkinSurface);
    const points = mesh.vertices.map(vertex => projectHeldPoint(transform(vertex)));
    for (const {indices,material} of mesh.faces) {
      const corners = indices.map(index => points[index]);
      const [a,b,c] = corners;
      const u = b.map((n,i)=>n-a[i]), v = c.map((n,i)=>n-a[i]);
      const normal = [u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0]];
      const length = Math.hypot(...normal) || 1;
      const incidence = (-.3*normal[0]+.8*normal[1]-.5*normal[2])/length;
      const surfaceLight = emitter ? emitterSurfaceLight(material, incidence, normal[2]/length) : null;
      const faceLight = surfaceLight ?? (.78 + .27*Math.max(0,incidence));
      // In cover, skylight keeps the grip and finish readable together; the
      // small emissive seams retain their authored brightness.
      const shade = device && material === 'light' ? faceLight : faceLight * exposure;
      const rgb = parseInt(materials[material].color.slice(1),16);
      const color = [rgb>>16,(rgb>>8)&255,rgb&255].map(n=>Math.round(n*shade));
      const texture = detail ? heldTexture(material, emitter) : null;
      polygons.push({corners,color:[...color,255],texture});
    }
  }
  add(tool.mesh,tool.materials,vertex=>vertex,true);
  let offset = 0;
  for (const name of ['handR','forearmR','upperArmR']) {
    const part = model.parts.find(part=>part.id===name);
    add(part.mesh,model.materials,([x,y,z])=>{
      const length = y+offset-tool.pivot[1];
      return [x+.36*length-tool.pivot[0], -.54*length+.84*z, -.84*length-.54*z-tool.pivot[2]];
    });
    offset -= part.pivot[1];
  }
  // The mesh path also draws during artwork decode. Seat the other palm on
  // the same authored model landmark used by the remote rig.
  const support = supportHandForSlot(player.activeSlot);
  if (support) {
    let armOffset = 0;
    const [cx,cy,cz] = support;
    for (const name of ['handL','forearmL','upperArmL']) {
      const part = model.parts.find(part=>part.id===name);
      add(part.mesh, model.materials, ([x,y,z])=>{
        const along = y + armOffset + .062, across = z - .011;
        return [cx + x - .016 - .58*along, cy - .54*along + .84*across, cz - .84*along - .54*across];
      });
      armOffset -= part.pivot[1];
    }
  }
  const vertices = polygons.flatMap(face=>face.corners);
  const left = Math.min(...vertices.map(p=>p[0]))-.003, top = Math.max(...vertices.map(p=>p[1]))+.003;
  const scale = 560;
  const surface = document.createElement('canvas');
  surface.width = Math.ceil((Math.max(...vertices.map(p=>p[0]))-left+.003)*scale);
  surface.height = Math.ceil((top-Math.min(...vertices.map(p=>p[1]))+.003)*scale);
  const ctx = surface.getContext('2d');
  drawHeldFaces(ctx,polygons,left,top,scale);
  const sprite = {surface,scale,left,top};
  if (player.activeSlot === 1) {
    const [px,py] = projectHeldPoint([.055,.11,.02]);
    sprite.longCell = [(px-left)*scale,(top-py)*scale,scale/915];
  }
  if (sprites.size >= 96) sprites.delete(sprites.keys().next().value);
  sprites.set(key,sprite);
  return sprite;
}

function smooth(t) {
  return t <= 0 ? 0 : t >= 1 ? 1 : t*t*(3-2*t);
}

// Sample the previous curve at each transition. This also handles a short
// jump or an immediate slide from sprint into crouch without a pose snap.
class CarryMotion {
  stance(now) {
    return this.from + (this.target-this.from)*smooth((now-this.changedAt)/155);
  }

  lift(now) {
    const age = now-this.contactAt;
    if (this.airborne) {
      return this.startLift*(1-smooth(age/85)) + .027*smooth(age/85) - .036*smooth((age-85)/235);
    }
    if (age >= 275) return 0;
    const land = smooth(age/72);
    return this.startLift*(1-land) + .045*land - .051*smooth((age-72)/113) + .006*smooth((age-185)/90);
  }

  observe(player,last,now) {
    const target = player.crouching ? -1 : player.sprinting ? 1 : 0;
    if (!last) {
      this.target = this.from = target;
      this.changedAt = now;
      this.airborne = false;
      this.contactAt = -Infinity;
      this.startLift = 0;
      return;
    }
    if (target !== this.target) {
      this.from = this.stance(now);
      this.target = target;
      this.changedAt = now;
    }
    const takeoff = last.grounded === true && player.grounded === false;
    const landed = player.grounded && last.grounded === false &&
      player.landingSequence > last.landingSequence;
    if (takeoff || landed) {
      this.startLift = this.lift(now);
      this.airborne = takeoff;
      this.contactAt = now;
    } else if (this.airborne && player.grounded) {
      // A non-jump step onto a platform has no landing impulse.
      this.airborne = false;
      this.contactAt = -Infinity;
    }
  }
}

export class HeldDeviceView {
  #carry = new CarryMotion();
  #last;
  #walkStart = 0;
  #movedAt = -Infinity;
  #pulsedAt = -Infinity;
  #drawAt = -Infinity;
  #pulseSequence = 0;
  #emptySequence = 0;
  #pendingLaunch = null;
  #emptyAt = -Infinity;
  #ammoSampleAt = 0;
  #poseRemaining = Infinity;
  #reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');

  constructor() {
    prepareHeldEmitterArt();
  }

  #preparation;
  #loadoutScale;

  // A resize can change the backing resolution without a new server phase.
  // Compare the rendered dimensions so small layout changes keep their queue.
  resizeLoadout(player,canvas,gunGameSlots) {
    if (canvas.width<=1 || canvas.height<=1) return;
    const scale=handScale(Math.min(canvas.width*.48,canvas.height*.76));
    if (scale===this.#loadoutScale) return;
    // A scoped view skips frame(), but the old hand must still be available
    // when zoom is released after rotating back.
    this.#retainPreviousHand(player);
    this.prepareLoadout(player,canvas,false,gunGameSlots);
  }

  #retainPreviousHand(player) {
    if (this.#loadoutScale) {
      retainHand(handKey(this.#loadoutScale,player.team,player.activeSlot,skinForPlayerDevice(player)));
    }
  }

  prioritizeEquip(slot) {
    const queue=this.#preparation?.queue;
    if (!queue) return;
    const index=queue.findIndex(item=>item.slot===slot);
    // Index zero belongs to the outstanding reply. Never change its identity.
    if (index>1) {
      const [next]=queue.splice(index,1);
      queue.splice(1,0,next);
    }
  }

  handHint(player,canvas) {
    return {slot:player.activeSlot,skin:skinForPlayerDevice(player),
      scale:handScale(Math.min(canvas.width*.48,canvas.height*.76))};
  }

  // A return may already have its first snapshot by the time the map is
  // visible. Start in the lobby and trust only a matching key on first draw.
  prepareEntry(hint,starterSkin) {
    const queue=[];
    if (hint && playableTiles.some(tile=>tile.slot===hint.slot) &&
        (hint.team==="cyan" || hint.team==="amber") && (hint.scale===512 || hint.scale===720)) {
      const {slot,team,scale}=hint;
      const skin=skinForPlayerDevice({activeSlot:slot,activeSkinId:hint.skin});
      queue.push({slot,team,scale,skin});
    } else {
      const slot=defaultWeaponSlot;
      const skin=skinForPlayerDevice({activeSlot:slot,activeSkinId:starterSkin});
      // The match canvas is hidden in the lobby. Cover both teams, and
      // only prepare the larger surface when the viewport can fit it.
      const scales=handScale(Math.min(innerWidth*.48,innerHeight*.76))===512 ? [512] :
        innerHeight<735 || innerWidth<900 ? [512,720] : [720,512];
      for (const scale of scales) {
        for (const team of ["amber","cyan"]) queue.push({slot,team,scale,skin});
      }
    }
    this.#prepare(queue);
  }

  // Prioritize the common switches without delaying room entry or drawing
  // a placeholder. A synchronous first draw always wins a race with a reply.
  prepareLoadout(player,canvas,skipActive,gunGameSlots) {
    if (!player || !canvas.clientWidth || !canvas.clientHeight) {
      this.#loadoutScale=null;
      clearQueuedReload();
      return this.#prepare([]);
    }
    const width=Math.min(1440,canvas.clientWidth);
    const height=Math.round(width*canvas.clientHeight/canvas.clientWidth);
    const scale=handScale(Math.min(width*.48,height*.76));
    this.#loadoutScale=scale;
    const team=player.team;
    const queue=[];
    // Gun Game only allows the server's promotion sequence.
    const slots=Array.isArray(gunGameSlots) ? gunGameSlots.filter(isFirearm) : handPriority;
    for (const slot of slots) {
      const skin=skinForPlayerDevice(player,slot);
      // Protect matching surfaces from FIFO eviction when teams or scales
      // change and the worker fills the rest of this loadout.
      const key=handKey(scale,team,slot,skin);
      if (retainHand(key)) continue;
      if (skipActive && slot===player.activeSlot) {
        // A matching lobby/return render can be one message away. Keep it
        // first, but never start an extra job in front of the first draw.
        if (this.#preparation?.queue[0]?.key===key) queue.unshift({slot,team,scale,skin});
        continue;
      }
      queue.push({slot,team,scale,skin});
    }
    this.#prepare(queue);
  }

  #prepare(queue) {
    for (const item of queue) item.key=handKey(item.scale,item.team,item.slot,item.skin);
    const pending=this.#preparation?.queue;
    if (queue.length && pending?.[0]?.key===queue[0].key) {
      // Keep the worker's live queue and the identity of its pending reply.
      // Only the new team, resolution and mode can decide which hands follow.
      pending.splice(1,pending.length-1,...queue.slice(1));
      return;
    }
    this.#preparation?.worker.terminate();
    this.#preparation=null;
    if (!queue.length || typeof Worker==="undefined") return;
    if (queue.every(item=>handSprites.has(item.key))) return;
    let worker;
    const stop=()=>{
      worker?.terminate();
      if (worker===this.#preparation?.worker) this.#preparation=null;
    };
    const sendNext=()=>{
      while (queue.length && handSprites.has(queue[0].key)) queue.shift();
      if (!queue.length) return stop();
      const {slot,skin,team,scale}=queue[0];
      worker.postMessage({slot,skin,team,scale,support:supportForGrip(slot)});
    };
    try {
      worker=new Worker(new URL("./assets/arda/devices/equip-worker.js",import.meta.url),{type:"module"});
      this.#preparation={worker,queue};
      worker.onerror=worker.onmessageerror=stop;
      worker.onmessage=({data})=>{
        if (worker!==this.#preparation?.worker) return;
        const {slot,skin,team,scale,key}=queue.shift();
        if (data && !handSprites.has(key)) {
          const tool=selectedProp(slot,skin,0);
          const render=slot>=knifeSlot ? heldBlade : heldFirearm;
          if (tool?.mesh.id===data.id) cacheHand(key,render(tool,slot,team,scale,data.image));
        }
        sendNext();
      };
      sendNext();
    } catch {
      stop();
    }
  }

  observe(player,now,baseline=false) {
    this.#pendingLaunch = null;
    if (!player) {
      if (this.#last) clearQueuedReload();
      this.#last = null;
      return 0;
    }
    const last = this.#last;
    const authoritativeLong = isFirearm(player.activeSlot) && 'lastLongUse' in player;
    const reset = baseline || !last || last.id !== player.id || last.spawnSequence !== player.spawnSequence;
    // A scoped weapon can skip the foreground draw entirely.
    if (reset || last.activeSlot!==player.activeSlot) clearQueuedReload();
    this.#carry.observe(player,reset ? null : last,now);
    const ammo = player.longAmmo, previousAmmo = last?.longAmmo;
    const sameReload = !reset && ammo?.reloading && previousAmmo?.reloading &&
      player.activeSlot === last.activeSlot && ammo.reloadStartedSequence === previousAmmo.reloadStartedSequence &&
      ammo.reloadDurationMs === previousAmmo.reloadDurationMs;
    if (!sameReload) this.#poseRemaining = Infinity;
    if (reset) {
      this.#movedAt = this.#pulsedAt = -Infinity;
      this.#emptyAt = this.#drawAt = -Infinity;
      this.#pulseSequence = player.pulseSequence ?? 0;
      this.#emptySequence = player.longAmmo?.emptySequence ?? 0;
      this.#ammoSampleAt = now;
    } else {
      const step = Math.hypot(player.x-last.x,player.z-last.z);
      if (step > .001 && !(player.feedback > 0)) {
        if (now-this.#movedAt > 200) this.#walkStart = now;
        this.#movedAt = now;
      }
      if (player.activeSlot !== last.activeSlot && (player.activeSlot === 1 || last.activeSlot === 1 ||
          player.activeSlot >= 15 || last.activeSlot >= 15)) {
        this.#pulsedAt = -Infinity;
        this.#emptyAt = -Infinity;
        this.#drawAt = authoritativeLong || player.activeSlot >= knifeSlot ? now : -Infinity;
      }
      if (authoritativeLong) {
        const use = acceptedLongUse(player, last);
        if (use && use.pulseSequence > this.#pulseSequence) {
          this.#pendingLaunch = use;
          this.#pulsedAt = now;
          this.#drawAt = this.#emptyAt = -Infinity;
        }
      } else if (player.pulseSequence > last.pulseSequence && !isAcceptedLongUse(player)) {
        // A coalesced firearm receipt must not start a swing or a second reticle pulse.
        this.#pulsedAt = now;
        this.#drawAt = -Infinity;
      }
      this.#pulseSequence = Math.max(this.#pulseSequence, player.pulseSequence ?? 0);
      if (ammo && (!sameReload || ammo.reloadRemainingMs !== previousAmmo.reloadRemainingMs)) this.#ammoSampleAt = now;
      if (player.activeSlot !== last.activeSlot) this.#emptySequence = ammo?.emptySequence ?? 0;
      if (isFirearm(player.activeSlot) && ammo?.emptySequence > this.#emptySequence) {
        this.#emptySequence = ammo.emptySequence;
        this.#emptyAt = now;
      }
      if (ammo?.reloading) this.#drawAt = -Infinity;
    }
    this.#last = player;
    return authoritativeLong && !this.#reducedMotion.matches ? longUseOffset(now - this.#pulsedAt, player.activeSlot) : 0;
  }

  // Between packets the hand moves on the local clock. A delayed update for
  // this reload may trail the last drawn pose. Hold there until it catches
  // up, without advancing the magazine, the shot timer or any audio cue.
  #poseElapsed(ammo,now) {
    const elapsed = now-this.#ammoSampleAt;
    if (!ammo?.reloading || !Number.isFinite(ammo.reloadRemainingMs)) return elapsed;
    this.#poseRemaining = Math.min(this.#poseRemaining, Math.max(0, ammo.reloadRemainingMs-elapsed));
    return ammo.reloadRemainingMs-this.#poseRemaining;
  }

  frame(ctx,player,now,directLight,longMotion) {
    const authoritativeLong = isFirearm(player.activeSlot) && 'lastLongUse' in player;
    const pose = devicePoseForPlayer(player, this.#reducedMotion.matches ? 0 : Date.now());
    const {width,height} = ctx.canvas;
    const unit = Math.min(width*.48,height*.76);
    // Protect the previous size before this draw can evict it. A quick
    // rotation back can reuse both the hand and its split reload layers.
    if (handScale(unit)!==this.#loadoutScale) this.#retainPreviousHand(player);
    const sprite = heldSprite(player, pose, directLight, unit);
    if (!sprite) return;
    const {surface,scale,left,top} = sprite;
    if (sprite.prepareReload && !this.#reducedMotion.matches) {
      sprite.prepareReload();
      // A reload already in motion needs all three layers on its first
      // rotated frame. Warm only an existing, matching hand at the other
      // resolution. Avoid the extra canvases on low-memory devices.
      if (player.longAmmo?.reloading && (globalThis.navigator?.deviceMemory ?? Infinity)>2) {
        const key=handKey(scale===720 ? 512 : 720,player.team,player.activeSlot,skinForPlayerDevice(player));
        handSprites.get(key)?.prepareReloadIfIdle?.();
      }
    } else clearQueuedReload();
    const age = Math.max(0,(now-this.#pulsedAt)/350);
    const kick = authoritativeLong ? longMotion :
      age < 1 ? Math.sin(age*Math.PI)*(1-age) : 0;
    let gait = Math.min(1,(now-this.#walkStart)/100,Math.max(0,1-(now-this.#movedAt-55)/145));
    const phase = (now-this.#walkStart)*.011;
    const motion = this.#reducedMotion.matches ? 0 : 1;
    let pivotX = sprite.gun ? Math.max(width*sprite.anchor, width-.94*unit) : width*.75;
    // Keep enough forearm past the edge even at full extension on ultrawide screens.
    if (sprite.blade) pivotX = Math.max(pivotX,width-.54*unit);
    let pivotY = height-unit*(sprite.gun ? .177 : .22);
    let carryAngle = 0;
    if (motion && sprite.blade && !player.expansionActionProgress) {
      const draw = 1 - smooth((now-this.#drawAt)/145);
      pivotX += unit*.04*draw;
      pivotY += unit*.112*draw;
      carryAngle = .16*draw;
    }
    if (motion && (sprite.gun || player.activeSlot >= knifeSlot)) {
      const stance = this.#carry.stance(now);
      const run = Math.max(0,stance), brace = Math.max(0,-stance);
      const lift = this.#carry.lift(now);
      pivotX += unit*(.029*run - .018*brace);
      pivotY += unit*(.024*run - .011*brace + lift);
      carryAngle += (sprite.gun ? -.135 : -.075)*run - .65*lift;
      gait *= player.grounded === false ? 0 : 1 + .6*run - .55*brace;
    }
    let restX = pivotX + unit * left;
    if (sprite.study) {
      // The authored forearm continues past the image's right edge.
      restX = Math.max(restX, width - surface.width * unit / scale + .025 * unit);
    }
    const x = restX + unit*motion*(.006*gait*Math.sin(phase)+(authoritativeLong ? .019 : .012)*kick);
    const y = pivotY-unit*top + unit*motion*(.007*gait*Math.cos(2*phase)+(authoritativeLong ? .039 : .022)*kick);
    return {sprite,pose,x,y,unit,age,motion,authoritativeLong,pivotX,pivotY,carryAngle};
  }

  takeCarrierOrigin(ctx,frame,camera,yaw,eye,focal) {
    const use = this.#pendingLaunch;
    this.#pendingLaunch = null;
    if (!use || !frame?.sprite.longTip) return null;
    const {sprite,unit,x,y} = frame;
    const [tx,ty] = sprite.longTip;
    // Apply the same carry rotation as draw, then undo the world crop.
    const {pivotX,pivotY,carryAngle} = frame;
    const dx = x+tx*unit/sprite.scale-pivotX, dy = y+ty*unit/sprite.scale-pivotY;
    const c = Math.cos(carryAngle), s = Math.sin(carryAngle);
    const pixel = ctx.getTransform().inverse().transformPoint({
      x:pivotX + dx*c - dy*s, y:pivotY + dx*s + dy*c
    });
    const {width,height} = ctx.canvas, depth = .75;
    const right = (pixel.x-width/2)*depth/focal, up = (height/2-pixel.y)*depth/focal;
    const cos = Math.cos(yaw), sin = Math.sin(yaw);
    return {sourceId:use.sourceId,pulseSequence:use.pulseSequence,
      from:[camera.x+cos*right+sin*depth,eye+up,camera.z-sin*right+cos*depth]};
  }

  draw(ctx,player,now,directLight = 1,longMotion = this.observe(player,now),
       frame = this.frame(ctx,player,now,directLight,longMotion)) {
    if (!frame) return;
    const {sprite,pose,x,y,unit,age,motion,authoritativeLong} = frame;
    const {surface,scale} = sprite, {width,height} = ctx.canvas;
    // An accepted shot retains the carry angle but cancels the equip pose.
    const hand = motion && (authoritativeLong
      ? age > 0 && firearmHandPose(player.activeSlot, player.longAmmo, this.#poseElapsed(player.longAmmo,now),
          now-this.#drawAt, now-this.#emptyAt)
      : expansionHandPose(player.deviceKey, player.expansionActionProgress));
    if (hand || frame.carryAngle) {
      ctx.save();
      const {pivotX,pivotY} = frame;
      ctx.translate(pivotX + unit * (hand ? hand.x : 0), pivotY + unit * (hand ? hand.y : 0));
      ctx.rotate(frame.carryAngle + (hand ? hand.angle : 0));
      ctx.translate(-pivotX, -pivotY);
    }
    if (hand?.reach > 0 && sprite.reloadLayers) {
      const {receiver,magazine,support}=sprite.reloadLayers();
      const {travelX,travelY,gripX,gripY}=hand.path;
      const dx=travelX*hand.drop, dy=travelY*hand.drop;
      const {left,top,magazineTop}=sprite.reloadLayout;
      const paint=(layer,u,v)=>ctx.drawImage(layer,x+u*unit,y+v*unit,
        layer.width*unit/scale,layer.height*unit/scale);
      paint(magazine,.375+dx,magazineTop+dy);
      paint(receiver,left,top);
      // The support glove leaves its original grip and follows the magazine.
      const reach=hand.reach;
      paint(support,left+gripX*reach*reach+dx,top+gripY*reach+dy);
    } else {
      ctx.drawImage(surface,x,y,surface.width*unit/scale,surface.height*unit/scale);
    }
    if (sprite.longCell && player.longAmmo) {
      ctx.save();
      const [cx,cy,cellScale] = sprite.longCell;
      ctx.translate(x+cx*unit/scale,y+cy*unit/scale);
      ctx.scale(cellScale*unit/scale,cellScale*unit/scale);
      drawLongCell(ctx, player.longAmmo, Math.max(0, now-this.#ammoSampleAt),
        Math.max(0, now-this.#emptyAt), this.#reducedMotion.matches);
      ctx.restore();
    }
    if (sprite.study) {
      const overlay = studyPoseOverlay(player.activeSlot, skinForPlayerDevice(player), pose, sprite.study);
      if (overlay) {
        const ratio = unit * sprite.studyScale / scale;
        ctx.drawImage(overlay.surface, x + overlay.x * ratio, y + overlay.y * ratio,
          overlay.surface.width * ratio, overlay.surface.height * ratio);
      }
    }
    if (hand || frame.carryAngle) ctx.restore();
    if (!authoritativeLong && age < 1) {
      ctx.save();
      ctx.globalAlpha = .52*(1-age);
      ctx.strokeStyle = player.pulseColor;
      ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.arc(width/2,height/2,4+age*7,0,Math.PI*2);
      ctx.stroke();
      ctx.restore();
    }
  }
}
