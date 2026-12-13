import base from "../../bases/mac-10.js";
import { finishCollection } from "./illustration.js";
import paperParade from "./paper-parade.js";
import saltSwallow from "./salt-swallow.js";
import reedOrgan from "./reed-organ.js";
import orchardPair from "./orchard-pair.js";
import sideshowStub from "./sideshow-stub.js";
import tidepoolCrab from "./tidepool-crab.js";
import sugarCone from "./sugar-cone.js";
import ribbonParcel from "./ribbon-parcel.js";
import brassChorus from "./brass-chorus.js";
import nightLocal from "./night-local.js";

// The broad side panel centres the subject above the grip. The border continues on its shoulders.
const field = {center:[49,15.4], width:78, height:24};

const drawings = [
  paperParade, saltSwallow, reedOrgan, orchardPair, sideshowStub,
  tidepoolCrab, sugarCone, ribbonParcel, brassChorus, nightLocal
];
const collection = finishCollection(base, field, drawings);
export const mac10Finishes = collection.finishes;
export const getMac10Finish = collection.getFinish;
