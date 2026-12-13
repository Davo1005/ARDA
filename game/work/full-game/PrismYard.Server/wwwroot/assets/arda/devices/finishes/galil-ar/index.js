import base from "../../bases/galil-ar.js";
import { finishCollection } from "../mp7/panel-paint.js";
import rainTapir from "./rain-tapir.js";
import parcelSnail from "./parcel-snail.js";
import dressmakersCut from "./dressmakers-cut.js";
import amberDuet from "./amber-duet.js";
import strataSample from "./strata-sample.js";
import museumKeys from "./museum-keys.js";
import spareLane from "./spare-lane.js";
import sardineTin from "./sardine-tin.js";
import pearlDiver from "./pearl-diver.js";
import tilersFountain from "./tilers-fountain.js";

// The side field is centred on the uninterrupted painted panel of this model.
const field = { center: [31, 15.6], width: 40, height: 23 };
const drawings = [
  rainTapir, parcelSnail, dressmakersCut, amberDuet, strataSample,
  museumKeys, spareLane, sardineTin, pearlDiver, tilersFountain
];

export const { finishes, getFinish } = finishCollection(base, field, drawings);
export { finishes as galilArFinishes, getFinish as getGalilARFinish };
