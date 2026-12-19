async ()=> {
 const {mesh,box}=await import('/assets/depot/geometry.js');const s=view.scene, locker=s.instances.find(i=>i.mesh==='frontline-screen-7'),obj=s.meshes.find(m=>m.id===locker.mesh);
 const solid=mesh('qa-east-envelope');box(solid,'flIron',0,.5,0,1,1,1);
 const bounds=s.instances.map(i=>{
   const mesh=s.meshes.find(m=>m.id===i.mesh);const co=Math.cos(i.rotationY||0),sn=Math.sin(i.rotationY||0),[sx,sy,sz]=i.scale,[px,py,pz]=i.position;
   const verts=mesh.vertices.map(([x,y,z])=>[px+co*x*sx+sn*z*sz,py+y*sy,pz-sn*x*sx+co*z*sz]);
   return {mesh:i.mesh,min:[0,1,2].map(j=>Math.min(...verts.map(v=>v[j]))),max:[0,1,2].map(j=>Math.max(...verts.map(v=>v[j])))};
 }).filter(a=>a.min[0]<=7.5 && a.max[0]>=6.5&&a.max[2]>=-9&&a.min[2]<=9&&a.max[1]>.4&&a.min[1]<2);
 window.variants=(name)=>{
   const adding=(name==='full'||name==='replace');
   const instances=s.instances.filter(i=>!(name==='replace'&&i.mesh===locker.mesh));
   if(adding)instances.push({...locker,mesh:solid.id});
   view.depot.setScene({...s,instances,meshes:adding?s.meshes.concat(solid):s.meshes},'depot');
 };
 return {locker,intersecting:bounds};
}
