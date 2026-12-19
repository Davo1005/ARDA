// Both panels are part of the suspended car, at t=18/48 on the main
// cable in relay-yard.js. Keep this temporary light on the side in view.
const dusk=[19,30,38],honey=[255,182,59],glass=[255,244,177],sea=[124,239,203];
const pulses=[[0,470],[840,1980],[2350,2820]];
function shutter(ms){
  // Ease each edge of the shutter. Play once, never loop it.
  for(const [open,close] of pulses){
    if(ms>=open && ms<=close)return Math.min(1,(ms-open)/105,(close-ms)/105);
  }
  return 0;
}

export function rescueLight(camera,eye,{active,player}){
  const lamp=player?.rescueLamp;
  if(active || !lamp)return;
  const {stage,code,elapsed,still}=lamp;
  const listen=stage==="watch" || stage==="reply";
  const steady=stage==="safe";
  const level=steady || (listen && still) ? 1 : listen ? shutter(elapsed) : 0;
  const side=camera.z < -13.45 ? -1 : 1;
  const faces=[];
  function layer(color,d,points,opacity=1){
    faces.push({color,opacity,points:points.map(([x,y])=>[21.375+x,6.0584375+y,-13.45+side*d])});
  }
  function strip(c,x,y,w,h,d,a){
    const u=w/2,v=h/2;
    layer(c,d,[[x-u,y-v],[x+u,y-v],[x+u,y+v],[x-u,y+v]],a);
  }
  // Reflect the visitor's notes below the window in reading order from
  // either side. Leave the original case and end windows untouched.
  strip(dusk,.958,.656,1.256,.388,1.199);
  const lit=steady?sea:honey;
  for(let i=0;i<3;i++){
    const x=.958-side*(i-1)*.428;
    const width=code[i]==="l" ? .384 : .169;
    strip([72,83,84],x,.656,.334,.048,1.21);
    if(code[i]){
      strip(stage==="miss"?[244,117,67]:lit,x,.656,width,.177,1.219);
      strip(glass,x,.687,width*.78,.054,1.222);
    }
  }
  // The dark metal frame, cap and handle stay in front of the glass.
  const x=.744,y=1.63;
  strip(dusk,x,y,.271,.337,1.206);
  const open=.011+.232*level;
  strip(lit,x,y,open,.301,1.211);
  if(level>0){
    for(const [r,alpha] of [[.77,.065],[.52,.12],[.32,.32]]){
      layer(lit,1.213,Array.from({length:16},(_,i)=>{
        const a=i*Math.PI/8;
        return [x+r*Math.cos(a),y+r*Math.sin(a)];
      }),alpha*level);
    }
    strip(glass,x,y,open*.68,.224,1.222);
    strip(glass,x,y,.94,.023,1.225,.79*level);
    strip(glass,x,y,.024,.7,1.226,.71*level);
    for(const k of [-1,1]){
      const u=x+k*.13;
      layer([152,78,37],1.228,[[u,y-.165],[u-k*.052,y-.14],[u-k*.052,y+.14],[u,y+.165]]);
      strip(lit,u,y,.018,.27,1.231);
    }
  }
  return faces;
}
