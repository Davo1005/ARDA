// Compare only exported scene data from two published Spindle Quay packages.
import assert from "node:assert/strict";
import {readFile, writeFile} from "node:fs/promises";
import {resolve} from "node:path";
import {pathToFileURL} from "node:url";

async function scene(root) {
  const assets = resolve(root, "wwwroot/assets");
  const file = resolve(assets, "worlds/cape-town/environment.js");
  const {capeTownEnvironment} = await import(pathToFileURL(file));
  const {meshes, instances} = capeTownEnvironment;
  const map = JSON.parse(await readFile(resolve(assets, "maps/cape-town.json"), "utf8"));
  const front = JSON.parse(await readFile(resolve(assets, "frontlines.json"), "utf8"));
  return {meshes, instances, map, frontline:front["cape-town"]};
}

const [prior, next, output] = process.argv.slice(2);
assert(prior && next, "Pass baseline and candidate publication directories");
const before = await scene(prior), after = await scene(next);
const fixture = "cape-auction-hall-fittings";
const frame = before.map.doors.find(d => d.id === "street-exit");
const wall = before.map.blocks.find(b => b.id === "market-east-upper");
const face = wall.x + wall.w/2, edge = frame.z + frame.width/2;
assert.equal(face, 7.25);
assert.equal(edge, 5);

const source = before.meshes.find(m => m.id === fixture);
const updated = after.meshes.find(m => m.id === fixture);
const moved = new Set();
const oldDepth = [], newDepth = [];
for (const [i, point] of updated.vertices.entries()) {
  const [x,y,z] = source.vertices[i];
  if (x === point[0]) continue;
  assert(z > edge && z <= 7.021 && y >= .029 && y <= frame.height);
  assert(x > face && x <= face + .136001);
  assert(Math.abs(point[0] - face - (x - face) * .40) < 1e-12);
  moved.add(i);
  oldDepth.push(x - face);
  newDepth.push(point[0] - face);
  point[0] = x;
}
// Restoring just those x coordinates must restore the entire data structure.
assert.deepEqual(after, before);
const affected = source.faces.filter(f => f.indices.some(i => moved.has(i)));
assert.equal(moved.size, 56);
assert.equal(affected.length, 42);
assert(affected.every(f => f.indices.every(i => moved.has(i))));
const materials = {};
for (const f of affected) materials[f.material] = (materials[f.material] || 0) + 1;
assert.deepEqual(materials, {"capeArt-oak":6, "capeArt-cedar":36});
const mm = n => Math.round(n * 1e6) / 1000;
const depth = a => [mm(Math.min(...a)), mm(Math.max(...a))];
const report = {fixture, door:frame, wall, planeX:face, changedVertices:moved.size,
  changedFaces:affected.length, materials, beforeDepthMm:depth(oldDepth),
  afterDepthMm:depth(newDepth), recoveredMm:mm(Math.max(...oldDepth)-Math.max(...newDepth)),
  restoreExact:true, matching:["layout", "frontline", "instances", "faces", "unaffected vertices"]};
if (output) await writeFile(output, JSON.stringify(report,null,2)+"\n");
console.log(fixture, report.beforeDepthMm, "→", report.afterDepthMm, report.recoveredMm, "mm recovered");
