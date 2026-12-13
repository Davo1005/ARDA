import base from "../../bases/chroma-sail.js";
import { createPortraitFinishes } from "./portrait.js";
import eveningRegatta from "./evening-regatta.js";
import saltHeron from "./salt-heron.js";
import velvetMatinee from "./velvet-matinee.js";
import glassMarbles from "./glass-marbles.js";
import figHarvest from "./fig-harvest.js";
import transitEclipse from "./transit-eclipse.js";
import ribbonCarp from "./ribbon-carp.js";
import kilnArch from "./kiln-arch.js";
import iceFern from "./ice-fern.js";
import harborPost from "./harbor-post.js";

const catalog = createPortraitFinishes(base, [
  eveningRegatta, saltHeron, velvetMatinee, glassMarbles, figHarvest,
  transitEclipse, ribbonCarp, kilnArch, iceFern, harborPost
]);
export const chromaSailFinishes = catalog.list;
export const getChromaSailFinish = catalog.get;
