import {face} from "../../depot/geometry.js";

// Stencil the existing surfaces, including the shadows across the pale tile.
// Clip convex ink shapes out of a face in order, preserving its winding and
// plane. No transparent overlay, offset or additional depth at the cabinet.
const ink="ptNight",jade="ptTurquoise",mint="ptMint",gold="ptGold",cream="ptIvory";
const area=ps=>ps.reduce((sum,[x,y],i)=>{
  const [a,b]=ps[(i+1)%ps.length];
  return sum+x*b-y*a;
},0);
function split(poly,a,b){
  const distance=([u,v])=>(b[0]-a[0])*(v-a[1])-(b[1]-a[1])*(u-a[0]);
  const sides=[[],[]];
  for(let i=0;i<poly.length;i++){
    const p=poly[i],q=poly[(i+1)%poly.length];
    const h=distance(p),k=distance(q);
    sides[h>=0?0:1].push(p);
    if((h<0)!==(k<0)){
      const t=h/(h-k),at=[p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1])];
      sides[0].push(at);sides[1].push(at);
    }
  }
  return sides;
}
function paint(m,f,u,v,marks){
  const original=f.indices.map(i=>m.vertices[i]);
  const plane=3-u-v;
  if(!original.every(p=>p[plane]===original[0][plane]))throw Error("Curved paint surface");
  let bare=[original.map(p=>[p[u],p[v]])];
  const patches=[];
  for(const [colour,shape] of marks){
    const stamp=area(shape)>0?shape.slice():shape.slice().reverse();
    // Cut across narrow ends first to keep the remaining paintwork local.
    const lengths=stamp.map(([x,y],i)=>{
      const [a,b]=stamp[(i+1)%stamp.length];
      return Math.hypot(x-a,y-b);
    });
    stamp.push(...stamp.splice(0,lengths.indexOf(Math.min(...lengths))));
    const next=[];
    for(const piece of bare){
      let core=piece;
      const rim=[];
      for(let i=0;i<stamp.length&&core.length;i++){
        const [cut,rest]=split(core,stamp[i],stamp[(i+1)%stamp.length]);
        core=cut;
        if(Math.abs(area(rest))>1e-9)rim.push(rest);
      }
      if(Math.abs(area(core))>1e-9){
        patches.push([colour,core]);
        next.push(...rim);
      }else next.push(piece);
    }
    bare=next;
  }
  if(!patches.length)return;
  const put=(colour,ps)=>{
    const pts=ps.filter(([x,y],i)=>{
      const [a,b]=ps[(i+1)%ps.length];
      return Math.hypot(x-a,y-b)>1e-8;
    });
    if(pts.length<3)return;
    face(m,colour,pts.map(([x,y])=>{
      const p=original[0].slice();p[u]=x;p[v]=y;
      return p;
    }));
  };
  m.faces.splice(m.faces.indexOf(f),1);
  for(const [colour,piece] of patches)put(colour,piece);
  for(const piece of bare)put(f.material,piece);
}

function stencil(){
  const marks=[];
  const stamp=(colour,...ps)=>marks.push([colour,ps]);
  const bar=(c,l,b,r,t)=>stamp(c,[l,b],[r,b],[r,t],[l,t]);
  function sprig(base,length,width,pairs,at){
    const stem=(c,...ps)=>stamp(c,...ps.map(([u,v])=>at(base+u*length,v*width)));
    stem(gold,[.67,0],[.828,-.32],[1,0],[.828,.32]);
    for(let j=0;j<pairs;j++){
      const a=.028+j*.564/pairs,b=a+.427/pairs;
      const h=1-j*.35/pairs;
      for(const k of [-1,1]){
        stem(j%2?mint:jade,[a+.125,k*.092],[b+.124,k*.12],[b,k*h],[a,k*h*.73]);
      }
    }
    stem(cream,[0,-.045],[.73,-.045],[.73,.045],[0,.045]);
  }
  return {marks,stamp,bar,sprig};
}

function tiles(models){
  const index=models.findIndex(m=>m.id==="cloudbell-glass-seed-hall");
  const base=models[index];
  const hall={...base,vertices:base.vertices.slice(),faces:base.faces.slice(),floorFaces:base.faces};
  models[index]=hall;
  const {marks,stamp,sprig}=stencil();
  for(const [colour,size] of [[cream,.17],[gold,.39],[ink,.54]]){
    stamp(colour,[8-size,3],[8,3+size*1.23],[8+size,3],[8,3-size*1.23]);
  }
  // A bed label enlarged into a path. The two cut sprays grow out from
  // the seed at (8,3), one towards the arch, the other towards the bell.
  for(const side of [-1,1]){
    const angle=side>0?0:Math.atan2(-3,-8);
    const c=Math.cos(angle),s=Math.sin(angle);
    const at=(u,v)=>[8+u*c-v*s,3+u*s+v*c];
    const end=side>0?3.78:5.85;
    sprig(.63,end-.78,.42,side>0?4:5,at);
    for(const k of [-1,1]){
      stamp(gold,at(.77,k*.52),at(end-.5,k*.52),at(end-.42,k*.484),at(.79,k*.484));
    }
    stamp(ink,at(.21,0),at(.78,-.58),at(end-.41,-.58),at(end,0),at(end-.41,.58),at(.78,.58));
  }

  for(const f of hall.faces.slice()){
    if(f.material!=="seedTile"&&f.material!=="seedTileShade")continue;
    paint(hall,f,0,2,marks);
  }
}

function cabinet(models){
  const m=models.find(m=>m.id==="frontline-screen-1");
  for(const f of m.faces.slice()){
    if(f.material!=="flSteel")continue;
    const ps=f.indices.map(i=>m.vertices[i]);
    const {marks,bar,sprig}=stencil();
    if(ps.every(p=>Math.abs(p[2])===.4925&&p[2]===ps[0][2])){
      // Local -X is north on both long faces. Leave the gauges and tank
      // glazing untouched. The same yellow bud always points to the turn.
      sprig(-.447,.91,.041,4,(u,v)=>[-u,.947+v]);
      bar(ink,-.485,.900,.485,.994);
      paint(m,f,0,1,marks);
    }else if(ps.every(p=>Math.abs(p[2])===.454&&p[2]===ps[0][2])){
      sprig(-.175,.346,.049,3,(u,v)=>[-.226-u,.807+v]);
      bar(ink,-.414,.752,-.064,.862);
      paint(m,f,0,1,marks);
    }else if(ps.every(p=>Math.abs(p[0]+.4965)<1e-8)){
      sprig(.01,.213,.246,2,(u,v)=>[v,.651+u]);
      bar(ink,-.344,.655,.344,.871);
      paint(m,f,2,1,marks);
    }
  }
}

export function withWayfern(scene){
  return {...scene,fitPressure(models){
    scene.fitPressure(models);
    tiles(models);
    cabinet(models);
  }};
}
