import { device, slab, strut } from "./forms.js";

const art=device("bloom-lens",{skinPanel:"#eb9eaf", rim:"#99586c", pearl:"#ffe9cb", moss:"#4b8077",
  bezel:"#865739", lip:"#dca75d", umber:"#a36230", amber:"#c57c37", honey:"#e39946",
  seed:"#f5b557", gold:"#ffce75", glow:"#ffe39b", reflection:"#fff3c5"});
const part=art.mesh;
strut(part,"moss",[0,-0.069,-0.025],[0,0.205,0.075],0.068,0.047);
slab(part,[[-0.017,0.068],[-0.125,0.152],[-0.084,0.16],[0.052,0.109]],0.034,"moss","pearl");
const center=[0.084,0.202];
for(let i=0;i<5;i++) {
  const angle=i*2*Math.PI/5+0.24;
  const s=Math.sin(angle), c=Math.cos(angle);
  const petal=[[0.018,-0.018],[0.098,-0.063],[0.164,-0.048],[0.197,0.004],
    [0.154,0.062],[0.085,0.057],[0.014,0.015]];
  const loop=petal.map(([r,t])=>[center[0]+r*c-t*s,center[1]+r*s+t*c]);
  slab(part,loop,0.04,"skinPanel","rim",i*0.002);
}
const sectors = 24;
const radius = 0.078;
const seat = 0.032;
const rise = 0.049;
const tones = ["umber", "amber", "honey", "seed", "gold", "glow"];

function surfacePoint(side, latitude, angle, lift = 0) {
  const r = radius * Math.cos(latitude);
  return [side * (seat + rise * Math.sin(latitude) + lift),
    center[1] + r * Math.sin(angle), center[0] + r * Math.cos(angle)];
}

function ring(makePoint) {
  const start = part.vertices.length;
  for (let i = 0; i < sectors; i++) part.vertices.push(makePoint(i * 2 * Math.PI / sectors));
  return start;
}

function joinRings(side, outer, inner, materialAt, pole = false) {
  for (let i = 0; i < sectors; i++) {
    const next = (i + 1) % sectors;
    const indices = pole ? [outer + i, inner, outer + next] :
      [outer + i, inner + i, inner + next, outer + next];
    part.faces.push({material: materialAt((i + 0.5) * 2 * Math.PI / sectors),
      indices: side > 0 ? indices : indices.reverse()});
  }
}

function glassTone(latitude, angle) {
  // A warm upper edge and a darker lower shoulder give the glass depth at HUD scale.
  const radial = Math.cos(latitude);
  const light = 0.56 * Math.sin(latitude) + radial * (0.70 * Math.sin(angle) - 0.37 * Math.cos(angle));
  const index = Math.round((light + 0.78) / 1.78 * (tones.length - 1));
  return tones[Math.max(0, Math.min(tones.length - 1, index))];
}

function curvedReflection(side) {
  // Both ends of the reflection taper into the glass on the same curved surface.
  const start = part.vertices.length;
  const steps = 12;
  for (let i = 0; i <= steps; i++) {
    const t = i / steps;
    const angle = 0.72 + 2.06 * t;
    const width = 0.15 * Math.sin(Math.PI * t);
    part.vertices.push(surfacePoint(side, 0.54 - width, angle, 0.0015));
    if (i > 0 && i < steps) part.vertices.push(surfacePoint(side, 0.54 + width, angle, 0.0015));
  }
  for (let i = 0; i < steps; i++) {
    const a = start + Math.max(0, 2 * i - 1);
    const indices = i === 0 ? [a, a + 2, a + 1] :
      i === steps - 1 ? [a, a + 1, a + 2] : [a, a + 1, a + 3, a + 2];
    part.faces.push({material:"reflection", indices:side > 0 ? indices : indices.reverse()});
  }
}

const girdle = ring(angle => [0, center[1] + 0.084 * Math.sin(angle), center[0] + 0.084 * Math.cos(angle)]);
for (const side of [-1, 1]) {
  const rim = ring(angle => [side * seat, center[1] + 0.083 * Math.sin(angle), center[0] + 0.083 * Math.cos(angle)]);
  joinRings(side, girdle, rim, () => "bezel");
  let outer = ring(angle => surfacePoint(side, 0, angle));
  joinRings(side, rim, outer, () => "lip");
  let previous = 0;
  for (const latitude of [0.23, 0.48, 0.72, 0.98, 1.24]) {
    const inner = ring(angle => surfacePoint(side, latitude, angle));
    joinRings(side, outer, inner, angle => glassTone((previous + latitude) / 2, angle));
    outer = inner;
    previous = latitude;
  }
  const pole = part.vertices.push([side * (seat + rise), center[1], center[0]]) - 1;
  joinRings(side, outer, pole, angle => glassTone((previous + Math.PI / 2) / 2, angle), true);
  curvedReflection(side);
}
export default art;
