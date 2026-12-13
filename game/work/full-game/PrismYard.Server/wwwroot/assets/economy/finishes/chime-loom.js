import { bodyPrint, slant, line, facet } from "./body-print.js";

// Three measured groups run across the shoulder, with a compact rhythm on the nose.
export default {
  ember: bodyPrint("ember",
    [0.01,0.33,0.65].flatMap(u=>[slant(u,u+0.16,0.09),slant(u+0.10,u+0.26,0.03,"detail")]),
    [line(0.04,0.13,0.19),line(0.34,0.13,0.19),line(0.65,0.13,0.19)]),
  tide: bodyPrint("tide",
    [...[0.18,0.49,0.80].map(u=>slant(u,u,0.035,"detail")),line(0.28,0.055),line(0.63,0.055),
      ...[0.18,0.49,0.80].map(u=>facet(u,0.30,0.037,0.095))],
    [slant(0.26,0.26,0.09),slant(0.65,0.65,0.09),line(0.32,0.09),line(0.66,0.09)]),
  aurora: bodyPrint("aurora",
    [-0.16,0.16,0.48,0.80].flatMap(u=>[slant(u,u+0.26,0.052),slant(u+0.25,u-0.01,0.045,"detail")]),
    [slant(-0.07,0.7,0.14),slant(0.92,0.15,0.13,"detail"),facet(0.50,0.55,0.11,0.14)])
};
