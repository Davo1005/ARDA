import {box, face, mesh, strut} from "./geometry.js";

// The fictional depot's car 12. Six plan-view stations round each end of the saloon.
// The wheels, lower skirt, cab glazing and electrical gear are separate depths.
export function makeTram() {
  const car = mesh("overhaul-car-12");
  const outline = [[-0.74,-5.95],[0.74,-5.95],[1.03,-5.70],[1.19,-5.12],
    [1.19,5.12],[1.03,5.70],[0.74,5.95],[-0.74,5.95],[-1.03,5.70],
    [-1.19,5.12],[-1.19,-5.12],[-1.03,-5.70]];
  const ring = (y,sx,sz) => outline.map(([x,z]) => [x*sx,y,z*sz]);
  const bands = [
    [0.68,0.92,0.984,"tramShade"],[0.82,1.00,1.00,"tramRed"],
    [1.46,1.00,1.00,"tramRed"],[1.52,1.008,1.002,"tramIvory"],
    [1.63,1.01,1.002,"tramIvory"],[2.63,0.979,0.992,"tramIvory"],
    [2.74,1.005,1.003,"tramRoof"],[2.89,0.95,0.989,"tramRoof"],
    [2.99,0.72,0.955,"tramRoof"]
  ];
  for (let k=1;k<bands.length;k++) {
    const lo=ring(...bands[k-1].slice(0,3)),hi=ring(...bands[k].slice(0,3));
    for(let i=0;i<lo.length;i++) {
      const j=(i+1)%lo.length;
      face(car,bands[k][3],[lo[j],lo[i],hi[i],hi[j]]);
    }
  }
  face(car,"tramRoof",ring(...bands.at(-1).slice(0,3)).reverse());
  box(car,"millScale",0,0.81,0,1.36,0.27,9.28);

  // Track top is world Y=0.045; the body origin is Y=0.046.
  // A 0.390 m rolling radius puts the local axle at Y=0.389.
  const axleHeight=0.389;
  function axleCylinder({innerX,outerX,axleZ,material,radius}) {
    const near=[], far=[];
    const sides=20;
    for(let i=0;i<sides;i++) {
      const a=(i/sides)*Math.PI*2;
      const y=axleHeight+Math.cos(a)*radius, z=axleZ+Math.sin(a)*radius;
      near.push([innerX,y,z]);
      far.push([outerX,y,z]);
    }
    face(car,material,outerX>innerX?far:[...far].reverse());
    face(car,material,outerX>innerX?[...near].reverse():near);
    for(let i=0;i<sides;i++) {
      const j=(i+1)%sides;
      const rim=[near[i],near[j],far[j],far[i]];
      face(car,material,outerX>innerX?rim:rim.reverse());
    }
  }
  for(const bogie of [-3.47,3.47]) {
    box(car,"lattice",0,0.607,bogie,1.74,0.18,0.45);
    // The centre bearing bridges the bogie cross-member to the underframe.
    box(car,"millScale",0,.694,bogie,.59,.09,.52);
    for(const axleZ of [bogie-.61,bogie+.61]){
      axleCylinder({innerX:-.705,outerX:.705,axleZ,material:"millScale",radius:.070});
    }
  }
  for(const sign of [-1,1]) {
    for(const bogie of [-3.47,3.47]) {
      for(const axleZ of [bogie-0.61,bogie+0.61]) {
        axleCylinder({innerX:sign*.674,outerX:sign*.716,axleZ,material:"millScale",radius:.407});
        axleCylinder({innerX:sign*.695,outerX:sign*.825,axleZ,material:"railHead",radius:.390});
        axleCylinder({innerX:sign*.825,outerX:sign*.848,axleZ,material:"millScale",radius:.306});
        axleCylinder({innerX:sign*.848,outerX:sign*.872,axleZ,material:"railWeb",radius:.22});
        box(car,"steel",sign*.899,axleHeight,axleZ,.11,.16,.18);
        for(let i=0;i<3;i++)box(car,"lattice",sign*.916,.495+i*.041,axleZ,.079,.031,.42-i*.055);
      }
      box(car,"steel",sign*.916,.595,bogie,.09,.11,1.79);
    }
    // Flush sides have individual recessed-looking gaskets, mullions and drip rails.
    for(const z of [-3.22,-2.01,-0.80,0.41,1.62,2.83]) {
      box(car,"rubber",sign*1.192,2.12,z,0.032,0.84,1.062);
      box(car,"tramGlass",sign*1.213,2.12,z,0.020,0.742,0.966);
      box(car,"glass",sign*1.226,2.37,z,0.012,0.162,0.947);
      box(car,"zinc",sign*1.235,2.282,z,0.014,0.026,0.966);
      const outline=[[sign*1.2265,1.96,z-.44],[sign*1.2265,2.18,z+.29],
        [sign*1.2265,2.21,z+.46],[sign*1.2265,2.00,z-.32]];
      face(car,"tramReflection",sign===1?outline:outline.reverse());
      box(car,"tramShade",sign*1.193,1.08,z-.58,.018,.67,.017);
      box(car,"tramIvory",sign*1.199,1.42,z,.016,.03,1.18);
    }
    for(const z of [-4.4,4.25]) {
      box(car,"tramShade",sign*1.202,1.64,z,0.050,1.92,1.026);
      for(const dz of [-0.245,0.245]) {
        box(car,"pine",sign*1.237,1.66,z+dz,0.032,1.72,0.448);
        box(car,"tramGlass",sign*1.257,2.09,z+dz,0.018,0.73,0.325);
        box(car,"tramRed",sign*1.259,1.22,z+dz,0.015,0.57,0.329);
      }
      box(car,"steel",sign*1.267,0.65,z,0.18,0.09,1.11);
    }
    for(const z of [-5.26,5.26]) {
      const s=Math.sign(z);
      const glazing=[[1.085*sign,1.68,z+s*.34],[1.197*sign,1.68,z-s*.16],
        [1.16*sign,2.55,z-s*.16],[1.05*sign,2.55,z+s*.34]];
      face(car,"glassDark",sign*s>0?glazing:glazing.reverse());
    }
  }
  for(const side of [-1,1]){
    const x=1.205*side;
    for(let i=0;i<18;i++){
      const z=-4.86+i*.54,y=.80+.019*Math.sin(i*2.41);
      face(car,"tramPatina",[[x,y,z],[x,y+.026,z+.045],[x,y+.017,z+.19],[x,y-.008,z+.12]]);
    }
    for(const z of [-2.70,1.02,3.19])box(car,"brass",1.209*side,1.30,z,.023,.06,.19);
  }

  for(const side of [-1,1]) {
    const z=side*5.96;
    for(const x of [-0.37,0.37]) {
      box(car,"rubber",x,2.10,z,0.667,0.83,0.055);
      box(car,"tramGlass",x,2.11,z+side*0.041,0.59,0.734,0.02);
      strut(car,"millScale",[x-.16,1.78,z+side*.06],[x+.20,1.96,z+side*.06],.023);
    }
    for(const x of [-0.50,0.50]) {
      box(car,"brass",x,1.27,z+side*.065,.185,.185,.11);
      box(car,"lamp",x,1.27,z+side*.13,.117,.117,.035);
    }
    box(car,"tramShade",0,.87,z+side*.09,1.68,.17,.16);
    box(car,"millScale",0,.58,z+side*.28,.28,.16,.36);
    box(car,"millScale",0,2.78,z-side*.02,.70,.24,.07);
    // Destination blind with the depot's own "12" route number.
    const faceZ=z+side*.028;
    const stroke=(x,y,w,h)=>box(car,"tramIvory",x*side,y,faceZ,w,h,.012);
    stroke(-.105,2.78,.032,.144);
    for(const y of [2.85,2.78,2.71])stroke(.086,y,.111,.021);
    stroke(.14,2.816,.023,.062);stroke(.033,2.745,.023,.063);
  }
  for(const z of [-3.6,-1.9,1.9,3.6]) {
    box(car,"millScale",0,3.005,z,.67,.10,.38);
    box(car,"zinc",0,3.08,z,.82,.065,.48);
  }
  for(const x of [-.36,.36]) {
    strut(car,"millScale",[x,3.04,-1.12],[x,3.64,.62],.050);
    strut(car,"millScale",[x,3.64,.62],[x,4.12,-.48],.045);
    strut(car,"steel",[x,3.04,.49],[x,3.59,-1.06],.042);
    strut(car,"steel",[x,3.59,-1.06],[x,4.12,-.48],.043);
  }
  box(car,"railHead",0,4.13,-.48,1.69,.052,.09);
  return car;
}
