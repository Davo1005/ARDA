async () => {
  const {mesh,box}=await import('/assets/depot/geometry.js');
  const original=view.scene,id='frontline-screen-4';
  const locker=original.instances.filter(i=>i.mesh===id);
  if(locker.length!==1||!original.instances.some(i=>i.mesh==='frontline-screen-6'))throw Error('Missing locker or guard');
  const solid=mesh('qa-physical-locker');
  box(solid,'flIron',0,.5,0,1,1,1);
  // Add the complete mapped collision envelope behind the published artwork;
  // preserve each original art face and both guard meshes, including the foot.
  const core=mesh('qa-painted-locker-core');
  // Independent opaque primitives wholly inside the actual physical fittings:
  // iron shell, rubber foot, lid, and six side trims from dispatchScreen.
  // An inward 0.00002 local margin avoids coplanar double rendering.
  const kit=[[0,.5,0,.984,.955,.897],[0,.058,0,1,.116,1],[0,.956,0,1,.088,.99]];
  for(const side of [-1,1])kit.push([side*.473,.51,0,.039,.789,.972],[side*.492,.568,0,.015,.18,.52],[side*.495,.602,0,.01,.05,.418]);
  for(const [x,y,z,w,h,d]of kit)box(core,'flIron',x,y,z,w-.00004,h-.00004,d-.00004);
  window.switchSolid=(enabled)=>{
    const proxy=enabled==='core'?core:solid;
    const scene=enabled?{...original,meshes:[...original.meshes,proxy],instances:[...original.instances,{...locker[0],mesh:proxy.id}]}:original;
    view.depot.setScene(scene,'tokyo');
  };
  return {instance:locker[0]};
}
