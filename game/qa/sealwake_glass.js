// Replay a single real inspection frame with the same camera, time and progress.
async software=>{
  const {scene,canvas,ctx}=sealView, {width:w,height:h}=canvas;
  const p=visit, focal=Math.min(w*.77,h*1.25)*(p.zoom?2:1);
  const sample=(t,flag)=>scene.viewFaces(p,p.y+1.33,{active:false,
    player:{...p,flaskTravel:t,checkedSeal:flag}});
  const no=sample(1,false), yes=sample(1,true), stamp=yes.slice(no.length);
  const compare=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  if(!compare(yes.slice(0,no.length),no))throw Error('Carrier changed');
  const encode=async a=>{
    const hash=await crypto.subtle.digest('SHA-256',a);
    return Array.from(new Uint8Array(hash),n=>n.toString(16).padStart(2,'0')).join('');
  };
  const encoder=new TextEncoder(),trip=[];
  if(!software){
    for(let i=0;i<=60;i++){
      const a=sample(i/60,false);
      if(i<60&&!compare(a,sample(i/60,true)))throw Error('Paint before arrival');
      trip.push(a);
    }
  }
  const sceneAt=flag=>{
    redraw(flag,software);
    return ctx.getImageData(0,0,w,h).data;
  };
  // The black, twelve-sided surround is part of the static gate.
  const gate=scene.meshes.find(m=>m.id==='tideglass-passage');
  const perimeter=gate.faces.find(f=>f.indices.length===12&&
      f.indices.every(i=>Math.abs(gate.vertices[i][2]+1.296)<1e-5));
  const s=Math.sin(p.yaw),c=Math.cos(p.yaw);
  const project=([x,y,z])=>{
    const dx=x-p.x,dz=z-p.z,k=focal/(dx*s+dz*c);
    return [w*.5+(dx*c-dz*s)*k,h*.5-(y-p.y-1.33)*k];
  };
  const ring=perimeter.indices.map(i=>gate.vertices[i]).map(([x,y,z])=>
    project([x*.83-2,y*.83,z*.83-71]));
  const inside=([x,y],pad)=>{
    const cross=ring.map(([u,v],i)=>{
      const [a,b]=ring[(i+1)%ring.length];
      return ((a-u)*(y-v)-(b-v)*(x-u))/Math.hypot(a-u,b-v);
    });
    return Math.min(...cross)>=-pad||Math.max(...cross)<=pad;
  };
  if(!stamp.every(f=>f.points.every(v=>inside(project(v),0))))throw Error('Mark outside die');
  let base,pair,back,original;
  try{
    original=ctx.getImageData(0,0,w,h).data;
    base=sceneAt(false);
    pair=sceneAt(true);
    back=sceneAt(false);
  }finally{redraw(sealChecked,false)}
  let pixels=0,strong=0,drift=0,outside=0,fringe=0,l=w,r=-1,t=h,b=-1;
  for(let i=0;i<base.length;i+=4){
    const x=i/4%w,y=Math.floor(i/4/w);
    const delta=Math.max(...[0,1,2].map(k=>Math.abs(base[i+k]-pair[i+k])));
    if([0,1,2].some(k=>base[i+k]!==back[i+k]))drift++;
    if(!delta)continue;
    pixels++;
    if(delta>=64)strong++;
    if(!inside([x+.5,y+.5],0))fringe++;
    if(!inside([x+.5,y+.5],Math.SQRT1_2))outside++;
    l=Math.min(l,x);r=Math.max(r,x);t=Math.min(t,y);b=Math.max(b,y);
  }
  return {pixels,strong,outside,fringe,drift,faces:stamp.length,base:await encode(base),
    shot:await encode(original),pair:await encode(pair),width:w,height:h,pose:p,
    box:pixels?[l,t,r,b]:[],trip:software?null:await encode(encoder.encode(JSON.stringify(trip)))};
}
