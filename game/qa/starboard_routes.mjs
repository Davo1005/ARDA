// Appended to the Sailcloth finite-segment harness. Use the published guard
// builder in memory for each trial and measure both published scenes directly.
const id = 'quay-tide-guards';
const actual = scene.meshes.find(m=>m.id===id);
const market = map.blocks[79];
const marketModule = new URL('worlds/cape-town/repair-loft.js',root);
const code = readFileSync(marketModule,'utf8').replace(/from "(\.\.\/.+?)";/g,
  (_,file)=>'from "'+new URL(file,marketModule).href+'";');
const extra = JSON.parse(readFileSync(process.argv[5],'utf8'));
const sizes = JSON.parse(process.argv[6]);
const output = [];
const digest = x=>createHash('sha256').update(JSON.stringify(x)).digest('hex');
const faces = model=>model.faces.map(({indices,material})=>({
  material,points:indices.map(index=>model.vertices[index])
}));
const west = [], delivered = [];
for(const face of faces(actual)) {
  const outside = face.points.map(p=>p[0]<-17);
  if(outside.some(Boolean)!==outside.every(Boolean))throw Error('unpartitioned face');
  (outside[0]?west:delivered).push(face);
}
const outsideMarket = r=>Math.min(r.start[0],r.end[0])> -14.199 ||
  Math.max(r.start[0],r.end[0])< -15.801 ||
  Math.max(r.start[2],r.end[2])< -7.921 || Math.min(r.start[2],r.end[2])> -7.799;
const focus = extra.filter(r=>!outsideMarket(r));
if(extra.some(r=>outsideMarket(r)&&r.faces.includes(79)))throw Error('lost market line');
const controls = [...rays,...focus];
const checks = controls.map(r=>({r,d:sub(r.end,r.start)}));
for(const option of [null,...sizes]){
  let surface=delivered;
  if(option){
    const [base,height]=option;
    const text=code.replace('base=quay ? .72 : .74','base=quay ? .72 : '+base/1000)
                   .replace('height=quay ? .62 : .75','height=quay ? .62 : '+height/1000);
    const {test}=await import('data:text/javascript;base64,'+Buffer.from(text+
      '\nexport function test(k){const m=mesh("pilot");tideGuard(m,k);return m;}').toString('base64'));
    surface=faces(test(market));
  }
  const points=surface.flatMap(f=>f.points);
  for(const [x,y,z]of points)if(x< -15.800001||x> -14.199999||z< -7.920001||z> -7.799999)
    throw Error('market footprint');
  const level = points=>points.map(([x,y])=>1000*(y+(x+14.2)/3));
  const frame=level(surface.filter(f=>f.points.every(p=>Math.abs(p[0]+14.2)<1e-8)).flatMap(f=>f.points));
  const base=Math.round(Math.min(...frame)),top=Math.round(Math.max(...frame));
  const overhangMm=Math.max(0,Math.max(...level(points))-top,base-Math.min(...level(points)));
  const stats={base,height:top-base,faces:surface.length,vertices:points.length,sha256:digest(surface),
    overhangMm:Math.round(1000*overhangMm)/1000};
  if(option&&(base!==option[0]||top-base!==option[1]))throw Error('unexpected panel dimensions');
  const triangles=[];
  for(const {points:p} of surface)for(let i=2;i<p.length;i++)triangles.push([p[0],p[i-1],p[i]]);
  for(const mode of ['source','packed']){
    const tests=triangles.map(row=>triangle(...(mode==='source'?row:row.map(v=>v.map(Math.fround)))));
    const result={gridMiss:0,openHit:0,signedMiss:0,roomMiss:0,clearHit:0,other:0};
    for(const {r,d} of checks){
      const touch=tests.some(f=>f(r.start,d)!==false);
      if(touch===r.faces.includes(79))continue;
      if(touch)result[r.visible?(r.name.includes(':')?'openHit':'clearHit'):'other']++;
      else result[r.name.includes(':')?'gridMiss':r.cModel?'roomMiss':'signedMiss']++;
    }
    stats[mode]=result;
    if(!option){
      // Extrapolate the model offsets separately from live room shots.
      const offsets=[];
      for(const a of [0,.03,.04])for(const b of [0,.03,.04]){
        let missed=0,blocked=0,grid=0;
        for(const r of focus)if(!r.roomTest){
          const p=r.start.slice(),q=r.end.slice();
          p[1]+=a;
          q[1]+=a+(b-a)*r.length/r.range;
          const d=sub(q,p);
          const hit=tests.some(f=>f(p,d)!==false);
          if(hit===r.visible)r.visible?blocked++:missed++;
          grid++;
        }
        offsets.push({a,b,grid,missed,blocked});
      }
      stats[mode+'Offsets']=offsets;
    }
  }
  output.push(stats);
}
// In addition to the guard and gauge, check every local static triangle
// at Float32 precision on the signed controls, fine openings and room tests.
const all=[...entries,...nearby].map(t=>triangle(...t.xyz.map(v=>v.map(Math.fround))));
const failures=[];
const staticRows=[...rays,...extra.filter(r=>r.visible||r.roomTest)];
for(const [i,r] of staticRows.entries()){
  const d=sub(r.end,r.start), hit=all.some(f=>f(r.start,d)!==false);
  if(hit===r.visible)failures.push(i);
}
console.log(JSON.stringify({quay:digest(west),market:output.shift(),trials:output,
  count:staticRows.length,failures,focused:focus.length,others:extra.length-focus.length}));
