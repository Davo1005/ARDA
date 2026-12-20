// Verify the extra plates against the same two solid boxes used by SoloCamera.
import {readFileSync,writeFileSync} from "node:fs";
import {pathToFileURL} from "node:url";
import {join} from "node:path";
import assert from "node:assert/strict";

const [root,aisle,out]=process.argv.slice(2);
const {stand,bench}=JSON.parse(readFileSync(aisle));
const {ferrule}=await import(pathToFileURL(join(root,"wwwroot/assets/worlds/montreal/ferrule.js")));
const mesh=ferrule();
assert(mesh.id==="frostwheel-ferrule" && mesh.decoration);
// Corner arithmetic in the map and in box() can differ by a few ulps.
// Record the raw bounds and maximum excess. Keep each face in one convex box.
const results=[stand,bench].map(b=>{
    function excess([x,y,z]) {
        return Math.max(0,Math.abs(x-b.x)-b.w/2,Math.abs(z-b.z)-b.d/2,-y,y-b.h);
    }
    const inside=p=>excess(p)<1e-12;
    const pts=mesh.vertices.filter(inside);
    const faces=mesh.faces.filter(f=>f.indices.every(i=>inside(mesh.vertices[i])));
    assert(pts.length && faces.length);
    const bounds=[0,1,2].map(i=>[Math.min(...pts.map(p=>p[i])), Math.max(...pts.map(p=>p[i]))]);
    return {id:b.id, vertices:pts.length, faces:faces.length, bounds,
        excessMetres:Math.max(...pts.map(excess))};
});
for (const key of ["vertices","faces"])
    assert.equal(results[0][key]+results[1][key],mesh[key].length);
console.log(results);
writeFileSync(out,JSON.stringify(results));
