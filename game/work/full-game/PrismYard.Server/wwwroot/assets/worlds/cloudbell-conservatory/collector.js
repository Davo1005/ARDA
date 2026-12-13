import {face, mesh, strut} from "../../depot/geometry.js";

// UX/UI 04 · Original rain collector from the 08:09:24 UTC Cloudbell sketch.
// Water flows down the flutes into a rolled annular gutter; the small centre
// pendant sits inside the open skirt. All fittings hang above the walking aisle.
export function rainCollector() {
  const bell=mesh("cloudbell-fluted-rain-collector");
  const sectors=32;
  const profile=[
    [.31,6.76],[.48,6.48],[.64,5.87],[.88,5.16],
    [1.17,4.64],[1.57,4.22],[2.09,3.98],[2.15,3.86]
  ];
  const angle=i=>i*2*Math.PI/sectors;
  function point(radius,y,i,fluted=true) {
    const flute=fluted && i%2 ? .962 : 1;
    return [radius*flute*Math.cos(angle(i)),y,radius*flute*Math.sin(angle(i))];
  }
  function ringBand(radiusA,yA,radiusB,yB,material) {
    for(let i=0;i<sectors;i++) {
      face(bell,material,[point(radiusA,yA,i,false),point(radiusA,yA,i+1,false),
        point(radiusB,yB,i+1,false),point(radiusB,yB,i,false)]);
    }
  }
  for(let row=1;row<profile.length;row++) {
    const [a,ay]=profile[row-1], [b,by]=profile[row];
    for(let i=0;i<sectors;i++) {
      const metal=i%8===1?"patinaLight":i%8===4?"patinaDeep":"patina";
      face(bell,metal,[point(a,ay,i),point(a,ay,i+1),point(b,by,i+1),point(b,by,i)]);
      if(i%4===0)strut(bell,"seam",point(a,ay,i),point(b,by,i),.047);
    }
  }
  ringBand(2.09,3.98,2.15,3.86,"brass");
  ringBand(2.15,3.86,2.08,3.80,"brassLight");
  ringBand(2.08,3.80,1.96,3.89,"brass");
  // Follow the flare on the inside, so its darker lining never cuts through
  // the outer casting when viewed at a shallow angle from either doorway.
  const lining=[[1.96,3.89],[1.45,4.18],[1.04,4.61],[.77,5.11],[.49,5.35]];
  for(let j=1;j<lining.length;j++) {
    ringBand(...lining[j-1],...lining[j],"bellInside");
  }
  ringBand(.49,5.35,.24,5.42,"brass");
  // Rounded casting bands, retaining bolts and the shadow under the crown.
  ringBand(.34,6.73,.35,6.65,"brass");
  ringBand(.40,6.61,.40,6.56,"bellInside");
  ringBand(1.13,4.72,1.19,4.64,"seam");
  ringBand(1.19,4.64,1.17,4.59,"patinaDeep");
  for(let i=0;i<sectors;i+=2) {
    const a=angle(i),tangent=[-Math.sin(a),0,Math.cos(a)];
    const c=point(1.203,4.66,i,false);
    const ring=[];
    for(let k=0;k<6;k++) {
      const t=k*Math.PI/3, r=.047;
      ring.push([c[0]+r*tangent[0]*Math.cos(t),c[1]+r*Math.sin(t),c[2]+r*tangent[2]*Math.cos(t)]);
    }
    face(bell,"brassLight",ring);
  }
  for(const side of [-1,1]) {
    strut(bell,"zinc",[side*.31,6.60,0],[side*1.04,7.80,0],.09);
    strut(bell,"zinc",[0,6.60,side*.31],[0,7.75,side*.72],.09);
  }
  strut(bell,"brass",[0,5.43,0],[0,4.16,0],.075);
  for(let i=0;i<8;i++) {
    const a=i*Math.PI/4,b=(i+1)*Math.PI/4;
    const u=[.13*Math.cos(a),4.06,.13*Math.sin(a)],v=[.13*Math.cos(b),4.06,.13*Math.sin(b)];
    face(bell,"brassLight",[[0,4.30,0],u,v]);
    face(bell,"brass",[u,[0,3.89,0],v]);
  }
  return bell;
}
