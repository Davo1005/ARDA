import {withBellows} from "./bellows.js";
import {withWayfern} from "./wayfern.js";
import {withPetal} from "./petal.js";
import {withVent} from "./vent.js";
import {instance} from "../../depot/geometry.js";
import plan from "../../maps/cloudbell-conservatory.json" with {type:"json"};
import {worldScene as hall} from "./art.js";
import {buildRainChainCourt,rainCourtMaterials} from "./rain-chain-court.js";
import {buildRainChainVessels,rainVesselMaterials} from "./rain-chain-vessels.js";
import {withRainChainWater} from "./rain-chain-water.js";
import {buildFernNursery,fernNurseryMaterials} from "./fern-nursery.js";
import {buildFernBench,fernBenchMaterials} from "./fern-bench.js";
import {withLandmark} from "./scenic-detail.js";

function rainCourtScene(){
  const basinIds=["chain-copper-bowl","chain-stone-cistern","chain-spill-trough"];
  if(!plan.rooms?.some(r=>r.id==="rain-chain-court")||!basinIds.every(id=>plan.blocks.some(b=>b.id===id)))
    return withLandmark(hall);
  const additions=[buildRainChainCourt(plan),buildRainChainVessels()];
  const garden={...hall,
    materials:{...hall.materials,...rainCourtMaterials,...rainVesselMaterials},
    meshes:[...hall.meshes,...additions],
    instances:[...hall.instances,...additions.map(model=>instance(model.id,0,0,0))],
    explorePlace:{name:"Rain Chain Court",x:21.8,z:13.5,yaw:Math.atan2(16.6-21.8,19.1-13.5),
      arrivalClue:"Follow the hanging copper cups down to their bowl, then trace the stone channels to the long trough."}
  };
  return withRainChainWater(withLandmark(garden));
}

function withFernNursery(scene){
  if(!plan.rooms?.some(r=>r.id==="fern-nursery"))return scene;
  const bench=plan.blocks.find(b=>b.id==="fern-propagation-bench");
  const walls=["fern-overflow-south","fern-overflow-north","fern-garden-west","fern-garden-east","fern-north-bed","fern-west-bed"];
  const curbs=walls.map(id=>plan.blocks.find(b=>b.id===id&&b.kind==="fern-curb"));
  const overflow=plan.doors.find(d=>d.id==="fern-overflow-gate"),south=plan.doors.find(d=>d.id==="fern-conservatory-gate");
  if(!bench||!overflow||!south||curbs.some(b=>!b))return scene;
  const models=[buildFernNursery(curbs,overflow,south),buildFernBench(bench)];
  const nursery={...scene,
    materials:{...scene.materials,...fernNurseryMaterials,...fernBenchMaterials},
    meshes:[...scene.meshes,...models],
    instances:[...scene.instances,...models.map(m=>instance(m.id,0,0,0))]
  };
  if(scene.explorePlace)nursery.explorePlace={...scene.explorePlace,
    arrivalClue:scene.explorePlace.arrivalClue+" At the trough overflow, follow the bronze inspection covers to the fern gate."};
  return nursery;
}

export const worldScene=withWayfern(withBellows(withPetal(withVent(withFernNursery(rainCourtScene())),plan.blocks)));
