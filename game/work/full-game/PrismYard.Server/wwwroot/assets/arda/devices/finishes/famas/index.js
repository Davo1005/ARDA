import base from "../../bases/famas.js";
import { finishCollection } from "../mp7/panel-paint.js";
import tidalHerons from "./tidal-herons.js";
import canalTaxi from "./canal-taxi.js";
import velvetMarquee from "./velvet-marquee.js";
import fairgroundPony from "./fairground-pony.js";
import yellowViaduct from "./yellow-viaduct.js";
import windOrchard from "./wind-orchard.js";
import longDistance from "./long-distance.js";
import kilnShelf from "./kiln-shelf.js";
import foldedSummit from "./folded-summit.js";
import candleChoir from "./candle-choir.js";

// The side field is centred on the uninterrupted painted panel of this model.
const field = { center: [33, 15.3], width: 33, height: 23 };
const drawings = [
  tidalHerons, canalTaxi, velvetMarquee, fairgroundPony, yellowViaduct,
  windOrchard, longDistance, kilnShelf, foldedSummit, candleChoir
];

export const { finishes, getFinish } = finishCollection(base, field, drawings);
export { finishes as famasFinishes, getFinish as getFAMASFinish };
