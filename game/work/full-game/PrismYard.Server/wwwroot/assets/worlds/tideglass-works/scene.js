import {withFlasks} from "./flask.js";
import {withFerryman} from "./ferryman.js";
import {ferryPassage} from "./water-run.js";
import {buildFloatChannel,floatChannelMaterials} from "./float-channel.js";
import {buildChannelExhibits,channelExhibitMaterials} from "./channel-exhibits.js";
import {withLandmark} from "./scenic-detail.js";
import plan from "../../maps/tideglass-works.json" with {type:"json"};
import {box,instance} from "../../depot/geometry.js";
import {arch, interiorScene, paving} from "../interior-scene.js";
import {authoredArt} from "./art.js";

const style = {
  width:28, depth:20, divide:"x", height:4.6,
  colors:{earth:"#a3ada6", firstWall:"#adc4bd", secondWall:"#e8ddbe", firstFloor:"#819c94",
    secondFloor:"#bdab8b", trim:"#345b58", partitionTrim:"#885f48",
    chalk:"#ece7ce", timber:"#725944", glass:"#a2c4c6"},
  lighting:{direction:[-.73,.60,-.32],color:"#fff0d3",ambient:"#d8e5e2"}
};

const hallPlan={...plan,blocks:plan.blocks.filter(b=>b.kind==="wall" || b.kind==="partition")};
const originalScene = interiorScene(hallPlan,style,authoredArt,({rooms,yard,portals,height})=>{
  const [entry,,exit]=portals;
  arch(rooms,"trim",entry.point,entry.width+.46,.68,entry.height+.12,-.30,.22);
  for(const sign of [-1,1]) {
    exit.beam("chalk",sign*(exit.width/2+.50),1.65,.30,.80,3.3,.16);
    exit.beam("timber",sign*(exit.width/2+.51),1.65,.40,.08,3.25,.07);
  }
  for(let x=-13.5;x<14;x+=2) {
    box(rooms,x<0?"glass":"chalk",x,height+.09,0,1.96,.15,20.3);
    box(rooms,"timber",x+.96,height+.01,0,.12,.16,20.35);
  }
  paving(yard,"timber",-6,-22,16,19);
  for(let z=-31;z<-12;z+=.85)paving(yard,"firstFloor",-6,z,16,.055,-.033);
  paving(yard,"chalk",25,6,17,21);
});

const works=withLandmark(originalScene);
const channel=[buildFloatChannel(plan),buildChannelExhibits()];
export const worldScene=withFerryman(withFlasks({
  ...works,
  viewFaces:ferryPassage,
  materials:{...works.materials,...floatChannelMaterials,...channelExhibitMaterials},
  meshes:[...works.meshes,...channel],
  instances:[...works.instances,...channel.map(part=>instance(part.id,0,0,0))],
  explorePlace:{
    name:"Float Gauging Channel",x:-26.1,z:-30.5,yaw:0,
    arrivalClue:"Cross the timber deck between the floats. Use each marked staff to compare the 60 cm and 110 cm waterlines."
  }
}));
