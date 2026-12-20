// Run with node game/qa/prismline_coverage.mjs. No server or saved match required.
import assert from "node:assert/strict";
import {SoftwareWorld} from "../work/full-game/PrismYard.Server/wwwroot/world-renderer.js";

const ctx={canvas:{},drawImage(){},putImageData(image){this.frame=image;}};
globalThis.ImageData??=class {constructor(data,width,height){Object.assign(this,{data,width,height});}};
globalThis.document={createElement:()=>({getContext:()=>ctx})};
const sw=new SoftwareWorld({data:[],batches:[]});
const eye={x:0,z:0};
const render=(faces=[])=>sw.draw(ctx,eye,[],0,0,1,0,faces);
const bytes=(x,y)=>[...ctx.frame.data.slice((y*sw.w+x)*4,(y*sw.w+x)*4+4)];

for(const [width,height] of [[640,360],[360,204],[319,567],[1,1],[640,360]]){
  Object.assign(ctx.canvas,{width,height});
  render();
  const {left,top,width:side,first,stride}=sw.focus;
  assert.equal(sw.depth.length,width*height+2*side*side);
  assert.equal(ctx.frame.data.length,4*width*height);
  const x=Math.floor(width/2),y=Math.floor(height/2);
  const mid=y*width+x,l=first+(y-top)*stride+x-left,r=l+side;
  // Specify a vertical plane by its projected left and right edges at focal length 1.
  function strip(a,b,z,color,opacity=1){
    const points=[[a,y],[b,y],[b,y+1],[a,y+1]].map(([i,j])=>[(i-width/2)*z,(height/2-j)*z,z]);
    return {points,color,opacity};
  }
  const white=[255,255,255],red=[255,0,0];
  const wall=strip(x+.25,x+1,1,white),far=strip(x,x+1,2,red);
  render([wall,far]);
  assert.deepEqual([sw.depth[l],sw.depth[mid],sw.depth[r]],[.5,1,1]);
  assert.deepEqual(bytes(x,y),[255,170,170,255]);
  render([far,wall]);
  assert.deepEqual(bytes(x,y),[255,170,170,255]);
  render([strip(x,x+1,1,white),far]);
  assert.deepEqual(bytes(x,y),[255,255,255,255]);
  render([strip(x,x+.25,2,red)]);
  assert.deepEqual(bytes(x,y),[255,0,0,85]);
  render([strip(x,x+.25,1,red,.5)]);
  assert.deepEqual(bytes(x,y),[255,0,0,43]);
  assert.equal(sw.depth[l],0);
  if(left>0){
    render([strip(left-1,left-.75,1,red)]);
    assert.deepEqual(bytes(left-1,y),[0,0,0,0]);
  }
  render();
  assert.ok(sw.depth.every(v=>!v) && sw.pixels.every(v=>!v));
}
// A large projected effect can outgrow a small triangle buffer. The next face
// must only read its own vertices, even when the near plane clips an edge.
Object.assign(ctx.canvas,{width:64,height:64});
const ring=Array.from({length:20},(_,i)=>{
  const theta=i*Math.PI/10;
  return [20*Math.cos(theta),20*Math.sin(theta),2];
});
const face={points:ring,color:[7,91,125],opacity:1};
const clipped={points:[[-1,-1,.02],[1,-1,1],[0,2,1]],color:[48,127,32],opacity:1};
const snapshot=JSON.stringify([face,clipped]);
render([clipped]);
const expected=sw.depth.slice(),colours=sw.pixels.slice();
assert.ok(expected.some(z=>z>0) && expected.every(z=>z<=1/.06+1e-5));
render([face]);
assert.deepEqual(bytes(32,32),[7,91,125,255]);
assert.deepEqual(bytes(0,0),[0,0,0,0]);
render([clipped]);
assert.deepEqual(sw.depth,expected);
assert.deepEqual(sw.pixels,colours);
assert.equal(JSON.stringify([face,clipped]),snapshot);
console.log("PASS independent depths, wall order, sky alpha, translucent faces, peripheral rays, resize, cache, clipping and large face reuse");
