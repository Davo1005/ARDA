// The right firebox is part of winterKilns in outer-works.js. Use the same
// east wall basis, including the 0.88 building scale. These are transient
// depth-tested faces in Explore. No mesh, collider or shared scene is mutated.
const eyelet = [255,232,138];
const cold = [80,25,24];
const iron = [95,45,34];

export function kilnFire(camera,eye,{active,player,now}){
  if(active || !player?.kilnFired || camera.x>42.7)return;
  const t=player.kilnStill ? 0 : now/1000;
  const faces=[];
  function patch(points,depth,color,opacity=1){
    faces.push({points:points.map(([u,v])=>[43-.88*depth,.88*v,-31.56+.88*u]),color,opacity});
  }
  function strip(x,y,width,height,depth,color,opacity){
    patch([[x,y],[x+width,y],[x+width,y+height],[x,y+height]],depth,color,opacity);
  }

  const draft=.5+.3*Math.sin(3.6*t)+.2*Math.sin(5.1*t+.7);
  const copper=[255,106+41*draft,28];
  // Two narrow air slots, the joint between the iron leaves and the
  // light escaping around the sliding latches on the closed doors.
  for(const y of [3.93,4.25]){
    strip(-.77,y,1.54,.135,.21,copper);
    strip(-.65,y+.021,1.30,.072,.23,eyelet);
    strip(-.80,y-.062,1.60,.26,.25,copper,.13+.11*draft);
  }
  for(const u of [-1.21,1.16]){
    strip(u,.30,.049,2.55,.36,copper);
    strip(u-.046,.31,.146,2.51,.366,copper,.19);
  }
  strip(-.04,.32,.08,.94,.36,eyelet);
  strip(-1.09,.34,2.18,.09,.36,copper);
  // The small firing port sits above the lock bar, between the straps.
  // Its iron arch, refractory lining and coals remain fixed as the hot
  // gas rises. Each flame bends less at the base than at the tip.
  const arch=[[-.82,1.62],[.82,1.62],[.82,2.29],[.7,2.59],[.42,2.81],[0,2.89],
              [-.42,2.81],[-.7,2.59],[-.82,2.29]];
  for(const [size,z,color] of [[1,.49,iron],[.93,.501,copper],[.82,.512,cold]]){
    patch(arch.map(([u,v])=>[u*size,2.15+(v-2.15)*size]),z,color);
  }
  for(let i=0;i<6;i++){
    const x=-.51+i*.205,phase=2.4*i,base=1.80+.025*Math.cos(phase);
    const h=(.58+.15*Math.sin(5.1*t+phase)+.09*Math.cos(7.8*t+phase))*(1-.63*x*x);
    const bend=.078*Math.sin(4*t+phase)+.028*Math.cos(2.2*t);
    const depth=.526+i*.005;
    patch([[x-.14,base],[x+.14,base],[x+.108+bend*.3,base+h*.44],
           [x+bend,base+h],[x-.093+bend*.3,base+h*.37]],depth,[255,82+24*draft,17]);
    patch([[x-.095,base],[x+.093,base],[x+bend*.65,base+h*.68]],depth+.002,[255,192,51]);
  }
  strip(-.64,1.78,1.28,.085,.566,eyelet);
  for(let i=-2;i<=2;i++)strip(i*.247-.019,1.73,.038,.78-.038*i*i,.578,iron);
  strip(-.73,1.63,1.46,.09,.59,[58,36,35]);
  return faces;
}
