import {mesh} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

const ink="waitingSeam",blue="karasBlue",jade="waitingEnamel",sea="flGlow",mint="ffJaw";
const gold="ffBrass",paper="ffIvory",red="clock-vermilion",rust="karasBand",clay="karasLip";

// The window faces south across the clockmaker's side door. The brass pin
// and the two bands on the scarf are repeated on the jar in the yard.
export function birdRelay(){
  const m=mesh("claywing-relay");
  m.decoration=true;
  const p=panel(m,([x,y,d])=>[-21.68+x/1000,1.28+y*.0008,35.054-d*.00034],-1);
  function enamel(mat,w,h,d){
    const k=47;
    p.patch(mat,[[-w+k,-h,d],[w-k,-h,d],[w,-h+k,d],[w,h-k,d],
      [w-k,h,d],[-w+k,h,d],[-w,h-k,d],[-w,-h+k,d]]);
  }
  enamel(ink,616,274,0);
  enamel(gold,601,260,2);
  enamel(blue,592,251,4);
  for(const x of [-550,550])for(const y of [-204,204])p.disk(gold,x,y,6,10,6);
  for(const s of [-1,1]){
    p.brace(paper,-505,0,-336,s*126,40,8);
    p.brace(gold,-504,0,-337,s*125,24,10);
  }
  p.rect(paper,-331,0,8,316,40);
  p.rect(gold,-331,0,10,316,24);

  // A raised wing points back along the return lane.
  p.disk(gold,54,23,6,205,24);
  p.disk(ink,54,23,7,196,24);
  for(const j of [0,1,2]){
    const y=-115+j*35;
    p.patch(j===1?clay:jade,[[83,-67,10+j],[296,y-13,10+j],[265,y+15,10+j],[80,-12,10+j]]);
    p.brace(j===1?gold:mint,116,-51,256,y+2,8,18+j);
  }
  p.patch(sea,[[-61,34,25],[209,-45,25],[147,-92,25],[15,-125,25],[-68,-63,25]]);
  p.patch(gold,[[-68,5,26],[93,-101,26],[12,-118,26],[-65,-61,26]]);
  p.patch(paper,[[-65,-11,27],[22,-109,27],[-14,-94,27],[-60,-58,27]]);
  for(let j=0;j<4;j++){
    const u=196+21*j,v=190-49*j;
    const x=56+.58*(u-56),y=-39+.58*(v+39),dx=(v+39)*.095,dy=(u-56)*.095;
    p.patch(j%2?sea:mint,[[56,-39,30+j],[x-dx,y+dy,30+j],[u,v,30+j],[x+dx,y-dy,30+j]]);
    p.brace(j===0?gold:ink,60,-38,u-.21*(u-56),v-.21*(v+39),6,34+j);
  }
  p.brace(red,-76,7,-6,-19,31,37);
  for(const x of [-43,-27])p.brace(paper,x,-20,x+10,10,7,38);
  p.patch(clay,[[-91,105,39],[-25,183,39],[-35,90,39]]);
  p.disk(sea,-57,55,41,61,16);
  p.patch(gold,[[-109,71,43],[-172,42,43],[-114,28,43]]);
  p.disk(rust,-27,25,43,18,10);
  p.disk(paper,-76,64,44,27,12);
  p.disk(ink,-80,65,45,19,12);
  p.disk(mint,-87,73,46,6,8);
  p.disk(gold,53,-39,46,41,12);
  p.disk(rust,53,-39,47,32,12);
  for(const s of [-1,1]){
    p.patch(gold,[[47,-39,48],[53,-39+s*26,48],[59,-39,48]]);
    p.patch(gold,[[53,-33,48],[53+s*21,-39,48],[53,-45,48]]);
  }

  // The pot keeps the same shoulder, neck and blue band as the gate marker.
  const jar=[[ -132,45],[-22,95],[27,95],[94,43],[126,43]];
  for(let i=1;i<jar.length;i++){
    const [y,w]=jar[i-1],[v,h]=jar[i];
    p.patch(i%2?paper:"districtClock",[[421-w,y,8],[421+w,y,8],[421+h,v,8],[421-h,v,8]]);
  }
  p.rect(gold,421,128,11,114,21);
  p.rect(jade,421,9,11,189,29);
  p.rect(gold,421,-16,11,189,11);
  p.rect(jade,421,98,11,82,14);
  for(const x of [376,421,466])p.patch(gold,[[x-12,9,12],[x,20,12],[x+12,9,12],[x,-2,12]]);
  return m;
}
