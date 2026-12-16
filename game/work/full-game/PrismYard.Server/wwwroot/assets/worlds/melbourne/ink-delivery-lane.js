import {box, face, instance, mesh} from "../../depot/geometry.js";
import {sign} from "./arcade.js";

export function markInkDeliveryLane(scene) {
  const board = mesh("melbourne-ink-delivery-board");
  const centerZ = -4.35;
  // Both rear doors face this wall. From the lane, left leads north to the press.
  box(board, "copper", 23.97, 1.65, centerZ, .08, 1.02, 2.04);
  box(board, "ink", 23.92, 1.65, centerZ, .035, .95, 1.97);
  box(board, "steel", 23.893, 1.65, centerZ, .010, .018, 1.80);

  function direction(word, height, side, colour) {
    const point = (u, v) => [23.891, height+v, centerZ-u];
    sign(board, word, .048, (u,v) => point(u-side*.13,v));
    box(board, colour, 23.884, height, centerZ-side*.62, .009, .073, .25);
    const head = [[.71,.13],[.91,0],[.71,-.13]].map(([u,v]) => point(side*u,v));
    face(board, colour, side===1 ? head : head.reverse());
  }
  direction("PRESS", 1.88, -1, "pollen");
  direction("INK", 1.42, 1, "jade");
  return {...scene, meshes:[...scene.meshes, board],
    instances:[...scene.instances, instance(board.id,0,0,0)]};
}
