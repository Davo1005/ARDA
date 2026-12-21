// Repaint the complete foreground, including transparent borders, as a
// reference. Verify that the cropped canvases retain every occupied pixel.
import assert from 'node:assert/strict';
import { readFileSync, writeFileSync } from 'node:fs';
import { resolve, join } from 'node:path';
import { pathToFileURL } from 'node:url';
import { createHash } from 'node:crypto';

const [game, receipt, output, flag] = process.argv.slice(2);
assert(!flag || flag==='--all');
const player = JSON.parse(readFileSync(receipt));
const digest = bytes => createHash('sha256').update(bytes).digest('hex');
const manifest = readFileSync(join(game,'SHA256SUMS'));
assert.equal(digest(manifest),player.inventorySha256);
for (const line of manifest.toString().trimEnd().split(/\r?\n/)) {
  const [,sha,name] = /^([a-f0-9]{64})  (.+)$/.exec(line);
  if (name.endsWith('.js')) assert.equal(digest(readFileSync(join(game,name))),sha);
}
const get = name => import(pathToFileURL(resolve(game,'wwwroot/assets/arda/devices',name)));
const {firearmCamera,reloadImages} = await get('firearm-studio.js');
const {supportForGrip} = await get('held-firearm.js');
const {gloveRig} = await get('gloves.js');
const {finishFamily} = await get('finishes/registry.js');

function compare(actual,reference,u,v) {
  assert(Number.isInteger(u) && Number.isInteger(v));
  const {width,height,pixels} = actual;
  const stride = reference.width;
  const dst = new Uint32Array(reference.width*reference.height);
  const src = new Uint32Array(pixels.buffer,pixels.byteOffset,width*height);
  for (let y=0;y<height;y++) {
    dst.set(src.subarray(y*width,(y+1)*width),(y+v)*stride+u);
  }
  const expected = new Uint32Array(reference.pixels.buffer,reference.pixels.byteOffset,dst.length);
  // Studio grain is in canvas coordinates. Test silhouette separately
  // from the color difference introduced by the different texture origin.
  let filled=0,missing=0,extra=0,changed=0,delta=0;
  for (let n=0;n<expected.length;n++) {
    if (expected[n]) filled++;
    if (!dst[n] && expected[n]) missing++;
    if (dst[n] && !expected[n]) extra++;
    if (dst[n]!==expected[n]) {
      changed++;
      for (const shift of [0,8,16]) delta+=Math.abs((dst[n]>>shift&255)-(expected[n]>>shift&255));
    }
  }
  assert(filled>100 && missing===0 && extra===0,JSON.stringify({width,height,filled,missing,extra}));
  return [width,height,filled,missing,extra,changed,Number((delta/(3*filled)).toFixed(3)),digest(pixels)];
}

const rows=[];
const models=[[25,'tec-9',66],[30,'galil-ar',124]];
if (flag==='--all') models.push([19,'m4a4',76],[24,'mp5-sd',70],[26,'ump-45',50],[33,'ak-47',228]);
for (const [slot,key,expectedFaces] of models) {
  const base=(await get('bases/'+key+'.js')).default;
  const family=finishFamily(key);
  const variants=[base,...family.finishes.map(item=>family.getModel(item.id))];
  assert.equal(variants.length,11);
  for(const tool of variants) {
    const partition=magazine=>({materials:tool.materials,mesh:{...tool.mesh,
      faces:tool.mesh.faces.filter(f=>!!f.magazine===magazine)}});
    const moving=partition(true),body=partition(false);
    const count=moving.mesh.faces.length;
    assert.equal(count,expectedFaces);
    assert.equal(body.mesh.faces.length+count,tool.mesh.faces.length);
    for(const team of ['cyan','amber'])for(const scale of [512,720]){
      const support=supportForGrip(slot);
      const camera=firearmCamera(Boolean(support),true,scale);
      const [width,height]=[Math.ceil(1.78*scale),Math.ceil((slot===25 ? .49+.8125 : .585+.57)*scale)];
      const reference=parts=>camera.render(parts,0,0,width,height);
      const {receiver,magazine,support:hand}=reloadImages(tool,{support,team,scale});
      const {left,top,magazineTop}=camera.layers;
      const layers=[
        compare(receiver,reference([body,gloveRig(support,team,'right')]),left*scale,top*scale),
        compare(hand,reference([gloveRig(support,team,'left')]),left*scale,top*scale),
        compare(magazine,reference([moving]),.375*scale,magazineTop*scale)
      ];
      const bytes=layers.reduce((sum,[w,h])=>sum+4*w*h,0);
      const untrimmed=4*((width+(support ? .75 : .9375)*scale)*height+.5*.625*scale*scale);
      rows.push({slot,id:tool.mesh.id,team,scale,count,layers,bytes,untrimmed});
    }
  }
}
const report={commit:player.commit,archiveSha256:player.sha256,
  order:['receiver','support','magazine'],columns:['width','height','occupied','missing','extra','changed','meanRgbDelta','sha256'],rows};
writeFileSync(output,JSON.stringify(report,null,2)+'\n',{flag:'wx'});
console.log('Checked',rows.length*3,'layers with exact masks, largest mean RGB difference',
  Math.max(...rows.flatMap(row=>row.layers.map(col=>col[6]))));
