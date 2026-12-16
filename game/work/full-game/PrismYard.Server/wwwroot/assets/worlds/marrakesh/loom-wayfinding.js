import {box, face, instance, mesh, strut} from "../../depot/geometry.js";

// A boat shuttle and its loaded bobbin distinguish the weaving room from the dye vats.
function loomSign(id, direction) {
  const sign = mesh(id);
  box(sign, "cedar", 0, 0, 0, 1.92, .62, .08);
  box(sign, "deepGlaze", 0, 0, -.046, 1.84, .54, .022);
  const paint = (color, points) => face(sign, color, points.map(([x,y]) => [x,y,-.06]));
  box(sign, "warmWhite", direction*.55, 0, -.064, .28, .069, .008);
  const tip = [[direction*.655,.132],[direction*.84,0],[direction*.655,-.132]];
  paint("warmWhite", direction===1 ? tip : tip.reverse());
  const shuttleX = -direction*.64;
  paint("honeyGlaze", [[-.204,0],[-.122,.091],[.107,.091],[.209,0],[.104,-.089],[-.102,-.089]]
    .map(([x,y])=>[shuttleX+x,y]));
  box(sign, "umber", shuttleX, 0, -.065, .184, .083, .008);
  for (const u of [-.05, 0, .05]) box(sign, "ivory", shuttleX+u, 0, -.071, .028, .061, .008);
  const round = [[0,.055],[.036,.108],[.125,.108],[.16,.055],[.16,-.055],[.125,-.108],[.036,-.108],[0,-.055],[0,.055]];
  const letters = [
    [[0,.108],[0,-.108],[.145,-.108]], round, round,
    [[0,-.108],[0,.108],[.08,-.002],[.16,.108],[.16,-.108]]
  ];
  for (const [index, letter] of letters.entries()) {
    const x = -.378 + index*.203;
    for (let n=1; n<letter.length; n++) {
      const [ax,ay]=letter[n-1], [bx,by]=letter[n];
      strut(sign,"warmWhite",[x+ax,ay,-.065],[x+bx,by,-.065],.031,.009);
    }
  }
  return sign;
}

export function loomWayfinding(scene) {
  const lane=loomSign("loom-service-lane-sign",-1);
  const gateway=loomSign("loom-souk-gateway-sign",1);
  // A hanging blade reads edge-on from the souk and face-on from the westbound service lane.
  const bracket=mesh("loom-gateway-bracket");
  box(bracket,"cedar",-2.74,3.32,-14.20,.111,.115,2.52);
  strut(bracket,"cedar",[-2.74,2.76,-13.02],[-2.74,3.27,-14.45],.082);
  for (const z of [-14.97,-13.97]) strut(bracket,"copper",[-2.74,3.31,z],[-2.74,2.67,z],.031);
  return {...scene, meshes:[...scene.meshes,lane,gateway,bracket], instances:[...scene.instances,
    instance(lane.id,20.10,1.62,-12.43), instance(gateway.id,-2.74,2.36,-14.47,-Math.PI/2),
    instance(bracket.id,0,0,0)]};
}
