import { worldScene as street } from "./art.js";
import { applyShopWindow } from "./shop-window.js";
import { applyWestRoad } from "./west-road.js";
import { applyMarketMaterials } from "./market-materials.js";
import { applyMarketWindowLight } from "./market-window-light.js";

import { applyMarketDistrict } from "./market-district.js";
import { applyMarketDistrictArt } from "./market-district-art.js";
import { applyMarketHorizon } from "./market-horizon.js";
import { preserveMarketRidges } from "./market-ridges.js";

const market = applyMarketMaterials(applyWestRoad(applyShopWindow(street)));
const district = applyMarketDistrict(applyMarketWindowLight(market));
export const worldScene = preserveMarketRidges(applyMarketHorizon(applyMarketDistrictArt(district)));
export const ambientUrl = new URL("./station-street.wav", import.meta.url).href;
export const entryRadioUrl = new URL("./tokyo-radio-performance.wav", import.meta.url).href;
