// Compare the same authored walks on two publications. Pass their wwwroot folders.
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import {pathToFileURL} from "node:url";

const [prior, current, report] = process.argv.slice(2);
const read = name => JSON.parse(fs.readFileSync(name, "utf8"));
const archive = new URL("../../../../verification/arda-worlds/", import.meta.url);
async function build(folder) {
  const {SoloCamera} = await import(pathToFileURL(path.resolve(folder, "solo-camera.js")));
  const sectors = read(path.join(folder, "assets/frontlines.json"));
  return {folder, SoloCamera, sectors};
}
const builds = await Promise.all([prior, current].map(build));
const rows = [];

function layout({folder, sectors}, key) {
  const map = read(path.join(folder, "assets/maps", key + ".json"));
  const front = sectors[key];
  return {...map, blocks:[...map.blocks, ...front.cover],
    walkSurfaces:[...(map.walkSurfaces ?? []), ...front.walkSurfaces]};
}

function trial(key, name, maps, points, reverse) {
  const stops = reverse ? [...points].reverse() : points;
  const cameras = builds.map(({SoloCamera}, i) => new SoloCamera(maps[i], {...stops[0], yaw:0}));
  for (const c of cameras) c.setKey("KeyW", true);
  const [start] = cameras;
  let matchingFrames = 0;
  for (const [i, {x,z}] of stops.slice(1).entries()) {
    let ticks = 0;
    const label = [key, name, reverse ? "return" : "out", i+1].join(" ");
    while (Math.hypot(x-start.x, z-start.z) > .095) {
      assert.ok(++ticks <= 1500, label + " stalled near " + JSON.stringify([start.x,start.z]));
      const poses = cameras.map(c => {
        c.turn(Math.atan2(x-c.x, z-c.z) - c.yaw);
        return c.step(1/60);
      });
      assert.deepEqual(poses[1], poses[0], label);
      matchingFrames++;
    }
  }
  rows.push({key, name, reverse, stops:stops.length, matchingFrames});
}

for (const [key, front] of Object.entries(builds[1].sectors)) {
  const old = builds[0].sectors[key];
  if (JSON.stringify([old.cover, old.walkSurfaces]) === JSON.stringify([front.cover, front.walkSurfaces])) continue;
  // The depot is assembled in code and has no JSON walk definitions.
  if (key === "depot" && !fs.existsSync(path.join(prior, "assets/maps/depot.json"))) continue;
  const maps = builds.map(b => layout(b, key));
  const map = maps[0];
  const routes = Object.entries({main:map.route, ...map.routes});
  for (const [i, p] of (map.exteriorRoutes ?? []).entries()) routes.push(["side-" + (i+1), p]);
  if (key === "rio-de-janeiro") {
    const study = read(new URL("rio-instrument-makers-bench/route-study.json", archive));
    routes.push(["radio district", map.district.route], ...map.district.routes.map(r => [r.id, r.points]),
      ...Object.entries(study.continuations));
  }
  if (key === "tokyo") {
    const district = map.district;
    routes.push(["market walk", district.walk], ...district.routes.map(r => [r.id, r.points]),
      ...district.streets.map(street => [street.name, street.path]));
  }
  if (key === "saffron-tideworks") {
    const shed = read(new URL("saffron-salt-grading-shed/route-study.json", archive));
    const bridge = read(new URL("saffron-salt-pan-bridge/collision-prototype.json", archive));
    const {saltWalk} = await import(pathToFileURL(path.resolve(prior, "saffron-salt-walk.js")));
    routes.push(["salt guide", [saltWalk.start, ...saltWalk.stops.flatMap(stop => [...(stop.via ?? []), stop])]],
      ...Object.entries(shed.continuations));
    for (const [site, fixture] of [["shed", shed.routeFixture], ["bridge", bridge.routeFixture]]) {
      const returnWalk = [...fixture.walk].reverse();
      for (const team of ["cyan", "amber"]) {
        const start = map.spawns[team][0];
        routes.push([site + " " + team + " forward", [start, ...fixture[team], ...fixture.walk]],
          [site + " " + team + " reverse", [start, ...fixture.reverseApproaches[team], ...returnWalk]]);
      }
    }
  }
  const seen = new Set();
  for (const [name, route] of routes) {
    if (!route) continue;
    const points = route.map(p => Array.isArray(p) ? {x:p[0], z:p[1]} : {x:p.x, z:p.z});
    assert.ok(points.length > 1 && points.every(p => Number.isFinite(p.x) && Number.isFinite(p.z)), key + " " + name);
    const id = JSON.stringify(points);
    if (seen.has(id)) continue;
    seen.add(id);
    for (const reverse of [false,true]) trial(key, name, maps, points, reverse);
  }
}
assert.ok(rows.length, "No changes found on maps with authored routes");
if (report) fs.writeFileSync(report, JSON.stringify(rows, null, 2) + "\n");
console.log(rows.length, "unique directed walks,", rows.reduce((n,r)=>n+r.matchingFrames,0), "matching frames");
