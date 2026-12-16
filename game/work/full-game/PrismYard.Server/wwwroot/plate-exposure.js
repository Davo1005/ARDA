import {connectExhibitSwitch} from "./exhibit-switch.js";

export function connectPlateExposure(button, view, atReadingAisle, redraw) {
  return connectExhibitSwitch(button, view, view.scene?.plateComparisonScene, atReadingAisle,
    exposure => { button.textContent = exposure === 1 ? "Exposure I" : "Exposure II"; }, redraw);
}
