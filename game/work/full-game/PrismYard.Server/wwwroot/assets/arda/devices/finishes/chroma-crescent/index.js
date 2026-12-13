import base from "../../bases/chroma-crescent.js";
import { crescentCollection } from "./surface.js";
import pressedFern from "./pressed-fern.js";
import festivalThread from "./festival-thread.js";
import diversPearls from "./divers-pearls.js";
import courtDiamonds from "./court-diamonds.js";
import copperChimes from "./copper-chimes.js";
import toffeeTwist from "./toffee-twist.js";
import leadedWing from "./leaded-wing.js";
import velvetGills from "./velvet-gills.js";
import alleyCats from "./alley-cats.js";
import seamstress from "./seamstress.js";

const drawings = [
  pressedFern, festivalThread, diversPearls, courtDiamonds, copperChimes,
  toffeeTwist, leadedWing, velvetGills, alleyCats, seamstress
];
const collection = crescentCollection(base, drawings);
export const chromaCrescentFinishes = collection.finishes;
export const getChromaCrescentFinish = collection.getFinish;
