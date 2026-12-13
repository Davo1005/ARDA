import {beltRadio, poseBeltRadio} from "../../arda/devices/belt-radio.js";
import {box, mesh} from "../../depot/geometry.js";

const colors = Object.fromEntries(Object.entries(beltRadio.materials).map(([name, material]) => [
  name, [1, 3, 5].map(at => parseInt(material.color.slice(at, at + 2), 16))
]));
colors.glove = [88, 69, 59];
colors.stitch = [139, 112, 83];
const palm = mesh("yerevan-radio-grip");
const palmCenter = [.052, -.046, -.030], palmHeight = .091;
const lowerPalm = [palmCenter[0], palmCenter[1] - palmHeight/2, palmCenter[2]];
box(palm, "glove", ...palmCenter, .057, palmHeight, .053);
for (let finger = 0; finger < 3; finger++) {
  box(palm, "glove", .044, -.045 - finger * .018, .021, .048, .016, .034);
}
const thumb = mesh("yerevan-radio-thumb");
box(thumb, "stitch", -.015, 0, -.008, .036, .023, .029);

function ease(time, start, end) {
  const t = Math.max(0, Math.min(1, (time - start) / (end - start)));
  return t * t * (3 - 2 * t);
}

// The approach to the window starts this local story beat. Both views use the
// same actor's pose and radio anchors, including the moving transmit button.
const liftStart = 2.2;
const stowedAt = 7.15;
export function radioInHand(seconds) {
  return seconds >= liftStart && seconds < stowedAt;
}

export function radioPose(seconds) {
  const lift = ease(seconds, liftStart, 3.1) * (1 - ease(seconds, 6.5, stowedAt));
  const press = ease(seconds, 3.15, 3.38) * (1 - ease(seconds, 3.95, 4.2));
  const reach = ease(seconds, 4.25, 5.15) * (1 - ease(seconds, 6.2, 6.7));
  return {lift, press, reach};
}

export function radioFrame(actor, seconds) {
  const {lift, press, reach} = radioPose(seconds);
  const prop = poseBeltRadio(press);
  const yaw = actor.yaw ?? 0;
  const sin = Math.sin(yaw), cos = Math.cos(yaw);
  const side = .22 + lift * .015;
  const forward = .04 + lift * .38;
  const baseX = actor.x + side * cos + forward * sin;
  const baseZ = actor.z - side * sin + forward * cos;
  const dx = 6.25 - baseX, dz = 7 - baseZ;
  const distance = Math.hypot(dx, dz);
  const extension = reach * Math.min(.28, Math.max(0, distance - .16)) / (distance || 1);
  // Leave room for the enclosure and glove on the platform side of the window.
  const x = Math.min(6.145, baseX + dx * extension), z = baseZ + dz * extension;
  const y = (actor.y ?? 0) + .85 + .34 * lift + .12 * reach;
  const beltAngle = yaw + Math.PI * .5;
  const gripAngle = yaw + Math.PI - .30;
  const turnToGlass = Math.atan2(dx,dz) - gripAngle;
  const angle = beltAngle + (gripAngle - beltAngle) * lift +
    Math.atan2(Math.sin(turnToGlass),Math.cos(turnToGlass)) * reach;
  const c = Math.cos(angle), s = Math.sin(angle);
  const clip = prop.anchors.beltClip, grip = prop.anchors.handR;
  const pivot = grip.map((v,i) => clip[i] + (v - clip[i]) * lift);

  function worldPoint([u,v,w], offset = [0,0,0]) {
    u += offset[0] - pivot[0];
    w += offset[2] - pivot[2];
    return [x + u*c + w*s, y + v + offset[1] - pivot[1], z - u*s + w*c];
  }
  function faces(model, offset) {
    const vertices = model.vertices.map(point => worldPoint(point, offset));
    return model.faces.map(face => ({color:colors[face.material], points:face.indices.map(i => vertices[i])}));
  }
  const shell = faces(prop.mesh);
  if (!radioInHand(seconds)) return {faces:shell, wrist:null};
  const button = prop.anchors.button;
  return {faces:shell.concat(faces(palm), faces(thumb, [button[0] - .012*(1-press),button[1],button[2]])),
    wrist:worldPoint(lowerPalm)};
}

export function radioFaces(actor, seconds) {
  return radioFrame(actor, seconds).faces;
}
