import {withMoonwake} from "./moonwake.js";
import {withWildleaf} from "./wildleaf.js";
import {withDewpoint} from "./dewpoint.js";
import {withNurseryPower} from "./power.js";
import {withWeavingShelter} from "./rush-shelter.js";
import {withLandmark} from "./scenic-detail.js";
import plan from "../../maps/reedline-conservatory.json" with {type:"json"};
import {box, face, instance, strut} from "../../depot/geometry.js";
import {interiorScene, paving} from "../interior-scene.js";
import {authoredArt} from "./art.js";
import {buildBirdHide, hideMaterials} from "./bird-hide.js";
import {buildHideWildlife, hideWildlifeMaterials} from "./hide-wildlife.js";
import {withHeronTrail} from "./heron-trail.js";
import {buildMountingHouse, mountingHouseMaterials} from "./mounting-house.js";
import {buildMountingSpecimens, mountingSpecimenMaterials} from "./mounting-specimens.js";

const style = {
  width:20, depth:30, divide:"z", height:4.8,
  colors:{earth:"#999d7a", firstWall:"#bd957d", secondWall:"#b6c6b1", firstFloor:"#a58c73",
    secondFloor:"#9daa93", trim:"#5b6e55", partitionTrim:"#897557", wood:"#80664d",
    leaf:"#668466", lightLeaf:"#95ad82", glass:"#bed0bf", silt:"#b8ae89"},
  lighting:{direction:[.49,.81,-.32],color:"#f6edcf",ambient:"#e4e8da"}
};

// The original hall, open hide and vaulted mounting house use different wall and roof elevations.
const hallPiece = piece => piece.id!=="gallery-end-cap" &&
  !piece.id.startsWith("hide-") && !piece.id.startsWith("herbarium-") && !piece.id.startsWith("rush-");
const conservatoryPlan = {...plan,
  blocks:plan.blocks.filter(hallPiece),
  doors:plan.doors.filter(hallPiece)
};
const originalScene = interiorScene(conservatoryPlan,style,authoredArt,({rooms,yard,portals,height})=>{
  const [entry,,exit]=portals;
  for(const sign of [-1,1]) {
    entry.beam("wood",sign*2.46,1.64,-.42,.54,3.28,.68);
    for(const offset of [.29,.61]) {
      const edge=sign*2.13;
      const points=[[edge,3.13],[edge*.88,3.54],[edge*.52,3.90],[0,4.17]];
      for(let i=1;i<points.length;i++)strut(rooms,"trim",exit.point(...points[i-1],offset),exit.point(...points[i],offset),.12);
    }
  }
  entry.beam("wood",0,3.39,-.42,5.5,.29,.7);
  box(rooms,"firstFloor",0,height+.02,-7.5,20.15,.18,15);
  for(const sign of [-1,1]) {
    face(rooms,"glass",[[sign*10.08,height,0],[sign*3.05,5.44,0],
      [sign*3.05,5.44,15.05],[sign*10.08,height,15.05]]);
    for(let z=0;z<15;z+=2)strut(rooms,"trim",[sign*10.08,height,z],[sign*3.05,5.44,z],.10);
  }
  paving(yard,"wood",2,26,5.8,21);
  for(let z=15.8;z<37;z+=.72)paving(yard,"silt",2,z,5.8,.045,-.033);
  paving(yard,"silt",-26,-11,21,15);
  for(let i=0;i<8;i++)paving(yard,i%2?"leaf":"lightLeaf",20+i*2.2,0,1.48,38-i*.7);
});

const hide=buildBirdHide(plan), wildlife=buildHideWildlife();
const northBoardwalk={...originalScene,
  materials:{...originalScene.materials,...hideMaterials,...hideWildlifeMaterials},
  meshes:[...originalScene.meshes,hide,wildlife],
  instances:[...originalScene.instances,instance(hide.id,0,0,0),instance(wildlife.id,0,0,0)]
};
const originalGarden=withHeronTrail(withLandmark(northBoardwalk));
const mountingHouse=buildMountingHouse(plan), specimens=buildMountingSpecimens();
const sedgeGarden={...originalGarden,
  materials:{...originalGarden.materials,...mountingHouseMaterials,...mountingSpecimenMaterials},
  meshes:[...originalGarden.meshes,mountingHouse,specimens],
  instances:[...originalGarden.instances,instance(mountingHouse.id,0,0,0),instance(specimens.id,0,0,0)]
};

const gallery=withDewpoint(withNurseryPower(sedgeGarden),plan);
// Both positions of the loose strip need the nursery screen and the full gallery.
export const worldScene=withWeavingShelter(withMoonwake(withWildleaf(gallery,plan)),plan);
