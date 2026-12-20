// Static and active camera twins for the established return seam.
import {indexScene} from './ParallaxArrivals/scene_segments.mjs';
import {registerHooks} from 'node:module';
import {readFileSync,writeFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
import {gunzipSync} from 'node:zlib';
import assert from 'node:assert/strict';

const [game,ledger,out,trial]=process.argv.slice(2);
const file=p=>pathToFileURL(resolve(game,'wwwroot',p));
const renderer=file('world-renderer.js');
const hook=registerHooks({load(url,ctx,next){
 const r=next(url,ctx);
 if(url!==renderer.href)return r;
 return {...r,source:Buffer.from(r.source).toString()+'\nexport {rigFor,poseMatrices,transformPoint,sceneDrawsHand};\n'};
}});
const {rigFor,poseMatrices,transformPoint,sceneDrawsHand}=await import(renderer);
hook.deregister();
const {eyeHeight}=await import(file('movement-stance.js'));
const {worldScene}=await import(file('assets/worlds/tokyo/scene.js'));
const {dressSector}=await import(file('assets/frontline-art.js'));
const json=p=>JSON.parse(readFileSync(file('assets/'+p)));
const map=json('maps/tokyo.json'),sector=json('frontlines.json').tokyo;
const blocks=[...map.blocks,...sector.cover];
const scene=dressSector(worldScene,{...map,world:'tokyo',blocks,
  walkSurfaces:[...(map.walkSurfaces??[]),...sector.walkSurfaces]});
const idx=indexScene(scene);
const room=JSON.parse(readFileSync(ledger));
const ref=JSON.parse(gunzipSync(readFileSync(new URL('../verification/arda-worlds/reedtip/routes/after-verts.json.gz',import.meta.url))));
const rows={},cases=[],materials={},contacts={};
const actors={};
function target(r,stance){
 const actor={id:r.target,team:r.target==='c1'?'cyan':'amber',modelId:'wayfinder',x:r.goal[0],z:r.goal[2],y:0,
   grounded:true,activeSlot:r.slot,activeSkinId:'m4a4-base',crouching:stance[1]==='C',yaw:r.heading,walkAmount:0,walkPhase:0};
 const key=JSON.stringify(actor);
 if(actors[key])return actors[key];
 const rig=rigFor(actor,scene.crewOutfit);
 const mat=poseMatrices(actor,4500,rig,()=>0);
 const meshes=rig.joints.flatMap((part,i)=>sceneDrawsHand(actor,part)?[]:[{
     id:part.id,faces:part.faces,vertices:part.vertices.map(v=>transformPoint(mat[i],v))}]);
 const instances=meshes.map(m=>({mesh:m.id,rotationY:0,scale:[1,1,1],position:[0,0,0]}));
 return actors[key]=indexScene({meshes,instances});
}
for(const [state,flags] of Object.entries(ref.sweep)){
  for(let i=0;i<flags.length;i++)if(flags[i]==='X'){
    cases.push(state+'/'+i);
    let [name,n,team,stance,sign,tick]=state.split('/');
    for(const [dt,j] of [[0,i],[-1,i],[1,i],[0,i-1],[0,i+1],[0,8]]){
      const k=[name,n,team,stance,sign,+tick+dt,j].join('/');
      const r=room.rows[k];
      assert(r,k);
      const end=(p,d,t)=>p.map((v,l)=>v+d[l]*t);
      const eye=[r.source[0],eyeHeight({y:0,crouching:stance[0]==='C'}),r.source[2]];
      const horizon=[Math.sin(r.yaw),0,Math.cos(r.yaw)];
      const cast=(p,d)=>{
        const limit=end(p,d,r.along+2);
        const staticHits=idx.cast(p,limit);
        const actor=target(r,stance).cast(p,limit)[0]??null;
        const s=staticHits[0]??null;
        const depth=h=>h?h[3]/Math.hypot(...d):null;
        return {eye:p,ray:d,first:s,staticDepth:depth(s),actor,actorDepth:depth(actor),
          before:staticHits.filter(h=>depth(h)<r.entry)};
      };
      const shot=cast(r.source,r.ray),camera=cast(eye,horizon);
      if(dt===0&&j===i){
        assert(r.recipient===r.target && (trial ? !shot.before.length : shot.before.length));
        for(const [id,face,material] of shot.before){
          const m=scene.meshes.find(q=>q.id===id);
          const f=m.faces[face];
          contacts[id+'/'+face]={id,material,face,vertices:f.indices.map(v=>m.vertices[v]),decal:f.decal??false};
          materials[material]=(materials[material]??0)+1;
        }
      }
      rows[k]={native:r,shot,camera};
    }
  }
}
// Also request every crossing directly from the server, including tangents
// previously omitted when their exact entry was unknown.
const chart={};
for(const [s,flags] of Object.entries(room.sweeps)){
 let mask='';
 for(let i=0;i<flags.length;++i){
    const r=room.rows[s+'/'+i];
    if(!r){assert((i===17||i===106)&&flags[i]==='.');mask+='?';continue;}
    const hit=idx.cast(r.source,r.source.map((v,j)=>v+r.entry*r.ray[j]))[0];
    mask+=r.stopped?(hit?'#':'-'):(hit?'X':'+');
 }
 chart[s]=mask;
}
console.log(cases.length,materials,Object.keys(contacts));
const witness=rows[cases[0]];
console.log(witness.shot.staticDepth,witness.native.entry,witness.camera.staticDepth);
writeFileSync(out,JSON.stringify({cases,rows,contacts,materials,triangles:idx.count,chart}));
