import longEmitter from './assets/devices/long-emitter.js';
import { attachEmitterToPalm } from './remote-emitter.js';

// Both sets of contact points are authored with the prop and its held artwork.
export const longHeldContacts = longEmitter.heldHandAnchorsPx;
// The +Z end face is the visible end of the authored casing. Work in mesh
// space once, then attach it with the same transform as the rendered vertices.
export function frontFaceCenter(vertices) {
  const z = vertices.reduce((end, point) => Math.max(end, point[2]), -Infinity);
  const cap = vertices.filter(point => z - point[2] < .00001);
  return [0, 1, 2].map(axis => cap.reduce((sum, point) => sum + point[axis], 0) / cap.length);
}
// Mesh-space palm contacts shared by the first-person sprite and remote skeleton.
const supports = new Map([
  [19,[0,.070,.216]], [21,[0,.018,.204]], [22,[0,.005,.165]],
  [24,[0,.048,.16]], [26,[0,.028,.129]], [27,[0,.045,.223]],
  [28,[0,-.016,.108]], [29,[0,.043,.167]], [30,[0,.036,.182]],
  [32,[0,.010,.118]], [33,[0,.035,.193]], [34,[0,.033,.081]]
]);
export function supportHandForSlot(slot) {
  return slot === 1 ? longEmitter.handAnchors.handL : supports.get(slot);
}

// The forward pad sits inside the thumb side of the closed support hand.
// The outer knuckles remain below and alongside its visible front surface.
export const longLeftPalm = [-.034, -.033, .011];
const add = (a, b) => a.map((v, i) => v + b[i]);
const minus = (a, b) => a.map((v, i) => v - b[i]);
const scale = (v, k) => v.map(n => n * k);
const dot = (a, b) => a.reduce((sum, v, i) => sum + v * b[i], 0);
const unit = v => scale(v, 1 / Math.hypot(...v));
const cross = ([x,y,z], [u,v,w]) => [y*w-z*v, z*u-x*w, x*v-y*u];

function frame(x, y, z, position) {
  return new Float32Array([...x, 0, ...y, 0, ...z, 0, ...position, 1]);
}

function segment(from, to) {
  // The crew's upper and lower arms both extend down their local Y axis.
  const up = unit(minus(from, to));
  const side = unit(cross(up, [0, 0, 1]));
  return frame(side, up, cross(side, up), from);
}

function elbowFor(shoulder, wrist, upperLength, forearmLength, side) {
  const span = minus(wrist, shoulder);
  const distance = Math.hypot(...span);
  const axis = unit(span);
  const pole = [side, -.8, -.45];
  const bend = unit(minus(pole, scale(axis, dot(axis, pole))));
  const along = (upperLength ** 2 - forearmLength ** 2 + distance ** 2) / (2 * distance);
  const offset = Math.sqrt(Math.max(0, upperLength ** 2 - along ** 2));
  return add(shoulder, add(scale(axis, along), scale(bend, offset)));
}

// Precompute the closed chain once per cached rig, in the torso's coordinate
// system. Stride, breathing and world rotation then carry both palms together.
export function createLongHandPose(joints, jointTransform, transformPoint, compose, slot, rearAnchor) {
  const index = new Map(joints.map((joint, i) => [joint.id, i]));
  const [rear, front] = attachEmitterToPalm(slot, [rearAnchor, supportHandForSlot(slot)]);
  const origin = [0, 0, 0];
  const rightWrist = compose(jointTransform(origin,[0,-.45,0]),jointTransform(origin,[-.95,0,0]));
  const rearContact = [.145, .24, .205];
  rightWrist.set(minus(rearContact, transformPoint(rightWrist, rear)), 12);
  const leftWrist = jointTransform([0, 0, 0], [-.84, -.12, .14]);
  const frontContact = transformPoint(rightWrist, front);
  leftWrist.set(minus(frontContact, transformPoint(leftWrist, longLeftPalm)), 12);

  // A long fore-end can place the support wrist just beyond a shorter
  // sleeve's reach. Translate the whole grip, keeping both palms seated
  // and leaving the elbow a millimetre of room to bend.
  const shoulderL = joints[index.get('upperArmL')].pivot;
  const reach = Math.hypot(...joints[index.get('forearmL')].pivot)
    + Math.hypot(...joints[index.get('handL')].pivot);
  const inward = minus(shoulderL, leftWrist.subarray(12, 15));
  const excess = Math.hypot(...inward) - (reach - .001);
  if (excess > 0) {
    const offset = scale(unit(inward), excess);
    for (const wrist of [leftWrist, rightWrist]) {
      for (let i = 0; i < 3; i++) wrist[12+i] += offset[i];
    }
  }

  const arms = new Map();
  for (const [side, wrist] of [['R', rightWrist], ['L', leftWrist]]) {
    const upper = index.get('upperArm' + side);
    const forearm = index.get('forearm' + side);
    const hand = index.get('hand' + side);
    const shoulder = joints[upper].pivot;
    const wristPosition = wrist.subarray(12, 15);
    const elbow = elbowFor(shoulder, wristPosition, Math.hypot(...joints[forearm].pivot),
      Math.hypot(...joints[hand].pivot), side === 'R' ? 1 : -1);
    arms.set(upper, segment(shoulder, elbow));
    arms.set(forearm, segment(elbow, wristPosition));
    arms.set(hand, wrist);
  }
  return { torso: index.get('torso'), arms };
}
