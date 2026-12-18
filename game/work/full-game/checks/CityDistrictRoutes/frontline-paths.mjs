// Compare the same authored walks on two publications. Pass their wwwroot folders.
// After the report path, --folio includes the library and harbor even on an
// unchanged layout. --all also checks authored paths on art-only releases.
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import {pathToFileURL} from "node:url";

const [prior, current, report, suite] = process.argv.slice(2);
assert.ok(!suite || ["--folio","--all"].includes(suite), "Optional route suite: --folio or --all");
const read = name => JSON.parse(fs.readFileSync(name, "utf8"));
const archive = new URL("../../../../verification/arda-worlds/", import.meta.url);
const guides = {
  "rain-gardens": ["rain-gardens-seed-walk.js", "seedWalk"],
  "kiln-arcade": ["kiln-glaze-walk.js", "glazeWalk"],
  "cloudbell-conservatory": ["cloudbell-overflow-walk.js", "overflowWalk"],
  "marrakesh": ["marrakesh-dyers-walk.js", "dyersWalk"],
  "harbor": ["harbor-quay-walk.js", "quayWalk"]
};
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
  for (const [i, {x,z,radius = .095}] of stops.slice(1).entries()) {
    let ticks = 0;
    const label = [key, name, reverse ? "return" : "out", i+1].join(" ");
    while (Math.hypot(x-start.x, z-start.z) > radius) {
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

function addPlace(routes, map, name, fixture) {
  const returnWalk = [...fixture.walk].reverse();
  for (const team of ["cyan", "amber"]) {
    const start = map.spawns[team][0];
    routes.push([name + " " + team + " forward", [start, ...fixture[team], ...fixture.walk]]);
    if (fixture.reverseApproaches) routes.push([name + " " + team + " reverse",
      [start, ...fixture.reverseApproaches[team], ...returnWalk]]);
  }
}

function addPlaces(routes, key, map) {
  const places = read(new URL("./place-routes.json", import.meta.url));
  for (const [place, fixture] of Object.entries(places)) {
    if ((fixture.city ?? place) === key) addPlace(routes, map, place, fixture);
  }
}

for (const [key, front] of Object.entries(builds[1].sectors)) {
  const old = builds[0].sectors[key];
  const folio = suite === "--folio" && (key === "cinder-library" || key === "harbor");
  if (suite !== "--all" && !folio && JSON.stringify([old.cover, old.walkSurfaces]) === JSON.stringify([front.cover, front.walkSurfaces])) continue;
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
      addPlace(routes, map, site, fixture);
    }
  }
  if (guides[key]) {
    const [file, name] = guides[key];
    const guide = (await import(pathToFileURL(path.resolve(prior, file))))[name];
    // city-walk-guide accepts a turn within .55 m and each stop within its authored radius.
    const guideStops = guide.stops.flatMap(stop => [
      ...(stop.via ?? []).map(p => ({...p, arrivalRadius:.55})), {...stop, arrivalRadius:stop.radius}
    ]);
    routes.push([guide.label, [guide.start, ...guideStops]]);
    addPlaces(routes, key, map);
    if (key === "rain-gardens") {
      const {gateRoutes} = read(new URL("rain-gardens-seed-exchange/seed-walk-study.json", archive));
      const throughGarden = [guide.start, ...guideStops, ...gateRoutes.north.northboundAfterFinalStopXZ];
      for (const [gate, walk] of [["west", throughGarden], ["north", [...throughGarden].reverse()]]) {
        for (const [team, approach] of Object.entries(gateRoutes[gate].fromTeamSpawn)) {
          routes.push(["seed walk " + gate + " gate " + team, [map.spawns[team][0], ...approach, ...walk]]);
        }
      }
    }
    if (key === "cloudbell-conservatory" || key === "kiln-arcade") {
      const study = key === "kiln-arcade" ? "kiln-mosaic-setters-workshop" : "cloudbell-fern-nursery";
      routes.push(...Object.entries(read(new URL(study + "/route-study.json", archive)).continuations));
    }
    if (key === "marrakesh") {
      const district = read(path.join(prior, "assets/worlds/marrakesh/district-layout.json"));
      for (const [name, walk] of Object.entries(district.routes)) {
        routes.push([name, walk.map(([,x,,z]) => ({x,z}))]);
      }
      const house = read(new URL("./residential-routes.json", import.meta.url)).marrakesh;
      routes.push(["dyers family home", [map.spawns.cyan[0], ...house.approach, ...house.throughHouse]]);
    }
  }
  if (key === "cinder-library") addPlaces(routes, key, map);
  if (key === "harbor") {
    const landing = read(new URL("harbor-pilot-landing/route-study.json", archive));
    routes.push(...Object.entries(landing.continuations));
  }
  const seen = new Set();
  for (const [name, route] of routes) {
    if (!route) continue;
    const points = route.map(p => Array.isArray(p) ? {x:p[0], z:p[1]} :
      {x:p.x, z:p.z, radius:p.arrivalRadius});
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
