// Check progress across publications using the guide's own serialization and readback.
import assert from 'node:assert/strict';
import {readFileSync, writeFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';

const [prior, next, output] = process.argv.slice(2);
const load = build => import(pathToFileURL(resolve(build, 'wwwroot/city-walk-guide.js')).href);
const old = await load(prior);
const current = await load(next);
assert.deepEqual(current.walkDestinations, old.walkDestinations);
assert.equal(old.walkDestinations.length, 22);

class Control {
  hidden = true;
  style = {};
  attributes = new Map();
  addEventListener() {}
  setAttribute(name, value) { this.attributes.set(name, value); }
  getAttribute(name) { return this.attributes.get(name); }
}

function visit(build, module, world, storage) {
  globalThis.sessionStorage = {
    getItem: key => storage.get(key) ?? null,
    setItem: (key, value) => storage.set(key, String(value))
  };
  const layout = JSON.parse(readFileSync(resolve(build, 'wwwroot/assets/maps', world + '.json'), 'utf8'));
  layout.world = world;
  let pose;
  const controls = Object.fromEntries(
    ['button','panel','stop','clue','bearing','arrow','distance','restart'].map(k => [k, new Control()]));
  const guide = module.connectCityWalk({...controls, cameraPose: () => pose, onOpen() {}, focusView() {}});
  guide.ready(layout, {}, p => { pose = p; });
  const state = guide.describe(world);
  assert.ok(state.loaded);
  return {guide, state, controls, camera: () => pose};
}

const checkpoints = {};
const keys = new Set();
for (const {world} of old.walkDestinations) {
  const storage = new Map();
  const {guide, state, camera: start} = visit(prior, old, world, storage);
  const writer = globalThis.sessionStorage;
  assert.equal(state.verb, 'Start');
  assert.ok(guide.startFromJournal());
  const {stops} = state;
  const states = [];
  for (let n = 0; n <= stops.length; n++) {
    if (n) {
      const stop = stops[n - 1];
      guide.update({x:stop.x, y:stop.floor, z:stop.z, yaw:0}, true);
    }
    assert.equal(storage.size, 1);
    const [[key, value]] = storage;
    assert.equal(value, String(n));
    keys.add(key);
    const resume = visit(next, current, world, new Map(storage));
    assert.equal(resume.state.reached, n);
    assert.equal(resume.state.verb, n === stops.length ? 'Repeat' : 'Resume');
    assert.ok(resume.guide.startFromJournal());
    const target = n % stops.length;
    const camera = resume.camera();
    if (target > 0) {
      assert.equal(camera.x, stops[target - 1].x);
      assert.equal(camera.z, stops[target - 1].z);
    } else {
      assert.deepEqual(camera, start());
    }
    assert.equal(resume.controls.stop.textContent, 'Stop ' + (target + 1) + ' of ' + stops.length + ' · ' + stops[target].name);
    states.push({reached:n, verb:resume.state.verb, camera, next:stops[target].name});
    // Restore the writer's session after probing a disposable copy.
    globalThis.sessionStorage = writer;
  }
  checkpoints[world] = {key:storage.keys().next().value, states};
}
assert.equal(keys.size, 22);
const total = Object.values(checkpoints).reduce((n, r) => n + r.states.length, 0);
assert.equal(total, 98);
writeFileSync(output, JSON.stringify({total, checkpoints}));
console.log('Passed', total, 'saved walk states across', keys.size, 'storage keys.');
