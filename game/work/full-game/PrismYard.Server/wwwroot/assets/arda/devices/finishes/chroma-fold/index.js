import base from "../../bases/chroma-fold.js";
import { createFoldFinishes } from "./fold-paper.js";
import copperSeahorse from "./copper-seahorse.js";
import festivalFan from "./festival-fan.js";
import wisteriaRain from "./wisteria-rain.js";
import tidalJelly from "./tidal-jelly.js";
import vermilionFox from "./vermilion-fox.js";
import spiralStair from "./spiral-stair.js";
import rakuSeam from "./raku-seam.js";
import breadWindow from "./bread-window.js";
import cuckooClock from "./cuckoo-clock.js";
import paperCrane from "./paper-crane.js";

const catalog = createFoldFinishes(base, [
  copperSeahorse, festivalFan, wisteriaRain, tidalJelly, vermilionFox,
  spiralStair, rakuSeam, breadWindow, cuckooClock, paperCrane
]);
export const chromaFoldFinishes = catalog.list;
export const getChromaFoldFinish = catalog.get;
