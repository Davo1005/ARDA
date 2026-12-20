import {marketMantle} from "./pinwing.js";
import {withPostmark} from "./postmark.js";
import plan from "../../maps/tokyo.json" with {type:"json"};
import {withUmbrellaYard} from "./umbrella-yard.js";
import {withCityStreetDetail} from "../city-street-details.js";
import {addLanternCourt} from "./lantern-court.js";
import { worldScene as street } from "./art.js";
import { applyShopWindow } from "./shop-window.js";
import { applyWestRoad } from "./west-road.js";
import { applyMarketMaterials } from "./market-materials.js";
import { applyMarketWindowLight } from "./market-window-light.js";

import { applyMarketDistrict } from "./market-district.js";
import { applyMarketDistrictArt } from "./market-district-art.js";
import { applyMarketHorizon } from "./market-horizon.js";
import { preserveMarketRidges } from "./market-ridges.js";
import { applyPrintmakersHouse } from "./printmakers-house.js";
import { finishPrintmakersHouse } from "./printmakers-interior.js";

const market = applyMarketMaterials(applyWestRoad(applyShopWindow(street)));
const district = applyMarketDistrict(applyMarketWindowLight(market));
const house = applyPrintmakersHouse(applyMarketDistrictArt(district));
const neighborhood = preserveMarketRidges(applyMarketHorizon(finishPrintmakersHouse(house)));
const cityWithoutStreetDetail = addLanternCourt(neighborhood);
export const ambientUrl = new URL("./station-street.wav", import.meta.url).href;
export const entryRadioUrl = new URL("./tokyo-radio-performance.wav", import.meta.url).href;

const streets = withPostmark(withUmbrellaYard(withCityStreetDetail(cityWithoutStreetDetail, "tokyo"),plan));
// The high-resolution skyline replaces the initial scene after image decode.
const dress = city => ({...city, crewOutfit:marketMantle});
export const worldScene = dress(streets);
if (streets.prepareBackground) {
  worldScene.prepareBackground = async () => dress(await streets.prepareBackground());
}
