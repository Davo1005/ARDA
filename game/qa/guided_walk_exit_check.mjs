import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {pathToFileURL} from "node:url";

import {connectCityWalk} from "../work/full-game/PrismYard.Server/wwwroot/city-walk-guide.js";
import {SoloCamera} from "../work/full-game/PrismYard.Server/wwwroot/solo-camera.js";

class WalkControl {
  hidden = true;
  textContent = "";
  style = {};
  attributes = new Map();

  addEventListener() {}
  setAttribute(name, value) { this.attributes.set(name, value); }
  getAttribute(name) { return this.attributes.get(name) ?? null; }
}

function followArrow(layout, checkpoint, headingDegrees, walk) {
  globalThis.sessionStorage = {
    getItem() { return String(checkpoint); },
    setItem() {}
  };
  const controls = {};
  for (const name of ["button", "panel", "stop", "clue", "bearing", "arrow", "distance", "restart"]) {
    controls[name] = new WalkControl();
  }
  let camera;
  const guide = connectCityWalk({...controls, cameraPose: () => camera, onOpen() {}, focusView() {}});
  guide.ready(layout, {}, pose => { camera = new SoloCamera(layout, pose); });
  assert.ok(guide.startFromJournal());
  camera.yaw = headingDegrees * Math.PI / 180;
  guide.update(camera, false);

  // Follow the visible arrow with the same four movement keys as the browser test.
  for (let command = 0; command < walk.commandLimit; command++) {
    if (controls.stop.textContent === walk.completion) return;
    const [, angle] = /^rotate\((-?\d+)deg\)$/.exec(controls.arrow.style.transform);
    const radians = Number(angle) * Math.PI / 180;
    const forward = Math.cos(radians);
    const right = Math.sin(radians);
    const keys = [];
    if (Math.abs(forward) > 0.41) keys.push(forward > 0 ? "KeyW" : "KeyS");
    if (Math.abs(right) > 0.41) keys.push(right > 0 ? "KeyD" : "KeyA");

    for (const key of keys) camera.setKey(key, true);
    const frames = parseInt(controls.distance.textContent, 10) >= 2 ? 8 : 4;
    for (let frame = 0; frame < frames; frame++) {
      const {x, z} = camera;
      const pose = camera.step(1 / 60);
      guide.update(pose, pose.x !== x || pose.z !== z);
    }
    for (const key of keys) camera.setKey(key, false);
  }
  assert.fail(`${layout.world} checkpoint ${checkpoint}, heading ${headingDegrees}° stopped at (${camera.x}, ${camera.z}): ${controls.clue.textContent}`);
}

// Each pair of saved stops approaches a tight turn from different starting points.
const walks = [
  {world: "opal-viaduct", completion: "Detour walk complete", checkpoints: [0, 1, 2, 3], degreeStep: 1, commandLimit: 180},
  {world: "cinder-library", completion: "Key walk complete", checkpoints: [0, 1, 2, 3], degreeStep: 1, commandLimit: 180},
  {world: "salt-archive", completion: "Register walk complete", checkpoints: [0, 1, 2, 3, 4], degreeStep: 1, commandLimit: 240},
  {world: "tideglass-works", completion: "Gauge walk complete", checkpoints: [0, 1, 2, 3], degreeStep: 2, commandLimit: 260},
  {world: "rain-gardens", completion: "Seed walk complete", checkpoints: [0, 1, 2, 3], degreeStep: 2, commandLimit: 200},
  {world: "kiln-arcade", completion: "Glaze walk complete", checkpoints: [0, 1, 2], degreeStep: 2, commandLimit: 160},
  {world: "cloudbell-conservatory", completion: "Overflow walk complete", checkpoints: [0, 1, 2], degreeStep: 2, commandLimit: 200},
  {world: "harbor", completion: "Quay walk complete", checkpoints: [0, 1, 2], degreeStep: 2, commandLimit: 180},
  {world: "reedline-conservatory", completion: "Weaver walk complete", checkpoints: [0, 1, 2], degreeStep: 2, commandLimit: 240},
  {world: "kestrel-cableway", completion: "Carrier walk complete", checkpoints: [0, 1, 2], degreeStep: 2, commandLimit: 160},
  {world: "saffron-tideworks", completion: "Salt walk complete", checkpoints: [2, 3], degreeStep: 3, commandLimit: 175},
  {world: "lisbon", completion: "Bakery walk complete", checkpoints: [1, 2], degreeStep: 1, commandLimit: 570}
];

export function checkWalkExits(world) {
  for (const walk of walks) {
    if (world && walk.world !== world) continue;
    const mapUrl = new URL(`../work/full-game/PrismYard.Server/wwwroot/assets/maps/${walk.world}.json`, import.meta.url);
    const layout = JSON.parse(readFileSync(mapUrl, "utf8"));
    layout.world = layout.key;
    // Explore also loads the field equipment and both slopes beside the archive.
    if (walk.world === "salt-archive") {
      const lines = new URL("../work/full-game/PrismYard.Server/wwwroot/assets/frontlines.json", import.meta.url);
      const sector = JSON.parse(readFileSync(lines, "utf8"))[walk.world];
      layout.blocks.push(...sector.cover);
      layout.walkSurfaces = [...(layout.walkSurfaces ?? []), ...sector.walkSurfaces];
    }
    for (const checkpoint of walk.checkpoints) {
      for (let degrees = -180; degrees < 180; degrees += walk.degreeStep) {
        followArrow(layout, checkpoint, degrees, walk);
      }
    }
    const cases = 360 / walk.degreeStep * walk.checkpoints.length;
    console.log(`Passed ${cases} checkpoint and heading pairs in ${walk.world}.`);
  }
}

if (process.argv[1] && pathToFileURL(process.argv[1]).href === import.meta.url) checkWalkExits();
