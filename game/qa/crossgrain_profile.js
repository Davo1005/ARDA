async ({width,height,poses,stages})=>{
  view.canvas.style.cssText='width:'+width+'px;height:'+height+'px;display:block';
  view.depot=null;
  view.smoothSmallScreens=false;
  view.environmentDetail=1;
  function frame(q){
    view.movement.reset();
    view.render(q.camera,q.actors,q.camera.yaw,q.timeMs,true,[],[],[],null);
  }
  frame(poses[0]);
  const sw=view.software,n=width*height;
  if(sw.w!==width||sw.h!==height)throw Error('wrong raster dimensions');
  const original=Object.getPrototypeOf(sw),clock=diagnosticClock.prototype,counter=diagnosticCounter.prototype;
  const select=proto=>{Object.setPrototypeOf(sw,proto);sw.cameraKey=null;};
  const bucket=()=>({spans:0,rays:0,solidWrites:0,blends:0,textureRays:0,textureWrites:0,shadedGroups:0});
  const empty=()=>({calls:0,polygons:0,vertices:0,rows:0,staticPolygons:0,staticCalls:0,
    resolved:0,centre:bucket(),sides:bucket()});
  const add=(a,b)=>Object.fromEntries(Object.entries(a).map(([k,v])=>[k,typeof v==="number"?v+b[k]:add(v,b[k])]));
  const hash=async a=>[...new Uint8Array(await crypto.subtle.digest("SHA-256",a))]
    .map(v=>v.toString(16).padStart(2,"0")).join("");
  function stage(key){
    sw.cameraKey=null;
    sw.setupOnly=key==="setup";
    sw.projectOnly=key==="project";
    sw.edgesOnly=key==="edges";
    sw.single=key==="centreDepth";
    sw.flat=sw.single||key==="allDepth";
  }
  const moving=[],buffers=[];
  const same=(a,b)=>a.every((v,i)=>v===b[i]);
  let parked;
  for(const [idx,q] of poses.entries()){
    select(original); frame(q);
    const depth=sw.depth.slice(),rgba=sw.pixels.slice();
    buffers.push([await hash(depth),await hash(rgba)]);
    select(counter); sw.work=empty(); frame(q);
    if(!same(depth,sw.depth)||!same(rgba,sw.pixels))throw Error("counting changed depth or colour");
    moving.push(sw.work);
    if(idx===1){
      sw.work=empty(); frame(q);
      if(!same(depth,sw.depth)||!same(rgba,sw.pixels))throw Error("parked frame mismatch");
      parked=sw.work;
    }
    select(clock);
    for(const name of stages){
      stage(name); frame(q);
      if(!sw.setupOnly&&!sw.projectOnly&&!sw.edgesOnly&&
        !same(sw.single?depth.subarray(0,n):depth,sw.depth))throw Error("timing changed depth "+name);
      if(name==="full"&&!same(rgba,sw.pixels))throw Error("timing changed colour");
    }
  }
  const measure=q=>{
    frame(q);
    return [+(sw.preResolve-sw.start).toFixed(4),+(sw.end-sw.preResolve).toFixed(4)];
  };
  window.diagnose=i=>{
    const result={};
    for(const key of (i%2?[...stages].reverse():stages)){
      stage(key);
      result[key]=poses.map(measure);
    }
    stage("full");
    frame(poses[1]);
    result.parked=Array.from({length:16},()=>measure(poses[1]));
    return result;
  };
  return {focus:sw.focus,buffers,movingTotal:moving.reduce(add),moving,parked};
}
