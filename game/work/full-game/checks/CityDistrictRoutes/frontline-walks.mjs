import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import {pathToFileURL} from "node:url";

const web = path.resolve(process.argv[2]);
const read = name => JSON.parse(fs.readFileSync(path.join(web, name), "utf8"));
const load = name => import(pathToFileURL(path.join(web, name)));
const {connectCityWalk, walkDestinations} = await load("city-walk-guide.js");
const {SoloCamera} = await load("solo-camera.js");
const sectors = read("assets/frontlines.json");
let stopCount = 0, frameCount = 0;

function control() {
  const attributes = new Map();
  return {
    hidden: true, style: {}, addEventListener() {},
    getAttribute: key => attributes.get(key), setAttribute: (key, value) => attributes.set(key, value)
  };
}

for (const {world} of walkDestinations) {
  const map = read("assets/maps/" + world + ".json");
  const front = sectors[world];
  const layout = {...map, world, blocks: [...map.blocks, ...front.cover],
    walkSurfaces: [...(map.walkSurfaces ?? []), ...front.walkSurfaces]};
  let camera, original, pose;
  const ui = Object.fromEntries(["button","panel","stop","clue","bearing","arrow","distance","restart"].map(key => [key,control()]));
  const guide = connectCityWalk({...ui, cameraPose: () => pose, focusView() {}, onOpen() {}});
  guide.ready(layout, true, start => {
    original = new SoloCamera(map, start);
    camera = new SoloCamera(layout, start);
    original.setKey("KeyW", true);
    camera.setKey("KeyW", true);
    pose = camera.step(0);
  });
  guide.startFromJournal();
  const stops = guide.describe(world).stops;
  assert.ok(camera, world + " has no available walk");
  for (const [index, stop] of stops.entries()) {
    for (const target of [...(stop.via ?? []), stop]) {
      let ticks = 0;
      const radius = target === stop ? stop.radius : .5;
      while (Math.hypot(target.x-pose.x,target.z-pose.z)>radius) {
        const heading = Math.atan2(target.x-pose.x,target.z-pose.z);
        original.turn(heading-original.yaw);
        camera.turn(heading-camera.yaw);
        const baseline = original.step(1/60);
        pose = camera.step(1/60);
        assert.deepEqual(pose, baseline, world + " changed movement at " + stop.name);
        guide.update(pose,true);
        frameCount++;
        assert.ok(++ticks<1500,world + " stalled at " + stop.name + " targeting " + JSON.stringify(target) + " from " + JSON.stringify(pose));
      }
    }
    assert.equal(guide.describe(world).reached,index+1, world+" did not reach "+stop.name);
    stopCount++;
  }
  console.log("PASS " + world + " " + stops.length + " guide stops");
}
console.log(walkDestinations.length+" walks, "+stopCount+" stops, "+frameCount+" matching camera frames");
