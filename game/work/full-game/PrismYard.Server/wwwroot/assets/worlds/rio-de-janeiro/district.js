import {worldScene as seafront} from "./foreground.js";
import {withQuayDistrict} from "./district-art.js";
import {finishRepairHall} from "./repair-hall.js";
import {withNetmakersHouse} from "./netmakers-house.js";

export const waterfrontDistrict = withNetmakersHouse(finishRepairHall(withQuayDistrict(seafront)));
