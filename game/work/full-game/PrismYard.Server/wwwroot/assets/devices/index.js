import { catalogBases } from "../arda/devices/catalog.js";
import longEmitter from "./long-emitter.js";
import compactEmitter from "./compact-emitter.js";
import shieldWeave from "./shield-weave.js";
import bloomLens from "./bloom-lens.js";
import glideRibbon from "./glide-ribbon.js";
import orbitFan from "./orbit-fan.js";
import tempoDial from "./tempo-dial.js";
import stasisBell from "./stasis-bell.js";
import echoPrism from "./echo-prism.js";
import chimeLoom from "./chime-loom.js";
import mosaicHalo from "./mosaic-halo.js";
import lunarShuttle from "./lunar-shuttle.js";
import chorusKnot from "./chorus-knot.js";
import lanternFold from "./lantern-fold.js";
import gleamKnife from "./gleam-knife.js";
import tintOrb from "./tint-orb.js";
import aegisOrb from "./aegis-orb.js";
import fiveSeven from "../arda/devices/bases/five-seven.js";
import m4a4 from "../arda/devices/bases/m4a4.js";

const devices = [
  longEmitter, compactEmitter, shieldWeave, bloomLens, glideRibbon, orbitFan, tempoDial,
  stasisBell, echoPrism, chimeLoom, mosaicHalo, lunarShuttle, chorusKnot, lanternFold,
  gleamKnife, tintOrb, aegisOrb, fiveSeven, m4a4, ...catalogBases.map(entry => entry.prop)
];

export function getDeviceProp(slot) {
  if (!Number.isInteger(slot) || slot < 1 || slot > devices.length) throw new RangeError("Unknown device slot: " + slot);
  return devices[slot-1];
}
