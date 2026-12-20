import {face,box} from "../../depot/geometry.js";

export const icewireMaterials={
  iwIron:{color:"#192834"}, iwSeal:{color:"#ff4a25"},
  iwCore:{color:"#ffd27c"}, iwIce:{color:"#fff5d2"}
};

// The AI lock cuts off pulses anywhere the line crosses the middle basin.
// Follow that exact footprint even though the water itself is much lower.
export function markChannel(model,channel) {
  const edge=channel.w/2, south=channel.z-channel.d/2, north=channel.z+channel.d/2;
  const paint=(mat,a,b,c,d)=>face(model,mat,[a,b,c,d]);
  const rect=(mat,x0,x1,z0,z1,y)=>paint(mat,[x0,y,z0],[x0,y,z1],[x1,y,z1],[x1,y,z0]);

  // Flat enamel plates repeat the padlock on the closed ferry gate.
  function lock(point) {
    const band=(mat,l,r,b,t,h)=>paint(mat,point(l,b,h),point(r,b,h),point(r,t,h),point(l,t,h));
    band("iwIron",-.53,.53,-.5,.5,0);
    band("iwIce",-.218,.218,.294,.385,1);
    for(const k of [-.17,.17])band("iwIce",k-.048,k+.048,.013,.307,1);
    band("iwSeal",-.333,.333,-.343,.074,2);
    band("iwIron",-.05,.05,-.221,-.032,3);
  }

  for(const side of [-1,1]){
    const x=side*edge;
    // A hot seam along the coping, broken into pairs wherever the AI has
    // clamped the circuit. The return stripe descends the existing quay wall.
    const run=(mat,u,v,z0,z1,y)=>rect(mat,x+side*u,x+side*v,z0,z1,y);
    run("iwIron",0,.396,south,north,.026);
    run("iwSeal",.054,.193,south,north,.029);
    const wall=(mat,z0,z1,y0,y1,depth)=>{
      const u=x-side*depth;
      paint(mat,[u,y0,z0],[u,y1,z0],[u,y1,z1],[u,y0,z1]);
    };
    wall("iwIron",south,north,-.31,.008,.004);
    wall("iwSeal",south,north,-.178,-.058,.008);
    const step=(north-south)/10;
    for(let i=0;i<10;i++){
      const z=south+step*(i+.5);
      for(const offset of [-.15,.05]){
        run("iwCore",.025,.371,z+offset,z+offset+.099,.033);
        wall("iwCore",z+offset,z+offset+.099,-.277,-.034,.012);
      }
      if(i%3===0){
        lock((a,b,h)=>[x-side*(.014+.002*h),-.364+b*.71,z+side*a*.78]);
        lock((a,b,h)=>[x+side*(.507-b*.67),.035+.002*h,z-side*a*.73]);
      }
    }

    // At the south crossing the deck hides the foot of the wall. Continue
    // the painted bearing across the paving so it reads from the upper ramp.
    // Leave bare stone under the runner's boots on each approach.
    for(const [lo,hi,y] of [[.396,.85,.026],[.85,1.04,-.012],[1.89,3.88,-.012]]){
      run("iwIron",lo,hi,south,south+.392,y);
      run("iwSeal",lo,hi,south+.052,south+.193,y+.003);
    }
    // The granite ends 38 mm above the street. Turn both colours down
    // the riser to avoid a gap when approaching from the lower paving.
    wall("iwIron",south,south+.392,-.012,.026,-.85);
    wall("iwSeal",south+.052,south+.193,-.009,.029,-.852);
    for(const u of [2.02,2.23,3.49,3.68]){
      run("iwCore",u,u+.116,south+.027,south+.358,-.005);
    }
    lock((a,b,h)=>[x+side*2.86+a*1.01,-.005+.002*h,south+.317+b*1.11]);
  }

  // Wrap the existing iron rail to keep the view clear in front of
  // runners. The top reads from the high deck, both flanks from the ramps.
  const z=south+.05;
  function stripe(mat,a,b,delta){
    const v=.0375+delta;
    rect(mat,a,b,z-.037,z+.037,.68+v);
    for(const k of [-1,1]){
      const w=z+k*v;
      paint(mat,[a,.644,w],[a,.716,w],[b,.716,w],[b,.644,w]);
    }
  }
  // Leave both ends bare where the sightline grazes the rail.
  stripe("iwSeal",-edge+1,edge-1,.0015);
  for(let i=-3;i<=3;i++){
    stripe("iwCore",i-.127,i-.035,.003);
    stripe("iwCore",i+.035,i+.127,.003);
  }

  // The lock on the coping turns edge-on along the ramp. Near the end
  // of each stripe a clamp repeats the same seal facing up the approach.
  for(const side of [-1,1]){
    const x=side*2.52, y=.842;
    box(model,"iwIron",x,.677,z,.118,.147,.119);
    box(model,"iwCore",x,.677,z,.055,.154,.124);
    box(model,"iwIron",x,y,z,.059,.223,.223);
    for(const k of [-1,1]){
      lock((a,b,h)=>[x+k*(.032+h*.002),y+b*.223,z-k*a*.212]);
    }
  }
}
