// WORLD-TIDE · original procedural raster masters by UX/UI 02. No sampled photographs.
// Cells in the delivered 2×2 atlas are limestone, fired glaze, brushed metal, salt flags.
const tau=2*Math.PI;
const clamp=(n,lo=0,hi=1)=>Math.max(lo,Math.min(hi,n));
const ease=t=>t*t*(3-2*t);
const mix=(a,b,t)=>a+(b-a)*t;
function hash(x,y,seed){
  let h=Math.imul(x+239,1597334677)^Math.imul(y+413,3812015801)^Math.imul(seed+23,2246822519);
  h=Math.imul(h^(h>>>15),3266489917);
  return ((h^(h>>>16))>>>0)/4294967296;
}
function grain(u,v,nx,ny,seed){
  const ax=u*nx, ay=v*ny, x=Math.floor(ax),y=Math.floor(ay);
  const wrap=(i,n)=>((i%n)+n)%n;
  const sample=(a,b)=>hash(wrap(x+a,nx),wrap(y+b,ny),seed);
  return mix(mix(sample(0,0),sample(1,0),ease(ax-x)),
    mix(sample(0,1),sample(1,1),ease(ax-x)),ease(ay-y));
}
function crackle(u,v){
  const n=9, a=u*n,b=v*n, x=Math.floor(a),y=Math.floor(b);
  let nearest=4,second=4;
  for(let j=-1;j<=1;j++)for(let i=-1;i<=1;i++){
    const k=(x+i+n)%n,l=(y+j+n)%n;
    const dx=x+i+.18+.64*hash(k,l,41)-a,dy=y+j+.18+.64*hash(k,l,43)-b;
    const d=dx*dx+dy*dy;
    if(d<nearest){second=nearest;nearest=d;}else if(d<second)second=d;
  }
  return clamp(1-(second-nearest)*51);
}
function limestone(u,v){
  const cloud=grain(u,v,5,4,13), grainy=grain(u,v,113,97,7)-.5;
  const bend=.024*Math.sin(tau*u)+.04*(grain(u,v,6,3,18)-.5);
  const bedding=v+bend, stripe=grain(u,bedding,8,79,25);
  const seam=Math.max(0,Math.cos(tau*(bedding*5+.29*Math.sin(u*tau))))**17;
  const pits=Math.max(0,grain(u,v,129,103,51)-.67)*117;
  const veins=grain(u,v,22,10,17);
  const t=(cloud-.5)*43+(stripe-.5)*25+grainy*18-11*seam-pits+5*Math.sin(tau*bedding*13);
  return [207+t+4*veins,198+t,170+t-7*veins];
}
function ceramic(u,v){
  const drift=grain(u,v,3,6,29), haze=grain(u+.035*drift,v,12,17,12);
  const crack=crackle(u+.007*Math.sin(tau*v*3),v+.005*Math.sin(tau*u*4));
  const fleck=Math.max(0,grain(u,v,93,62,93)-.78)*33;
  const t=(drift-.5)*28+(haze-.5)*14+(grain(u,v,86,96,3)-.5)*5-crack*23-fleck;
  return [83+t*.78,153+t,146+t*.97];
}
function metal(u,v){
  const abrasion=grain(u,v,127,4,6)-.5, patina=grain(u,v,11,8,33);
  const salt=Math.max(0,grain(u,v,57,51,44)-.70)*54;
  const t=abrasion*30+(patina-.5)*23+(grain(u,v,197,27,8)-.5)*9+salt;
  return [151+t+6*patina,145+t,124+t-4*patina];
}
function flags(u,v){
  const sediment=grain(u,v,8,4,37), aggregate=grain(u,v,98,112,92);
  const shell=Math.max(0,1-Math.abs(aggregate-.72)*11)*grain(u,v,75,72,49)*15;
  const dry=grain(u,v,5,7,63);
  const t=(sediment-.5)*30+(dry-.5)*24+(aggregate-.5)*19+shell;
  return [173+t,164+t*.97,142+t*.93];
}
export function createSurfaceAtlas(size=1024){
  const half=size/2, pixels=new Uint8Array(size*size*3), samples=[limestone,ceramic,metal,flags];
  for(let y=0;y<size;y++)for(let x=0;x<size;x++){
    const cell=Number(x>=half)+2*Number(y>=half);
    const rgb=samples[cell]((x%half+.5)/half,(y%half+.5)/half);
    const index=3*(y*size+x);
    for(let c=0;c<3;c++)pixels[index+c]=Math.round(clamp(rgb[c],0,255));
  }
  return pixels;
}

// A half panorama is mirrored by ArenaView. Broad cloud banks and far tide ridges
// sit below the readable tower silhouette. The light source remains the scene sun.
export function createTidalSky(width=1536,height=448) {
  const pixels=new Uint8Array(width*height*3);
  for(let x=0;x<width;x++){
    const u=x/(width-1), ridge=.883+.022*Math.sin(tau*u*3+.7)+.019*Math.sin(tau*u*7)+.008*Math.sin(tau*u*19);
    const closer=.946+.016*Math.sin(tau*u*5)+.018*Math.cos(tau*u*2.7);
    for(let y=0;y<height;y++){
      const v=y/(height-1), g=ease(v), mist=grain(u,v,9,17,51);
      let rgb=[mix(104,235,g),mix(153,222,g),mix(166,186,g)];
      const cloud=grain(u,v,7,13,7)*.51+grain(u,v,17,39,13)*.31+grain(u,v,43,100,17)*.18;
      const band=Math.max(0,1-Math.abs(v-.51)/.42), strength=clamp((cloud-.44)*2.1)*band*.78;
      rgb=rgb.map((c,i)=>mix(c,[243,236,211][i],strength));
      if(v>ridge)rgb=[166+8*mist,179+6*mist,166+8*mist];
      if(v>closer)rgb=[127+9*mist,156+7*mist,148+6*mist];
      if(v>.982)rgb=[158,185,170];
      const offset=3*(y*width+x);
      for(let c=0;c<3;c++)pixels[offset+c]=Math.round(rgb[c]);
    }
  }
  return pixels;
}
