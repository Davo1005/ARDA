import {rainChainDrops} from "./rain-chain-vessels.js";

const reducedMotion=globalThis.matchMedia?.("(prefers-reduced-motion: reduce)");
const water=[130,188,184], glint=[220,238,220];
const circle=Array.from({length:25},(_,i)=>[Math.cos(i*Math.PI/12),Math.sin(i*Math.PI/12)]);

// Follow a pulse down the chain. Each cup retains the water briefly before releasing it.
const falls=[];
let nextRelease=.10;
for(const gap of rainChainDrops) {
  const duration=Math.sqrt(2*(gap.top-gap.bottom)/6.4);
  falls.push({...gap,start:nextRelease,duration});
  nextRelease+=duration+.15;
}
const bowl=falls[falls.length-1], impact=bowl.start+bowl.duration, period=impact+1.04;

function fallingBead(fall,progress,yaw) {
  const height=fall.top+(fall.bottom-fall.top)*progress*progress;
  const halfWidth=.020, halfLength=.022+.030*progress;
  const rightX=Math.cos(yaw),rightZ=-Math.sin(yaw);
  const point=(u,v)=>[fall.x+u*rightX,height+v,fall.z+u*rightZ];
  const outline=[point(0,halfLength),point(-halfWidth,.001),point(-halfWidth*.73,-.017),
    point(0,-.023),point(halfWidth*.74,-.017),point(halfWidth,.001)];
  return [{points:outline,color:water,opacity:.88},
    {points:[point(0,halfLength*.83),point(-halfWidth*.60,.001),point(-.001,-.011)],color:glint,opacity:.96}];
}

function ripple(faces,age,delay) {
  const progress=(age-delay)/.76;
  if(progress<=0 || progress>=1)return;
  const radius=.057+.56*progress, inner=radius-.019*(1-progress*.5);
  const point=([u,v],r)=>[bowl.x+u*r,bowl.bottom+.007,bowl.z+v*r];
  for(let i=0;i<24;i++) {
    const a=circle[i], b=circle[i+1];
    faces.push({points:[point(a,inner),point(b,inner),point(b,radius),point(a,radius)],
      color:i<12?glint:water,opacity:(1-progress)*.82});
  }
}

export function withRainChainWater(scene) {
  return {...scene,viewFaces(camera,eye,frame) {
    const inherited=scene.viewFaces?.(camera,eye,frame) ?? [];
    if(Math.hypot(camera.x-bowl.x,camera.z-bowl.z)>17 || !frame)return inherited;
    const phase=reducedMotion?.matches ? impact+.31 : (frame.now*.001)%period;
    const faces=[];
    for(const fall of falls) {
      const progress=(phase-fall.start)/fall.duration;
      if(progress>=0 && progress<1)faces.push(...fallingBead(fall,progress,frame.yaw));
    }
    ripple(faces,phase-impact,0);
    ripple(faces,phase-impact,.15);
    return inherited.concat(faces);
  }};
}
