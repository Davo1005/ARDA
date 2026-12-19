// The Star dial is the calibrated chart built by aperture.js. Its centre
// and the missing 30° sector are fixed. The removable mirror sits slightly
// closer to the visitor so that the chart and its brass rim remain visible.
const shadow=[28,44,60],bright=[255,237,166],brass=[234,153,61],silver=[194,242,247];
const amber=[255,188,65],green=[94,249,202],red=[248,93,53];

export function mirrorSignal(camera,eye,{active,player}){
  const signal=player?.mirrorSignal;
  if(active || !signal || camera.z>=-3.86)return;
  const {stage,hour,elapsed,still,turning}=signal;
  const hit=stage==="sent",miss=stage==="blocked";
  const rotation=still || !turning ? 1 : Math.min(1,elapsed/260);
  const angle=(hour-1+rotation*rotation*(3-2*rotation))*Math.PI/6;
  const u=Math.sin(angle),v=Math.cos(angle);
  const faces=[];
  const draw=(color,z,points,opacity=1)=>faces.push({
    color,opacity,points:points.map(([x,y])=>[5.5+x,1.77+y,-3.65-z])
  });
  const polar=(r,w)=>[r*u+w*v,r*v-w*u];
  const halo=(color,z,x,y,r,n,opacity=1)=>draw(color,z,Array.from({length:n},(_,i)=>{
    const a=i*2*Math.PI/n;
    return [x+r*Math.sin(a),y+r*Math.cos(a)];
  }),opacity);
  // The crew salvaged a hexagonal glass plate. The six triangular facets
  // share the central rivet and rotate with the sighting notch.
  halo(shadow,.238,0,0,.196,18);
  halo(brass,.243,0,0,.166,18);
  const point=i=>polar(.132*Math.cos(i*Math.PI/3),.132*Math.sin(i*Math.PI/3));
  for(let i=0;i<6;i++)draw([silver,[94,157,189],[49,101,155]][i%3],.246,[[0,0],point(i),point(i+1)]);
  draw(shadow,.251,[polar(.058,-.065),polar(.214,0),polar(.058,.065)]);
  draw(bright,.256,[polar(.079,-.04),polar(.192,0),polar(.079,.04)]);
  halo(shadow,.265,0,0,.039,8);
  const reach=hit ? 1.11 : miss ? .59 : .515;
  const color=hit?green:miss?red:amber;
  const ray=(z,a,b,w,color,alpha=1)=>draw(color,z,
    [polar(a,-w),polar(b,-w),polar(b,w),polar(a,w)],alpha);
  ray(.268,.178,reach,.044,color,.23);
  ray(.272,.185,reach,.016,color);
  ray(.275,.191,reach,.006,bright);
  // One glint travels along the ray. On reduced motion it starts at rest.
  const phase=still?1:Math.min(1,Math.max(0,elapsed-(turning?260:0))/720);
  const [x,y]=polar(.19+(reach-.19)*phase,0);
  halo(color,.278,x,y,.089,10,.27);
  halo(bright,.281,x,y,.031,8);
  if(miss){
    for(const s of [-1,1])draw(red,.289,[polar(.518,-.073*s),polar(.549,-.083*s),
      polar(.669,.073*s),polar(.638,.083*s)]);
  }
  if(hit){
    // A folded receipt with a wax stamp is clipped to the outgoing ray.
    const note=(c,z,...points)=>draw(c,z,points.map(([a,b])=>[x+a,y+b]));
    note(shadow,.285,[-.21,-.137],[.21,-.137],[.21,.137],[-.21,.137]);
    note(green,.289,[-.187,-.11],[.187,-.11],[.187,.11],[-.187,.11]);
    note(shadow,.293,[-.187,.106],[.187,.106],[0,-.051]);
    note(bright,.297,[-.186,.11],[.186,.11],[0,-.018]);
    halo([171,61,43],.301,x,y-.021,.05,10);
    halo(red,.305,x,y-.021,.034,10);
  }
  return faces;
}
