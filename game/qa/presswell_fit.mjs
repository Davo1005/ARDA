// Inspect the actual panel mesh without the renderer. Units below are metres.
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFileSync,writeFileSync} from 'node:fs';
import {fitPressEquipment} from '../work/full-game/PrismYard.Server/wwwroot/assets/worlds/melbourne/hand-press.js';
import {mesh} from '../work/full-game/PrismYard.Server/wwwroot/assets/depot/geometry.js';

const input=new URL('../work/full-game/PrismYard.Server/wwwroot/assets/worlds/melbourne/hand-press.js',import.meta.url);
const file=new URL('../verification/arda-worlds/presswell/fit.json',import.meta.url);
const truck=mesh('van');
fitPressEquipment(truck,mesh('receiver'));
const vertices=truck.vertices.map(([x,y,z])=>[x*2.75,y*1.85,z*1.2]);
const faces=truck.faces.map(f=>({colour:f.material,points:f.indices.map(i=>vertices[i])}));
const round=n=>Math.round(n*1e6)/1e6;
const extent=(points,axis)=>[Math.min(...points.map(v=>v[axis])),Math.max(...points.map(v=>v[axis]))].map(round);
const bounds=points=>[0,1,2].map(axis=>extent(points,axis));
const centre=face=>bounds(face.points).map(([lo,hi])=>round((lo+hi)/2));
assert.ok(vertices.every(p=>p.every(Number.isFinite)));
const sides=[];
for(const sign of [-1,1]){
  const panels=faces.filter(f=>f.points.every(p=>sign*p[2]>0));
  const samples=panels.filter(f=>f.points.every(([x,y])=>x>.42&&y<.86));
  const all=samples.flatMap(f=>f.points);
  const [xs,ys,depths]=bounds(all.map(([x,y,z])=>[x,y,z*sign]));
  assert.deepEqual(xs,[.428,1.034]);
  assert.deepEqual(ys,[.612,.842]);
  assert.ok(depths[0]<=.451*1.2 && depths[1]<.6);
  const clearance={
    handle:round(xs[0]-(.114+.033)*2.75),
    lamp:round((.411-.026)*2.75-xs[1]),
    arch:round(ys[0]-.322*1.85),
    trim:round((.503-.0085)*1.85-ys[1])
  };
  assert.ok(Math.min(...Object.values(clearance))>.016);
  const badges=samples.filter(f=>f.points.length===12&&Math.abs(Math.abs(centre(f)[2])-.567)<1e-6);
  const inks=panels.filter(f=>f.points.length===4&&centre(f)[1]===1.15);
  const readOrder=list=>list.slice().sort((a,b)=>sign*(centre(b)[0]-centre(a)[0])).map(f=>f.colour);
  const colours=readOrder(badges);
  assert.deepEqual(colours,['pressMint','flLamp','flGlow']);
  assert.deepEqual(readOrder(inks),colours);
  const hubs=panels.filter(f=>f.colour==='flGlow'&&f.points.length===6&&Math.abs(centre(f)[2])===.565);
  assert.deepEqual(centre(hubs[0]),[-.808,1.354,round(sign*.565)]);
  const contact=panels.filter(f=>f.colour==='pressRed');
  assert.deepEqual(centre(contact[0]),[-.267,1.306,round(sign*.572)]);
  sides.push({sign,xs,ys,depths,clearance,colours,faces:samples.length,panels:panels.length});
}
assert.equal(sides[0].panels*2,faces.length);
assert.equal(sides[0].faces,sides[1].faces);
const report={sha256:createHash('sha256').update(readFileSync(input)).digest('hex'),sides};
const json=JSON.stringify(report,null,2)+'\n';
if(process.argv.includes('--record'))writeFileSync(file,json);
else assert.equal(readFileSync(file,'utf8'),json);
console.log('Checked both faces, printed colours, wheel centres and case clearance',sides[0]);
