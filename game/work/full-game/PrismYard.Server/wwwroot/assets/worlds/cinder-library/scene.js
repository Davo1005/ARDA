import {withPaperMoth} from "./paper-moth.js";
import {withVellum} from "./vellum.js";
import {withBookmark} from "./bookmark.js";
import {buildCourtShell,courtShellMaterials} from "./court-shell.js";
import {buildMarbling,marblingMaterials} from "./marbling.js";
import {withLandmark} from "./scenic-detail.js";
import plan from "../../maps/cinder-library.json" with {type:"json"};
import {box, face, instance, mesh} from "../../depot/geometry.js";
import {authoredArt} from "./art.js";
import {binderyArt} from "./bindery.js";

const shell = mesh("cinder-library-map-shell");
const walls = plan.blocks.filter(block => block.kind === "wall");
for (const block of walls) {
  box(shell,"clPlaster",block.x,block.h/2,block.z,block.w,block.h,block.d);
}
for (const door of plan.doors) {
  const alongX = door.axis === "x";
  const wall = walls.find(b => alongX ? b.z===door.z && b.w>b.d : b.x===door.x && b.d>b.w);
  const lintel = wall.h-door.height;
  box(shell,"clBrick",door.x,door.height+lintel/2,door.z,
    alongX?door.width:wall.w,lintel,alongX?wall.d:door.width);
}

const half=plan.halfSize;
face(shell,"clAsh",[[-half,-.075,-half],[-half,-.075,half],[half,-.075,half],[half,-.075,-half]]);

// These two continuous walls span the original reading hall, up to the courtyard threshold.
const northWall=walls.find(block=>block.id==="north");
const westWall=walls.find(block=>block.id==="west");
const left=northWall.x-northWall.w/2, right=northWall.x+northWall.w/2;
const near=westWall.z-westWall.d/2, far=westWall.z+westWall.d/2;
face(shell,"clStone",[[left,0,near],[left,0,far],[right,0,far],[right,0,near]]);

const originalScene = {
  materials:{...authoredArt.materials,...binderyArt.materials},
  meshes:[shell,...authoredArt.meshes,...binderyArt.meshes],
  instances:[instance(shell.id,0,0,0),...authoredArt.instances,...binderyArt.instances],
  lighting:{direction:[.48,.82,-.31],color:"#ffe5bb",ambient:"#e9dcca"}
};

const additions=[buildCourtShell(plan),buildMarbling()];
const workyard={...originalScene,
  materials:{...originalScene.materials,...courtShellMaterials,...marblingMaterials},
  meshes:[...originalScene.meshes,...additions],
  instances:[...originalScene.instances,...additions.map(model=>instance(model.id,0,0,0))],
  explorePlace:{name:"Marbled Endpaper Court",x:8.8,z:20,yaw:Math.atan2(4.4-8.8,22.2-20),
    arrivalClue:"Compare the comb tracks in the bath with the hanging sheets, then pass between the racks to the north yard."}
};
export const worldScene=withPaperMoth(withVellum(withBookmark(withLandmark(workyard)),plan));
