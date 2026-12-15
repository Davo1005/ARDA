import plan from "../../maps/gyumri.json" with {type:"json"};
import {instance} from "../../depot/geometry.js";
import {buildDistrict, districtMaterials} from "./district.js";
import {makePotteryWorkshop, potteryMaterials} from "./pottery-workshop.js";

const meshes=[...buildDistrict(plan),makePotteryWorkshop(plan)];
export const worldScene={
  explorePlace:{name:"Gyumri Pottery Workshop",x:8,z:-8.15,yaw:0},
  materials:{...districtMaterials,...potteryMaterials},
  meshes,
  instances:meshes.map(model=>instance(model.id,0,0,0)),
  skylineUrl:new URL("./skyline.webp",import.meta.url).href,
  skyline360:true,
  surfaceAtlas:{url:new URL("./district-surfaces.webp",import.meta.url).href},
  lighting:{direction:[-.42,.78,-.46],color:"#ffebd0",ambient:"#d9e2ec"}
};
