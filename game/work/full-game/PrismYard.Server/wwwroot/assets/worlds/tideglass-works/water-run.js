// The raised leaf at x=1.32 already holds the middle flask in flask.js.
// The two outer carriers run along separate tow lines on the upper pool.
const ink=[21,42,47],brass=[226,150,69],wax=[249,202,69],rope=[232,202,155];
const green=[37,126,124],mint=[129,225,199],cream=[255,239,196];

export function ferryPassage(camera,eye,{active,player}){
  const progress=player?.flaskTravel;
  if(active || !Number.isFinite(progress))return;
  const t=Math.max(0,Math.min(1,progress));
  const glide=t*t*(3-2*t),swell=Math.sin(Math.PI*t);
  const z=-53.3-18.75*glide;
  const faces=[];
  const face=(color,...points)=>faces.push({color,points,opacity:1});
  for(const hand of [-1,1]){
    const x=1.32+hand*(1.20+1.83*(1-glide));
    const y=.39+.044*swell*Math.sin(t*18+hand);
    const plane=(color,depth,...points)=>face(color,...points.map(([u,v])=>[x+u,y+v,z+depth]));
    const band=(color,depth,w,low,high)=>plane(color,depth,[-w,low],[w,low],[w,high],[-w,high]);
    // A wet towline and its ripples shorten as each boat reaches its cleat.
    const end=1.32+hand*1.19;
    face(rope,[end-.029,.4,-72.06],[end+.029,.4,-72.06],[x+.036,y,z-.53],[x-.036,y,z-.53]);
    for(const side of [-1,1]){
      const u=x+side*.48;
      for(const tick of [0,1,2]){
        const v=z+tick*.38+.15,span=side*(.18+(1.4-.32*tick)*swell);
        face(tick===1?green:mint,[u,.043,v],[u+span,.043,v+.51+swell],
          [u+span,.043,v+.62+swell],[u,.043,v+.17]);
      }
    }
    // The hull is a tapered box with a shallow pointed bow under the flask.
    face(brass,[x-.596,y,z+.53],[x+.596,y,z+.53],[x+.53,y,z-.42],[x,y,z-.69],[x-.53,y,z-.42]);
    plane(ink,.53,[-.596,0],[.596,0],[.46,-.306],[-.46,-.306]);
    band(brass,.54,.52,-.155,-.042);
    for(const side of [-1,1]){
      const a=side*.596;
      face(ink,[x+a,y,z+.53],[x+.53*side,y,z-.42],[x+.43*side,y-.24,z-.42],[x+.46*side,y-.306,z+.53]);
    }
    // Faceted enamel body, shoulder and bronze collar. The gold seal is
    // riveted to the near facet so its colour survives either renderer.
    for(let i=0;i<8;i++){
      const a=(i-.5)*Math.PI/4,b=a+Math.PI/4;
      const point=(angle,r,h)=>[x+Math.sin(angle)*r,y+h,z+Math.cos(angle)*r];
      for(const [r1,r2,h1,h2,color] of [
        [.46,.46,0,.81,[mint,green,ink,green,green,ink,green,green][i]],
        [.46,.294,.81,.94,green],[.294,.294,.94,1.024,ink],[.34,.34,1.024,1.158,brass]
      ])face(color,point(a,r1,h1),point(b,r1,h1),point(b,r2,h2),point(a,r2,h2));
      face(cream,[x,y+1.158,z],point(a,.34,1.158),point(b,.34,1.158));
    }
    band(brass,.427,.36,.337,.49);
    plane(ink,.432,[-.278,.218],[0,.067],[.278,.218],[.278,.578],[0,.758],[-.278,.578]);
    plane(wax,.445,[0,.697],[.196,.399],[.163,.242],[0,.166],[-.163,.242],[-.196,.399]);
    plane(cream,.45,[.036,.23],[.134,.313],[.129,.423],[.065,.32]);
  }
  // Only Check seals catches the light. The tow can finish before inspection.
  // Follow the original brass die at the gate scale, behind the carrying net.
  if(player.checkedSeal && progress===1 && camera.z>-72){
    const seal=(color,offset,pts)=>face(color,...pts.map(([u,v])=>[
      1.32+.83*.58*u,.83*(1.088+.58*v),-71+.83*(-1.287+offset)]));
    seal(wax,0,[[0,.83],[.51,.125],[.49,-.222],[.29,-.474],[0,-.56],
      [-.29,-.474],[-.49,-.222],[-.51,.125]]);
    seal(cream,.003,[[.13,-.42],[.33,-.198],[.34,.10],[.195,-.154]]);
  }
  return faces;
}
