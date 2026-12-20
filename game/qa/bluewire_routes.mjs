// Invoked after the Fanlight and Wickglass tests in one isolated Node module.
// Inspect the final model in place. No loader or mesh is replaced.
import assert from 'node:assert/strict';
const hash=obj=>createHash("sha256").update(JSON.stringify(obj)).digest("hex");
const modelData=scene.meshes.find(m=>m.id===frame.name);
const placements=scene.instances.filter(m=>m.mesh===frame.name);
assert.equal(placements.length,1);
const {position,scale,rotationY}=placements[0];
assert.deepEqual(position,[0,0,0]);
assert.deepEqual(scale,[1,1,1]);
assert.equal(rotationY,0);
const count=phase==="after"?6:0;
assert.equal(modelData.faces.length,280+count);
const priorFaces=modelData.faces.slice(0,280);
const priorSize=Math.max(...priorFaces.flatMap(f=>f.indices))+1;
const prior=hash([modelData.vertices.slice(0,priorSize),priorFaces,placements]);
const tieFaces=modelData.faces.slice(280);
const band=[[6.346,6.754],[1.975,1.983],[-20.313,-20.307]];
const tieTris=[];
const points=new Set();
for(const [index,{material,indices}] of tieFaces.entries()){
  assert.equal(material,"hoistGlaze");
  assert.equal(indices.length,4);
  const verts=indices.map(i=>modelData.vertices[i]);
  for(const p of verts){
    points.add(p.map(round).join('/'));
    p.forEach((axis,i)=>assert.ok(band[i].includes(round(axis))));
  }
  for(const k of [2,3])tieTris.push([280+index,triangle(verts[0],verts[k-1],verts[k])]);
}
assert.equal(points.size,count?8:0);
const tieHit=(p,d)=>{
  let nearest=null;
  for(const [face,test] of tieTris){
    const t=test(p,d);
    if(t!==false&&(!nearest||nearest.t>t))nearest={face,t,at:p.map((x,i)=>x+t*d[i])};
  }
  return nearest;
};
const bothWays={segments:0,clear:0,lamp:0,frame:0,throughBox:0,clearImpacts:0};
const samples=[];
for(const c of contacts){
  const label="C"+c.cyan+"/A"+c.amber+" "+c.cyanMark+c.amberMark;
  const a=paths['c'+c.cyan+'-'+c.cyanMark], b=paths['a'+c.amber+'-'+c.amberMark];
  for(let t=0;t<=c.throughTick;t++){
    const p=a[t],q=b[t],d=sub(q,p),r=sub(p,q);
    const clear=c.amberToCyan.some(([i,j])=>t>=i&&t<=j);
    assert.equal(clear,c.cyanToAmber.some(([i,j])=>t>=i&&t<=j));
    const postHit=interval(q,r,bounds);
    const shaftHit=lamp.hit(q,r), back=frame.hit(q,r), mark=marker.hit(q,r);
    if(clear&&(postHit||shaftHit||back||mark))bothWays.clearImpacts++;
    bothWays.segments++;
    if(clear)bothWays.clear++;
    if(postHit)bothWays.throughBox++;
    if(shaftHit)bothWays.lamp++;
    if(back)bothWays.frame++;
    const span=interval(p,d,band);
    if(!span)continue;
    assert.ok(postHit&&!clear);
    // Even if a bar already lies in shadow, check both faces of the new tie.
    const forward=tieHit(p,d), reverse=tieHit(q,r);
    if(count){
      assert.ok(forward&&reverse);
      assert.ok(Math.abs(forward.t-span[0])<1e-10);
      assert.ok(Math.abs(reverse.t+span[1]-1)<1e-10);
    }else assert.ok(!forward&&!reverse);
    samples.push({label,t,shaft:!!shaftHit,frame:!!back,forward,reverse});
  }
}
assert.equal(bothWays.clearImpacts,0);
assert.equal(bothWays.lamp,total.lampMesh);
assert.equal(bothWays.frame,complete.any);
assert.equal(bothWays.throughBox,total.lanternCrossings);
assert.equal(bothWays.segments,total.segments);
assert.equal(bothWays.clear,total.clear);
console.log(JSON.stringify({prior,bothWays,samples,band,tieFaces,points:[...points]}));
