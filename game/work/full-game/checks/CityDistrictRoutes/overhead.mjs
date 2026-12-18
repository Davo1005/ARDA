import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import path from "node:path";
import { pathToFileURL } from "node:url";

const [root, city, radiusText] = process.argv.slice(2);
const dir = path.join(root, "assets", "worlds", city);
const layout = JSON.parse(await readFile(path.join(dir, "district-layout.json"), "utf8"));
const { applyDistrict } = await import(pathToFileURL(path.join(dir, "district.js")));
const scene = applyDistrict({materials:{}, meshes:[], instances:[]}, layout);
const triangles = [];
for (const instance of scene.instances) {
    const mesh = scene.meshes.find(m => m.id === instance.mesh);
    const cos = Math.cos(instance.rotationY), sin = Math.sin(instance.rotationY);
    const vertices = mesh.vertices.map(p => {
        const [x,y,z] = p.map((v, i) => v * instance.scale[i]);
        return [instance.position[0] + x*cos + z*sin, instance.position[1] + y, instance.position[2] + z*cos - x*sin];
    });
    for (const {indices} of mesh.faces) {
        for (let i = 2; i < indices.length; i++) {
            triangles.push([vertices[indices[0]], vertices[indices[i-1]], vertices[indices[i]]]);
        }
    }
}

function overhead(x, z, floor) {
    let lowest = Infinity;
    for (const [a,b,c] of triangles) {
        const bx=b[0]-a[0], bz=b[2]-a[2], cx=c[0]-a[0], cz=c[2]-a[2];
        const det=bx*cz-bz*cx;
        if (Math.abs(det)<1e-10) continue;
        const u=((x-a[0])*cz-(z-a[2])*cx)/det;
        const v=(bx*(z-a[2])-bz*(x-a[0]))/det;
        if (u < -1e-8 || v < -1e-8 || u+v > 1.00000001) continue;
        const height=a[1]+u*(b[1]-a[1])+v*(c[1]-a[1])-floor;
        // Ignore the decorative paving and threshold above the walking datum.
        if (height > .12) lowest=Math.min(lowest,height);
    }
    return lowest;
}

const primary = Object.values(layout.routes)[0];
const doors = layout.doors.map(door => {
    const stop = primary.find(([,x,,z]) => x === door.x && z === door.z);
    assert.ok(stop, `Door ${door.id} is off the authored route.`);
    const half = door.width/2 - Number(radiusText) - .01;
    const heights = [-half, 0, half].map(offset => overhead(door.x+offset*door.normal[1], door.z+offset*door.normal[0], stop[2]));
    for (const clear of heights) assert.ok(Math.abs(clear-door.height) < .03, `Door ${door.id} header is ${clear} m above datum.`);
    return {id:door.id, clearMetres:heights};
});
const room = layout.hall;
const clearances = [];
// The souk's solid roof ends before the last run of cedar battens. Check each beam
// and skylight independently, then continue testing clearance under the entire walking route.
const battenStart = -2.2, firstBatten = -2.05, pitch = .61, halfBatten = .105;
const battens = [];
if (layout.id === "dyers-souk-and-riad") {
    for (let z = firstBatten; z < room.maxZ; z += pitch) battens.push(z);
    for (const z of battens) {
        for (const x of [room.minX + .2, (room.minX + room.maxX) / 2, room.maxX - .2]) {
            const metres = overhead(x, z, 0);
            assert.ok(Math.abs(metres - room.height) < .03, `Missing cedar batten at (${x},${z}).`);
            if (z + pitch < room.maxZ) {
                assert.equal(overhead(x, z + pitch / 2, 0), Infinity, "Cedar canopy skylight is obstructed.");
            }
        }
    }
}
for (let i=1; i<primary.length; i++) {
    const [,x0,y0,z0]=primary[i-1], [,x1,y1,z1]=primary[i];
    const count=Math.ceil(Math.hypot(x1-x0,z1-z0)/.25);
    for (let j=0; j<count; j++) {
        const t=j/count, x=x0+(x1-x0)*t, z=z0+(z1-z0)*t;
        if (x <= room.minX || x >= room.maxX || z <= room.minZ || z >= room.maxZ) continue;
        const clear = overhead(x,z,y0+(y1-y0)*t);
        const betweenBattens = battens.length > 0 && z > battenStart &&
            battens.every(centre => Math.abs(z-centre) > halfBatten + 1e-8);
        if (betweenBattens && !Number.isFinite(clear)) continue;
        assert.ok(Number.isFinite(clear), `Missing overhead mesh at (${x},${z}).`);
        clearances.push(clear);
    }
}
assert.ok(clearances.length && Math.min(...clearances) >= Math.min(...layout.doors.map(d=>d.height))-.03, "Insufficient hall clearance on the traversed route.");
console.log(JSON.stringify({doors, ...(battens.length ? {battens: battens.length, skylights: battens.length - 1} : {}), hallSamples:clearances.length, minimumHallClearMetres:Math.min(...clearances), maximumHallClearMetres:Math.max(...clearances)}));
