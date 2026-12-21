// Rasterize the original game mesh into the cached hand view or an inventory portrait.
// An inverse-depth buffer keeps rails, the fingers and negative space in the correct order.
const steel = 0, polymer = 1, wood = 2, glass = 3, fabric = 4, leather = 5, paint = 6;
function surface(name) {
  if (/lens|glass|opticGlass/i.test(name)) return glass;
  if (/wood|walnut|grain|birch|maple/i.test(name)) return wood;
  if (/cloth|fabric|weave/i.test(name)) return fabric;
  if (/palm|glove|leather|stitch/i.test(name)) return leather;
  if (name.startsWith("finish-") || name === "light" || name === "tritium") return paint;
  if (/polymer|inset|rubber|grip|recess|stock|seam|graphite/i.test(name)) return polymer;
  return steel;
}

function noise(x,y) {
  let a = Math.imul(x,374761393) + Math.imul(y,668265263);
  a = Math.imul(a ^ (a >>> 13),1274126177);
  return ((a ^ (a >>> 16))>>>0) / 4294967296 - .5;
}

const saturate = value => Math.max(0, Math.min(1,value));

function faceLight(a,b,c,side) {
  const ax=b[0]-a[0], ay=b[1]-a[1], az=b[2]-a[2];
  const bx=c[0]-a[0], by=c[1]-a[1], bz=c[2]-a[2];
  let x=ay*bz-az*by, y=az*bx-ax*bz, z=ax*by-ay*bx;
  const facing=side ? -x+.13*y-.064*z : -.56*x+.42*y-z;
  const norm=(facing<0?-1:1)/(Math.sqrt(x*x+y*y+z*z)||1);
  x*=norm;y*=norm;z*=norm;
  const sky = saturate(y*.65+.39);
  const softbox = Math.max(0,.81*y-.51*x+.29*z);
  const edge = Math.max(0,.52*x+.79*y-.32*z);
  const fresnel = 1-saturate(facing*norm*(side ? .99 : .819));
  const highlight = Math.pow(softbox,15)*62 + Math.pow(edge,12)*58 +
    Math.pow(Math.max(0,.975*y-.22*x),28)*27 + fresnel*fresnel*17;
  return [.27+.39*sky+.37*softbox+.26*edge, highlight, sky];
}

// Adjacent rings of a glove share their point objects. Blend their lighting
// across the fabric while retaining hard edges on the metal and sight plates.
function gloveLighting(mesh) {
  const lights=new Map();
  for(const {indices} of mesh.faces) {
    const [a,b,c]=indices;
    const [sun]=faceLight(mesh.vertices[a],mesh.vertices[b],mesh.vertices[c],false);
    for(const index of indices) {
      const point=mesh.vertices[index];
      const l=lights.get(point) ?? {sum:0,faces:0};
      l.sum+=sun; l.faces++;
      lights.set(point,l);
    }
  }
  return mesh.vertices.map(p=>{
    const {sum,faces}=lights.get(p);
    return sum/faces;
  });
}

// A large, thin triangle may cover only a few pixels of each scanline.
// Intersect the three barycentric half planes before testing the pixels.
// Round outward so boundary coverage still comes from the original test.
function span(u,v,du,dv,width) {
  let lo=0,hi=width;
  if (du>0) lo=Math.max(lo,(-1e-6-u)/du);
  else if (du<0) hi=Math.min(hi,(-1e-6-u)/du);
  if (dv>0) lo=Math.max(lo,(-1e-6-v)/dv);
  else if (dv<0) hi=Math.min(hi,(-1e-6-v)/dv);
  const slope=du+dv;
  if (slope<0) lo=Math.max(lo,(1.000001-u-v)/slope);
  else if (slope>0) hi=Math.min(hi,(1.000001-u-v)/slope);
  return [Math.max(0,Math.floor(lo)-1),Math.min(width,Math.ceil(hi)+2)];
}

// Separate the hot scan converter from the once-per-face material work.
function drawFace(points,indices,smooth,sun,highlight,r,g,b,kind,color,buffer) {
  const {width,height,depth,pixels,kinds}=buffer;
  const a = points[indices[0]];
  for(let j=2; j<indices.length; j++){
    const p=points[indices[j-1]], q=points[indices[j]];
    const x1=p[0]-a[0], y1=p[1]-a[1], x2=q[0]-a[0], y2=q[1]-a[1];
    const det=x1*y2-x2*y1;
    if (Math.abs(det)<1e-6) continue;
    const top=Math.max(0,Math.ceil(Math.min(a[1],p[1],q[1])-.5));
    const bottom=Math.min(height,Math.ceil(Math.max(a[1],p[1],q[1])-.5));
    const left=Math.max(0,Math.ceil(Math.min(a[0],p[0],q[0])-.5));
    const right=Math.min(width,Math.ceil(Math.max(a[0],p[0],q[0])-.5));
    if (left>=right || top>=bottom) continue;
    const du=y2/det,dv=-y1/det;
    const z=a[2], dzU=p[2]-z, dzV=q[2]-z;
    const base=smooth ? smooth[indices[0]] : 0;
    const deltaU=smooth ? smooth[indices[j-1]]-base : 0;
    const deltaV=smooth ? smooth[indices[j]]-base : 0;
    for(let y=top;y<bottom;y++){
      const dy=y+.5-a[1], dx=left+.5-a[0];
      let u=dx*du-dy*x2/det, v=dx*dv+dy*x1/det;
      let start=left,end=right;
      if (right-left>48) {
        const [skip,stop]=span(u,v,du,dv,right-left);
        start+=skip; end=left+stop;
        u+=du*skip; v+=dv*skip;
      }
      for(let x=start, i=y*width+x; x<end; x++,i++,u+=du,v+=dv){
        if(u< -1e-6 || v< -1e-6 || u+v>1.000001) continue;
        const d=z+u*dzU+v*dzV;
        if(d>depth[i]+.000001) continue;
        depth[i]=d;
        if(smooth) {
          const light=(base+u*deltaU+v*deltaV)*.88+sun*.12;
          pixels[i]=0xff000000 | (r*light+highlight) | (g*light+highlight+2)<<8 | (b*light+highlight+4)<<16;
        } else pixels[i]=color | 0xff000000;
        kinds[i]=kind;
      }
    }
  }
}

// Scan conversion in pixel centers handles both the mesh caps and curved strips.
function raster(mesh,materials,project,side,buffer) {
  const points=mesh.vertices.map(project);
  const smooth=mesh.id==="operator-gloves" ? gloveLighting(mesh) : null;
  const colors=new Map();
  for (const {material,indices} of mesh.faces) {
    let swatch=colors.get(material);
    if (!swatch) {
      const hex=parseInt(materials[material].color.slice(1),16);
      swatch=[hex>>16,hex>>8&255,hex&255,surface(material)];
      colors.set(material,swatch);
    }
    const [r,g,b,kind]=swatch;
    const [sun,reflection,sky]=faceLight(mesh.vertices[indices[0]],mesh.vertices[indices[1]],mesh.vertices[indices[2]],side);
    const highlight=reflection*(kind===steel ? 1 : kind===wood ? .44 : kind===glass ? 1.6 : .21);
    const k=kind===paint ? .52+.6*sun : kind===wood ? .22+sun*.87 : sun;
    const cold = kind===wood || kind===paint ? 0 : sky*6;
    const color=Math.min(255, r*k+highlight*.91) |
      Math.min(255,g*k+highlight+cold*.5)<<8 | Math.min(255,b*k+highlight*1.1+cold)<<16;
    drawFace(points,indices,smooth,sun,highlight,r,g,b,kind,color,buffer);
  }
}

// Contact shadows at three radii, glints on proud edges and grain in the local
// projection. Only evaluated on a cache miss, never for a walking or recoil frame.
function finish(buffer,scale,side) {
  const {width,height,pixels,radius}=buffer;
  const data=new Uint8ClampedArray(pixels.buffer);
  const near = 1.75/scale;
  const mid=near*radius, far=mid*2.6;
  const probes=[-1,1,-width,width];
  for(let y=0;y<height;y++) finishRow(y,buffer,data,near,mid,far,probes,side);
}

function finishRow(row,buffer,data,near,mid,far,probes,side) {
  const {width,field,pixels,kinds,radius,margin,originX,originY}=buffer;
  // A cropped reload layer keeps the same material coordinates as the
  // assembled weapon. Only the depth and color indices are local.
  const y=row+originY, end=(row+1)*width;
  for(let i=row*width,x=originX; i<end; i++,x++){
    if(!pixels[i]) continue;
    const at=i+margin;
    const d=field[at], kind=kinds[i], grain=noise(x,y);
    const stripe=side ? y+x*.035 : y-x*.57;
    let occlusion=0, glint=0;
    for(let j=0; j<4; j++){
      const offset=probes[j], gap=field[at+offset]-d;
      if(gap>near) glint+=j===2 ? 16 : j===0 ? 9 : 3;
      if(gap< -near) occlusion+=.10;
      if(field[at+offset*radius]<d-mid) occlusion+=.061;
      if(field[at+offset*radius*3]<d-far) occlusion+=.048;
    }
    let sheen=grain*7;
    let tone=1-occlusion;
    if(kind===steel) {
      const brush=noise(x>>4,Math.floor(stripe));
      sheen+=glint*(.95+grain)+brush*6;
      sheen+=7*Math.sin(x*.016+stripe*.027)+3*Math.sin(x*.062+stripe*.009);
      if(brush>.484 && grain>-.16) sheen+=21;
    } else if (kind===wood) {
      const curl=stripe+.044*x+Math.sin(x*.039)*3+Math.sin(x*.12+y*.051)*1.35;
      const streak=Math.sin(curl*1.9+noise(x>>4,y>>3)*1.4);
      tone*=1+.06*streak+.085*Math.sin(curl*.41)+.15*noise(x>>4,Math.floor(curl));
      sheen+=glint*.59;
    } else if (kind===glass){
      const f=.5+.5*Math.sin(.07*x+.14*y);
      const n=i*4;
      data[n]=10+17*f+glint;
      data[n+1]=20+62*f*f+glint;
      data[n+2]=33+69*f*f+glint;
      continue;
    } else if (kind===leather || kind===fabric){
      sheen+=grain*10+glint*.45;
      if(kind===fabric) sheen+=((x+y*2)&3)===1 ? 5 : -2;
      else sheen+=3*noise(x>>1,y>>1);
    } else {
      sheen+=glint*.55;
    }
    const n=i*4;
    data[n]=data[n]*tone+sheen;
    data[n+1]=data[n+1]*tone+sheen;
    data[n+2]=data[n+2]*tone+sheen;
  }
}

export function photograph(parts,project,width,height,scale,side=false,originX=0,originY=0) {
  // Pad the depth field once. Out-of-range shadow and glint probes used
  // to return undefined. NaN preserves their comparisons at the boundary.
  const radius=Math.max(2,Math.round(.006*scale)), margin=width*radius*3;
  const field=new Float32Array(width*height+2*margin);
  field.fill(NaN,0,margin);
  field.fill(NaN,margin+width*height);
  const depth=field.subarray(margin,margin+width*height).fill(Infinity);
  const buffer={width,height,pixels:new Uint32Array(width*height),
    depth,field,margin,radius,originX,originY,kinds:new Uint8Array(width*height)};
  for (const part of parts) raster(part.mesh,part.materials,project,side,buffer);
  finish(buffer,scale,side);
  return {width,height,pixels:new Uint8ClampedArray(buffer.pixels.buffer)};
}


// Orthographic catalogue view with a small lift to reveal the top plates.
// Area average in premultiplied alpha to keep dark edges clean over any HUD.
export function portrait(art,width,height) {
  const samples = width<=320 ? 3 : width<=720 ? 2 : 1;
  const w=width*samples, h=height*samples;
  const side=([x,y,z])=>[z-.064*x,-y+.13*x-.015*z,x-.13*y+.064*z];
  let left=Infinity, top=Infinity, right=-Infinity, bottom=-Infinity;
  for (const p of art.mesh.vertices) {
    const [u,v]=side(p);
    left=Math.min(u,left); right=Math.max(u,right);
    top=Math.min(v,top); bottom=Math.max(v,bottom);
  }
  const scale=Math.min(.955*w/(right-left),.913*h/(bottom-top));
  const project=p=>{
    const [u,v,d]=side(p);
    return [w/2+scale*(u-(left+right)/2),h/2+scale*(v-(top+bottom)/2),d];
  };
  const view=photograph([art],project,w,h,scale,true);
  if (samples===1) return view;
  const pixels=new Uint8ClampedArray(width*height*4), data=view.pixels;
  for(let y=0, n=0;y<h;y+=samples) {
    for(let x=0;x<w;x+=samples,n+=4) {
      let r=0,g=0,b=0,count=0;
      for(let j=0;j<samples;j++) {
        for(let k=0,i=((y+j)*w+x)*4;k<samples;k++,i+=4) {
          if(!data[i+3]) continue;
          r+=data[i]; g+=data[i+1]; b+=data[i+2]; count++;
        }
      }
      if(!count) continue;
      pixels[n]=r/count; pixels[n+1]=g/count; pixels[n+2]=b/count;
      pixels[n+3]=255*count/(samples*samples);
    }
  }
  return {width,height,pixels};
}
