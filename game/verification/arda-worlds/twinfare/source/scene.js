constScene => {
  const s=view.scene;
  window.treat=skip=>{
    if(skip.some(id=>!s.instances.some(a=>a.mesh===id)))throw Error('Unknown fixture '+skip);
    view.depot.setScene(skip.length?{...s,instances:s.instances.filter(a=>!skip.includes(a.mesh))}:s,'depot');
  };
  return s.instances.map(v=>({id:v.mesh,p:v.position,s:v.scale}));
}
