// Compare two published packages without touching a live room.
import assert from "node:assert/strict";
import {readFile, writeFile} from "node:fs/promises";
import {resolve} from "node:path";
import {pathToFileURL} from "node:url";

async function hall(root) {
  const assets = resolve(root, "wwwroot/assets");
  const layout = JSON.parse(await readFile(resolve(assets, "maps/montreal.json"), "utf8"));
  const {marketHall} = await import(pathToFileURL(resolve(assets, "worlds/montreal/market-hall.js")));
  return {layout, mesh:marketHall(layout)};
}

const [prior, next, output] = process.argv.slice(2);
assert(prior && next, "Pass the baseline and candidate publication directories");
const before = await hall(prior), after = await hall(next);
assert.deepEqual(after.layout, before.layout, "changed collisions, doors or routes");
assert.deepEqual(after.mesh.faces, before.mesh.faces, "changed face order or materials");
assert.equal(after.mesh.vertices.length, before.mesh.vertices.length);
const door = after.layout.doors.find(d => d.id === "market-court");
const wall = after.layout.blocks.find(b => b.id === "market-east-south");
const wallX = wall.x + wall.w / 2;
const mm = x => Math.round(100000 * (x - wallX)) / 100;
const close = (x, y) => Math.abs(x - y) < 1e-9;
const courses = new Map();
let moved = 0;
for (const [index, [x, y, z]] of after.mesh.vertices.entries()) {
  const [oldX, oldY, oldZ] = before.mesh.vertices[index];
  assert(close(oldY, y) && close(oldZ, z), "changed course height or doorway width");
  if (close(oldX, x)) continue;
  assert(x > wallX && x < oldX, "only the outer court relief may recede");
  assert(Math.abs(z - door.z) > door.width / 2 && Math.abs(z - door.z) < door.width / 2 + .87);
  const course = Math.round((y - .245) / .465);
  assert(course >= 0 && course < 7);
  const key = (z < door.z ? "south" : "north") + "-" + course;
  if (!courses.has(key)) courses.set(key, {moved:0, oldMm:0, newMm:0});
  const stone = courses.get(key);
  stone.moved++;
  stone.oldMm = Math.max(stone.oldMm, mm(oldX));
  stone.newMm = Math.max(stone.newMm, mm(x));
  // Two low courses overlap the granite base which projects 12.5 mm.
  const base = course < 2 ? 12.5 : 0;
  assert(mm(x) > base && mm(x) <= base + 3, key + " obscures the east lane");
  moved++;
}
assert.equal(courses.size, 14);
for (const stone of courses.values()) assert.equal(stone.moved, 12);
const report = {mesh:after.mesh.id, faces:after.mesh.faces.length, openingM:door.width,
  wallX, vertices:after.mesh.vertices.length, moved, courses:Object.fromEntries(courses)};
if (output) await writeFile(output, JSON.stringify(report, null, 2) + "\n");
console.log("Both door apertures and face topology preserved.", moved, "court vertices moved inward.");
