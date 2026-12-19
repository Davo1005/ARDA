// Exercise the same variant callback that the exhibit switch uses in Explore.
import assert from "node:assert/strict";
import {readFile} from "node:fs/promises";
import {resolve} from "node:path";
import {pathToFileURL} from "node:url";

const root=pathToFileURL(resolve(process.argv[2]??"game/work/full-game/PrismYard.Server/wwwroot")+"/");
const key="reedline-conservatory";
const {worldScene}=await import(new URL("assets/worlds/"+key+"/scene.js",root));
const {dressSector}=await import(new URL("assets/frontline-art.js",root));
const json=async file=>JSON.parse(await readFile(new URL("assets/"+file+".json",root),"utf8"));
const {cover,walkSurfaces}=(await json("frontlines"))[key];
const arena={...await json("maps/"+key),world:key,walkSurfaces};
arena.blocks.push(...cover);
const garden=await (worldScene.prepareBackground?.()??worldScene);
const meshes=s=>Object.fromEntries(s.meshes.map(m=>[m.id,m]));
const loose=meshes(garden);
const weft="reedline-rush-weft";
assert.ok(loose[weft]);
for(const position of [1,2,1]){
  const next=garden.weaveShelterScene(position);
  assert.equal(typeof next.nurseryScreen,"function","Changing the mat lost the nursery screen");
  const byId=meshes(next);
  assert.deepEqual(Object.keys(byId),Object.keys(loose));
  assert.deepEqual(next.instances,garden.instances);
  assert.deepEqual(next.materials,garden.materials);
  const different=Object.keys(loose).filter(id=>loose[id]!==byId[id]);
  assert.deepEqual(different,position===2?[weft]:[]);
  if(position===2)assert.notDeepEqual(byId[weft].vertices,loose[weft].vertices);
}
const original=dressSector(garden,arena);
assert.ok(original.frontline);
const tucked=original.weaveShelterScene(2);
const restored=tucked.weaveShelterScene(1);
assert.equal(restored,original);
for(const scene of [original,tucked,restored]){
  const parts=meshes(scene);
  for(const id of ["dew-downpipe","wildleaf-cues","reed-shed","frontline-screen-1",weft])
    assert.ok(parts[id]?.faces.length,id+" is missing");
}
console.log("PASS loose, woven and lifted. Only the weft changes and the dressed scene returns intact.");
