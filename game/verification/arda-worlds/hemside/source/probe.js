/* Browser-side instrumentation of the published WebGL renderer. */
({width,height,smooth})=>{
  const view=window.view, r=view.depot, gl=r.gl, rig=r.mechanics;
  const surface=document.createElement('canvas');
  surface.width=width;surface.height=height;
  const ctx=surface.getContext('2d',{willReadFrequently:true});
  // Keep readbacks off the live canvas so repeated samples cannot switch the
  // published 2D compositor between GPU and CPU during a trajectory.
  const copySurface=document.createElement('canvas');
  copySurface.width=width;copySurface.height=height;
  const copyCtx=copySurface.getContext('2d',{willReadFrequently:true});
  function readNatural(box){
    copyCtx.globalCompositeOperation='copy';
    copyCtx.drawImage(view.canvas,0,0);
    return copyCtx.getImageData(...box).data;
  }
  view.canvas.style.width=width+'px';view.canvas.style.height=height+'px';
  view.smoothSmallScreens=smooth;r.smoothSmallScreens=smooth;
  view.environmentDetail=1;
  const clearCache=new Map();
  const baseFocal=Math.min(width*.77,height*1.25);
  function alphaAt(q) {
    const {camera,actors,timeMs}=q;
    const target=actors.find(a=>a.id===q.target);
    if(!target)throw Error('Target missing');
    const orig=rig.draw;let visible=true,draws=0;
    const draw=()=>{
      draws=0;ctx.clearRect(0,0,width,height);r.environmentDetail=1;r.lastView=null;
      if(!r.draw(ctx,camera,actors,camera.yaw,timeMs,baseFocal,boardingEyeHeight(camera),[],view.floorAt.heightAt)||draws!==1)
        throw Error('Unexpected body draw pass');
    };
    try{
      rig.draw=function(observer,roster,now,heightAt){
        draws++;const tag=roster.filter(a=>a.id===q.target);
        if(tag.length!==1)throw Error('Target outside frame');
        if(visible)orig.call(this,observer,roster.filter(a=>a.id!==q.target),now,heightAt);
        gl.clear(gl.COLOR_BUFFER_BIT|(visible?0:gl.DEPTH_BUFFER_BIT));
        orig.call(this,observer,tag,now,heightAt);
        return []; // Suppress every boot shadow in both body-only alpha passes.
      };
      const cacheKey=JSON.stringify([camera,target,timeMs]);
      let control=clearCache.get(cacheKey);
      if(!control){
        visible=false;draw();const pix=ctx.getImageData(0,0,width,height).data;
        let l=width,t=height,rr=0,b=0,count=0;
        for(let i=0;i<width*height;i++)if(pix[i*4+3]){
          const x=i%width,y=Math.floor(i/width);l=Math.min(l,x);t=Math.min(t,y);rr=Math.max(rr,x);b=Math.max(b,y);count++;
        }
        if(!count||l<3||t<3||rr>width-4||b>height-4)throw Error('Invalid depth-cleared body');
        control={box:[l-2,t-2,rr-l+5,b-t+5],count};clearCache.set(cacheKey,control);
      }
      visible=true;draw();const mask=ctx.getImageData(...control.box).data;
      return {control,mask};
    }finally{rig.draw=orig}
  }
  function natural(q,suppress,photo){
    const {camera,actors,timeMs}=q;
    const orig=rig.draw;
    try{
      if(suppress)rig.draw=function(observer,roster,now,heightAt){
        const i=roster.findIndex(a=>a.id===q.target);
        if(i<0)throw Error('Target culled in RGB control');
        const first=orig.call(this,observer,roster.slice(0,i),now,heightAt);
        let targetShadows;
        try{
          gl.colorMask(false,false,false,false);gl.depthMask(false);
          targetShadows=orig.call(this,observer,[roster[i]],now,heightAt);
        }finally{gl.colorMask(true,true,true,true);gl.depthMask(true)}
        const last=orig.call(this,observer,roster.slice(i+1),now,heightAt);
        return first.concat(targetShadows,last);
      };
      r.lastView=null;view.render(camera,actors,camera.yaw,timeMs,false);
      if(view.canvas.width!==width||view.canvas.height!==height)throw Error('Viewport mismatch');
      if(gl.getError()!==gl.NO_ERROR)throw Error('WebGL render error');
      return photo?view.canvas.toDataURL('image/png').split(',')[1]:null;
    }finally{rig.draw=orig}
  }
  window.sampleBody=q=>{
    const {mask,control}=alphaAt(q), box=control.box, v=[];
    for(let i=0;i<box[2]*box[3];i++){
      const a=mask[i*4+3],idx=box[0]+i%box[2]+width*(box[1]+Math.floor(i/box[2]));
      if(a)v.push(idx*256+a);
    }
    return v;
  };
  window.stepPhoto=q=>natural(q,false,true);
  window.stepSample=(q,photo=false)=>{
    const {mask,control}=alphaAt(q), box=control.box;
    const image=natural(q,false,photo),before=readNatural(box);
    natural(q,true,false);const after=readNatural(box);
    const packed=[];let sum=0,peak=0,rgb=0,rgbOnBody=0,rgbPeak=0,rgbTotal=0;const rgbPacked=[];
    for(let i=0;i<box[2]*box[3];i++){
      const a=mask[4*i+3], idx=box[0]+i%box[2]+width*(box[1]+Math.floor(i/box[2]));
      if(a){packed.push(256*idx+a);sum+=a;peak=Math.max(peak,a)}
      let d=0;
      for(let j=0;j<3;j++)d=Math.max(d,Math.abs(before[4*i+j]-after[4*i+j]));
      if(d){rgb++;rgbOnBody+=a>0;rgbPeak=Math.max(rgbPeak,d);rgbTotal+=d;rgbPacked.push(256*idx+d)}
    }
    return {v:packed,rgb:rgbPacked,c:control.count,alpha:sum,peak,colorPixels:rgb,
      onBody:rgbOnBody,peakRGB:rgbPeak,totalRGB:rgbTotal,box,image};
  };
  return {renderer:gl.getParameter(gl.RENDERER)};
}
