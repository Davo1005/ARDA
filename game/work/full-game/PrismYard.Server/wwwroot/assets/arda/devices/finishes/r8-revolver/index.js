import base from "../../bases/r8-revolver.js";
import { finishCollection } from "../r8-revolver/illustration.js";
import orreryDial from "./orrery-dial.js";
import nautilusLog from "./nautilus-log.js";
import ferrisLights from "./ferris-lights.js";
import cameoHare from "./cameo-hare.js";
import tideClock from "./tide-clock.js";
import midnightFerry from "./midnight-ferry.js";
import kingfisherCameo from "./kingfisher-cameo.js";
import koiCurrent from "./koi-current.js";
import polderWindmill from "./polder-windmill.js";
import northByAmber from "./north-by-amber.js";

// Panel coordinates follow the visible side of the accepted slot 20 model.
const field = {"center":[28,11],"width":19,"height":18};
export const {finishes,getFinish} = finishCollection(base,field,[
  orreryDial, nautilusLog, ferrisLights, cameoHare, tideClock,
  midnightFerry, kingfisherCameo, koiCurrent, polderWindmill, northByAmber
 ]);
