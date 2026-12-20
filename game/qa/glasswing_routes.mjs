// Extends the Wickglass visitor and the Northreed triangle and box tests.
// All triangle endpoints retain native precision. Float32 applies to vertices.
const tests={},bands={},rows=[];
const fixedBands=[
  ['south',280,[[6.346,6.754],[1.975,1.983],[-20.313,-20.307]]],
  ['north',286,[[6.346,6.754],[1.206,1.214],[-19.893,-19.887]]],
  ['lower',292,[[6.346,6.754],[1.206,1.218],[-20.313,-20.307]]],
  ['post',298,[[6.38,6.394],[1.807,1.975],[-20.313,-20.307]]]
];
assert.ok(mesh.faces.length>=304 && (mesh.faces.length-304)%6===0);
if(phase==='before')assert.equal(mesh.faces.length,304);
for(let i=304;i<mesh.faces.length;i+=6){
  const points=mesh.faces.slice(i,i+6).flatMap(f=>f.indices.map(v=>mesh.vertices[v]));
  const box=[0,1,2].map(axis=>[Math.min(...points.map(p=>p[axis])),Math.max(...points.map(p=>p[axis]))]);
  fixedBands.push(['upright'+i,i,box]);
}
for(const [name,first,expected] of fixedBands){
  const pair=[compile(first,false,expected),compile(first,true,expected)];
  tests[name]=pair;
  bands[name]=pair.map(b=>b.box);
}

// Pack the entire frame too, so previously exposed corners remain observable
// even where a new upright is farther down the same line of sight.
const floatFrame=packedModel(frame.name);
const counts={segments:0,clear:0,box:0,marked:0,unmarked:0,clearHits:0,damageTests:0};
const casts=[];
for(const trial of contacts){
  const a=paths['c'+trial.cyan+'-'+trial.cyanMark],b=paths['a'+trial.amber+'-'+trial.amberMark];
  const label='C'+trial.cyan+'/A'+trial.amber+' '+trial.cyanMark+trial.amberMark;
  for(let t=0;t<=trial.throughTick;t++){
    const p=a[t],q=b[t],d=sub(q,p),r=sub(p,q);
    const clear=trial.amberToCyan.some(([i,j])=>t>=i&&t<=j);
    assert.equal(clear,trial.cyanToAmber.some(([i,j])=>t>=i&&t<=j));
    const box=interval(q,r,bounds);
    assert.equal(!!box,!!interval(p,d,bounds));
    counts.segments++;
    if(clear)counts.clear++;
    const hits=[];
    for(const [from,dir] of [[p,d],[q,r]]){
      const source=frame.hit(from,dir),packed=floatFrame.hit(from,dir),shaft=lamp.hit(from,dir);
      if(clear&&(box||source||packed||shaft||marker.hit(from,dir)))counts.clearHits++;
      assert.equal(!!source,!!packed);
      if(!box)continue;
      hits.push([shaft?.face??null,source?.face??null,packed?.face??null]);
    }
    if(!box)continue;
    assert.ok(!clear);
    assert.equal(hits[0][0]!==null,hits[1][0]!==null);
    assert.equal(hits[0][1]!==null,hits[1][1]!==null);
    counts.box++;
    if(hits[0][0]!==null||hits[0][1]!==null)counts.marked++;
    else counts.unmarked++;
    casts.push([label,t,...hits]);
    for(const [name,[source,packed]] of Object.entries(tests)){
      const f=source.hit(p,d),g=packed.hit(p,d),u=source.hit(q,r),v=packed.hit(q,r);
      assert.equal(!!f,!!g);
      assert.equal(!!u,!!v);
      assert.equal(!!u,!!f);
      if(!f)continue;
      assert.ok(hits[0][1]!==null);
      rows.push({name,label,t,source:[f,u],packed:[g,v]});
    }
  }
}
assert.equal(counts.clearHits,0);
for(const [p,q] of read(folder+'/'+phase+'-aim.json')){
  for(const [from,dir] of [[p,sub(q,p)],[q,sub(p,q)]]){
    for(const model of [lamp,marker,frame,floatFrame])assert.ok(!model.hit(from,dir));
    for(const pair of Object.values(tests))for(const part of pair)assert.ok(!part.hit(from,dir));
  }
  counts.damageTests++;
}
console.log(JSON.stringify({priorHash,bands,counts,rows,casts}));
