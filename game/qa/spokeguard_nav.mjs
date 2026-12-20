// Run the published Explore movement code on exact aisle edges without a renderer.
import { readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';
import { createHash } from 'node:crypto';
import assert from 'node:assert/strict';

const [root, file, geometry] = process.argv.slice(2);
const web = join(root, 'wwwroot');
const { SoloCamera } = await import(pathToFileURL(join(web, 'solo-camera.js')));
const layout = JSON.parse(readFileSync(join(web, 'assets/maps/montreal.json')));
const front = JSON.parse(readFileSync(join(web, 'assets/frontlines.json'))).montreal;
layout.blocks.push(...front.cover);
layout.walkSurfaces.push(...front.walkSurfaces);
const stand = layout.blocks.find(b => b.id === 'velo-repair-stand');
const bench = layout.blocks.find(b => b.id === 'velo-wheel-bench');
const radius = 0.45;
const low = stand.x + stand.w / 2 + radius;
const high = bench.x - bench.w / 2 - radius;
assert(Math.abs(high - low - 1.51) < 1e-12);
const rows = [];
for (const hz of [30,60]) {
  for (const [pace,key] of [['walk',null], ['crouch','KeyC'], ['run','ShiftLeft']]) {
    for (const reverse of [false,true]) {
      for (const x of [low-.001,low,low+.001,22.55,(low+high)/2,high-.001,high,high+.001]) {
        const start = reverse ? 14.2 : 8.7, end = reverse ? 8.7 : 14.2;
        const camera = new SoloCamera(layout, {x, z:start});
        camera.setKey(reverse ? 'KeyS' : 'KeyW', true);
        if (key) camera.setKey(key, true);
        const frames = [];
        let blocked = false;
        while ((reverse ? -1 : 1) * (end-camera.z)>1e-9) {
          const prev = camera.z;
          const p = camera.step(1/hz);
          assert(p.x===x && p.y===0 && p.sprinting===(pace==='run') && p.crouching===(pace==='crouch'));
          frames.push(p.z);
          assert(frames.length<=hz*3);
          if (p.z===prev) { blocked = true; break; }
        }
        const obstacle = x<low ? stand : x>high ? bench : undefined;
        assert.equal(blocked, Boolean(obstacle));
        if (obstacle) {
          const edge = obstacle.z + (reverse ? 1 : -1)*(obstacle.d/2+radius);
          assert(Math.abs(edge-camera.z)<1e-12);
        }
        rows.push({hz,pace,reverse,x,blocked,last:camera.z,ticks:frames.length,
          sha256:createHash('sha256').update(JSON.stringify(frames)).digest('hex')});
      }
    }
  }
}
writeFileSync(file,JSON.stringify({stand,bench,low,high,radius,rows}));
if (geometry) {
  const {apron} = await import(pathToFileURL(join(web,'assets/worlds/montreal/apron.js')));
  const mesh = apron();
  assert(mesh.decoration && mesh.id==='frostwheel-apron');
  // A convex box contains each face if it contains every corner of that face.
  const surfaces = [stand,bench].map(b => {
    const inside = ([x,y,z]) => Math.abs(x-b.x)<=b.w/2 && Math.abs(z-b.z)<=b.d/2 && y>=0 && y<=b.h;
    const pts = mesh.vertices.filter(inside);
    const faces = mesh.faces.filter(f => f.indices.every(i => inside(mesh.vertices[i])));
    assert(pts.length && faces.length);
    const bounds = [0,1,2].map(i => [Math.min(...pts.map(p=>p[i])), Math.max(...pts.map(p=>p[i]))]);
    const inset = b===stand ? b.x+b.w/2-bounds[0][1] : bounds[0][0]-(b.x-b.w/2);
    return {id:b.id, vertices:pts.length, faces:faces.length, bounds, aisleInsetMm:Math.round(inset*1e6)/1000};
  });
  assert.equal(surfaces[0].faces+surfaces[1].faces,mesh.faces.length);
  assert.equal(surfaces[0].vertices+surfaces[1].vertices,mesh.vertices.length);
  writeFileSync(geometry, JSON.stringify(surfaces));
}
