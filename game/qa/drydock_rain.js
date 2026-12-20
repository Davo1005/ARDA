// Playwright expression. Only intercept the final rain stroke on the output surface.
async ({width:w,height:h,software,batch})=>{
  const {scopeSlot}=await import('/assets/loadout/ui/device-tiles.js');
  const {eyeHeight}=await import('/movement-stance.js');
  const {ctx,canvas,depot,movement}=view;
  const {lineTo,stroke,beginPath}=ctx;
  const {sample}=movement;
  let suppress=false,lines=0,count=0,camera;
  const read=()=>ctx.getImageData(0,0,w,h).data;
  const digest=async data=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',data)),v=>v.toString(16).padStart(2,'0')).join('');
  if(software)view.depot=null;
  else view.software=null;
  canvas.style.width=w+'px';
  canvas.style.height=h+'px';
  movement.sample=function(...args){
    camera=sample.apply(this,args);
    return camera;
  };
  ctx.beginPath=function(...args){
    lines=0;
    return beginPath.apply(this,args);
  };
  ctx.lineTo=function(...args){
    ++lines;
    return lineTo.apply(this,args);
  };
  ctx.stroke=function(...args){
    if(this.strokeStyle==='#dcf5ff'){
      count+=lines;
      if(suppress)return;
    }
    return stroke.apply(this,args);
  };
  // A ray must intersect the near rectangle of the named opening.
  function difference(a,b,door,yaw,actor,edges){
    let pixels=0,through=0,centre=0,strong=0,overlap=0,peak=0;
    const {x,z}=camera,eye=eyeHeight(camera),c=Math.cos(yaw),s=Math.sin(yaw);
    const focal=Math.min(w*.77,h*1.25);
    for(let i=0;i<a.length;i+=4){
      const d=Math.max(Math.abs(a[i]-b[i]),Math.abs(a[i+1]-b[i+1]),Math.abs(a[i+2]-b[i+2]));
      if(!d)continue;
      pixels++;
      if(actor && actor[i/4])overlap++;
      if(d>=32)strong++;
      peak=Math.max(peak,d);
      const dx=i/4%w+.5-w/2,dy=h/2-Math.floor(i/4/w)-.5;
      if(Math.abs(dx)<w*.10 && Math.abs(dy)<h*.15)centre++;
      if(door){
        const vx=s+c*dx/focal,vz=c-s*dx/focal;
        const t=door.alongZ ? (door.x-x)/vx : (door.z-z)/vz;
        const offset=door.alongZ ? z+vz*t-door.z : x+vx*t-door.x;
        const y=eye+dy/focal*t;
        if(t>0 && Math.abs(offset)<door.w/2 && y>door.y && y<door.y+door.h)through++;
        else if(edges)edges.push({x:i/4%w,y:Math.floor(i/4/w),offset,height:y,delta:d});
      }
    }
    return {pixels,strong,through,centre,peak,overlap};
  }
  try{
    const records=[];
    for(const q of batch){
      view.environmentDetail=q.detail??1;
      view.exploreMagnified=!!q.zoom;
      view.scoped=!!q.scope;
      if(view.scoped)q.camera.activeSlot=scopeSlot;
      view.smoothSmallScreens=!!q.smooth;
      if(!q.continue)movement.reset();
      const frame=(actors,noRain)=>{
        count=0;
        suppress=noRain;
        depot.lastView=null;
        depot.stillReady=false;
        view.render(q.camera,actors,q.camera.yaw,q.timeMs,!!q.active,[],[],[],null);
        if(canvas.width!==w||canvas.height!==h||!!view.software!==software||depot.gl.getError())
          throw Error('Incorrect renderer or resolution at '+q.key);
        return read();
      };
      if(q.reduced!==!!view.reducedMotion.matches)throw Error('Motion setting mismatch');
      const actors=q.actor?[q.actor]:[];
      let base;
      frame(actors,true);
      if(q.actor)base=frame([],true);
      const dry=frame(actors,true);
      const dryCount=count;
      const wet=frame(actors,false);
      if(count!==dryCount)throw Error('Stroke mismatch at '+q.key);
      const row={key:q.key,streaks:count,sheltered:view.sheltered,
        eye:[camera.x,eyeHeight(camera),camera.z]};
      let actor;
      if(base){
        actor=new Uint8Array(w*h);
        for(let i=0;i<dry.length;i+=4){
          actor[i/4]=+(base[i]!==dry[i]||base[i+1]!==dry[i+1]||base[i+2]!==dry[i+2]);
        }
        row.actor=difference(dry,base,null,0);
      }
      if(q.audit)row.edge=[];
      row.rain=difference(wet,dry,q.door,q.camera.yaw,actor,row.edge);
      if(row.rain.pixels && !count)throw Error('Unstable non-rain render '+q.key+' '+row.rain.pixels);
      row.dry=await digest(dry);
      row.wet=await digest(wet);
      records.push(row);
    }
    return records;
  }finally{
    movement.sample=sample;
    ctx.stroke=stroke;
    ctx.lineTo=lineTo;
    ctx.beginPath=beginPath;
    view.depot=depot;
  }
}
