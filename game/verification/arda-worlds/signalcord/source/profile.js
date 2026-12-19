({width,height,smooth})=>{
 const r=view.depot,gl=r.gl,rig=r.mechanics,layer=document.createElement('canvas');
 layer.width=width;layer.height=height;const ctx=layer.getContext('2d',{willReadFrequently:true});
 const focal=Math.min(.77*width,1.25*height),radius=.45,N=128;
 const prog=gl.createProgram();
 for(const [ty,src]of [[gl.VERTEX_SHADER,`attribute vec3 point;uniform vec3 eye;uniform vec2 heading,proj;
 void main(){vec3 d=point-eye;float z=dot(d.xz,heading);gl_Position=vec4(dot(d.xz,vec2(heading.y,-heading.x))*proj.x,d.y*proj.y,1.0006*z-.120036,z);}`],[gl.FRAGMENT_SHADER,'precision mediump float;void main(){gl_FragColor=vec4(1.);}']]){
  const s=gl.createShader(ty);gl.shaderSource(s,src);gl.compileShader(s);if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s));gl.attachShader(prog,s);
 }gl.bindAttribLocation(prog,0,'point');gl.linkProgram(prog);if(!gl.getProgramParameter(prog,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(prog));const buf=gl.createBuffer();
 function proxy(q,vertices){
  const oldprog=gl.getParameter(gl.CURRENT_PROGRAM), oldbuf=gl.getParameter(gl.ARRAY_BUFFER_BINDING),id=0;
  const attr=key=>gl.getVertexAttrib(id,key),source=attr(gl.VERTEX_ATTRIB_ARRAY_BUFFER_BINDING),enabled=attr(gl.VERTEX_ATTRIB_ARRAY_ENABLED),size=attr(gl.VERTEX_ATTRIB_ARRAY_SIZE),type=attr(gl.VERTEX_ATTRIB_ARRAY_TYPE),norm=attr(gl.VERTEX_ATTRIB_ARRAY_NORMALIZED),stride=attr(gl.VERTEX_ATTRIB_ARRAY_STRIDE),off=gl.getVertexAttribOffset(id,gl.VERTEX_ATTRIB_ARRAY_POINTER),cull=gl.isEnabled(gl.CULL_FACE);
  const cam=q.camera;gl.useProgram(prog);gl.disable(gl.CULL_FACE);gl.bindBuffer(gl.ARRAY_BUFFER,buf);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(vertices.flat()),gl.STREAM_DRAW);gl.enableVertexAttribArray(id);gl.vertexAttribPointer(id,3,gl.FLOAT,false,0,0);
  gl.uniform3f(gl.getUniformLocation(prog,'eye'),cam.x,boardingEyeHeight(cam),cam.z);gl.uniform2f(gl.getUniformLocation(prog,'heading'),Math.sin(cam.yaw),Math.cos(cam.yaw));gl.uniform2f(gl.getUniformLocation(prog,'proj'),2*focal/width,2*focal/height);
  gl.drawArrays(gl.TRIANGLES,0,vertices.length);gl.useProgram(oldprog);if(cull)gl.enable(gl.CULL_FACE);
  if(source){gl.bindBuffer(gl.ARRAY_BUFFER,source);gl.vertexAttribPointer(id,size,type,norm,stride,off);}if(!enabled)gl.disableVertexAttribArray(id);gl.bindBuffer(gl.ARRAY_BUFFER,oldbuf);
 }
 function profile(q){
  const cam=q.camera,T=q.actors.find(a=>a.id===q.target), f=[Math.sin(cam.yaw),Math.cos(cam.yaw)],v=[f[1],-f[0]],ds=(T.x-cam.x)*f[0]+(T.z-cam.z)*f[1],sy=cam.y+(cam.crouching?.87:1.25),ty=T.y+(T.crouching?.87:1.25),slope=(ty-sy)/ds;
  const side=p=>(p[0]-T.x)*v[0]+(p[2]-T.z)*v[1],dist=p=>(p[0]-cam.x)*f[0]+(p[2]-cam.z)*f[1],h=p=>p[1]-sy-slope*dist(p),centreLat=(cam.x-T.x)*v[0]+(cam.z-T.z)*v[1];
  const geom={},groups=new Map(),faces=q.auditMaterials?Object.fromEntries(sourceParts(T).map(j=>[j.id,j.mesh.faces])):null;let minY=Infinity,maxY=-Infinity,cut=null,actualJoint=null;
  function sample(j,M){
   function world(a){return [0,1,2].map(k=>M[k]*a[0]+M[4+k]*a[1]+M[8+k]*a[2]+M[12+k])}
   const points=j.vertices.map(world), vv=points.map(side), hs=points.map(h), lateral=[],allR=points.map(p=>Math.hypot(p[0]-T.x,p[2]-T.z));
   const min0=Math.min(...points.map(p=>p[1])),max0=Math.max(...points.map(p=>p[1]));minY=Math.min(minY,min0);maxY=Math.max(maxY,max0);
   for(const face of j.faces){const ix=face.indices;for(let n=1;n+1<ix.length;n++){const idx=[ix[0],ix[n],ix[n+1]],xs=[];for(let k=0;k<3;k++){
    let i=idx[k],b=idx[(k+1)%3];if((hs[i]>0)===(hs[b]>0))continue;const t=hs[i]/(hs[i]-hs[b]);const p=points[i].map((a,k)=>a+t*(points[b][k]-a));xs.push([side(p),dist(p)]);lateral.push(side(p));
   }if(xs.length===2&&(xs[0][0]-centreLat)*(xs[1][0]-centreLat)<=0&&xs[1][0]!==xs[0][0]){let t=(centreLat-xs[0][0])/(xs[1][0]-xs[0][0]),d=xs[0][1]+t*(xs[1][1]-xs[0][1]);if(d>=0&&(cut===null||d<cut)){cut=d;actualJoint=j.id}}}}
   geom[j.id]={vertical:[min0,max0],side:[Math.min(...vv),Math.max(...vv)],maxRadius:Math.max(...allR),torsoPlane:lateral.length?[Math.min(...lateral),Math.max(...lateral)]:null};
  }
  function primitives(kind){
   const tri=[],ring=[];const cc=[T.x,ty,T.z];
   for(let i=0;i<N;i++){let a=i*2*Math.PI/N;let x=T.x+radius*Math.cos(a),z=T.z+radius*Math.sin(a);ring.push([x,sy+slope*dist([x,0,z]),z])}
   for(let i=0;i<N;i++){let a=ring[i],b=ring[(i+1)%N];
    if(kind==='disk'){tri.push(cc,a,b);continue}
    let top=[a[0],maxY,a[2]],bot=[a[0],minY,a[2]],tp=[b[0],maxY,b[2]],bt=[b[0],minY,b[2]];
    tri.push([T.x,minY,T.z],bot,bt,[T.x,maxY,T.z],top,tp,bot,bt,tp,bot,tp,top);
   }return tri;
  }
  const base=rig.draw,quant=x=>Math.round(x*1e6)/1e6;
  function pass(kind){
   rig.draw=function(observer,all,now,heightAt){
    const tag=all.filter(p=>p.id===q.target);if(tag.length!==1)throw Error('target missing');
    base.call(this,observer,all.filter(p=>p.id!==q.target),now,heightAt);
    gl.clear(gl.COLOR_BUFFER_BIT);
    if(kind==='disk'||kind==='column'){proxy(q,primitives(kind));return [];}
    if(kind!=='body'){
     gl.colorMask(false,false,false,false);base.call(this,observer,tag,now,heightAt);gl.colorMask(true,true,true,true);
     gl.clear(gl.COLOR_BUFFER_BIT);
    }
    const da=gl.drawArrays,um=gl.uniformMatrix4fv,depth=gl.getParameter(gl.DEPTH_FUNC);let matrix=null,joints;
    gl.uniformMatrix4fv=function(loc,transpose,m){if(loc===rig.transform)matrix=m;return um.call(gl,loc,transpose,m)};
    gl.drawArrays=function(mode,first,count){
     if(!joints){const b=gl.getParameter(gl.ARRAY_BUFFER_BINDING),raw=[...rig.buffers].find(v=>v[1]===b)[0];joints=new Map(raw.joints.filter(j=>j.count).map(j=>[j.first,j]));}
     const j=joints.get(first);if(!j||j.count!==count)throw Error('unknown joint range');
     if(kind==='body'){sample(j,matrix);groups.set(j.id,true);return da.call(gl,mode,first,count)}
     if(kind.startsWith(j.id+'#')){
      const custom=kind.slice(j.id.length+1);let next=first;const modelFaces=faces[j.id];if(modelFaces.length!==j.faces.length)throw Error('Mismatch original equipped mesh');
      gl.depthFunc(gl.LEQUAL);for(let i=0;i<j.faces.length;i++){
       const n=(j.faces[i].indices.length-2)*3;if(modelFaces[i].material===custom)da.call(gl,mode,next,n);next+=n;
      }if(next!==first+count)throw Error('Unmatched triangle count');return;
     }if(kind===j.id){gl.depthFunc(gl.LEQUAL);return da.call(gl,mode,first,count)}
    };
    try{base.call(this,observer,tag,now,heightAt)}finally{gl.drawArrays=da;gl.uniformMatrix4fv=um;gl.depthFunc(depth)}
    return [];
   };
   try{ctx.clearRect(0,0,width,height);r.lastView=null;r.draw(ctx,cam,q.actors,cam.yaw,q.timeMs,focal,boardingEyeHeight(cam),[],view.floorAt.heightAt);}
   finally{rig.draw=base;}
   const {data}=ctx.getImageData(0,0,width,height),out=[];for(let i=0;i<width*height;i++)if(data[4*i+3])out.push(256*i+data[4*i+3]);return out;
  }
  const body=pass('body'),disk=pass('disk'),column=pass('column'),columns=new Set(column.map(x=>x>>8)),parts={};
  if(body.length) for(const j of groups.keys()){
     const mask=pass(j);if(mask.length) parts[j]={visible:mask.length,outsideColumn:mask.filter(v=>!columns.has(v>>8)).length};
  }
  const materialCoverage={};
  if(faces)for(const j of Object.keys(parts)){materialCoverage[j]={};for(const mat of new Set(faces[j].map(f=>f.material))){const n=pass(j+'#'+mat).length;if(n)materialCoverage[j][mat]=n}}
  const xy=centreLat,entry=ds-Math.sqrt(radius*radius-xy*xy);
  const entryP=[cam.x+f[0]*entry,sy+slope*entry,cam.z+f[1]*entry];
  const entryScreen=[width/2,height/2-focal*(entryP[1]-boardingEyeHeight(cam))/entry];
  return {materialCoverage,body,disk,column,parts,geom,ray:{side:xy,entry,entryP,entryScreen,modelEntry:cut,joint:actualJoint},height:[minY,maxY]};
 }window.spindleProfile=profile;
}
