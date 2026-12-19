// Explore-only bell pull at the cab and a visual reply on the semaphore.
// All positions use the same world coordinates as the static fittings.
const dark=[42,32,26],iron=[25,44,52],brass=[222,144,55],gold=[255,205,76];
const paper=[255,234,175],lit=[255,255,213],green=[84,253,186],red=[250,82,45];

export function tramReply(camera,eye,{active,player}){
  const cord=player?.bellCord;
  if(active || !cord)return;
  const {stage,pulls,elapsed,still}=cord;
  const seconds=still?2:Math.max(0,elapsed*.001);
  const tower=stage==="answer" || stage==="wait" || stage==="halt";
  const faces=[];
  // The cord hangs in the YZ plane. The signal arm runs in XY.
  const project=tower ? (x,y,d)=>[x,y,-.24-d] : (u,y,d)=>[-6.052+d,y,-5.24+u];
  function face(color,d,points,opacity=1){
    faces.push({color,opacity,points:points.map(([u,y])=>project(u,y,d))});
  }
  function disk(color,d,x,y,r,alpha=1,n=14){
    face(color,d,Array.from({length:n},(_,i)=>{
      const a=i*2*Math.PI/n;
      return [x+r*Math.sin(a),y+r*Math.cos(a)];
    }),alpha);
  }
  function line(c,d,x,y,u,v,r){
    const k=r/Math.hypot(u-x,v-y),a=k*(v-y),b=k*(x-u);
    face(c,d,[[x-a,y-b],[x+a,y+b],[u+a,v+b],[u-a,v-b]]);
  }
  function lamp(x,y,r,color){
    disk(color,.013,x,y,r*1.82,.23);
    disk(iron,.016,x,y,r*1.07);
    disk(color,.019,x,y,r*.87);
    disk(lit,.022,x,y,r*.46);
  }
  if(tower){
    if(camera.z>=-.3)return;
    const yes=stage==="answer";
    lamp(-.81,3.82,.153,yes?green:pulls===1?gold:red);
    if(yes){
      // A pair of running lights separates into two steady lamps at the tip.
      for(let i=0;i<2;i++){
        const t=Math.max(0,Math.min(1,(seconds-.21*i)/.84));
        const u=(1-(1-t)**2)*(.98-.2*i);
        if(u>.11)lamp(-.81-1.89*u,3.82+1.28*u,.137,green);
      }
    }else{
      const x=-1.9,y=4.56;
      line(dark,.025,x-.36,y,x+.36,y,.117);
      line(pulls===1?gold:red,.029,x-.29,y,x+.29,y,.06);
    }
    return faces;
  }
  if(camera.x<=-6.06)return;
  // Spring return after a short downward pull. The brass ring swings around
  // its top eye at the natural frequency of a short pendulum.
  const t=pulls?seconds:2;
  const release=Math.max(0,t-.2);
  const fall=t>=2?0:t<.2?.174*Math.sin(t*Math.PI/.4)**2:.174*Math.exp(-6*release)*Math.cos(13*release);
  const swing=t>=2?0:.22*Math.exp(-3*release)*Math.sin(Math.sqrt(9.81/.29)*release);
  const len=.291+fall,x=len*Math.sin(swing),y=1.313-len*Math.cos(swing)-.085;
  line(dark,.003,0,1.313,x,y+.079,.019);
  line(paper,.006,0,1.313,x,y+.079,.009);
  disk(dark,.01,x,y+.082,.032);
  disk(brass,.012,x,y+.082,.022);
  // Leave the centre open so the existing cab panel shows through.
  for(let i=0;i<20;i++){
    const polar=(j,r)=>[x+Math.sin(j*Math.PI/10)*r,y+Math.cos(j*Math.PI/10)*r];
    const arc=(c,d,a,b)=>face(c,d,[polar(i,a),polar(i,b),polar(i+1,b),polar(i+1,a)]);
    arc(dark,.015,.058,.108);
    arc(i>9 && i<17?brass:gold,.018,.066,.099);
    if(i<5 || i>17)arc(lit,.021,.086,.095);
  }
  if(stage==="safe"){
    // A punched return ticket is tucked through the loop.
    face(dark,.024,[[-.093,.924],[.097,.924],[.126,.624],[-.064,.624]]);
    face(paper,.027,[[-.081,.916],[.086,.916],[.113,.637],[-.054,.637]]);
    for(const k of [-.04,.04]){
      line(brass,.03,k,.887,k+.008,.809,.013);
      disk(iron,.033,k+.014,.754,.019);
    }
    line([28,130,108],.036,-.04,.683,.092,.683,.019);
  }
  for(let i=0;i<2;i++){
    const u=(i-.5)*.106;
    disk(iron,.008,u,1.192,.041);
    if(pulls===3 || i<pulls)lamp(u,1.192,.035,pulls===3?red:stage==="safe"?green:gold);
  }
  return faces;
}
