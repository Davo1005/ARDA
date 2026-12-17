import assert from "node:assert/strict";
import {readFileSync} from "node:fs";

import {connectCityWalk} from "../work/full-game/PrismYard.Server/wwwroot/city-walk-guide.js";
import {SoloCamera} from "../work/full-game/PrismYard.Server/wwwroot/solo-camera.js";

const mapUrl = new URL("../work/full-game/PrismYard.Server/wwwroot/assets/maps/saffron-tideworks.json", import.meta.url);
const layout = JSON.parse(readFileSync(mapUrl, "utf8"));
layout.world = layout.key;

class WalkControl {
  hidden = true;
  textContent = "";
  style = {};
  attributes = new Map();

  addEventListener() {}
  setAttribute(name, value) { this.attributes.set(name, value); }
  getAttribute(name) { return this.attributes.get(name) ?? null; }
}

function followArrow(checkpoint, headingDegrees) {
  globalThis.sessionStorage = {
    getItem() { return String(checkpoint); },
    setItem() {}
  };
  const controls = {};
  for (const name of ["button", "panel", "stop", "clue", "bearing", "arrow", "distance", "restart"]) {
    controls[name] = new WalkControl();
  }
  const guide = connectCityWalk({...controls, onOpen() {}, focusView() {}});
  let camera;
  guide.ready(layout, {}, pose => { camera = new SoloCamera(layout, pose); });
  assert.ok(guide.startFromJournal());
  camera.yaw = headingDegrees * Math.PI / 180;
  guide.update(camera, false);

  // Follow the visible arrow with the same four movement keys as the browser test.
  for (let command = 0; command < 175; command++) {
    if (controls.stop.textContent === "Salt walk complete") return;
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
  assert.fail(`Checkpoint ${checkpoint}, heading ${headingDegrees}° stopped at (${camera.x}, ${camera.z}): ${controls.clue.textContent}`);
}

// Both the screen and the tray checkpoints send the player through the east jamb.
for (const checkpoint of [2, 3]) {
  for (let degrees = -180; degrees < 180; degrees += 3) followArrow(checkpoint, degrees);
}
console.log("Passed all 240 checkpoint and heading pairs through the HALL exit.");
