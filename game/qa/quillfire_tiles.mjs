// Export the actual inlay faces through an orthographic camera facing east.
// The backs are hidden in the concrete, so the projection only needs front faces.
import assert from "node:assert/strict";
import {mkdirSync, readFileSync, writeFileSync} from "node:fs";
import {resolve, join} from "node:path";
import {glazes, hangFrieze} from "../work/full-game/PrismYard.Server/wwwroot/assets/worlds/gyumri/quillfire.js";

const dir = resolve(process.argv[2]);
mkdirSync(dir, {recursive:true});
const mesh=hangFrieze();
const motifs=["cold","watch","cutter","bowl","hoopoe","stitch","dawn","ember","lit"];
const tiles=motifs.map(()=>[]);
for(const {indices,material} of mesh.faces){
  const vertices=indices.map(i=>mesh.vertices[i]);
  const x=vertices[0][0];
  assert(vertices.every(v=>v[0]===x));
  const bay=Math.round(-(vertices[0][2]+21)/(.88*4.8));
  const points=vertices.map(([_,y,z])=>{
    const u=206-100*((z+21)/.88+4.8*bay);
    const v=206-100*(y/.88+3.68);
    assert(u>=0 && u<=412 && v>=-.001 && v<=412.001);
    return [u,v].map(n=>Number(n.toFixed(2))).join(",");
  });
  const color=glazes[material].color;
  assert(/^#[\da-f]{6}$/i.test(color));
  tiles[bay+4].push({x,svg:'<polygon fill="'+color+'" points="'+points.join(" ")+'"/>'});
}

function save(name,width,height,content){
  writeFileSync(join(dir,name+'.svg'),
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 '+width+' '+height+'">\n'+
    '<title>ARDA · Coalclay · '+name+'</title>\n'+content+'\n</svg>\n');
}
let sheet='<rect width="1316" height="1316" fill="#10202a"/>';
for(const [i,faces] of tiles.entries()){
  assert.equal(faces.length,[34,26,42,31,41,25,33,22,34][i]);
  const art=faces.sort((a,b)=>b.x-a.x).map(f=>f.svg).join("\n");
  save(motifs[i],412,412,art);
  sheet+='\n<g transform="translate('+(20+432*(i%3))+' '+(20+432*Math.floor(i/3))+')">\n'+art+'\n</g>';
}
save('Coalclay',1316,1316,sheet);
console.log(mesh.faces.length,"faces in",tiles.length,"tiles");

// Chrome can open a file: link as a document instead of honouring download.
// Keep one local copy of the tile paths to build a same-page Blob in the viewer.
const sheets={};
for(const id of [...motifs,'Coalclay']){
  sheets[id]=readFileSync(join(dir,id+'.svg'),'utf8');
}
writeFileSync(join(dir,'prints.js'),'const prints = '+JSON.stringify(sheets)+';\n');
