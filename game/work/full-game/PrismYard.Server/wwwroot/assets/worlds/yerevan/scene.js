import {addResidentialStructure} from "./residential-structure.js";
import {furnishStudioRooms} from "./studio-rooms.js";
import {materialWindowScene as platform} from "./art.js";
import {stationTicketFaces, knockUrl} from "./opening.js";
import {radioFrame} from "./radio.js";
import {passengerFaces} from "./passenger.js";
import {applyStationMaterials, stationGlassFaces} from "./station-materials.js";
import {applyPlatformLight, platformGlassFaces} from "./platform-light.js";
import {applyArcadeFinish, arcadeGlassFaces} from "./arcade-finish.js";
import {loadStationPanorama} from "./station-panorama.js";
import {applyDistrict} from "./district.js";
import {finishExchange} from "./exchange-architecture.js";
import districtLayout from "./district-layout.json" with {type:"json"};
export {windUrl as ambientUrl} from "./opening.js";

const views = new WeakMap();

function stationView(camera, eye, context = {}) {
  const now = (context.now ?? performance.now()) / 1000;
  const owner = context.canvas ?? platform;
  const identity = context.player ?? camera;
  const entry = [identity.id, identity.spawnSequence].join("/");
  let visit = views.get(owner);
  if (!visit || visit.entry !== entry || now < visit.last) {
    visit = {entry, since:now, last:now, windowAt:null, actors:new Map(), wrists:new Map()};
    views.set(owner, visit);
  }
  visit.last = now;
  const local = {...camera, id:identity.id, spawnSequence:identity.spawnSequence, yaw:context.yaw ?? camera.yaw ?? 0};
  const players = [local, ...(context.players ?? []).filter(p => p.id !== local.id)];
  const seen = new Set();
  const radios = [];
  visit.localId = local.id;
  visit.wrists.clear();
  for (const actor of players) {
    const key = [actor.id, actor.spawnSequence].join("/");
    seen.add(key);
    // Start the beat at the measured window viewpoint; B can watch A approach.
    const distance = Math.hypot(actor.x - 6.25, actor.z - 7);
    if (distance <= 3.55 && !visit.actors.has(key)) {
      visit.actors.set(key, now);
      if (visit.windowAt === null) {
        visit.windowAt = now;
        context.canvas?.dispatchEvent?.(new CustomEvent("prism:city-cue", {
          bubbles:true, detail:{world:"yerevan", cue:"three-knocks", url:knockUrl}
        }));
      }
    } else if (distance > 5) {
      visit.actors.delete(key);
    }
    const raisedAt = visit.actors.get(key);
    const elapsed = raisedAt === undefined ? 0 : now - raisedAt;
    const radio = radioFrame(actor, elapsed);
    if (radio.wrist) visit.wrists.set(actor.id, radio.wrist);
    radios.push(...radio.faces);
  }
  for (const key of visit.actors.keys()) if (!seen.has(key)) visit.actors.delete(key);
  const gesture = visit.windowAt === null ? 0 : Math.max(0, now - visit.windowAt - 1.4);
  const wipe = (gesture - .6) / 1.15;
  return stationTicketFaces(now - visit.since).concat(passengerFaces(gesture),
    stationGlassFaces(camera, eye, wipe), platformGlassFaces(camera, eye), arcadeGlassFaces(camera, eye), radios);
}

// This scene owns the decode and fallback choice. Keep the URL out of the
// generic skyline loader, which mirrors the photograph across the second half.
const finishedPlatform = applyArcadeFinish(applyPlatformLight(applyStationMaterials(platform)));
const district = applyDistrict(finishedPlatform, districtLayout);
const {skylineUrl, skylineFallbackMeshIds, ...station} = furnishStudioRooms(addResidentialStructure(finishExchange(district, districtLayout)));
const fallback = {
  ...station,
  viewFaces:stationView,
  radioWristFor:(canvas,actorId) => views.get(canvas)?.wrists.get(actorId) ?? null,
  radioInHandFor:(canvas,actorId) => views.get(canvas)?.wrists.has(actorId) === true,
  hideFirstPersonDevice(canvas) {
    const visit = views.get(canvas);
    return visit?.wrists.has(visit.localId) === true;
  }
};

let panorama;
export const worldScene = {
  ...fallback,
  async prepareBackground() {
    panorama ??= loadStationPanorama(skylineUrl);
    const drawBackground = await panorama;
    if (!drawBackground) {
      panorama = undefined;
      return fallback;
    }
    return {...fallback, drawBackground,
      instances: fallback.instances.filter(item => !skylineFallbackMeshIds.includes(item.mesh))};
  }
};
