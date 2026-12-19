()=>{const s=view.scene, locker=s.meshes.find(m=>m.id==='frontline-screen-4');
const foot=locker.faces.filter(f=>f.material==='flRubber'&&f.indices.every(i=>locker.vertices[i][1]<.12));
if(foot.length!==6)throw Error('Expected the six original rubber-foot faces');
window.treatment=(name)=>{
  if(name==='full'||name==='core'){switchSolid(name==='full'?true:'core');return;}
  const skip=({'omitRear':'frontline-screen-4','omitWestGuard':'frontline-screen-6'})[name];
  const m=name==='omitFoot'?{...locker,faces:locker.faces.filter(f=>!foot.includes(f))}:locker;
  const scene={...s,meshes:s.meshes.map(v=>v===locker?m:v),instances:s.instances.filter(v=>v.mesh!==skip)};
  view.depot.setScene(scene,'tokyo');
};
return {id:locker.id,footFaceCount:foot.length,faceCount:locker.faces.length};}
