/* Classify the actual submitted vertex-buffer spans at the five parity cameras. */
async world => {
  const NativeImage=window.Image,requested=[];
  window.Image=class extends NativeImage {
    constructor(...args){
      super(...args);
      const loaded=new Promise(resolve=>this.addEventListener('load',()=>setTimeout(resolve,0),{once:true}));
      requested.push({image:this,loaded});
    }
  };
  const [{ArenaView},{worldTriangles},{frontlineStops}]=await Promise.all([
    import('/arena.js'),import('/depot-renderer.js'),import('/frontline-tour.js')
  ]);
  const canvas=document.createElement('canvas');
  canvas.width=480;canvas.height=270;
  const view=new ArenaView(canvas);
  const layout=await(await fetch('/api/arena?'+new URLSearchParams({world}))).json();
  await view.setArena(layout);
  await Promise.all(requested.filter(({image})=>image.src).map(({image,loaded})=>Promise.all([image.decode(),loaded])));
  await new Promise(resolve=>requestAnimationFrame(resolve));
  window.Image=NativeImage;
  const renderer=view.depot, gl=renderer?.gl;
  if(!gl)throw Error('Fixed range inspection needs WebGL');
  const data=worldTriangles(view.scene,world).data;
  const ctx=canvas.getContext('2d',{willReadFrequently:true});
  const stops=frontlineStops(world,view.scene);
  const deck=view.scene.frontline.walkSurfaces[1];
  const deckPose={x:deck.x,z:deck.z,y:deck.startY,yaw:stops[1].yaw};
  // Match the ground-facing fixed camera table in frontline_static_check.py.
  const turn=({'reedline-conservatory':.5,'cape-town':.5,gyumri:-.5})[world]??0;
  const forward={...deckPose,name:'Deck forward',yaw:deckPose.yaw-(world==='seoul' ? .1 : 0)};
  const reverse={...deckPose,name:'Deck reverse',yaw:deckPose.yaw+Math.PI+turn};
  const poses=[...stops,forward,reverse]
    .map(pose=>{
      const y=Number.isFinite(pose.y)?pose.y:view.floorAt.heightAt(pose.x,pose.z);
      if(![pose.x,y,pose.z,pose.yaw].every(Number.isFinite))throw Error('Nonfinite audit camera');
      return {...pose,y};
    });
  let tally, prefix;
  function range(first,count) {
    if(first%3 || count%3 || (first+count)*8>data.length)throw Error('Unexpected static triangle range');
    tally.ranges++;
    tally.vertices+=count;
    tally.provablyOffscreenVertices+=prefix[(first+count)/3]-prefix[first/3];
  }
  const draw=gl.drawArrays.bind(gl);
  gl.drawArrays=(mode,first,count)=>{
    if(tally && mode===gl.TRIANGLES){tally.calls++;range(first,count);}
    return draw(mode,first,count);
  };
  const extension=renderer.multiDraw;
  if(extension){
    const multi=extension.multiDrawArraysWEBGL.bind(extension);
    extension.multiDrawArraysWEBGL=(mode,firsts,start,counts,offset,n)=>{
      if(tally && mode===gl.TRIANGLES){
        tally.calls++;
        for(let i=0;i<n;i++)range(firsts[start+i],counts[offset+i]);
      }
      return multi(mode,firsts,start,counts,offset,n);
    };
  }
  const rows=[];
  for(const [index,pose] of poses.entries()){
    const sn=Math.sin(pose.yaw),cs=Math.cos(pose.yaw),eye=pose.y+1.33;
    for(const lens of [1,3]){
      const focal=337.5*lens,tx=240/focal,ty=135/focal;
      prefix=new Uint32Array(data.length/24+1);
      for(let tri=0;tri+1<prefix.length;tri++){
        let common=63;
        for(let corner=0;corner<3;corner++){
          const i=tri*24+corner*8,dx=data[i]-pose.x,dz=data[i+2]-pose.z;
          const d=dx*sn+dz*cs,h=dx*cs-dz*sn,v=data[i+1]-eye;
          const outside=(d<.0599?1:0)|(d>200.1?2:0)|(h>d*tx+.0001?4:0)|
            (-h>d*tx+.0001?8:0)|(v>d*ty+.0001?16:0)|(-v>d*ty+.0001?32:0);
          common&=outside;
        }
        prefix[tri+1]=prefix[tri]+(common?3:0);
      }
      for(const detail of lens===1?[1,.5,0]:[1]){
        tally={calls:0,ranges:0,vertices:0,provablyOffscreenVertices:0};
        ctx.clearRect(0,0,canvas.width,canvas.height);
        renderer.lastView=null;renderer.stillReady=false;renderer.environmentDetail=detail;
        renderer.draw(ctx,{...pose,id:'observer'},[],pose.yaw,2500,focal,eye);
        const rgba=ctx.getImageData(0,0,canvas.width,canvas.height).data;
        let staticPixels=0;
        for(let i=3;i<rgba.length;i+=4)if(rgba[i])staticPixels++;
        if(!staticPixels)throw Error('Empty static range view at '+pose.name);
        const digest=new Uint8Array(await crypto.subtle.digest('SHA-256',rgba));
        rows.push({name:pose.name,stop:index,x:pose.x,y:pose.y,z:pose.z,yaw:pose.yaw,lens,detail,...tally,
          frustumCandidateVertices:tally.vertices-tally.provablyOffscreenVertices,staticPixels,
          rgbaSha256:Array.from(digest,b=>b.toString(16).padStart(2,'0')).join('')});
        tally=null;
      }
    }
  }
  return rows;
}
