// Effects use DepotRenderer's world-space effectFaces contract. Time is seconds since entry.
export const windUrl = new URL("./platform-wind.wav", import.meta.url).href;
export const knockUrl = new URL("./three-knocks.wav", import.meta.url).href;
// The raised passenger aisle places her eyes and wiping hand inside the cleared pane.
export const windowAnchor = {x:6.99, y:.55, z:7.15, yaw:-Math.PI/2};

export function stationTicketFaces(seconds) {
  const smooth=value=>{
    const t=Math.max(0,Math.min(1,value));
    return t*t*(3-2*t);
  };
  // A crosswind first carries the ticket out from below the player's view.
  // It catches on the left paving joint before the gust towards the map's end mark.
  const lift=smooth(seconds/.85), carry=smooth((seconds-3.8)/3.1);
  const cx=-1.45-1.36*lift+3.81*carry;
  const cz=-17.8+3.48*lift+3.12*carry;
  const flutter=Math.sin(Math.PI*lift)+Math.sin(Math.PI*carry);
  const heading=.20+.42*lift-.38*carry+.32*flutter*Math.sin(seconds*8.4);
  const height=.029+.21*flutter*(.6+.4*Math.cos(seconds*17));
  function point(u,v,h=0) {
    return [cx+u*Math.cos(heading)+v*Math.sin(heading),
      height+h+.058*Math.abs(v),cz-u*Math.sin(heading)+v*Math.cos(heading)];
  }
  function strip(left,right,near,far,lift,color) {
    const points=[[left,near],[right,near],[right,far],[left,far]].map(([u,v])=>point(u,v,lift));
    return {points,color};
  }
  return [
    strip(-.126,.126,-.070,.070,0,[231,207,152]),
    {points:[point(.085,.070,.002),point(.126,.021,.002),point(.113,.065,.018)],color:[252,231,186]},
    strip(-.097,-.076,-.070,.070,.002,[132,63,48]),
    strip(-.046,.082,-.037,-.028,.002,[100,91,75]),
    strip(-.046,.052,-.015,-.007,.002,[117,102,81]),
    strip(.079,.092,.014,.050,.002,[118,96,73])
  ];
}

// A sliding boundary uncovers the fixed wiped aperture and the people behind it.
// The caller starts the wipe after the knocks; reveal=1 means the hand has passed.
export function stationEffects(seconds, reveal = 1) {
  const faces=stationTicketFaces(seconds), shown=Math.min(1, Math.max(0,reveal));
  if (shown < 1) {
    const left=5.61+2.78*shown;
    faces.push({color:[164,186,180],opacity:.87,points:[
      [6.313,1.18,left],[6.313,2.58,left],[6.313,2.58,8.39],[6.313,1.18,8.39]]});
  }
  return faces;
}
