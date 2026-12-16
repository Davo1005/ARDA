import {box, face, instance, mesh, strut} from "../depot/geometry.js";
import {arenaScenicViews} from "./arena-scenic-views.js";

export function addScenicDetail(scene,key,position,colours,draw) {
  const model=mesh(key+"-scenic-detail");
  const paint=name=>key+"-detail-"+name;
  const palette=Object.fromEntries(Object.entries(colours).map(([name,color])=>[paint(name),{color}]));
  const panel=(name,points)=>face(model,paint(name),points);
  const block=(name,x,y,z,w,h,d)=>box(model,paint(name),x,y,z,w,h,d);
  const bar=(name,a,b,w,d=w)=>strut(model,paint(name),a,b,w,d);

  function cylinder(name,start,end,radius,segments=20) {
    const delta=end.map((n,i)=>n-start[i]), length=Math.hypot(...delta);
    const direction=delta.map(n=>n/length);
    const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
    const radial=cross(direction,Math.abs(direction[1])<.85?[0,1,0]:[1,0,0]);
    const u=radial.map(n=>n/Math.hypot(...radial)),v=cross(direction,u);
    const ring=p=>Array.from({length:segments},(_,i)=>{
      const t=i*2*Math.PI/segments;
      return p.map((n,j)=>n+radius*(u[j]*Math.cos(t)+v[j]*Math.sin(t)));
    });
    const a=ring(start),b=ring(end);
    panel(name,a.slice().reverse());panel(name,b);
    for(let i=0;i<segments;i++) {
      const n=(i+1)%segments;panel(name,[a[i],a[n],b[n],b[i]]);
    }
  }

  function hoop(name,x,y,z,radius,width,from=0,to=2*Math.PI) {
    const steps=Math.max(3,Math.ceil((to-from)*6));
    const p=(t,r)=>[x+Math.sin(t)*r,y+Math.cos(t)*r,z];
    for(let i=0;i<steps;i++) {
      const a=from+(to-from)*i/steps, b=from+(to-from)*(i+1)/steps;
      panel(name,[p(a,radius-width),p(a,radius),p(b,radius),p(b,radius-width)]);
    }
  }

  draw({panel,block,bar,cylinder,hoop});
  const addition=instance(model.id,position[0],0,position[1],position[2]);
  function attach(base) {
    return {...base,scenicView:arenaScenicViews[key],materials:{...base.materials,...palette},
      meshes:[...base.meshes,model],instances:[...base.instances,addition]};
  }
  const result=attach(scene);
  if(scene.prepareBackground) {
    result.prepareBackground=async function() {
      const prepared=await scene.prepareBackground();
      return prepared===scene?result:attach(prepared);
    };
  }
  return result;
}
