// Continue the Wickglass / Fanlight comparison against the delivered meshes.
// Float32 here means vertex packing only. Both casts keep native endpoints.
import assert from 'node:assert/strict';
const mesh=scene.meshes.find(m=>m.id===frame.name);
const placed=scene.instances.filter(i=>i.mesh===frame.name);
assert.equal(placed.length,1);
assert.deepEqual(placed[0].position,[0,0,0]);
assert.equal(placed[0].rotationY,0);
assert.deepEqual(placed[0].scale,[1,1,1]);
const oldFaces=mesh.faces.slice(0,286);
const oldLength=Math.max(...oldFaces.flatMap(f=>f.indices))+1;
const priorHash=createHash('sha256').update(JSON.stringify(
  [oldFaces,mesh.vertices.slice(0,oldLength),placed])).digest('hex');
assert.equal(mesh.faces.length,phase==='after'?292:286);

function compile(first,packed,expected) {
  const all=[], tests=[];
  for(let idx=first;idx<first+6;idx++){
    const face=mesh.faces[idx];
    assert.equal(face.material,'hoistGlaze');
    const points=face.indices.map(i=>mesh.vertices[i].map(x=>packed?Math.fround(x):x));
    all.push(...points);
    assert.equal(points.length,4);
    for(let i=2;i<4;i++)tests.push([idx,triangle(points[0],points[i-1],points[i])]);
  }
  const box=[0,1,2].map(i=>[Math.min(...all.map(v=>v[i])),Math.max(...all.map(v=>v[i]))]);
  assert.equal(new Set(all.map(v=>v.join('/'))).size,8);
  for(const p of all)for(let i=0;i<3;i++){
    assert.ok(box[i].includes(p[i]));
    assert.ok(expected[i].some(x=>Math.abs(x-p[i])<1e-6));
  }
  for(let i=0;i<3;i++)assert.ok(box[i][0]>bounds[i][0] && box[i][1]<bounds[i][1]);
  return {box, hit(p,d){
    const intervalHit=interval(p,d,box);
    let found=null;
    for(const [face,test] of tests){
      const t=test(p,d);
      if(t!==false&&(!found||t<found.t))found={face,t};
    }
    assert.equal(!!found,!!intervalHit);
    if(!found)return null;
    assert.ok(Math.abs(found.t-intervalHit[0])<1e-10);
    const at=p.map((x,i)=>x+d[i]*found.t);
    // Exclude the plane of entry, where the margin is always zero.
    const margins=at.map((x,i)=>Math.min(box[i][1]-x,x-box[i][0]));
    const axis=margins.indexOf(Math.min(...margins));
    const spare=Math.min(...margins.filter((_,i)=>i!==axis));
    assert.ok(spare>0);
    return {face:found.face,at,axis,spareMm:1000*spare};
  }};
}
const tests={},bands={},rows=[];
const gauge=phase==='before'?0:Math.round(2000*Math.abs(
  mesh.vertices[mesh.faces[286].indices[0]][1]-1.21));
if(phase==='after')assert.ok(gauge===4||gauge===8);
for(const [name,first,expected]of [
    ['south',280,[[6.346,6.754],[1.975,1.983],[-20.313,-20.307]]],
    ['north',286,[[6.346,6.754],[1.21-gauge/2000,1.21+gauge/2000],[-19.893,-19.887]]]]){
  if(first>=mesh.faces.length)continue;
  const pair=[compile(first,false,expected),compile(first,true,expected)];
  tests[name]=pair;
  bands[name]=pair.map(b=>b.box);
}
const counts={segments:0,clear:0,reverseLamp:0,reverseFrame:0,clearHits:0,box:0,packedPulseTests:0};
for(const c of contacts){
  const a=paths['c'+c.cyan+'-'+c.cyanMark],b=paths['a'+c.amber+'-'+c.amberMark];
  const label="C"+c.cyan+"/A"+c.amber+" "+c.cyanMark+c.amberMark;
  for(let t=0;t<=c.throughTick;t++){
    const p=a[t],q=b[t],d=sub(q,p),r=sub(p,q);
    const clear=c.amberToCyan.some(([i,j])=>t>=i&&t<=j);
    assert.equal(clear,c.cyanToAmber.some(([i,j])=>t>=i&&t<=j));
    const box=interval(q,r,bounds),shaft=lamp.hit(q,r),rail=frame.hit(q,r);
    counts.segments++;
    if(shaft)counts.reverseLamp++;
    if(rail)counts.reverseFrame++;
    if(clear){
      counts.clear++;
      if(box||shaft||rail||marker.hit(q,r))counts.clearHits++;
    }
    if(!box)continue; // Both packed and original tie boxes strictly inside #78.
    counts.box++;
    for(const [name,[source,packed]] of Object.entries(tests)){
      const f=source.hit(p,d),g=packed.hit(p,d),u=source.hit(q,r),v=packed.hit(q,r);
      assert.equal(!!f,!!g);
      assert.equal(!!u,!!v);
      assert.equal(!!u,!!f);
      if(!f)continue;
      assert.ok(rail&&!clear);
      rows.push({name,label,t,source:[f,u],packed:[g,v]});
    }
  }
}
assert.equal(counts.segments,total.segments);
assert.equal(counts.clear,total.clear);
assert.equal(counts.reverseLamp,total.lampMesh);
assert.equal(counts.reverseFrame,complete.any);
assert.equal(counts.box,total.lanternCrossings);
assert.equal(counts.clearHits,0);
for(const [p,q] of read(folder+'/'+phase+'-aim.json')){
  for(const [,packed] of Object.values(tests)){
    assert.ok(!packed.hit(p,sub(q,p)));
    assert.ok(!packed.hit(q,sub(p,q)));
  }
  counts.packedPulseTests++;
}
console.log(JSON.stringify({priorHash,bands,counts,rows}));
