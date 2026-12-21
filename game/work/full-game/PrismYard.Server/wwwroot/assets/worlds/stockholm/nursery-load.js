// Explore hoist at the bow. The landing positions are the two original
// shelves built by loadingFrames in catkin.js. Local +x points screen left.
const ink=[23,45,50],wood=[140,73,42],rim=[255,196,91],twine=[249,223,151];
const foam=[244,255,233],leaf=[76,196,100],mint=[129,239,166],pine=[16,103,86];
const gold=[255,185,37],red=[255,94,57],green=[66,255,169];

export function nurseryLoad(camera,eye,{active,player}){
  const state=player?.nurseryLoad;
  if(active || !state || camera.z<=-39.8)return;
  const faces=[];
  const seconds=state.still?2:Math.min(2,Math.max(0,state.elapsed*.001));
  const face=(color,points,opacity=1)=>faces.push({color,points,opacity});
  function plate(c,x,y,z,w,h){
    face(c,[[x-w/2,y-h/2,z],[x+w/2,y-h/2,z],[x+w/2,y+h/2,z],[x-w/2,y+h/2,z]]);
  }
  function rod(c,x,y,u,v,z,w){
    const ratio=w/Math.hypot(u-x,v-y),dx=(v-y)*ratio,dy=(x-u)*ratio;
    face(c,[[x-dx,y-dy,z],[x+dx,y+dy,z],[u+dx,v+dy,z],[u-dx,v-dy,z]]);
  }
  function disk(c,x,y,z,r,n=10,opacity=1){
    face(c,Array.from({length:n},(_,i)=>{
      const angle=2*Math.PI*i/n;
      return [x+r*Math.sin(angle),y+r*Math.cos(angle),z];
    }),opacity);
  }
  function sunflower(x,y,h,s){
    const top=y+h,z=-41.514;
    plate(pine,x,top-h/2,z-.05,.034,h);
    for(const d of [-1,1]){
      const k=top-.22+.044*d;
      face(leaf,[[x,k,z],[x+.045*d,k+.094,z],[x+.16*d,k+.116,z],[x+.095*d,k+.017,z]]);
    }
    for(let i=0;i<9;i++){
      const a=2*Math.PI*i/9;
      disk(i%2?gold:rim,x+.093*s*Math.cos(a),top+.093*s*Math.sin(a),z+.01,.057*s,6);
    }
    disk(wood,x,top,z+.02,.079*s);
    disk(ink,x,top,z+.03,.048*s);
  }
  function spruce(x,y,h){
    plate(wood,x,y+.135,-41.576,.049,.27);
    for(let j=0;j<3;j++){
      const top=y+h*(.63+.185*j),w=(.33-.059*j)*h,bottom=top-.445*h;
      const a=[x-w,bottom,-41.57],b=[x+w,bottom,-41.57],c=[x,top,-41.59],d=[x,bottom-.032,-41.448];
      face(j===2?mint:leaf,[a,c,d]);
      face(pine,[b,c,d]);
      face([46,143,108],[a,b,d]);
    }
  }
  function tray(kind){
    const flower=kind==="sun",held=state.held===kind;
    if(!held && !state[kind])return;
    const fresh=state.lower===kind;
    const progress=held?0:fresh?Math.min(1,seconds/.88):1;
    const lift=.93*(1-progress*progress*(3-2*progress));
    const swing=state.still || !(fresh||held)?0:.047*Math.sin(5.85*seconds)*Math.exp(-3*seconds);
    const x=(flower?.84:-1.54)+swing,y=1.194+lift;
    // The hoist takes up the sling once the tray is seated behind the clamps.
    if(held || fresh && progress<1){
      for(const d of [-1,1])rod(twine,x+d*.407,y+.18,x+d*.27,3.37,-41.462,.012);
    }
    plate(ink,x,y+.122,-41.454,.937,.244);
    plate(wood,x,y+.124,-41.447,.898,.198);
    plate(rim,x,y+.191,-41.438,.934,.042);
    face([89,56,42],[[x-.46,y+.244,-41.46],[x+.46,y+.244,-41.46],
      [x+.46,y+.244,-41.69],[x-.46,y+.244,-41.69]]);
    for(const d of [-1,1])plate(rim,x+d*.315,y+.122,-41.43,.037,.192);
    // Repeat the frame code on a dark enamel strip between the tray straps.
    plate(ink,x,y+.113,-41.427,.578,.193);
    for(const u of flower?[0]:[-.207,.207])plate(foam,x+u,y+.113,-41.421,flower?.145:.13,.154);
    if(flower){
      sunflower(x-.194,y+.227,.461,.82);
      sunflower(x+.139,y+.227,.57,1.08);
    }else{
      spruce(x-.225,y+.218,.484);
      spruce(x+.018,y+.218,.735);
      spruce(x+.276,y+.218,.516);
    }
    if(held && state.miss){
      // Mark the attempted side without hiding the cargo already in place.
      const bad=flower?-1.54:.84;
      disk(ink,bad,2.668,-41.351,.172);
      for(const d of [-1,1])rod(red,bad-.093,2.668+d*.093,bad+.093,2.668-d*.093,-41.34,.031);
    }
  }
  tray("sun");
  tray("fir");
  for(let i=0;i<3;i++){
    const x=-.08-.27*i,y=2.275;
    const lit=state.reply && seconds>=i*.23;
    const c=lit?green:gold;
    disk(ink,x,y,-43.00,.117);
    disk(c,x,y,-42.98,.082);
    if(lit){
      disk(green,x,y,-42.97,.161,12,.2);
      disk(foam,x,y,-42.96,.045);
    }
  }
  return faces;
}
