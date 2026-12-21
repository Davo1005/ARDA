// Validate the inspection animation and its material assignments independently of rasterization.
import assert from 'node:assert/strict';
import {readFileSync,writeFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {clinicLoad,clinicFaces} from '../work/full-game/PrismYard.Server/wwwroot/assets/worlds/lisbon/handline.js';

const resource=new URL('../work/full-game/PrismYard.Server/wwwroot/assets/worlds/lisbon/handline.js',import.meta.url);
const destination=new URL('../verification/arda-worlds/slingpost/rope/motion.json',import.meta.url);
const canvas={};
const state=(haul,clinicFrom,now,still=false)=>clinicLoad({destination:{haul},started:0,clinicFrom},now,still);
const draw=clinicLoad=>clinicFaces({player:{clinicLoad},canvas});
const paths=[['half',0,1],['top',1,2],['half',2,1],['low',1,0]];
let samples=0,reversals=0;
const rgb=new Set();
assert.equal(clinicLoad(null,0,false),null);
assert.equal(clinicLoad({destination:{}},0,true),null);
for(const [stop,from,to] of paths){
  assert.equal(state(stop,from,-10).level,from);
  assert.equal(state(stop,from,10,true).level,to);
  assert.equal(state(stop,from,704).level,to);
  let last=from;
  for(let i=0;i<=80;i++){
    const load=state(stop,from,8*i);
    assert.ok((load.level-last)*(to-from)>=0);
    assert.ok(load.level>=0&&load.level<=2);
    const faces=draw(load);
    assert.strictEqual(faces,draw(load));
    assert.equal(faces.length,253);
    const badge=[];
    for(const face of faces){
      assert.equal(face.color.length,3);
      assert.ok(face.color.every(c=>Number.isInteger(c)&&c>=0&&c<256));
      assert.ok(face.points.length>=3&&face.points.every(p=>p.length===3&&p.every(Number.isFinite)));
      const key=face.color.join(',');
      rgb.add(key);
      if(key==='204,46,31')badge.push(...face.points.map(p=>p[1]));
    }
    const centre=(Math.max(...badge)+Math.min(...badge))*.5;
    assert.ok(Math.abs(centre-(3.132+load.level*1.54))<1e-6);
    if(i>0&&i<80){
      const reverse=['low','half','top'][from];
      assert.equal(state(reverse,load.level,0).level,load.level);
      assert.equal(state(reverse,load.level,640).level,from);
      reversals++;
    }
    last=load.level;
    samples++;
  }
  assert.equal(last,to);
}
const empty=draw(state('delivered',2,0));
assert.equal(empty.length,127);
assert.ok(empty.every(f=>f.color.join(',')!=='204,46,31'));
assert.equal(draw(state('top',1,640)).length,253);
const report={sha256:createHash('sha256').update(readFileSync(resource)).digest('hex'),samples,reversals,colors:[...rgb].sort(),empty:empty.length};
const json=JSON.stringify(report,null,2)+'\n';
if(process.argv.includes('--record'))writeFileSync(destination,json);
else assert.equal(readFileSync(destination,'utf8'),json);
console.log(samples,'states and',reversals,'reversals verified');
