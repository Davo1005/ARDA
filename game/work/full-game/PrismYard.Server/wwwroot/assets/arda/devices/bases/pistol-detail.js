import { face } from "../../../depot/geometry.js";
import { bevel, mark, pin, sleeve, stroke } from "./service-detail.js";
import { grip, shape } from "./exterior.js";

// These little surfaces run across the camera-facing heel. Paired white
// inserts and a warm foresight remain legible even on the painted slides.
function back(art,z,material,points) {
  face(art.mesh,material,points.map(([x,y])=>[.008*x,.008*y,.008*z]));
}

export function sights(art,rear,front,height,width,base) {
  const plate=(z,y,w,h,mat)=>back(art,z,mat,[[-w,y],[w,y],[w,y+h],[-w,y+h]]);
  plate(rear-.02,base+.45,width-.71,height-base-1.2,"recess");
  plate(rear-.04,base+.68,width-.96,height-base-1.86,"graphite");
  for(let i=0;i<5;i++) plate(rear-.08,base+1+i*.53,width-1.19,.12,"metal");
  bevel(art,[[rear+.72,height-.29,height+.42,width-.21,.2],
    [rear+4,height-.3,height+.46,width-.32,.2]],"graphite","seam");
  for(const side of [-1,1]) {
    shape(art,[[rear+.6,height],[rear+.6,height+1.64],[rear+1.18,height+1.94],
      [rear+2.75,height+1.94],[rear+3.7,height+.37],[rear+3.7,height]],1.78,"graphite","seam",side*1.67);
    back(art,rear+.55,"tritium",Array.from({length:12},(_,i)=>[
      side*1.64+Math.cos(i*Math.PI/6)*.39,height+1.05+Math.sin(i*Math.PI/6)*.39]));
  }
  shape(art,[[front-2.7,height-.26],[front-2.5,height+1.55],[front-1.57,height+1.55],
    [front-.31,height-.29]],1.13,"graphite","seam");
  plate(front-2.74,height+.55,.31,.78,"indicator");
}

export function serrations(art,x,z,base,top,count,slant=.68,step=.95) {
  for(let i=0;i<count;i++){
    const a=z+i*step;
    mark(art,x+.02,"recess",[[a,base],[a+.48,base],[a+.48+slant,top],[a+slant,top]]);
    stroke(art,x+.04,"brushed",.125,[[a+.48,base+.1],[a+.48+slant,top]]);
  }
}

export function lower(art,{heel,waist,bottom,nose,guard,w=3.44,frame="polymer",lip="metal"}) {
  const l=waist-7;
  bevel(art,[[l-1.2,4.6,5.8,w-.65,.36],[l,3.36,6.05,w,.54],[waist-2,1.96,6.05,w,.6],
    [guard-1,2.62,6.05,w,.49],[guard+2.5,3.38,6.05,w-.26,.56],
    [nose-.6,3.54,6.05,w-.32,.53],[nose,4.02,6,w-.58,.44]],frame,lip);
  grip(art,[[bottom,heel,4.9,w-.4],[bottom+.42,heel,5.44,w+.31,"rubber"],
    [bottom+1.25,heel,5.53,w+.3,"graphite"],[bottom+1.52,heel,5.24,w+.05,"metal"],
    [bottom+3,heel+.28,5.13,w+.14],[bottom*.42,(heel+waist)*.5,5.04,w+.2],
    [-1.2,waist-.35,4.62,w],[1.22,waist-.3,4.85,w],[3.21,waist,5.88,w],[4.2,waist,6,w]]);
  const lo=bottom+2.05;
  for (const s of [-1,1]){
    shape(art,[[heel-3.73,lo],[heel+3.63,lo],[waist+3,-1.6],[waist+1.5,.7],
      [waist-2,.72],[waist-3.9,-2.1]],.39,"rubber","graphite",s*w);
  }
  for(let j=0;j<10;j++) {
    const t=j/10;
    const y=lo+.69+(-lo-1.46)*t;
    const mid=heel*(1-t)+waist*t;
    for(let i=-3;i<=3;i++) {
      const z=mid+i*.82+.21*(j%2);
      mark(art,w+.24,(i+j)%4?"polymerHighlight":"polymer",[[z-.32,y],[z,y-.29],[z+.32,y],[z,y+.29]]);
    }
  }
  pin(art,w+.27,heel+.32,lo+1.61,.71);
  const a=waist+3.4, b=guard;
  shape(art,[[a,-3.94],[b-1.88,-3.94],[b-.24,-2.73],[b+.47,3.68],[b-1.24,3.33],
    [b-1.16,-1.54],[b-2.3,-2.89],[a+.6,-2.89],[a,-2.2]],2.6,frame,lip);
  shape(art,[[a+1.6,3.1],[a+3.72,3.17],[a+2.6,1.05],[a+2.67,-.35],[a+3.9,-1.7],
    [a+3.5,-2.08],[a+2,-1.47],[a+1.26,-.02]],1.39,"graphite","metal");
  mark(art,w+.05,"recess",[[l+.8,5.45],[b+.6,5.45],[b+.71,5.72],[l+.71,5.72]]);
  pin(art,w+.18,waist+2.86,4.13,.56);
  pin(art,w+.18,waist+5.92,4.34,.4);
  shape(art,[[waist-3,4],[waist-1.3,3.7],[waist+1.2,4.31],[waist+1.24,5.2],[waist-2.84,5.2]],
    2*w+.67,"graphite","metal");
  for(let i=0;i<3;i++) stroke(art,w+.42,"bevel",.11,[[waist-2.6,4.39+i*.26],[waist-.1,4.45+i*.26]]);
}

export function muzzle(art,z,y,r){
  sleeve(art,y,[[z-.64,r,"graphite"],[z+.08,r,"bevel"],[z+.26,r*.86]],"metal","inset",16);
  sleeve(art,y,[[z+.25,r*.67],[z+.32,r*.67]],"metal","recess",16);
}
