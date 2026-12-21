// Node 22.6+ from the repository root. --write refreshes the 17 HUD icons.
// Without --write this only verifies geometry, finishes and committed pixels.
import assert from "node:assert/strict";
import { readFileSync, writeFileSync } from "node:fs";
import { crc32, deflateSync, inflateSync } from "node:zlib";
import { getEconomyProp } from "../work/full-game/PrismYard.Server/wwwroot/assets/economy/skins.js";
import { finishFamily } from "../work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/registry.js";
import { devicePortrait } from "../work/full-game/PrismYard.Server/wwwroot/assets/loadout/ui/device-portrait.js";
import { isFirearm, playableTiles } from "../work/full-game/PrismYard.Server/wwwroot/assets/loadout/ui/device-tiles.js";
import { frontFaceCenter } from "../work/full-game/PrismYard.Server/wwwroot/long-hand-pose.js";

function chunk(type, bytes) {
  const result=Buffer.alloc(12+bytes.length);
  result.writeUInt32BE(bytes.length);
  result.write(type,4);
  bytes.copy(result,8);
  result.writeUInt32BE(crc32(result.subarray(4,-4)),result.length-4);
  return result;
}

function icon(file, {pixels,width,height}) {
  const header=Buffer.alloc(13);
  header.writeUInt32BE(width);
  header.writeUInt32BE(height,4);
  header.set([8,6],8);
  const w=width*4;
  const raw=Buffer.alloc((w+1)*height);
  for(let row=0;row<height;row++) raw.set(pixels.subarray(row*w,(row+1)*w),row*(w+1)+1);
  const prefix=Buffer.concat([Buffer.from("89504e470d0a1a0a","hex"),chunk("IHDR",header)]);
  const end=chunk("IEND",Buffer.alloc(0));
  if(process.argv.includes("--write"))
    writeFileSync(file,Buffer.concat([prefix,chunk("IDAT",deflateSync(raw,{level:9})),end]));
  // Compression may differ across Node builds. Compare the actual RGBA scanlines.
  const bytes=readFileSync(file);
  assert.ok(bytes.subarray(0,prefix.length).equals(prefix));
  assert.ok(bytes.subarray(-12).equals(end));
  const data=bytes.subarray(prefix.length+8,-16);
  assert.ok(chunk("IDAT",data).equals(bytes.subarray(prefix.length,-12)));
  assert.ok(inflateSync(data).equals(raw),file.toString());
}

function checkMesh({mesh,materials},tip) {
  assert.ok(mesh.vertices.every(p=>p.length===3 && p.every(Number.isFinite)),mesh.id);
  const end=frontFaceCenter(mesh.vertices);
  assert.ok(Math.abs(end[0])<1e-6 && end[2]>0,mesh.id);
  assert.ok(end.every((v,i)=>Math.abs(v-tip[i])<1e-6),mesh.id);
  for(const {material,indices} of mesh.faces) {
    assert.match(materials[material].color,/^#[a-f0-9]{6}$/i);
    assert.ok(indices.length>=3);
    const [a,...rest]=indices.map(i=>mesh.vertices[i]);
    for(let i=1;i<rest.length;i++) {
      const [x,y,z]=rest[i-1].map((v,j)=>v-a[j]);
      const [p,q,r]=rest[i].map((v,j)=>v-a[j]);
      assert.ok(Math.hypot(y*r-z*q,z*p-x*r,x*q-y*p)>1e-14,mesh.id+" "+material);
    }
  }
}

const tiles=playableTiles.filter(tile=>isFirearm(tile.slot));
assert.equal(tiles.length,17);
for(const {slot,key,icon:path} of tiles) {
  const base=getEconomyProp(slot);
  assert.equal(base.mesh.id,key);
  assert.equal(base.parent,"handR");
  assert.strictEqual(getEconomyProp(slot,"unknown-finish"),base);
  const tip=frontFaceCenter(base.mesh.vertices);
  const {finishes}=finishFamily(key);
  assert.equal(finishes.length,10);
  assert.ok(base.mesh.faces.length<=1400);
  const drawings=new Set();
  for(const id of [null,...finishes.map(f=>f.id)]) {
    const art=getEconomyProp(slot,id);
    assert.ok(art.studioPortrait);
    checkMesh(art,tip);
    const view=devicePortrait(art,288,162);
    const pixels=view.pixels;
    let covered=0;
    for(let i=3;i<pixels.length;i+=4) covered+=pixels[i]/255;
    assert.ok(covered>3100 && covered<34000,key);
    drawings.add(crc32(pixels));
    if(!id) icon(new URL(path),view);
  }
  assert.equal(drawings.size,11,key+" missing finish artwork");
  console.log(key,base.mesh.faces.length,"faces,",drawings.size,"distinct portraits");
}
