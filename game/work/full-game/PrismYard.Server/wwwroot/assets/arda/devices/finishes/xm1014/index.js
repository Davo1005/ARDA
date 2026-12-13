import base from "../../bases/xm1014.js";
import { finishCollection } from "../r8-revolver/illustration.js";
import dawnViaduct from "./dawn-viaduct.js";
import riverOtter from "./river-otter.js";
import willowBasket from "./willow-basket.js";
import reedHeron from "./reed-heron.js";
import fogBell from "./fog-bell.js";
import canoePortage from "./canoe-portage.js";
import waterwheelMill from "./waterwheel-mill.js";
import riverMarket from "./river-market.js";
import troutLadder from "./trout-ladder.js";
import lanternRegatta from "./lantern-regatta.js";

// Panel coordinates follow the visible side of the accepted slot 21 model.
const field = {"center":[18,16],"width":13,"height":22};
export const {finishes,getFinish} = finishCollection(base,field,[
  dawnViaduct, riverOtter, willowBasket, reedHeron, fogBell,
  canoePortage, waterwheelMill, riverMarket, troutLadder, lanternRegatta
 ]);
