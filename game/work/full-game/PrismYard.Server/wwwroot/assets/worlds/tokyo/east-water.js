// The curb-facing edge absorbs more rain than the sheltered edge at the riser.
// The source outline is the existing Tokyo puddle, in world-space x/z metres.
function waterRipples(columns,height){
  // Follow the real banks even at the shallow ends. The two incomplete
  // crescents start under the canopy lip and die out before the far edge.
  const left=columns[0].x,right=columns.at(-1).x,span=right-left;
  function surface(u,v){
    const x=left+u*span;
    const end=columns.findIndex(c=>c.x>=x),a=columns[end-1],b=columns[end];
    const ratio=(x-a.x)/(b.x-a.x);
    const bank=a.nearZ+ratio*(b.nearZ-a.nearZ),rim=a.farZ+ratio*(b.farZ-a.farZ);
    return [x,height+.0012,bank+v*(rim-bank)];
  }
  const facets=[];
  function crescent(u,v,r,from,to){
    const slices=12;
    for(let i=0;i<slices;i++){
      function pin(t,inner){
        const angle=from+(to-from)*t;
        const width=inner ? .043*Math.sin(Math.PI*t) : 0;
        return surface(u+Math.cos(angle)*(r-width)/span,v+Math.sin(angle)*(r-width)*.92);
      }
      const a=i/slices,b=(i+1)/slices;
      const points=[pin(a,false),pin(b,false),pin(b,true),pin(a,true)];
      const phase=from+(to-from)*(i+.5)/slices;
      facets.push({points,x:points[0][0],z:points[0][2],tiltX:Math.cos(phase)*.23-.10,
        tiltZ:Math.sin(phase)*.19-.35});
    }
  }
  crescent(.28,.55,.16,-2.55,.47);
  crescent(.28,.55,.30,-2.93,.24);
  crescent(.68,.49,.20,.33,2.79);
  crescent(.68,.49,.32,1.62,3.59);
  return facets;
}

function createThresholdMoisture(columns, waterHeight, sunDirection) {
  const near = columns.map(({x,nearZ}) => [x,nearZ]);
  const far = columns.map(({x,farZ}) => [x,farZ]);
  const left = near[0][0], right = near.at(-1)[0];
  const centerX = (left+right)/2;
  const halfWidth = (right-left)/2;
  const y = waterHeight-.0004;
  function shorePoint([x,z], exposed) {
    const u = (x-centerX)/halfWidth;
    const drainage = .82+.16*Math.sin(x*5.3)+.08*Math.cos(x*11.1);
    return {x,z,dx:.50*u**3,
      dz:exposed ? -drainage*(1-.45*u*u) : .045+.025*Math.cos(x*4.3)};
  }
  const boundary = near.map(p=>shorePoint(p,true)).concat(far.reverse().map(p=>shorePoint(p,false)));
  const at = (p,t) => [p.x+t*p.dx,y,p.z+t*p.dz];
  const colour = [31,41,44], sky = [173,188,187];
  const widths = [0,.10,.26,.46,.68,.86,1];
  const absorb = [.43,.385,.305,.205,.105,.04];
  const patches = [];
  for(let edge=0;edge<boundary.length;edge++) {
    const a=boundary[edge],b=boundary[(edge+1)%boundary.length];
    for(let band=0;band<absorb.length;band++) {
      const inner=widths[band],outer=widths[band+1];
      const points=[at(a,inner),at(b,inner),at(b,outer),at(a,outer)];
      const x=points.reduce((sum,p)=>sum+p[0],0)/4;
      const z=points.reduce((sum,p)=>sum+p[2],0)/4;
      const saturation=absorb[band]*(.95+.05*Math.sin(x*4.7+z*7.1));
      patches.push({points,x,z,saturation,
        // The broad sheen belongs to shallow, differently tilted grains.
        // Its break-up remains fixed to the paving as the observer moves.
        tiltX:-.18+.082*Math.sin(x*3.46+z*2.29),
        tiltZ:-.39+.081*Math.cos(x*2.98-z*1.41)});
    }
  }
  const sunLength=Math.hypot(...sunDirection);
  const [lx,ly,lz]=sunDirection.map(v=>v/sunLength);
  const ripples=waterRipples(columns,waterHeight);
  let last;
  return function thresholdMoisture(camera,eye) {
    if(last?.x===camera.x && last.z===camera.z && last.eye===eye)return last.faces;
    function sheenAt(patch) {
      const vx=camera.x-patch.x,vy=eye-y,vz=camera.z-patch.z;
      const length=Math.hypot(vx,vy,vz);
      const hx=lx+vx/length,hy=ly+vy/length,hz=lz+vz/length;
      const normalLength=Math.hypot(patch.tiltX,1,patch.tiltZ);
      const alignment=(patch.tiltX*hx+hy+patch.tiltZ*hz)/(normalLength*Math.hypot(hx,hy,hz));
      const grazing=1-vy/length;
      return Math.max(0,alignment)**89*grazing*grazing;
    }
    const damp=patches.map(patch=>{
      const sheen=.47*sheenAt(patch);
      const color=colour.map((v,i)=>Math.round(v+sheen*(sky[i]-v)));
      return {points:patch.points,color,opacity:patch.saturation};
    });
    const glints=ripples.map(ripple=>({points:ripple.points,color:sky,opacity:.085+.47*Math.sqrt(sheenAt(ripple))}));
    const faces={damp,glints};
    last={x:camera.x,z:camera.z,eye,faces};
    return faces;
  };
}

let prepared;
export function eastWaterFaces(camera,eye,threshold,context={}) {
  const {faces,height,bounds}=threshold;
  if(!faces.length || eye<=height)return faces;
  if(prepared?.input===faces && prepared.x===camera.x && prepared.z===camera.z && prepared.eye===eye)
    return prepared.output;
  // At the water plane each x cut has a near and a far bank. Door and pier
  // reflections sit slightly above the plane and must not shape the apron.
  const byX=new Map();
  for(const face of faces) {
    if(!face.points.every(p=>Math.abs(p[1]-height)<.0001))continue;
    for(const [x,,z] of face.points) {
      if(x<bounds.minX-.01 || x>bounds.maxX+.01 || z<bounds.minZ-.01 || z>bounds.maxZ+.01)continue;
      let column=byX.get(x);
      if(!column){column={x,nearZ:z,farZ:z};byX.set(x,column);}
      column.nearZ=Math.min(column.nearZ,z);
      column.farZ=Math.max(column.farZ,z);
    }
  }
  if(byX.size<2)return faces;
  const columns=[...byX.values()].sort((a,b)=>a.x-b.x);
  const sun=context.sunDirection??context.lighting?.direction??[-.42,.82,.38];
  const key=[height,...sun,...columns.flatMap(c=>[c.x,c.nearZ,c.farZ])].join("/");
  if(prepared?.key!==key)prepared={key,moisture:createThresholdMoisture(columns,height,sun)};
  const {damp,glints}=prepared.moisture(camera,eye);
  const output=damp.concat(faces,glints);
  Object.assign(prepared,{input:faces,x:camera.x,z:camera.z,eye,output});
  return output;
}
