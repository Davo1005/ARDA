import {worldScene as seafront} from "./foreground.js";
import {withQuayDistrict} from "./district-art.js";
import {finishRepairHall} from "./repair-hall.js";
import {withNetmakersHouse} from "./netmakers-house.js";
import {withChoroCourtyard} from "./choro-courtyard.js";

export const waterfrontDistrict = withChoroCourtyard(withNetmakersHouse(finishRepairHall(withQuayDistrict(seafront))));
