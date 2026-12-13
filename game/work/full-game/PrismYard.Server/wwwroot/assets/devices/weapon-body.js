import { face } from "../depot/geometry.js";
import { device, slab } from "./forms.js";
import { gripGrain } from "./weapon-shell.js";

export function weaponBody(id, panel, light) {
  const art = device(id, { skinPanel: panel, skinFront: panel, skinTrim: "#86969b",
    metal: "#485a65", bevel: "#8c9ca1", polymer: "#2c2f32", recess: "#263039",
    light, worn: "#b5b7ad", grainShade: "#383b3d", grainLight: "#4b4e4c" });
  art.frontSkinSurface = "skinFront";
  art.wrapSkinSurface = "skinTrim";
  return art;
}

// The palm meets the same hand joint; the heel profile belongs to each body.
export function palmGrip(art, heel, height, width) {
  const part = art.mesh;
  slab(part, [[heel-0.035,height+0.014],[heel+0.012,height],[heel+0.035,height+0.012],
    [0.043,0.070],[-0.029,0.081]], width, "polymer", "recess");
  slab(part, [[heel-0.039,height+0.010],[heel+0.014,height-0.007],[heel+0.040,height+0.008],
    [heel+0.030,height+0.021],[heel-0.030,height+0.023]], width+0.005, "metal", "polymer");
  gripGrain(part,width/2+0.0008,[heel,height+0.031],[0.003,0.045],0.014);
}

export function cheek(art, sideX, material, outline) {
  for (const side of [-1,1]) {
    const points=outline.map(([z,y])=>[side*sideX,y,z]);
    face(art.mesh,material,side>0 ? points : points.reverse());
  }
}

export function frontBadge(art, z, material, outline) {
  face(art.mesh,material,outline.map(([x,y])=>[x,y,z]));
}
