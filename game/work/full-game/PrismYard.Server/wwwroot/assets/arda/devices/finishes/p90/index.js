import base from "../../bases/p90.js";
import { finishCollection } from "../p250/illustration.js";
import orchardBandit from "./orchard-bandit.js";
import pondGlider from "./pond-glider.js";
import blueNoteRecord from "./blue-note-record.js";
import rainParasol from "./rain-parasol.js";
import nightPlatform from "./night-platform.js";
import tideMedusa from "./tide-medusa.js";
import brassMorning from "./brass-morning.js";
import peppermintTwist from "./peppermint-twist.js";
import canvasCamp from "./canvas-camp.js";
import sleepingCalico from "./sleeping-calico.js";

const field = {"center":[51,15],"width":44,"height":24};
const drawings = [
  orchardBandit, pondGlider, blueNoteRecord, rainParasol, nightPlatform,
  tideMedusa, brassMorning, peppermintTwist, canvasCamp, sleepingCalico
];
export const {finishes: p90Finishes, getFinish: getP90Finish} = finishCollection(base, field, drawings);
