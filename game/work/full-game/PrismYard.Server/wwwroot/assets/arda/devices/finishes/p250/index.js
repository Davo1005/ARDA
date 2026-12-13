import base from "../../bases/p250.js";
import { finishCollection } from "./illustration.js";
import persimmonSeal from "./persimmon-seal.js";
import bellowsSong from "./bellows-song.js";
import puddleBoot from "./puddle-boot.js";
import reedSwan from "./reed-swan.js";
import lastFerry from "./last-ferry.js";
import parrotTulip from "./parrot-tulip.js";
import inkPost from "./ink-post.js";
import sodaSiphon from "./soda-siphon.js";
import ribbonDancer from "./ribbon-dancer.js";
import harborLantern from "./harbor-lantern.js";

const field = {"center":[50,14],"width":46,"height":23};
const drawings = [
  persimmonSeal, bellowsSong, puddleBoot, reedSwan, lastFerry,
  parrotTulip, inkPost, sodaSiphon, ribbonDancer, harborLantern
];
export const {finishes: p250Finishes, getFinish: getP250Finish} = finishCollection(base, field, drawings);
