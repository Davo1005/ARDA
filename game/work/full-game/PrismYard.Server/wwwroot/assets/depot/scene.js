import {bellcrank} from "./bellcrank.js";
import {withBellcord} from "./bellcord.js";
import {tramReply} from "./tram-reply.js";
import {lockplate} from "./lockplate.js";
import {withSemaphore} from "./semaphore.js";
import {withLandmark} from "./scenic-detail.js";
import {depotMaterials} from "./materials.js";
import {box, face, instance, mesh, strut} from "./geometry.js";
import {makeTram} from "./tram.js";
import {makeWindowBay,makeDoorBay,makeShedFront,makeRoofTruss,makeHoist} from "./workshop.js";
import {makeApron,makeTrack,makeSideBench,makeSwitchCabinet,makeBoundaryRail,makeCanopy} from "./yard.js";

// Local +Y up, +Z forward. Instances use metres and rotations about Y in radians.
// Faces are convex, outward CCW. The renderer resolves material names through this palette.
const meshes=[makeTram(),makeWindowBay(),makeDoorBay(),makeShedFront(),makeRoofTruss(),
  makeApron(),makeTrack(),makeSideBench(),makeSwitchCabinet(),makeHoist(),makeBoundaryRail(),makeCanopy()];
const instances=[];
const place=(name,x,y,z,yaw=0,scale=[1,1,1])=>instances.push(instance(name,x,y,z,yaw,scale));
place("concrete-apron",0,0,0);

// The tram and canopy stand in a non-walkable service bay beyond the north boundary.
// This keeps the server's full centre route and side passages open.
const tramAngle=1.17, tramX=-2.20, tramZ=19.46;
place("overhaul-car-12",tramX,.046,tramZ,tramAngle);
for(let i=-2;i<=2;i++)place("embedded-track",tramX+Math.sin(tramAngle)*4*i,0,tramZ+Math.cos(tramAngle)*4*i,tramAngle);
for(let i=-3;i<=6;i++)place("embedded-track",0,0,4*i-1);
place("maintenance-canopy",tramX,0,19.70);
for(const z of [16.19,19.70,23.21])place("riveted-fink-truss",tramX,5.68,z);

// Three bays form a deep maintenance hall. A separate west shop and an east service
// wing turn the same masonry modules inward so the surrounds read from every lane.
for(const x of [-7.7,.30,8.30])place("repair-shed-gable",x,0,24.2);
for(const x of [-14.0,14.60])place("clerestory-bay",x,0,24.3);
for(let n=0;n<7;n++) {
  const z=-11.0+n*4.8;
  place(n===2?"fitters-door":"clerestory-bay",-15.78,0,z,-Math.PI/2);
  place(n===4?"fitters-door":"clerestory-bay",15.78,0,z,Math.PI/2);
}
for(let n=0;n<7;n++)place(n===2?"fitters-door":"clerestory-bay",-14.4+n*4.8,0,-16.25,Math.PI);

for(const x of [-6,6])place("bench-gantry",x,0,0);
// Join the inset gantry web to the reader backing. The transfer crane
// stops 0.5 mm short of the reader, enough to flash a column of the
// opposite player at grazing angles. Both ends sit inside solid steel.
const splice=mesh("reader-splice");
box(splice,"steel",0,0,0,.08,1.68,.09);
meshes.push(splice);
place(splice.id,6.975,.985,0);

for(const x of [-10.5,10.5])for(const z of [-5,5])place("service-bench",x,0,z);
for(const x of [-4,4])for(const z of [-11,11])place("traction-cabinet",x,0,z);
for(let i=-4;i<=4;i++)place("yard-guard",i*2.90,0,15.17);
for(const x of [-14.0,14.0])place("yard-guard",x,0,15.17);

// Low-frequency contact shade and cast framing on the concrete. All raised items
// stay on existing covers, outside the map, or above player headroom.
const shade=mesh("yard-light-and-shade");
function patch(material,x,z,w,d,offset=.0,level=-.018) {
  face(shade,material,[[x,level,z],[x+offset,level,z+d],[x+offset+w,level,z+d],[x+w,level,z]]);
}
for(const x of [-6,6])patch("concreteShade",x-.93,-1.4,2.0,4.65,1.85);
for(const x of [-10.5,10.5])for(const z of [-5,5])patch("concreteShade",x-1.45,z-.60,2.93,2.64,1.0);
for(const x of [-4,4])for(const z of [-11,11])patch("concreteShade",x-.72,z-.96,1.48,3.2,1.45);
for(const z of [15.55,19.1,22.62])patch("frameShadow",tramX-7,z,14.25,.12,.10,-.014);
for(const x of [-14.86,-14.47])for(let z=-13;z<18;z+=4.80)patch("skylightFloor",x,z,.31,3.57,.93,-.017);
meshes.push(shade);place(shade.id,0,0,0);

const poles=mesh("overhead-contact-pole");
box(poles,"basalt",0,.18,0,.40,.36,.40);
box(poles,"steel",0,2.87,0,.14,5.59,.15);
box(poles,"steel",-.91,5.58,0,1.96,.075,.077);
for(const x of [-1.63,-.51])box(poles,"putty",x,5.48,0,.12,.13,.12);
meshes.push(poles);
for(const z of [-12,-3,7])place(poles.id,15.30,0,z);

// Traction wire spans the main service road between anchored, outside-map posts.
const wire=mesh("traction-spans");
for(const z of [-11.6,-2.6,7.4]) {
  strut(wire,"millScale",[-15.5,5.54,z],[0,5.0,z],.021);
  strut(wire,"millScale",[0,5,z],[15.3,5.56,z],.021);
  box(wire,"putty",-.59,5.027,z,.19,.085,.096);
}
for(const z of [-11.6,-2.6]){
  const end=z===-11.6?-2.6:7.4;
  strut(wire,"railWeb",[0,4.99,z],[0,4.88,(z+end)/2],.022);
  strut(wire,"railWeb",[0,4.88,(z+end)/2],[0,4.99,end],.022);
}
meshes.push(wire);place(wire.id,0,0,0);

const originalScene={
  viewFaces:tramReply,
  bellcrank,
  lockplate,
  materials:depotMaterials,meshes,instances,
  lighting:{direction:[-.51,.78,-.36],color:"#ffe1ac",ambient:"#c7d5d8"}
};

export const depotScene=withBellcord(withSemaphore(withLandmark(originalScene)));
