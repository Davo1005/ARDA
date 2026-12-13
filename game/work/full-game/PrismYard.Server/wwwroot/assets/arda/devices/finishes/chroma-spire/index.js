import base from "../../bases/chroma-spire.js";
import { createPortraitFinishes } from "../chroma-sail/portrait.js";
import bluebellHour from "./bluebell-hour.js";
import nightWatch from "./night-watch.js";
import alpineCable from "./alpine-cable.js";
import laceBobbin from "./lace-bobbin.js";
import basaltFalls from "./basalt-falls.js";
import coralLadder from "./coral-ladder.js";
import cutOpal from "./cut-opal.js";
import scribeFeather from "./scribe-feather.js";
import dryingPeppers from "./drying-peppers.js";
import blueNote from "./blue-note.js";

const catalog = createPortraitFinishes(base, [
  bluebellHour, nightWatch, alpineCable, laceBobbin, basaltFalls,
  coralLadder, cutOpal, scribeFeather, dryingPeppers, blueNote
]);
export const chromaSpireFinishes = catalog.list;
export const getChromaSpireFinish = catalog.get;
