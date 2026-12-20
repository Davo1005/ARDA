import {glazeFaces,glazeSites} from "./glaze.js";
import {threadSign} from "./thread-sign.js";
import {kilnFire} from "./kiln-fire.js";
import {eastwindMarks,eastwindMaterials} from "./eastwind.js";
import {dryingYard} from "./drying-yard.js";
import {fitKilnEquipment,kilnMaterials} from "./kiln-rescue.js";
import {withWheelwrightYard} from "./wheelwright-yard.js";
import {withCityStreetDetail} from "../city-street-details.js";
import plan from "../../maps/gyumri.json" with {type:"json"};
import {instance} from "../../depot/geometry.js";
import {buildDistrict, districtMaterials} from "./district.js";
import {makePotteryWorkshop, potteryMaterials} from "./pottery-workshop.js";

import {makeCoppersmithShop,smithMaterials} from "./coppersmith-shop.js";
import {buildCopperware,copperwareMaterials} from "./copperware.js";

const meshes=[...buildDistrict(plan),makePotteryWorkshop(plan),makeCoppersmithShop(plan),buildCopperware(),...dryingYard(plan.halfSize),...eastwindMarks(),...threadSign()];
const cityWithoutStreetDetail ={
  glazeSites,
  viewFaces(camera,eye,context){
    return context.player?.glaze ? glazeFaces(camera,eye,context) : kilnFire(camera,eye,context);
  },
  exploreDisplayPose:{x:-8.6,z:-5.75,yaw:.66},
  explorePlace:{name:"Gyumri Pottery Workshop",x:8,z:-8.15,yaw:0},
  fitKilnEquipment,
  materials:{...eastwindMaterials,...kilnMaterials,...districtMaterials,...potteryMaterials,...smithMaterials,...copperwareMaterials},
  meshes,
  instances:meshes.map(model=>instance(model.id,0,0,0)),
  skylineUrl:new URL("./skyline.webp",import.meta.url).href,
  skyline360:true,
  surfaceAtlas:{url:new URL("./district-surfaces.webp",import.meta.url).href},
  lighting:{direction:[-.42,.78,-.46],color:"#ffebd0",ambient:"#d9e2ec"}
};

export const worldScene = withWheelwrightYard(withCityStreetDetail(cityWithoutStreetDetail, "gyumri"),plan);
