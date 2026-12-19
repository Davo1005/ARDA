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
        if(!count)throw Error('No unoccluded body inside the frame');
        const x0=Math.max(0,l-2),y0=Math.max(0,t-2); control={box:[x0,y0,Math.min(width,rr+3)-x0,Math.min(height,b+3)-y0],count};clearCache.set(cacheKey,control);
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
  window.deliveryCompare=(a,b)=>{
    function contribution(q) {
      const {mask,control}=alphaAt(q),box=control.box, entries=new Map();
      natural(q,false,false);const on=readNatural(box);
      natural(q,true,false);const off=readNatural(box);
      for(let i=0;i<mask.length/4;i++)if(mask[4*i+3]){
        const idx=box[0]+i%box[2]+width*(box[1]+Math.floor(i/box[2]));
        const base=4*i;entries.set(idx,[mask[base+3],on[base]-off[base],on[base+1]-off[base+1],on[base+2]-off[base+2]]);
      }
      return entries;
    }
    const x=contribution(a),y=contribution(b),indices=new Set([...x.keys(),...y.keys()]);
    let added=0,lost=0,alphaChanged=0,rgbChanged=0,peak=0,l=width,t=height,r=-1,bt=-1;
    const example=[],zero=[0,0,0,0];
    for(const i of indices){
      const old=x.get(i)||zero,cur=y.get(i)||zero,px=i%width,py=Math.floor(i/width);
      if(!old[0]&&cur[0])added++;if(old[0]&&!cur[0])lost++;
      if(old[0]!==cur[0])alphaChanged++;
      const d=Math.max(...[1,2,3].map(c=>Math.abs(cur[c]-old[c])));
      if(d){
        rgbChanged++;peak=Math.max(peak,d);l=Math.min(l,px);r=Math.max(r,px);t=Math.min(t,py);bt=Math.max(bt,py);
        if(example.length<4||d>example[example.length-1][2]){
          example.push([px,py,d]);example.sort((i,j)=>j[2]-i[2]);if(example.length>4)example.pop();
        }
      }
    }
    return {isolatedPixels:x.size,wholeRoomPixels:y.size,added,lost,alphaChanged,bodyRgbContributionChanged:rgbChanged,peak,box:rgbChanged?[l,t,r+1,bt+1]:null,example};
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
