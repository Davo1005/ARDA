import {box, face, instance, mesh} from "../../depot/geometry.js";
import {paintLetters} from "./painted-letters.js";

export function marketStudioSigns(scene) {
  const plaque = mesh("lisbon-market-studio-sign");
  box(plaque, "cobalt", 0, 0, 0, 2.52, .58, .026);
  box(plaque, "tileWhite", 0, 0, -.018, 2.45, .51, .012);
  const ink = -.027;
  // Four brushstrokes form the flower painted beside the lettering.
  for (let petal = 0; petal < 4; petal++) {
    const angle = petal * Math.PI / 2;
    const points = [[.016, 0], [.091, .045], [.158, 0], [.091, -.045]];
    face(plaque, "cobalt", points.map(([u, v]) => [
      -.985 + u*Math.cos(angle) - v*Math.sin(angle), u*Math.sin(angle) + v*Math.cos(angle), ink
    ]));
  }
  paintLetters(plaque, "OFICINA", -.025, -.112, ink, .224, "cobalt");
  box(plaque, "cobalt", .958, 0, ink, .259, .045, .002);
  face(plaque, "cobalt", [[1.043, .097, ink], [1.182, 0, ink], [1.043, -.097, ink]]);
  return {
    ...scene,
    meshes: [...scene.meshes, plaque],
    instances: [...scene.instances,
      instance(plaque.id, -2.5, 1.59, -4.56),
      instance(plaque.id, 6.24, 1.62, -7.65, -Math.PI / 2)]
  };
}
