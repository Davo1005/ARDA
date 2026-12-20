// Run from the repository root with node game/qa/sailframe_rays.mjs.
import assert from 'node:assert/strict';
import {SoftwareWorld} from '../work/full-game/PrismYard.Server/wwwroot/world-renderer.js';

const ctx={canvas:{},putImageData(){},drawImage(){}};
globalThis.document={createElement:()=>({getContext:()=>ctx})};
globalThis.ImageData??=class {constructor(data,width,height){Object.assign(this,{data,width,height});}};
const sw=new SoftwareWorld({data:[],batches:[]});
const material={
  normal:[0,0,-1],reflection:[.6,0,-.8],
  finish:{specular:.45,roughness:.8,metres:1,strength:.6},
  tile:[{size:1,values:[128]}]
};

let tested=0;
function probe(width,height,focal,yaw){
  const previous=sw.rayScale, oldFocal=sw.f;
  Object.assign(ctx.canvas,{width,height});
  sw.draw(ctx,{x:0,z:0},[],yaw,0,focal,0);
  const {first,top,bottom,left,right,stride,width:size}=sw.focus;
  assert.equal(sw.rayScale.length,first+2*size*size);
  const retained=previous===sw.rayScale && oldFocal===sw.f;
  if(!retained)assert(sw.rayScale.every(v=>v===0));
  function test(x,y,base,shift){
    const index=base+x;
    const vx=(sw.w*.5-x-.5-shift)/sw.f, vy=(y+.5-sw.h*.5)/sw.f;
    const norm=1/Math.hypot(vx,vy,1);
    if(retained)assert.equal(sw.rayScale[index],norm);
    const grazing=1-Math.min(1,norm);
    const shine=255*.45*(.36*Math.pow(Math.max(0,(.6*vx+.8)*norm),68-63*.8)+.15*grazing*grazing);
    const expected=new Uint8ClampedArray([42+.86*shine,85+.91*shine,252+.94*shine,255]);
    sw.materialSpan(x,x+1,y,1,0,0,0,0,0,0xfffc552a,material,base,shift);
    assert.equal(sw.rayScale[index],norm);
    assert.deepEqual(sw.colours.subarray(index*4,index*4+4),expected);
    assert.equal(sw.depth[index],1);
    tested++;
  }
  for(const y of new Set([0,top,bottom-1,sw.h-1])){
    for(const x of new Set([0,left,right-1,sw.w-1]))test(x,y,y*sw.w,0);
    if(y<top||y>=bottom)continue;
    for(const x of new Set([left,right-1])){
      const base=first+(y-top)*stride-left;
      test(x,y,base,-1/3);
      test(x,y,base+size,1/3);
    }
  }
}

for(const [w,h] of [[800,450],[360,204],[319,567],[1,1],[800,450]]){
  const focus=Math.min(.77*w,1.25*h);
  for(const zoom of [1,2,3,1]){
    probe(w,h,focus*zoom,0);
    probe(w,h,focus*zoom,.3);
  }
}
console.log('Verified',tested,'centre and side rays, lens changes, resize and colour clamping.');
