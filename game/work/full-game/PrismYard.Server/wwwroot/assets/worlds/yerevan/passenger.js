import {getStationPassengerFrame} from "../../mechanics/station-passenger.js";

// Three basis columns and an origin. Preserve the crew rig's X/Y/Z joint
// rotation order while attaching each child to its posed parent.
function transform(pivot, [rx,ry,rz]) {
  const sx = Math.sin(rx), cx = Math.cos(rx), sy = Math.sin(ry), cy = Math.cos(ry);
  const sz = Math.sin(rz), cz = Math.cos(rz);
  return [
    [cy*cz, cx*sz + sx*sy*cz, sx*sz - cx*sy*cz],
    [-cy*sz, cx*cz - sx*sy*sz, sx*cz + cx*sy*sz],
    [sy, -sx*cy, cx*cy], pivot
  ];
}
function place(basis, [x,y,z], translate) {
  return [0,1,2].map(i => basis[0][i]*x + basis[1][i]*y + basis[2][i]*z + (translate ? basis[3][i] : 0));
}

const windowPosition = [6.600,.443649,6.640];
const frames = new Map();
export function passengerFaces(seconds) {
  // Hold the final pointing pose. Sampling at 12 Hz also bounds the cache to
  // the three-second gesture regardless of how long someone watches it.
  const tick = Math.round(Math.max(0,Math.min(3.1,seconds))*12);
  if (frames.has(tick)) return frames.get(tick);
  const time = tick / 12;
  const turn = Math.max(0, Math.min(1, (time - 2.10) / .95));
  const yaw = -Math.PI / 2 + (-.985128 + Math.PI / 2) * turn * turn * (3 - 2 * turn);
  const root = transform(windowPosition,[0,yaw,0]);
  const {model,pose} = getStationPassengerFrame(time);
  const joints = new Map();
  const colors = Object.fromEntries(Object.entries(model.materials).map(([key, paint]) =>
    [key,[1,3,5].map(at => parseInt(paint.color.slice(at,at+2),16))]));
  const faces = [];
  for (const part of model.parts) {
    const parent = part.parent ? joints.get(part.parent) : root;
    const joint = transform(part.pivot, pose[part.id] ?? [0,0,0])
      .map((column,index) => place(parent,column,index === 3));
    joints.set(part.id,joint);
    const vertices = part.mesh.vertices.map(p => place(joint,p,true));
    for (const face of part.mesh.faces) {
      faces.push({color:colors[face.material],points:face.indices.map(i => vertices[i])});
    }
  }
  frames.set(tick,faces);
  return faces;
}
