// The hand slot faces +Z. The camera looks towards -Z, so print runs along -X.
// Coordinates on the paper are metres from its centre line and leading edge.
const ink=[32,44,59],wax=[178,66,26],gold=[255,180,35],cream=[255,242,201],
  edge=[178,134,79],red=[202,44,36],blue=[30,105,124],ivory=[255,250,225];

function ease(value){
  const u=Math.max(0,Math.min(1,value));
  return u*u*(3-2*u);
}

export function handDelivery(camera,eye,{active,player}){
  const state=player?.waxwing;
  if(active || !state || camera.z<=-21.186)return;
  const time=state.stage==="offer" ? 0 :
    state.stage==="receipt" || state.still ? 2020 : state.elapsed;
  const slip=time>=1100;
  const feed=slip ? ease((time-1100)/920) : ease((time-230)/830);
  // The upper edge tips into the mouth first. Hide just the portion of
  // each fold, stamp and perforation that has passed the lip.
  const tilt=slip ? .082 : .21+.82*ease(time/740);
  const cut=slip ? .351*(1-feed) : .302*feed;
  const sin=Math.sin(tilt),cos=Math.cos(tilt),faces=[];
  function patch(color,depth,points){
    const clipped=[];
    let a=points[points.length-1];
    for(const b of points){
      if((a[1]<cut)!==(b[1]<cut)){
        const t=(cut-a[1])/(b[1]-a[1]);
        clipped.push([a[0]+(b[0]-a[0])*t,cut]);
      }
      if(b[1]>=cut)clipped.push(b);
      a=b;
    }
    if(clipped.length<3)return;
    faces.push({color,opacity:1,points:clipped.map(([u,v])=>[
      .125-u,1.108-(v-cut)*cos+depth*sin,-21.171+(v-cut)*sin+depth*cos
    ])});
  }
  const rect=(color,d,x,y,w,h)=>patch(color,d,[[x,y],[x+w,y],[x+w,y+h],[x,y+h]]);
  function disk(color,d,x,y,r){
    patch(color,d,Array.from({length:16},(_,i)=>{
      const t=i*Math.PI/8;
      return [x+r*Math.cos(t),y+r*Math.sin(t)];
    }));
  }
  if(!slip){
    rect(ink,0,-.26,0,.52,.302);
    rect(cream,.002,-.254,.006,.508,.29);
    for(const k of [-1,1]){
      patch(edge,.004,[[k*.254,.01],[k*.254,.29],[0,.139]]);
      patch([230,195,140],.006,[[k*.254,.021],[k*.254,.284],[k*.021,.14]]);
      for(let i=0;i<4;i++)rect(i%2?blue:red,.008,k*.219-.014,.246-i*.045,.028,.013);
    }
    patch(ink,.009,[[-.254,.006],[.254,.006],[0,.187]]);
    patch(ivory,.011,[[-.24,.006],[.24,.006],[0,.17]]);
    disk(ink,.013,0,.162,.069);
    disk(wax,.016,0,.159,.063);
    disk(gold,.019,0,.154,.052);
    for(const k of [-1,1])patch(ink,.021,[[0,.158],[.029*k,.132],[.038*k,.143],[0,.179]]);
    disk(ivory,.023,-.026,.127,.006);
  }else{
    // A fresh perforated receipt feeds down over the old stub. Three
    // umbrella stamps are the couriers' acknowledgement from the market.
    rect(ink,0,-.232,0,.464,.333);
    rect(ivory,.002,-.227,0,.454,.329);
    for(let i=0;i<12;i++){
      const x=-.222+i*.037;
      patch(ivory,.004,[[x,.328],[x+.037,.328],[x+.0185,.351]]);
      rect(i%2?red:blue,.005,x,.036,.026,.013);
      rect(edge,.005,x,.304,.025,.006);
    }
    for(const k of [-1,1]){
      rect(blue,.005,k*.149-.049,.1,.098,.011);
      rect(gold,.005,k*.149-.034,.121,.068,.009);
    }
    // Dispatch number 07.
    rect(ink,.005,-.07,.068,.062,.088);
    rect(ivory,.007,-.054,.084,.03,.056);
    rect(ink,.005,.009,.068,.065,.017);
    patch(ink,.005,[[.054,.085],[.074,.085],[.036,.156],[.016,.156]]);
    for(const x of [-.14,0,.14]){
      // The bend shares a full edge with both uprights even on a small slip.
      rect(ink,.006,x-.009,.172,.018,.098);
      rect(ink,.006,x-.051,.246,.018,.024);
      patch(ink,.006,[[x-.051,.27],[x+.009,.27],[x+.001,.29],[x-.043,.29]]);
      for(const side of [-1,1]){
        patch(red,.01,[[x,.178],[x+.041*side,.197],[x+.061*side,.23],[x,.219]]);
      }
      patch(gold,.012,[[x,.178],[x+.022,.22],[x+.002,.216]]);
    }
  }
  return faces;
}
