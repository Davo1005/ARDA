const finishes = {
  limestone: [.86,.08], "brushed-metal": [.34,.48], "wet-tile": [.24,.38], glass: [.16,.45]
};
const proceduralTiles = new Map();
const atlases = new Map();
let lightLookups = new WeakMap();
const unit = (value,fallback) => Number.isFinite(value) ? Math.min(1,Math.max(0,value)) : fallback;
const stockFinishes = new Map();
const buildingFabric = [
  {match:/timber|wood|plank|cedar|pinewood|walnut|oakbeam|oakfloor|floorboard|woodgrain/i, kind:"timber", metres:2.4, strength:.79, roughness:.78, specular:.11},
  {match:/granite|stone|basalt|tuff|mortar|brick|concrete|asphalt|pavement|cobble|paving|slate/i, kind:"aggregate", metres:2.9, strength:.72, roughness:.91, specular:.07},
  {match:/plaster|stucco|chalkwall|firstWall|secondWall|renderWall|limewash/i, kind:"plaster", metres:3.6, strength:.61, roughness:.92, specular:.04},
  {match:/earth|loam|gravel|soil|sandbed|firstFloor|secondFloor/i, kind:"earth", metres:4.1, strength:.75, roughness:.94, specular:.035},
  {match:/cloth|canvas|linen|burlap|tarpaulin/i, kind:"cloth", metres:.8, strength:.48, roughness:.93, specular:.04},
  {match:/paintsteel|paintedmetal/i, kind:"brushed-metal", metres:1.7, strength:.27, roughness:.54, specular:.23},
  {match:/iron|steel|copper|brass|bronze|zinc|aluminium|aluminum|galvanized|patina|metal/i, kind:"brushed-metal", metres:1.3, strength:.45, roughness:.36, specular:.44},
  {match:/glass|glazed|wetTile|ceramic/i, kind:"glass", metres:1.8, strength:.34, roughness:.24, specular:.33}
];

function architecturalFinish(id) {
  // Preserve the deliberate flat paint and contrasting strokes in reading exhibits.
  if(/glyph|letter|numeral|ink|sign|staff|mark|dial|chart|socket|notch/i.test(id))return null;
  const fabric=buildingFabric.find(candidate=>candidate.match.test(id));
  if(!fabric)return null;
  if(!stockFinishes.has(fabric))stockFinishes.set(fabric,{...fabric,tile:fallbackTile(fabric.kind),inferred:true});
  return stockFinishes.get(fabric);
}

// Keep one repeating cell per texture so filtering cannot bleed into adjacent materials.
function readTile(rgba, size) {
  const means=[0,0,0];
  for(let i=0;i<rgba.length;i+=4)for(let c=0;c<3;c++)means[c]+=rgba[i+c];
  const mean=means.map(sum=>Math.max(.08,sum/(255*size*size)));
  const levels=[];
  let values=new Uint8Array(size*size), width=size;
  for(let i=0;i<values.length;i++){
    const p=i*4;
    // An authored luminance ratio preserves the base material colour in both paths.
    const lum=(.2126*rgba[p]/mean[0]+.7152*rgba[p+1]/mean[1]+.0722*rgba[p+2]/mean[2])/255;
    values[i]=Math.round(128*Math.min(1.75,Math.max(.4,lum)));
  }
  while(true){
    levels.push({size:width,values});
    if(width===1)break;
    const half=width/2, next=new Uint8Array(half*half);
    for(let y=0;y<half;y++)for(let x=0;x<half;x++){
      const p=2*(y*width+x);
      next[y*half+x]=(values[p]+values[p+1]+values[p+width]+values[p+width+1]+2)>>2;
    }
    width=half;values=next;
  }
  return levels;
}

function tileCanvas(size) {
  const canvas=document.createElement("canvas");
  canvas.width=canvas.height=size;
  return canvas.getContext("2d",{willReadFrequently:true});
}

function grainAt(x,y) {
  let h=Math.imul(x+457,0x1f1f1f1f)^Math.imul(y+109,0x7feb352d);
  h=Math.imul(h^(h>>>16),0x85ebca6b);
  return ((h^(h>>>13))>>>0)/4294967295-.5;
}

function mottling(u,v,columns,rows=columns) {
  const x=u*columns,y=v*rows,i=Math.floor(x),j=Math.floor(y);
  const nextI=(i+1)%columns,nextJ=(j+1)%rows;
  let fx=x-i,fy=y-j;
  fx=fx*fx*(3-2*fx);fy=fy*fy*(3-2*fy);
  const low=grainAt(i,j)*(1-fx)+grainAt(nextI,j)*fx;
  const high=grainAt(i,nextJ)*(1-fx)+grainAt(nextI,nextJ)*fx;
  return low*(1-fy)+high*fy;
}

function fallbackTile(kind) {
  if(proceduralTiles.has(kind))return proceduralTiles.get(kind);
  const size=128, pixels=new Uint8ClampedArray(size*size*4);
  for(let y=0;y<size;y++)for(let x=0;x<size;x++){
    const u=x*Math.PI*2/size, v=y*Math.PI*2/size;
    const grain=grainAt(x,y);
    let detail;
    const drift=mottling(x/size,y/size,4), grit=mottling(x/size,y/size,13);
    if(kind==="timber"){
      const growth=36*v+3.0*Math.sin(u)+1.8*Math.sin(2*u+v)+.65*Math.sin(5*u-2*v);
      detail=13*drift+5*Math.sin(3*v+Math.sin(u))+10*Math.sin(growth)-12*Math.pow(.5+.5*Math.cos(2*growth),8)+8*grain;
    }else if(kind==="aggregate")detail=24*drift+13*grit+34*grain;
    else if(kind==="plaster")detail=15*drift+12*grit+21*grain;
    else if(kind==="earth")detail=26*drift+18*grit+24*grain;
    else if(kind==="cloth")detail=13*Math.sin(24*u+.22*Math.sin(v))+9*Math.cos(24*v+.21*Math.sin(u))+11*drift+9*grain;
    else if(kind==="brushed-metal")detail=13*mottling(x/size,y/size,3,57)+9*drift+8*grain;
    else if(kind==="glass")detail=9*Math.sin(2*u+v)+3*grain;
    else if(kind==="wet-tile")detail=13*Math.cos(2*u+Math.sin(v))+9*Math.sin(3*v-u)+4*grain;
    else detail=12*Math.cos(3*v+.7*Math.sin(u))+15*grain+5*Math.sin(9*v+2*u);
    const p=4*(y*size+x);
    pixels[p]=pixels[p+1]=pixels[p+2]=128+detail;pixels[p+3]=255;
  }
  const tile=readTile(pixels,size);
  proceduralTiles.set(kind,tile);
  return tile;
}

function loadAtlas(url, across=2) {
  const key=across+":"+url;
  if(atlases.has(key))return atlases.get(key);
  const atlas={tiles:null};
  atlases.set(key,atlas);
  const image=new Image();
  if(across===1){
    let retried=false;
    image.onerror=()=>{
      if(retried){atlases.delete(key);return;}
      retried=true;
      setTimeout(()=>{image.src=url;},1000);
    };
  }
  image.onload=()=>{
    const w=image.naturalWidth/across, h=image.naturalHeight/across;
    const side=Math.min(w,h);
    if(side<1)return;
    const size=2**Math.floor(Math.log2(side)), ctx=tileCanvas(size);
    atlas.tiles=Array.from({length:across*across},(_,i)=>{
      ctx.drawImage(image,(i%across)*w,Math.floor(i/across)*h,w,h,0,0,size,size);
      return readTile(ctx.getImageData(0,0,size,size).data,size);
    });
  };
  image.src=url;
  return atlas;
}

export function sceneSurfaces(scene, depotAtlasMaterials) {
  const result=new Map();
  for(const [id,material] of Object.entries(scene.materials)){
    const surface=material.surface;
    if(!surface || !Object.hasOwn(finishes,surface.kind)){
      const inferred=!depotAtlasMaterials?.has(id) && architecturalFinish(id);
      if(inferred)result.set(id,inferred);
      continue;
    }
    const {kind,cell}=surface, [roughness,specular]=finishes[kind];
    const fallback=fallbackTile(kind);
    const url=scene.surfaceAtlas?.url;
    const atlas=url && typeof Image!=="undefined" && Number.isInteger(cell) && cell>=0 && cell<4 ? loadAtlas(url) : null;
    const detail=surface.tileUrl && typeof Image!=="undefined" ? loadAtlas(surface.tileUrl,1) : null;
    result.set(id,{
      metres:Number.isFinite(surface.metres)&&surface.metres>0 ? surface.metres : 1,
      strength:unit(surface.strength,.65), roughness:unit(surface.roughness,roughness),
      specular:unit(surface.specular,specular), get tile(){return detail?.tiles?.[0] ?? atlas?.tiles?.[cell] ?? fallback;}
    });
  }
  return result;
}

// Project the scene onto a plane perpendicular to the sun's rays. A query then
// needs just one grid cell and a height test, including under sloping roofs.
export function createSceneLightLookup(scene) {
  if(lightLookups.has(scene))return lightLookups.get(scene);
  const [dx,dy,dz]=scene.lighting.direction;
  if(dy<=.001)return ()=>1;
  // One-metre cells keep dense streets from testing distant triangles.
  // Numeric columns also avoid building a string for every light sample.
  const cells=new Map(), meshes=new Map(scene.meshes.map(m=>[m.id,m]));
  const ambient=parseInt(scene.lighting.ambient.slice(1),16);
  const inShade=.35+.35*((ambient>>16)*.2126+((ambient>>8)&255)*.7152+(ambient&255)*.0722)/255;
  for(const instance of scene.instances){
    const mesh=meshes.get(instance.mesh), [sx,sy,sz]=instance.scale, [tx,ty,tz]=instance.position;
    const c=Math.cos(instance.rotationY),s=Math.sin(instance.rotationY);
    const points=mesh.vertices.map(([x,y,z])=>{
      const height=ty+sy*y;
      return [tx+c*x*sx+s*z*sz-height*dx/dy,tz-s*x*sx+c*z*sz-height*dz/dy,height];
    });
    for(const {indices} of mesh.faces){
      const a=points[indices[0]];
      for(let i=1;i<indices.length-1;i++){
        const b=points[indices[i]],d=points[indices[i+1]];
        if(Math.max(a[2],b[2],d[2])<=0)continue;
        const bx=b[0]-a[0],bz=b[1]-a[1],ex=d[0]-a[0],ez=d[1]-a[1],det=bx*ez-bz*ex;
        if(Math.abs(det)<1e-7)continue;
        const face={a,bx,bz,ex,ez,inv:1/det,by:b[2]-a[2],ey:d[2]-a[2]};
        const minX=Math.floor(Math.min(a[0],b[0],d[0])),maxX=Math.floor(Math.max(a[0],b[0],d[0]));
        const minZ=Math.floor(Math.min(a[1],b[1],d[1])),maxZ=Math.floor(Math.max(a[1],b[1],d[1]));
        for(let x=minX;x<=maxX;x++){
          let column=cells.get(x);
          if(!column)cells.set(x,column=new Map());
          for(let z=minZ;z<=maxZ;z++){
            let faces=column.get(z);
            if(!faces)column.set(z,faces=[]);
            faces.push(face);
          }
        }
      }
    }
  }
  const exposure=(x,z,height=1.33)=>{
    const u=x-height*dx/dy,v=z-height*dz/dy;
    const faces=cells.get(Math.floor(u))?.get(Math.floor(v));
    if(faces)for(const f of faces){
      const du=u-f.a[0],dv=v-f.a[1];
      const p=(du*f.ez-dv*f.ex)*f.inv,q=(f.bx*dv-f.bz*du)*f.inv;
      if(p>=0 && q>=0 && p+q<=1 && f.a[2]+p*f.by+q*f.ey>height+.055)return inShade;
    }
    return 1;
  };
  // ArenaView and its renderer ask for the same grid while setting up a
  // scene. Keep that handoff cheap. Imported scenes can live for the whole
  // session, so drop the previous entry even if its scene is still loaded.
  // Active renderers hold their own exposure function.
  lightLookups=new WeakMap();
  lightLookups.set(scene,exposure);
  return exposure;
}
