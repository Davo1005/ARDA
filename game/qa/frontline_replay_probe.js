/* One fresh native renderer per run. The benchmark page replaces only measurement hooks. */
async ({tape, tier, profile, sampleIndices}) => {
  const NativeImage=window.Image, requested=[];
  window.Image=class extends NativeImage {
    constructor(...args) {super(...args);requested.push(this);}
  };
  const {ArenaView} = await import('/arena.js');
  const canvas = document.createElement('canvas');
  const [width,height] = tape.size;
  canvas.style.cssText = 'width:'+width+'px;height:'+height+'px';
  document.body.replaceChildren(canvas);
  const layout = await (await fetch('/api/arena?world=yerevan')).json();
  const view = new ArenaView(canvas);
  await view.setArena(layout);
  view.environmentDetail = tier;
  const renderer = view.depot, gl = renderer?.gl;
  if (!gl) throw Error('Rosevault requires native WebGL for this comparison');
  // Drain decoded atlases and first-person art before the synchronous replay,
  // so deferred image handlers cannot leave an entire run on fallback tiles.
  const first=tape.frames[0].args.map(id=>id===-1?undefined:tape.refs[id]);
  view.render(...first);
  await Promise.all(requested.filter(image=>image.src).map(image=>image.decode()));
  await new Promise(resolve=>requestAnimationFrame(resolve));
  window.Image=NativeImage;
  gl.finish();
  const info = gl.getExtension('WEBGL_debug_renderer_info');
  const driver = info ? gl.getParameter(info.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER);
  const timer = profile ? gl.getExtension('EXT_disjoint_timer_query') : null;
  if (profile && !timer) throw Error('GPU pass timing needs EXT_disjoint_timer_query');
  if (timer) gl.getParameter(timer.GPU_DISJOINT_EXT);

  const draws = gl.drawArrays.bind(gl);
  const world = renderer.draw.bind(renderer);
  const effects = renderer.drawEffects.bind(renderer);
  const actors = renderer.mechanics.draw.bind(renderer.mechanics);
  let frame, pass, query, start, reading, originalArgs, inRig=false;
  function begin(name) {
    pass = name;
    if (!frame || !timer) return;
    query = timer.createQueryEXT();
    frame[name].query = query;
    timer.beginQueryEXT(timer.TIME_ELAPSED_EXT, query);
    start = performance.now();
  }
  function end() {
    if (frame && timer && pass) {
      frame[pass].cpuMs = performance.now()-start;
      timer.endQueryEXT(timer.TIME_ELAPSED_EXT);
    }
    pass = null;
  }
  if (profile) {
    renderer.draw = (...args) => {
      originalArgs = args;
      begin('static');
      try { return world(...args); }
      finally { end(); }
    };
    renderer.drawEffects = (...args) => {
      if (pass === 'static') end();
      return effects(...args);
    };
    renderer.mechanics.draw = (self, peers, ...args) => {
      if (pass === 'static') end();
      begin('actors');
      if (frame) frame.ids = peers.filter(p=>p.id!==self.id).map(p=>p.id).sort();
      inRig = true;
      try { return actors(self,peers,...args); }
      finally { inRig = false; end(); }
    };
    gl.drawArrays = (type,first,count) => {
      if (frame && pass && type===gl.TRIANGLES) {
        frame[pass].draws++;
        frame[pass].vertices += count;
      }
      if (!inRig && reading==='uncovered') return;
      if (!inRig && reading==='covered') {
        gl.colorMask(false,false,false,false);
        try { return draws(type,first,count); }
        finally { gl.colorMask(true,true,true,true); }
      }
      return draws(type,first,count);
    };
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
      world(...args);
      return auditCanvas.toDataURL('image/png').split(',')[1];
    } finally {
      renderer.lastView=savedView;
      renderer.stillReady=savedReady;
      reading=null;
    }
  }
  const rows=[], pictures=[], selected=new Set(sampleIndices);
  const blank = () => ({draws:0,vertices:0,cpuMs:0,gpuMs:0});
  for (const [i,f] of tape.frames.entries()) {
    const args=f.args.map(id=>id===-1?undefined:tape.refs[id]);
    frame={static:blank(),actors:blank(),ids:[]};
    const t=performance.now();
    view.render(...args);
    gl.finish();
    frame.ms=performance.now()-t;
    rows.push(frame);
    frame=null;
    if (selected.has(i)) {
      const sample={index:i};
      for (const name of ['world','static','covered','uncovered']) sample[name]=picture(name);
      pictures.push(sample);
    }
  }
  if (timer) {
    gl.flush();
    const pending = rows.flatMap(f=>[f.static,f.actors]).filter(p=>p.query);
    const deadline=performance.now()+15000;
    while (!pending.every(p=>timer.getQueryObjectEXT(p.query,timer.QUERY_RESULT_AVAILABLE_EXT))) {
      if (performance.now()>deadline) throw Error('GPU timing result stalled');
      await new Promise(resolve=>setTimeout(resolve,12));
    }
    if (gl.getParameter(timer.GPU_DISJOINT_EXT)) throw Error('Discarded disjoint GPU timings');
    for (const p of pending) {
      p.gpuMs=timer.getQueryObjectEXT(p.query,timer.QUERY_RESULT_EXT)/1e6;
      timer.deleteQueryEXT(p.query);
      delete p.query;
    }
  }
  if (gl.getError()!==gl.NO_ERROR || canvas.width!==width || canvas.height!==height)
    throw Error('WebGL error or framebuffer resize');
  const {mapRevision,...geometry}=layout;
  return {rows,pictures,driver,mapRevision,geometry};
}
