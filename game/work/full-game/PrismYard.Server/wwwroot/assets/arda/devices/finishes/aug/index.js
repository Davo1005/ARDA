import base from "../../bases/aug.js";
import { finishCollection } from "../r8-revolver/illustration.js";
import palmHouse from "./palm-house.js";
import copperWateringCan from "./copper-watering-can.js";
import stagFern from "./stag-fern.js";
import glasswingVisitor from "./glasswing-visitor.js";
import ladybirdLedger from "./ladybird-ledger.js";
import orchidLadder from "./orchid-ladder.js";
import seedDrawer from "./seed-drawer.js";
import pitcherGarden from "./pitcher-garden.js";
import figLantern from "./fig-lantern.js";
import snailTrail from "./snail-trail.js";

// Panel coordinates follow the visible side of the accepted slot 22 model.
const field = {"center":[23,16],"width":25,"height":24};
export const {finishes,getFinish} = finishCollection(base,field,[
  palmHouse, copperWateringCan, stagFern, glasswingVisitor, ladybirdLedger,
  orchidLadder, seedDrawer, pitcherGarden, figLantern, snailTrail
 ]);
