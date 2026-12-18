/* One fresh native renderer per run. The benchmark page replaces only measurement hooks. */
async ({tape, world='yerevan', tier, profile, sampleIndices, blockFrames=0, loadControl=false, forceSingle=false, verifyUploads=false, splitWall=false}) => {
  const NativeImage=window.Image, requested=[];
  window.Image=class extends NativeImage {
    constructor(...args) {
      super(...args);
      // decode() may settle before the runtime's load handler has installed
      // the decoded tile. Resolve on the task after that event dispatch.
      const loaded=new Promise(resolve=>{
        this.addEventListener('load',()=>setTimeout(resolve,0),{once:true});
      });
      requested.push({image:this,loaded});
    }
  };
  const {ArenaView} = await import('/arena.js');
  const canvas = document.createElement('canvas');
  const [width,height] = tape.size;
  canvas.style.cssText = 'width:'+width+'px;height:'+height+'px';
  document.body.replaceChildren(canvas);
  const layout = await (await fetch('/api/arena?'+new URLSearchParams({world}))).json();
  if(layout.world!==world)throw Error('Unknown sector '+world);
  const view = new ArenaView(canvas);
  await view.setArena(layout);
  view.environmentDetail = tier;
  const renderer = view.depot, gl = renderer?.gl;
  if (!gl) throw Error(world+' requires native WebGL for this comparison');
  if(forceSingle)renderer.multiDraw=null;
  // Drain decoded atlases and first-person art before the synchronous replay,
  // so deferred image handlers cannot leave an entire run on fallback tiles.
  const first=tape.frames[0].args.map(id=>id===-1?undefined:tape.refs[id]);
  view.render(...first);
  await Promise.all(requested.filter(({image})=>image.src).map(({image,loaded})=>Promise.all([image.decode(),loaded])));
  await new Promise(resolve=>requestAnimationFrame(resolve));
  window.Image=NativeImage;
  gl.finish();
  const finishes = new Map(), tiles = new Map();
  for(const [index,batch] of renderer.batches.entries()) {
    const slot=batch.slot??index;
    if(!batch.finish || finishes.has(slot))continue;
    const tile=batch.finish.tile;
    if(!tiles.has(tile)){
      const bytes=new Uint8Array(await crypto.subtle.digest('SHA-256',tile[0].values));
      tiles.set(tile,Array.from(bytes,x=>x.toString(16).padStart(2,'0')).join(''));
    }
    finishes.set(slot,tiles.get(tile));
  }
  const materialBytes=new TextEncoder().encode(JSON.stringify(Array.from(finishes)));
  const materialHash=new Uint8Array(await crypto.subtle.digest('SHA-256',materialBytes));
  const materialTilesSha256=Array.from(materialHash,x=>x.toString(16).padStart(2,'0')).join('');
  const info = gl.getExtension('WEBGL_debug_renderer_info');
  const driver = info ? gl.getParameter(info.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER);
  const timer = profile ? gl.getExtension('EXT_disjoint_timer_query') : null;
  if (profile && !timer) throw Error('GPU pass timing needs EXT_disjoint_timer_query');
  if (timer) gl.getParameter(timer.GPU_DISJOINT_EXT);

  const draws = gl.drawArrays.bind(gl);
  const drawWorld = renderer.draw.bind(renderer);
  const effects = renderer.drawEffects.bind(renderer);
  const actors = renderer.mechanics.draw.bind(renderer.mechanics);
  if(loadControl){
    const controlTimer=gl.getExtension('EXT_disjoint_timer_query');
    if(!controlTimer)throw Error('GPU load control needs EXT_disjoint_timer_query');
    const fixed=[];
    renderer.draw=(...args)=>{fixed.push(args);return drawWorld(...args);};
    for(const ratio of [.12,.52,.9]){
      const f=tape.frames[Math.floor((tape.frames.length-1)*ratio)];
      view.render(...f.args.map(id=>id===-1?undefined:tape.refs[id]));
    }
    renderer.draw=drawWorld;
    if(fixed.length!==3)throw Error('Expected all three reference cameras to render');
    gl.finish();
    gl.getParameter(controlTimer.GPU_DISJOINT_EXT);
    window.frontlineControlLoad=async()=>{
      const q=controlTimer.createQueryEXT();
      const start=performance.now();
      controlTimer.beginQueryEXT(controlTimer.TIME_ELAPSED_EXT,q);
      for(const args of fixed)drawWorld(...args);
      controlTimer.endQueryEXT(controlTimer.TIME_ELAPSED_EXT);
      gl.finish();
      const wall=(performance.now()-start)/fixed.length;
      try {
        while(!controlTimer.getQueryObjectEXT(q,controlTimer.QUERY_RESULT_AVAILABLE_EXT)){
          if(performance.now()-start>10000)throw Error('Load calibration timed out');
          await new Promise(resolve=>setTimeout(resolve,1));
        }
        if(gl.getParameter(controlTimer.GPU_DISJOINT_EXT))throw Error('Disjoint load calibration');
        return {wallMs:wall,gpuMs:controlTimer.getQueryObjectEXT(q,controlTimer.QUERY_RESULT_EXT)/1e6/fixed.length};
      } finally {controlTimer.deleteQueryEXT(q);}
    };
    return;
  }
  let frame, pass, query, start, reading, originalArgs, inRig=false, uploads;
  function begin(name) {
    pass = name;
    if (!frame || !timer) return;
    query = timer.createQueryEXT();
    (frame[name].queries??=[]).push(query);
    timer.beginQueryEXT(timer.TIME_ELAPSED_EXT, query);
    start = performance.now();
  }
  function end() {
    if (frame && timer && pass) {
      frame[pass].cpuMs += performance.now()-start;
      timer.endQueryEXT(timer.TIME_ELAPSED_EXT);
    }
    pass = null;
  }
  if (profile) {
    if(verifyUploads){
      const bufferData=gl.bufferData.bind(gl);
      gl.bufferData=(target,data,usage,...tail)=>{
        if(uploads && pass==='effects' && ArrayBuffer.isView(data)){
          const bytes=new Uint8Array(data.buffer,data.byteOffset,data.byteLength);
          let hash=2166136261;
          for(const byte of bytes)hash=Math.imul(hash^byte,16777619);
          uploads.push([bytes.length,hash>>>0]);
        }
        return bufferData(target,data,usage,...tail);
      };
    }
    renderer.draw = (...args) => {
      originalArgs = args;
      begin('static');
      try { return drawWorld(...args); }
      finally { end(); }
    };
    renderer.drawEffects = (...args) => {
      if (pass === 'static') end();
      begin('effects');
      try {return effects(...args);}
      finally {end();}
    };
    renderer.mechanics.draw = (self, peers, ...args) => {
      if (pass === 'static') end();
      begin('actors');
      if (frame) frame.ids = peers.filter(p=>p.id!==self.id).map(p=>p.id).sort();
      inRig = true;
      try { return actors(self,peers,...args); }
      finally { inRig = false; end(); }
    };
    function submit(type,vertices,ranges,multi,draw) {
      if (frame && pass && type===gl.TRIANGLES) {
        frame[pass].draws++;
        frame[pass].vertices+=vertices;
        frame[pass].ranges+=ranges;
        if(multi)frame[pass].multiDraws++;
      }
      if (!inRig && reading==='uncovered') return;
      if (!inRig && reading==='covered') {
        gl.colorMask(false,false,false,false);
        try { return draw(); }
        finally { gl.colorMask(true,true,true,true); }
      }
      return draw();
    }
    gl.drawArrays=(type,first,count)=>submit(type,count,1,false,()=>draws(type,first,count));
    const extension=renderer.multiDraw;
    if(extension){
      const multiple=extension.multiDrawArraysWEBGL.bind(extension);
      extension.multiDrawArraysWEBGL=(type,firsts,firstOffset,counts,countOffset,ranges)=>{
        let vertices=0;
        for(let i=0;i<ranges;i++)vertices+=counts[countOffset+i];
        return submit(type,vertices,ranges,true,()=>multiple(type,firsts,firstOffset,counts,countOffset,ranges));
      };
    }
  }
  const auditCanvas = document.createElement('canvas');
  auditCanvas.width=width;
  auditCanvas.height=height;
  const auditCtx=auditCanvas.getContext('2d',{willReadFrequently:true});
  function picture(mode) {
    const savedView=renderer.lastView, savedReady=renderer.stillReady;
    const args=originalArgs.slice();
    args[0]=auditCtx;
    if (mode==='static') {args[2]=[];args[7]=[];}
    reading=mode;
    try {
      renderer.lastView=null;
      renderer.stillReady=false;
      auditCtx.clearRect(0,0,width,height);
      drawWorld(...args);
      return auditCanvas.toDataURL('image/png').split(',')[1];
    } finally {
      renderer.lastView=savedView;
      renderer.stillReady=savedReady;
      reading=null;
    }
  }
  const rows=[], pictures=[], selected=new Set(sampleIndices);
  const blank = () => ({draws:0,ranges:0,multiDraws:0,vertices:0,cpuMs:0,gpuMs:0});
  // Optional wall-clock boundaries in a non-profiled replay. drawImage can
  // synchronize the Canvas and WebGL contexts before the final finish call.
  if(splitWall){
    if(!blockFrames||profile)throw Error("Wall timing requires paired blocks");
    for(const method of ['frame','draw']){
      const paint=view.heldDevice[method].bind(view.heldDevice);
      view.heldDevice[method]=(...args)=>{
        if(frame.inHand)return paint(...args);
        frame.inHand=true;
        const start=performance.now();
        try{return paint(...args);}
        finally{
          frame.handMs+=performance.now()-start;
          frame.inHand=false;
        }
      };
    }
    const draw=view.ctx.drawImage.bind(view.ctx);
    view.ctx.drawImage=(image,...args)=>{
      if(image!==renderer.surface)return draw(image,...args);
      const begin=performance.now();
      draw(image,...args);
      frame.blitMs+=performance.now()-begin;
    };
    renderer.draw=(...args)=>{
      const begin=performance.now();
      const result=drawWorld(...args);
      frame.worldMs+=performance.now()-begin;
      return result;
    };
  }
  function renderFrame(i,f) {
    const args=f.args.map(id=>id===-1?undefined:tape.refs[id]);
    frame={static:blank(),actors:blank(),effects:blank(),ids:[]};
    if(splitWall)frame.handMs=frame.blitMs=frame.worldMs=0;
    const t=performance.now();
    view.render(...args);
    const returned=splitWall?performance.now():0;
    gl.finish();
    frame.ms=performance.now()-t;
    if(splitWall){
      const renderMs=returned-t;
      frame.wall={sceneMs:frame.worldMs-frame.blitMs,blitMs:frame.blitMs,
        handMs:frame.handMs,otherMs:renderMs-frame.worldMs-frame.handMs,finishMs:frame.ms-renderMs};
    }
    rows.push(frame);
    frame=null;
    if(verifyUploads){
      const saved=renderer.lastView,ready=renderer.stillReady;
      uploads=[];
      try{
        renderer.lastView=null;renderer.stillReady=false;
        drawWorld(auditCtx,...originalArgs.slice(1));
        rows[i].effectUploads=uploads;
      }finally{
        uploads=null;renderer.lastView=saved;renderer.stillReady=ready;
      }
      gl.finish();
    }
    if (selected.has(i)) {
      const sample={index:i};
      for (const name of ['world','static','covered','uncovered']) sample[name]=picture(name);
      pictures.push(sample);
    }
  }
  const {mapRevision,...geometry}=layout;
  const metadata={driver,mapRevision,geometry,materialTilesSha256,multiDrawEnabled:Boolean(renderer.multiDraw)};
  if(blockFrames){
    if(profile)throw Error('Block timing must use the uninstrumented renderer');
    let cursor=0;
    window.frontlineReplayBlock=()=>{
      const begin=cursor, end=Math.min(begin+blockFrames,tape.frames.length);
      while(cursor<end){renderFrame(cursor,tape.frames[cursor]);cursor++;}
      if(gl.getError()!==gl.NO_ERROR || canvas.width!==width || canvas.height!==height)
        throw Error('WebGL error or framebuffer resize');
      return rows.slice(begin,end).map(row=>splitWall?{ms:row.ms,...row.wall}:row.ms);
    };
    return metadata;
  }
  for(const [i,f] of tape.frames.entries())renderFrame(i,f);
  if (timer) {
    gl.flush();
    const passes=rows.flatMap(f=>[f.static,f.actors,f.effects]).filter(p=>p.queries);
    const pending=passes.flatMap(p=>p.queries);
    const deadline=performance.now()+15000;
    while (!pending.every(q=>timer.getQueryObjectEXT(q,timer.QUERY_RESULT_AVAILABLE_EXT))) {
      if (performance.now()>deadline) throw Error('GPU timing result stalled');
      await new Promise(resolve=>setTimeout(resolve,12));
    }
    if (gl.getParameter(timer.GPU_DISJOINT_EXT)) throw Error('Discarded disjoint GPU timings');
    for (const p of passes) {
      for(const q of p.queries){
        p.gpuMs+=timer.getQueryObjectEXT(q,timer.QUERY_RESULT_EXT)/1e6;
        timer.deleteQueryEXT(q);
      }
      delete p.queries;
    }
  }
  if (gl.getError()!==gl.NO_ERROR || canvas.width!==width || canvas.height!==height)
    throw Error('WebGL error or framebuffer resize');
  return {rows,pictures,...metadata};
}
