import base from "../../bases/mp7.js";
import { finishCollection } from "./panel-paint.js";
import berryFinch from "./berry-finch.js";
import lanternWalk from "./lantern-walk.js";
import bSide from "./b-side.js";
import apricotLabel from "./apricot-label.js";
import pocketWheel from "./pocket-wheel.js";
import sillCat from "./sill-cat.js";
import snowMitten from "./snow-mitten.js";
import nightTram from "./night-tram.js";
import greenhousePeas from "./greenhouse-peas.js";
import lateCheckout from "./late-checkout.js";

// The side field is centred on the uninterrupted painted panel of this model.
const field = { center: [49, 16], width: 40, height: 22 };
const drawings = [
  berryFinch, lanternWalk, bSide, apricotLabel, pocketWheel,
  sillCat, snowMitten, nightTram, greenhousePeas, lateCheckout
];

export const { finishes, getFinish } = finishCollection(base, field, drawings);
export { finishes as mp7Finishes, getFinish as getMP7Finish };
