import {conductor} from "./conductor.js";
import {pinionFaces,pinionKey,pinionTiles} from "./pinion.js";
import {withWaymarks} from "./waymark.js";
import {withPorterPlates} from "./bell-metal.js";
import {withCallBox,trainReply} from "./bellflower.js";
import {withClockSignal} from "./chime.js";
import {platformBarrier} from "./platform-barriers.js";
import {finishStationMesh} from "./station-meshes.js";
import {withCityStreetDetail} from "../city-street-details.js";
import {addStationWaitingRoom} from "./waiting-room.js";
import {addStationWalkSigns} from "./station-walk-signs.js";
import {addClockmakersRoom} from "./clockmakers-room.js";
import {addPottersLane} from "./potters-lane.js";
import {addResidentialStructure} from "./residential-structure.js";
import {diningRoomShadows, furnishStudioRooms} from "./studio-rooms.js";
import {materialWindowScene as platform} from "./art.js";
import {stationTicketFaces} from "./opening.js";
import {passengerFaces} from "./passenger.js";
import {applyStationMaterials, stationGlassFaces} from "./station-materials.js";
import {applyPlatformLight, platformGlassFaces} from "./platform-light.js";
import {applyArcadeFinish, arcadeGlassFaces} from "./arcade-finish.js";
import {loadStationPanorama} from "./station-panorama.js";
import {applyDistrict} from "./district.js";
import {finishExchange} from "./exchange-architecture.js";
import districtLayout from "./district-layout.json" with {type:"json"};

const views = new WeakMap();

function stationView(camera, eye, context = {}) {
  const now = (context.now ?? performance.now()) / 1000;
  const owner = context.canvas ?? platform;
  const identity = context.player ?? camera;
  const entry = [identity.id, identity.spawnSequence].join("/");
  let visit = views.get(owner);
  if (!visit || visit.entry !== entry || now < visit.last) {
    visit = {entry, since:now, last:now, windowAt:null};
    views.set(owner, visit);
  }
  visit.last = now;
  const scarf = !context.active && context.player?.scarf;
  if (!scarf && visit.windowAt === null && Math.hypot(camera.x - 6.25, camera.z - 7) <= 3.55) visit.windowAt = now;
  const gesture = scarf ? (scarf.still ? 3.1 : Math.max(0,scarf.elapsed/1000-.28))
    : visit.windowAt === null ? 0 : Math.max(0, now - visit.windowAt - 1.4);
  const wipe = (gesture - .6) / 1.15;
  const faces=stationTicketFaces(now - visit.since).concat(passengerFaces(gesture,!!scarf),
    stationGlassFaces(camera, eye, wipe), platformGlassFaces(camera, eye), arcadeGlassFaces(camera, eye),
    Math.abs(camera.x + 30.8) < 18 && Math.abs(camera.z - 54) < 18 ? diningRoomShadows : []);
  if(!context.active && context.player?.pinion)return faces.concat(pinionFaces(context));
  const reply=trainReply(camera,context);
  return reply ? faces.concat(reply) : faces;
}

// This scene owns the decode and fallback choice. Keep the URL out of the
// generic skyline loader, which mirrors the photograph across the second half.
const finishedPlatform = applyArcadeFinish(applyPlatformLight(applyStationMaterials(platform)));
const district = applyDistrict(finishedPlatform, districtLayout);
const {skylineUrl, skylineFallbackMeshIds, ...station} = addPottersLane(furnishStudioRooms(addResidentialStructure(finishExchange(district, districtLayout))));
const furnishedStation=addStationWaitingRoom(addStationWalkSigns(addClockmakersRoom(station)));
const fallback = withWaymarks(withCallBox(withPorterPlates(withClockSignal({
  ...furnishedStation, meshes:furnishedStation.meshes.map(finishStationMesh),
  viewFaces:stationView, platformBarrier, conductor, pinionKey, pinionTiles
}))));

let panorama;
const cityWithoutStreetDetail = {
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

export const worldScene = withCityStreetDetail(cityWithoutStreetDetail, "yerevan");
