// Airborne streaks are a screen pass in both renderers. At an open threshold
// the camera and the portion of the room in view can have different weather.
// Use the authored openings, including their reveals, without changing the
// ceiling test used by audio or adding faces to the collision map.
export function quayRain(layout) {
  const doors=new Map(layout.doors.map(d=>[d.id,d]));
  const floor=id=>layout.walkSurfaces.find(s=>s.id===id).startY;
  function opening(id,sign,inner,outer,y=0,trim=.025,sill=0) {
    const d=doors.get(id);
    return {...d,sign,inner,outer,y:y+sill,width:d.width-2*trim,height:d.height-trim-sill};
  }
  const kitchen=floor("sailmaker-kitchen"), loft=floor("sailmaker-loft");
  const repair=floor("repair-loft-floor");
  const roofs=[
    // [west, east, south, north, lowest floor, highest ceiling, openings]
    [17.8,24.2,13.94,20.06,kitchen,8.59,[
      opening("sailmakers-threshold",-1,18.24,17.84,kitchen,.07),
      // The open book stands above the sill. Leave the desk and its pages dry.
      {axis:"z",x:18,z:18.785,width:1.48,height:1.42,y:6.55,sign:-1,inner:18.3,outer:17.9}
    ]],
    [-21.66,-14.44,-18.43,-9.73,repair,6.75,[
      // The sign projects below the crossbeam and the posts stand proud.
      opening("repair-loft-quay-entry",-1,-17.78,-18.26,repair,.21),
      opening("repair-loft-market-exit",1,-10.18,-9.98,repair)
    ]],
    [-20.19,-13.81,10.79,19.21,0,5.4,[
      // The two thresholds have raised copper strips.
      opening("ice-house-quay-door",-1,-19.65,-20.1,0,.03,.07),
      opening("ice-house-delivery-door",1,-14.35,-13.9,0,.03,.07)
    ]],
    [-7.45,7.45,-8.4,8.4,0,6.8,[
      opening("quay-entry",-1,-7.75,-8.25),
      opening("street-exit",1,6.75,7.25)
    ]]
  ];

  function underRoof([w,e,s,n,base,top],x,z,y){
    return x>=w && x<=e && z>=s && z<=n && y>base && y<top;
  }

  return function drawRain(ctx,camera,eye,yaw,focal,sheltered,players,draw) {
    const {x,z}=camera;
    const room=roofs.find(roof=>underRoof(roof,x,z,eye));
    if(!room && sheltered)return;
    const {width,height}=ctx.canvas, sin=Math.sin(yaw), cos=Math.cos(yaw);
    for(const roof of roofs){
      if(room && roof!==room)continue;
      for(const door of roof[6]){
        if(roof===roofs[0] && (eye>=loft)!==(door.y>=loft))continue;
        const alongX=door.axis==="x";
        const pos=alongX?z:x, side=alongX?x-door.x:z-door.z;
        const distance=(pos-door.outer)*door.sign;
        // Outside, remove only the near doorway. Rain in the space between
        // viewer and facade progressively fills the opening farther away.
        if(!room && (distance<0 || distance>=3))continue;
        const range=room?0:Math.hypot(distance,Math.max(0,Math.abs(side)-door.width/2));
        if(range>=3)continue;
        const scale=Math.min(1,(3-range)/2);
        const half=door.width*scale/2, mid=door.y+door.height/2;
        function aperture(plane) {
          const d=plane-pos;
          const right=alongX?-sin*d:cos*d, depth=alongX?cos*d:sin*d;
          const ds=alongX?cos:-sin, dz=alongX?sin:cos;
          const a=-side-half,b=-side+half;
          return project(width,height,focal,mid-eye,door.height*scale/2,
            right+ds*a,depth+dz*a,right+ds*b,depth+dz*b);
        }
        if(!room){
          const hole=aperture(door.outer);
          if(!hole)continue;
          hole.rect(0,0,width,height);
          ctx.save();
          ctx.clip(hole,"evenodd");
          draw();
          ctx.restore();
          return;
        }
        // Intersect both jambs, even when the near one straddles the eye.
        // While standing in the reveal only the part ahead can hide rain.
        const far=aperture(pos+door.sign*Math.max(.02,-distance));
        if(!far)continue;
        const inRoom=(door.inner-pos)*door.sign>.01;
        const near=inRoom && aperture(door.inner);
        if(inRoom && !near)continue;
        ctx.save();
        ctx.clip(far);
        if(near)ctx.clip(near);
        for(const peer of players){
          if(peer.id===camera.id || !underRoof(room,peer.x,peer.z,(peer.y??0)+1))continue;
          if(room===roofs[0] && ((peer.y??0)>=loft)!==(eye>=loft))continue;
          const dx=peer.x-x, dz=peer.z-z;
          protectFigure(ctx,peer,eye,focal,dx*cos-dz*sin,dx*sin+dz*cos);
        }
        draw();
        ctx.restore();
      }
    }
    if(!room)draw();
  };
}

// The camera stays level, so each jamb is vertical. Trim the horizontal
// segment against the eye plane before dividing by depth on a grazing turn.
function project(w,h,f,centre,half,x0,z0,x1,z1) {
  const near=.001;
  if(z0<near && z1<near)return null;
  if(z0<near){x0+=(x1-x0)*(near-z0)/(z1-z0);z0=near;}
  if(z1<near){x1+=(x0-x1)*(near-z1)/(z0-z1);z1=near;}
  const a=w/2+f*x0/z0, b=w/2+f*x1/z1;
  if(Math.max(a,b)<=0 || Math.min(a,b)>=w)return null;
  const path=new Path2D();
  path.moveTo(a,h/2-f*(centre+half)/z0);
  path.lineTo(b,h/2-f*(centre+half)/z1);
  path.lineTo(b,h/2-f*(centre-half)/z1);
  path.lineTo(a,h/2-f*(centre-half)/z0);
  path.closePath();
  return path;
}

// Cut a conservative head, shoulder and boot outline for a sheltered peer.
// Apply one clip at a time so overlapping silhouettes cannot cancel out.
// No readback, second scene pass or changes to the underlying actor mesh.
function protectFigure(ctx,peer,eye,f,side,depth){
  if(depth<=.04)return;
  const {width,height}=ctx.canvas;
  const scale=f/depth, x=width/2+side*scale;
  const radius=.46+.16*Math.abs(side)/depth;
  if(x+radius*scale<0 || x-radius*scale>width)return;
  const base=height/2+scale*(eye-(peer.y??0));
  const top=base-scale*(peer.crouching?1.55:1.93);
  const path=new Path2D();
  path.rect(0,0,width,height);
  path.moveTo(x-.26*scale,top);
  path.lineTo(x+.26*scale,top);
  path.lineTo(x+radius*scale,top+.36*scale);
  path.lineTo(x+radius*scale,base+.06*scale);
  path.lineTo(x-radius*scale,base+.06*scale);
  path.lineTo(x-radius*scale,top+.36*scale);
  path.closePath();
  ctx.clip(path,"evenodd");
}
