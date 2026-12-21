import {dressSector,gradeSky,airborne,machineSignal} from "./assets/frontline-art.js";
import { isFirearm, scopeSlot } from "./assets/loadout/ui/device-tiles.js";
import {worldArt, SoftwareWorld, floorMaterialLookup, worldEffectFaces, longEmitterTip, catalogReleaseFaces} from "./world-renderer.js";
import {DepotRenderer,worldTriangles,trayInspection} from "./depot-renderer.js";
import {HeldDeviceView} from "./loadout-view.js";
import {hasHeldEmitterArt} from "./held-emitter-art.js";
import {CatalogEffectView} from "./gear-look/mosaic-lunar/view.js";
import {ChorusPulseView} from "./gear-look/chorus-lantern/view.js";
import {createSceneLightLookup} from "./world-surfaces.js";
import {deviceForSlot} from "./device-ui.js";
import {MovementView, contactAt} from "./movement-view.js";
import {expansionActorView} from "./expansion-action-view.js";
import {ZoneRenderer} from "./zone-renderer.js";
import {LongEmitterFeedback} from "./long-emitter-feedback.js";

import {eyeHeight} from "./movement-stance.js";

const teams = {
  cyan: ["#c3fff0","#65f1db","#3abdc2","#248a9f","#254b6c"],
  amber: ["#fff0be","#ffbb69","#f09357","#be5f4b","#834663"]
};

function drawScope(ctx, width, height) {
  const radius = Math.min(width, height) * .47;
  const x = width / 2, y = height / 2;
  ctx.save();
  // A clear optical axis, a shaded edge and two narrow retaining rings.
  // The outer mask stays opaque so it never leaks peripheral information.
  const lens = ctx.createRadialGradient(x, y, 0, x, y, radius * 1.06);
  lens.addColorStop(0, "rgba(7,21,27,0)");
  lens.addColorStop(.64, "rgba(7,21,27,0)");
  lens.addColorStop(.84, "rgba(7,21,27,.16)");
  lens.addColorStop(.917, "rgba(8,17,22,.50)");
  lens.addColorStop(.939, "rgba(9,19,23,.82)");
  lens.addColorStop(.943, "rgba(5,10,12,1)");
  lens.addColorStop(.953, "#090d10");
  lens.addColorStop(.957, "#41494b");
  lens.addColorStop(.961, "#1b2226");
  lens.addColorStop(.977, "#090b0d");
  lens.addColorStop(.981, "#2a3134");
  lens.addColorStop(.985, "#111619");
  lens.addColorStop(1, "#07090b");
  ctx.fillStyle = lens;
  ctx.fillRect(0, 0, width, height);
  const edge = ctx.createLinearGradient(x - radius, y - radius, x + radius, y + radius);
  edge.addColorStop(0, "#9bccce");
  edge.addColorStop(.38, "#25343b");
  edge.addColorStop(.68, "#0d1318");
  edge.addColorStop(1, "#9b7853");
  ctx.beginPath();
  ctx.arc(x, y, radius * .996, 0, Math.PI * 2);
  ctx.strokeStyle = edge;
  ctx.lineWidth = Math.max(1, radius * .007);
  ctx.stroke();

  // Tapered outer posts frame a fine, uninterrupted central cross.
  // Keep the markings outside the center so a distant target stays visible.
  const step = radius / 12;
  ctx.save();
  ctx.translate(x,y);
  for (let i=0; i<4; i++) {
    ctx.fillStyle = "#101316";
    const half = Math.max(1.6, step * .17);
    ctx.beginPath();
    ctx.moveTo(6 * step,0);
    ctx.lineTo(6.8 * step,-half);
    ctx.lineTo(radius,-half);
    ctx.lineTo(radius,half);
    ctx.lineTo(6.8 * step,half);
    ctx.closePath();
    ctx.fill();
    for (let j=1; j<=5; j++) {
      const length = Math.max(2,step * (j%2 ? .19 : .35));
      ctx.fillRect(j * step - .65,-length,1.3,2 * length);
    }
    ctx.rotate(Math.PI/2);
  }
  ctx.restore();
  ctx.lineWidth = 1.25;
  ctx.strokeStyle = "#16181a";
  ctx.beginPath();
  ctx.moveTo(x - radius, y); ctx.lineTo(x + radius, y);
  ctx.moveTo(x, y - radius); ctx.lineTo(x, y + radius);
  // A low-contrast outline keeps the cross readable in deep shade.
  ctx.save();
  ctx.strokeStyle = "rgba(239,244,232,.32)";
  ctx.lineWidth = 2.6;
  ctx.stroke();
  ctx.restore();
  ctx.stroke();
  ctx.restore();
}

function polygon(ctx, color, points) {
  ctx.beginPath();
  points.forEach(([x,y],i)=>i ? ctx.lineTo(x,y) : ctx.moveTo(x,y));
  ctx.closePath(); ctx.fillStyle=color; ctx.fill();
}

function echoAppearance(player,marks) {
  if (!marks?.length) return player;
  const echoMarked=marks.some(mark=>mark.remainingMs>0 && mark.sourceId===player.id);
  const echoTarget=marks.some(mark=>mark.remainingMs>0 && mark.targetId===player.id);
  return echoMarked||echoTarget ? {...player,echoMarked,echoTarget} : player;
}

// The local player cannot see their chest patch in first person.
function drawEchoTarget(ctx,width,height) {
  ctx.save();
  ctx.translate(width/2,height/2);
  ctx.beginPath();
  for (const side of [-1,1]) {
    ctx.moveTo(side*13,-6);
    ctx.lineTo(side*19,0);
    ctx.lineTo(side*13,6);
  }
  ctx.lineJoin="round";
  ctx.lineWidth=5;ctx.strokeStyle="#542f50";ctx.stroke();
  ctx.lineWidth=2;ctx.strokeStyle="#ffb6dc";ctx.stroke();
  ctx.restore();
}

function drawLunarTarget(ctx,width,height,remainingMs) {
  const radius = Math.max(16,Math.min(width,height)*0.035);
  const arc = Math.PI*(0.65+0.85*Math.min(1,remainingMs/500));
  ctx.save();
  ctx.beginPath();
  ctx.arc(width/2,height/2,radius,Math.PI-arc/2,Math.PI+arc/2);
  ctx.lineCap="round";
  ctx.lineWidth=6;ctx.strokeStyle="#283952";ctx.stroke();
  ctx.lineWidth=3;ctx.strokeStyle="#b2dcff";ctx.stroke();
  ctx.restore();
}

function drawLocalEffects(ctx, width, height, effects) {
  const x=width/2, y=height/2, r=Math.max(17,Math.min(width,height)*.047);
  ctx.save();
  ctx.translate(x,y);
  if (effects.localShieldMs>0) {
    ctx.globalAlpha=Math.min(1,effects.localShieldMs/450);
    ctx.strokeStyle="#81e4d1"; ctx.lineWidth=3;
    ctx.beginPath();
    ctx.moveTo(-r,r*.5);ctx.lineTo(-r*.7,r);ctx.lineTo(0,r*1.2);
    ctx.lineTo(r*.7,r);ctx.lineTo(r,r*.5);ctx.stroke();
  }
  if (effects.localGleamMs>0) {
    ctx.globalAlpha=Math.min(1,effects.localGleamMs/300);
    polygon(ctx,"#e6faff",[[0,-r-7],[4,-r],[0,-r+7],[-4,-r]]);
  }
  ctx.restore();
}

function labelBeacons(ctx,beacons,camera,yaw,eye,focal) {
  const {width,height}=ctx.canvas, sin=Math.sin(yaw), cos=Math.cos(yaw);
  ctx.save();
  ctx.font='600 13px "Barlow", sans-serif';ctx.textAlign="center";
  ctx.lineWidth=3;ctx.lineJoin="round";ctx.strokeStyle="#25323a";ctx.fillStyle="#fff3ce";
  for (const beacon of beacons) {
    const dx=beacon.x-camera.x, dz=beacon.z-camera.z, depth=dx*sin+dz*cos;
    if (depth<.3) continue;
    const x=width/2+focal*(dx*cos-dz*sin)/depth, y=height/2-focal*(beacon.y-eye)/depth-3;
    if (x<0 || x>width || y<12 || y>height) continue;
    ctx.strokeText("Team beacon",x,y);ctx.fillText("Team beacon",x,y);
  }
  ctx.restore();
}

function drawBeaconMap(ctx,layout,player,beacons,icon) {
  const {width,height}=ctx.canvas;
  const size=Math.min(144,width*.20,height*.30), left=14, top=(height-size)/2;
  const scale=(size-16)/(2*layout.halfSize);
  const mapX=x=>left+size/2+x*scale, mapZ=z=>top+size/2-z*scale;
  ctx.save();
  ctx.fillStyle="#172126e8";ctx.fillRect(left,top,size,size);
  ctx.strokeStyle="#aec2bd";ctx.strokeRect(left+.5,top+.5,size-1,size-1);
  ctx.fillStyle="#172126e8";ctx.fillRect(left,top-18,size,18);
  ctx.fillStyle="#e5f8ee";ctx.font='600 12px "Barlow", sans-serif';
  ctx.fillText("Team beacon",left+6,top-5);
  ctx.fillStyle="#8a9e9e";
  for(const block of layout.blocks){
    ctx.fillRect(mapX(block.x-block.w/2),mapZ(block.z+block.d/2),
      Math.max(1,block.w*scale),Math.max(1,block.d*scale));
  }
  ctx.beginPath();ctx.arc(mapX(player.x),mapZ(player.z),2.5,0,Math.PI*2);
  ctx.fillStyle="#fff8e7";ctx.fill();
  for(const point of beacons){
    const x=mapX(point.x), z=mapZ(point.z);
    if(icon.complete && icon.naturalWidth){
      // The artist's pin tip is (16,28) in its 32-pixel viewBox.
      ctx.drawImage(icon,x-8,z-14,16,16);
    }else polygon(ctx,"#adf5e5",[[x-4,z-7],[x+4,z-7],[x,z]]);
  }
  ctx.restore();
}

const skyPeriod=950;
function loadSkyline(view,layout,url,fullCircle=false) {
  const image=new Image();
  image.onload=()=>{
    if(view.layout!==layout)return;
    const panorama=document.createElement("canvas");
    panorama.width=image.naturalWidth*(fullCircle?1:2);
    panorama.height=image.naturalHeight;
    const ctx=panorama.getContext("2d");
    ctx.drawImage(image,0,0);
    if(!fullCircle){
      // Single-sided art fills the return half of a turn by reflection.
      ctx.translate(panorama.width,0);
      ctx.scale(-1,1);
      ctx.drawImage(image,0,0);
    }
    view.skyline=panorama;
  };
  image.src=url;
}

function paintSky() {
  const sky=document.createElement("canvas");
  sky.width=skyPeriod;sky.height=280;
  const ctx=sky.getContext("2d");
  const wash=ctx.createLinearGradient(0,0,0,280);
  wash.addColorStop(0,"#738da5");wash.addColorStop(.47,"#a5ada9");wash.addColorStop(1,"#cebba1");
  ctx.fillStyle=wash;ctx.fillRect(0,0,sky.width,sky.height);
  ctx.fillStyle="#ffe3aa";ctx.beginPath();ctx.arc(565,158,43,0,Math.PI*2);ctx.fill();
  for(let i=0;i<5;i++){ctx.fillStyle="#efad93";ctx.fillRect(520,168+i*6,88,1+i*.3)}
  polygon(ctx,"#a8a397",[[0,209],[61,185],[99,201],[162,174],[217,203],[291,178],[372,209],[448,184],[526,203],[580,181],[651,198],[727,167],[800,195],[881,173],[950,209],[950,280],[0,280]]);
  polygon(ctx,"#848a7a",[[0,237],[86,211],[137,229],[217,197],[272,219],[324,194],[430,230],[483,209],[553,227],[622,200],[699,223],[769,192],[864,220],[950,237],[950,280],[0,280]]);
  for(let i=0;i<45;i++){
    const x=(i*83)%950,y=218-Math.abs(Math.sin(i*41))*21;
    ctx.fillStyle="#7d8073";ctx.fillRect(x,y,6+(i%4)*3,62);
  }
  return sky;
}

export class ArenaView {
  constructor(canvas) {
    this.canvas=canvas;
    this.ctx=canvas.getContext("2d",{alpha:false});
    this.sky=paintSky();
    this.environmentDetail=1;
    this.smoothSmallScreens=false;
    this.reducedMotion=globalThis.matchMedia?.("(prefers-reduced-motion: reduce)");
    this.world=null;
    this.exploreMagnified=false;
    this.pulseAt=-Infinity;
    this.heldDevice=new HeldDeviceView();
    this.catalogEffects=new CatalogEffectView();
    this.chorusPulse=new ChorusPulseView();
    this.zoneRenderer=new ZoneRenderer();
    this.longEmitterFeedback=new LongEmitterFeedback((player,now)=>longEmitterTip(player,now,this.floorAt?.heightAt));
    this.movement=new MovementView((player,distance,reset)=>{
      const {id,spawnSequence,x,z,y=0,grounded=true,landingSequence,wallContactSequence}=player;
      const detail={playerId:id,spawnSequence,world:this.world,x,z,y,grounded,landingSequence,wallContactSequence,distance,reset,
        surface:this.floorAt?.(x,z)??null,contact:contactAt(this.layout,x,z,y)};
      this.canvas.dispatchEvent(new CustomEvent("prism:movement",{detail,bubbles:true}));
    });
  }
  releaseTray(){
    if(!this.inspectTray)return;
    this.inspectTray=false;
    this.tray=null;
    this.trayMeshes=null;
    if(this.depot)this.depot.tray=null;
    this.software=null;
    this.ready=null;
  }
  setArena(arena,inspection=false) {
    const world=arena.world ?? "depot";
    const art=worldArt[world];
    if(!art)throw Error("Unknown arena world: "+world);
    const inspectTray=inspection && world==="seoul";
    const sameLayout=this.world===world && this.layout?.mapRevision===arena.mapRevision;
    if(sameLayout && this.ready && this.inspectTray===inspectTray)return this.ready;
    this.releaseTray();
    if(!inspectTray || !sameLayout)this.trayLighting=null;
    this.inspectTray=inspectTray;
    this.layout=arena;
    this.movement.reset();
    this.world=world;
    this.deviceEffects=null;
    this.catalogEffects.reset();
    this.chorusPulse.reset();
    this.teamPings=null;
    this.art=art;
    this.scene=null;
    this.floorAt=null;
    this.software=null;
    this.skyline=null;
    if(art.skyline)loadSkyline(this,arena,art.skyline);
    this.ready=art.load().then(scene=>scene.prepareBackground?.() ?? scene).then(scene=>{
      if(this.layout!==arena)return;
      if(!art.skyline && scene.skylineUrl)loadSkyline(this,arena,scene.skylineUrl,scene.skyline360===true);
      // Sample paving before equipment and debris can mask the original ground.
      this.floorAt=floorMaterialLookup(scene,arena.walkSurfaces);
      scene=dressSector(scene,arena,this.floorAt.heightAt);
      if(this.inspectTray && scene.joinedTrayScene){
        // Keep light decisions only for a repeat visit to this exact scene.
        if(this.trayLighting?.scene!==scene)this.trayLighting={scene};
        this.tray=trayInspection(scene,world,this.trayLighting);
      }
      this.scene=scene;
      this.lightAt=createSceneLightLookup(scene);
      try{
        if(this.depot){
          this.depot.tray=this.tray;
          this.depot.setScene(scene,world,Boolean(this.tray && this.trayLighting.bits));
        }else this.depot=new DepotRenderer(scene,world,this.tray);
      }catch(error){this.depot=null;console.warn("Using software world renderer.",error);}
    }).catch(error=>{
      if(this.layout===arena){
        this.releaseTray();
        this.trayLighting=null;
        this.ready=null;
      }
      throw error;
    });
    return this.ready;
  }
  pulse(now){this.pulseAt=now}
  render(player,players,yaw,now,active,echoMarks,deviceEffects,teamPings,zone) {
    if(!this.layout)return;
    const feetY=this.layout.walkSurfaces?.length ? player.y : -Infinity;
    const camera=this.movement.sample(player,now,active,this.layout.blocks,feetY);
    const canvas=this.canvas,ctx=this.ctx;
    // Bound the software projection cost on high-density monitors.
    const width=Math.min(1440,Math.max(1,Math.round(canvas.clientWidth)));
    const height=Math.max(1,Math.round(width*canvas.clientHeight/Math.max(1,canvas.clientWidth)));
    if(canvas.width!==width||canvas.height!==height){canvas.width=width;canvas.height=height}
    const scoped=active && this.scoped && player.activeSlot===scopeSlot;
    const horizon=height/2, baseFocal=Math.min(width*.77,height*1.25)*(scoped ? 3 : 1);
    const eye=eyeHeight(camera)-(!active && !this.exploreMagnified ? player.exploreEyeDrop??0 : 0);
    const longMotion=this.heldDevice.observe(active && this.scene ? player : null,now);
    if(longMotion){
      // A crop anchored at the top keeps the canvas covered as the world dips.
      const zoom=1+.016*longMotion;
      ctx.save();ctx.translate(width*(1-zoom)/2,0);ctx.scale(zoom,zoom);
    }

    const magnified=!active && this.exploreMagnified;
    // Background painters use their original frame coordinates, centred on the same optical axis as geometry.
    if(magnified){
      ctx.save();
      ctx.translate(-width/2,-horizon);
      ctx.scale(2,2);
    }
    const tileWidth=this.skyline?Math.round(Math.PI*2*baseFocal):Math.round(width*1.25);
    const scroll=this.skyline?(yaw/(2*Math.PI)+.25)*tileWidth-width/2:yaw/(2*Math.PI)*tileWidth*4;
    const offset=((scroll%tileWidth)+tileWidth)%tileWidth;
    for(let x=-offset;x<width;x+=tileWidth)ctx.drawImage(this.skyline||this.sky,x,0,tileWidth+1,horizon+1);
    const ground=ctx.createLinearGradient(0,horizon,0,height);
    ground.addColorStop(0,this.art.ground[0]);ground.addColorStop(.36,this.art.ground[1]);ground.addColorStop(1,this.art.ground[2]);
    ctx.fillStyle=ground;ctx.fillRect(0,horizon,width,height-horizon);
    this.scene?.drawBackground?.(ctx,width,horizon,baseFocal,yaw);
    gradeSky(ctx,width,horizon,this.scene?.atmosphere,yaw,baseFocal);
    if(magnified)ctx.restore();
    if(!this.scene)return;
    const focal=magnified?2*baseFocal:baseFocal;
    let visiblePlayers=active?this.movement.peers(players,player.id,now):players;
    if(active&&echoMarks?.length)visiblePlayers=visiblePlayers.map(peer=>echoAppearance(peer,echoMarks));
    if(this.deviceEffects!==deviceEffects){
      this.deviceEffects=deviceEffects;
      this.effectsObservedAt=now;
      if(active){
        this.catalogEffects.observe(deviceEffects??[],players,now);
        this.chorusPulse.observe(players,now);
      }
    }
    if(!active){
      this.catalogEffects.reset();
      this.chorusPulse.reset();
    }
    if(this.teamPings!==teamPings){
      this.teamPings=teamPings;
      this.pingsObservedAt=now;
    }
    const age=Math.max(0,now-(this.effectsObservedAt??now));
    const actorView=peer=>peer.activeSlot===13 ? this.chorusPulse.actor(peer,now) :
      this.catalogEffects.actor(expansionActorView(peer,deviceEffects,age),deviceEffects??[],age,now);
    if(active)visiblePlayers=visiblePlayers.map(actorView);
    const effects=active && (deviceEffects?.length || teamPings?.length)
      ? worldEffectFaces(deviceEffects,age,player,visiblePlayers,yaw,this.floorAt.heightAt,teamPings,
          now-(this.pingsObservedAt??now),{playerId:player.id,player,camera,yaw,eye,focal,width,height})
      : null;
    const zoneFaces=this.zoneRenderer.facesFor(zone,this.floorAt.heightAt);
    const sceneFaces=this.scene.viewFaces?.(camera,eye,{now,yaw,player,players:visiblePlayers,active,canvas});
    if(active && this.scene.radioInHandFor){
      visiblePlayers=visiblePlayers.map(peer=>this.scene.radioInHandFor(canvas,peer.id)
        ? {...peer,radioInHand:true,radioWrist:this.scene.radioWristFor?.(canvas,peer.id) ?? null}
        : peer);
    }
    const hideHeldDevice=active && this.scene.hideFirstPersonDevice?.(canvas)===true;
    let faces=sceneFaces?.length ? sceneFaces.concat(zoneFaces) : zoneFaces;
    if(effects?.faces?.length)faces=faces.concat(effects.faces);
    if(active && visiblePlayers.some(peer=>peer.catalogUsePulse>0)){
      faces=faces.concat(catalogReleaseFaces(visiblePlayers,now,this.floorAt.heightAt));
    }
    const held=active ? actorView(echoAppearance(player,echoMarks)) : null;
    const exposure=held && hasHeldEmitterArt(held.activeSlot) ? this.lightAt(camera.x,camera.z,eye) : 1;
    const longFrame=!hideHeldDevice && !scoped && isFirearm(held?.activeSlot) ? this.heldDevice.frame(ctx,held,now,exposure,longMotion) : undefined;
    const carrierOrigin=this.heldDevice.takeCarrierOrigin(ctx,longFrame,camera,yaw,eye,focal);
    const longTrace=this.longEmitterFeedback.faces(now,carrierOrigin,{camera,yaw,eye,focal,width,height});
    if(longTrace.length)faces=faces.concat(longTrace);
    if(this.scene.frontline && !scoped && !magnified && this.environmentDetail===1 && !this.reducedMotion?.matches){
      const signal=machineSignal(this.scene,camera,yaw,now);
      if(signal.length)faces=faces.concat(signal);
    }
    const heightAt = this.floorAt.heightAt;
    if(this.depot){
      this.depot.environmentDetail=this.environmentDetail;
      this.depot.smoothSmallScreens=this.smoothSmallScreens;
    }
    if(!this.depot?.draw(ctx,camera,visiblePlayers,yaw,now,focal,eye,faces,heightAt)){
      if(!this.software){
        this.software=this.tray
          ? new SoftwareWorld(this.tray(this.scene), this.trayMeshes??=new WeakMap())
          : new SoftwareWorld(worldTriangles(this.scene,this.world));
      }
      this.software.draw(ctx,camera,visiblePlayers,yaw,now,focal,eye,faces,heightAt);
    }
    if(this.scene.frontline){
      this.sheltered=this.scene.shelterAt(camera.x,camera.z,eye);
      if(!scoped && !magnified && !this.reducedMotion?.matches && this.environmentDetail){
        const draw=()=>airborne(ctx,width,height,this.scene.atmosphere,yaw,now,this.environmentDetail);
        if(this.scene.drawRain && this.scene.atmosphere.weather==="rain")
          this.scene.drawRain(ctx,camera,eye,yaw,focal,this.sheltered,visiblePlayers,draw);
        else if(!this.sheltered)draw();
      }
      this.environmentAudio?.update(this,player,yaw,active);
    }
    if(active && effects?.beacons.length)labelBeacons(ctx,effects.beacons,camera,yaw,eye,focal);
    if(longMotion)ctx.restore();
    if(active){
      if(effects?.beacons.length){
        if(!this.beaconIcon){
          this.beaconIcon=new Image();
          this.beaconIcon.src=new URL("./assets/loadout/ui/team-beacon.svg",import.meta.url).href;
        }
        drawBeaconMap(ctx,this.layout,player,effects.beacons,this.beaconIcon);
      }
      if(scoped){
        drawScope(ctx,width,height);
      }else if(!hideHeldDevice){
        const echoPrism=held.activeSlot===9 && (held.weaponId??held.deviceKey)==="echo-prism";
        if(echoPrism||deviceForSlot(held.activeSlot)){
          this.heldDevice.draw(ctx,held,now,exposure,longMotion,longFrame);
        }
        else this.drawEmitter(width,height,player.team,now);
      }
      // A scope replaces the weapon sprite, but both views need the same confirmation.
      this.longEmitterFeedback.drawHit(ctx,now,player);
      if(held.echoTarget)drawEchoTarget(ctx,width,height);
      if(effects?.localLunarMs>0)drawLunarTarget(ctx,width,height,effects.localLunarMs);
      if(effects?.localShieldMs>0 || effects?.localGleamMs>0)drawLocalEffects(ctx,width,height,effects);
    }
  }
  drawEmitter(width,height,team,now) {
    const ctx=this.ctx,tint=teams[team]||teams.cyan;
    const age=now-this.pulseAt;
    const unit=Math.min(width/1150,height/640),x=width*.74,y=height;
    ctx.save();ctx.translate(x,y);ctx.scale(unit,unit);
    const kick=age<240?Math.sin((age/240)*Math.PI)*12:0;
    ctx.translate(0,kick);
    polygon(ctx,"#333345",[[-66,0],[-105,-48],[-77,-95],[-32,-115],[35,-78],[91,0]]);
    polygon(ctx,"#55546b",[[-105,-48],[-77,-95],[-32,-115],[-48,-79]]);
    polygon(ctx,tint[3],[[-77,-95],[-68,-104],[-22,-122],[-32,-115]]);
    polygon(ctx,tint[0],[[-93,-113],[-124,-150],[-85,-142]]);
    polygon(ctx,tint[1],[[-124,-150],[-85,-142],[-54,-113],[-78,-104]]);
    polygon(ctx,tint[4],[[-93,-113],[-78,-104],[-54,-113],[-68,-94]]);
    ctx.restore();
    if(age>=0&&age<190){
      ctx.save();ctx.globalAlpha=1-age/190;
      polygon(ctx,tint[1],[[x-112*unit,y-143*unit],[width/2-2,height/2],[width/2+2,height/2],[x-87*unit,y-145*unit]]);
      ctx.strokeStyle="#fff9e7";ctx.lineWidth=2;ctx.beginPath();ctx.arc(width/2,height/2,4+age*.13,0,Math.PI*2);ctx.stroke();ctx.restore();
    }
  }
}
