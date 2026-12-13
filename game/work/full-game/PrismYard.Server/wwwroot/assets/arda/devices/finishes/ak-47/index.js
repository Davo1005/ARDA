import base from "../../bases/ak-47.js";
import { finishCollection } from "../p250/illustration.js";
import soundings from "./soundings.js";
import lateenLetter from "./lateen-letter.js";
import bakeryKnot from "./bakery-knot.js";
import readingRoom from "./reading-room.js";
import wisteriaArbor from "./wisteria-arbor.js";
import peachScooter from "./peach-scooter.js";
import jamSkate from "./jam-skate.js";
import mesaPlanter from "./mesa-planter.js";
import shuttleLoom from "./shuttle-loom.js";
import highDesertDome from "./high-desert-dome.js";

const field = {"center":[52,15],"width":45,"height":25};
const drawings = [
  soundings, lateenLetter, bakeryKnot, readingRoom, wisteriaArbor,
  peachScooter, jamSkate, mesaPlanter, shuttleLoom, highDesertDome
];
export const {finishes: ak47Finishes, getFinish: getAK47Finish} = finishCollection(base, field, drawings);
