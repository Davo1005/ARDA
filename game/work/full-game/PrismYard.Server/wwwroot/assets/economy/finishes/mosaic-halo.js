import { bodyPrint, slant, line, facet } from "./body-print.js";

const tile = (u,v,size,ink) => ({
  ink, uv:[[u,v],[u+size,v],[u+size,v+size],[u,v+size]]
});

export default {
  ember: bodyPrint("ember",
    [slant(0.04,0.32,0.09),slant(0.45,0.73,0.09),
      tile(0.26,0.66,0.10,"detail"),tile(0.52,0.30,0.12,"stripe"),tile(0.81,0.68,0.10,"detail")],
    [slant(-0.14,0.25,0.16),slant(0.42,0.81,0.16),tile(0.43,0.55,0.19,"detail")]),
  tide: bodyPrint("tide",
    [slant(0.29,0.29,0.048),slant(0.65,0.65,0.048),line(0.33,0.06),line(0.68,0.06),
      tile(0.34,0.39,0.15,"detail"),tile(0.70,0.75,0.15,"detail")],
    [slant(0.44,0.44,0.11),line(0.44,0.11),tile(0.18,0.18,0.15,"detail"),tile(0.68,0.68,0.15,"detail")]),
  aurora: bodyPrint("aurora",
    [line(0.45,0.05,0.12,"detail"),facet(0.19,0.45,0.09,0.30),facet(0.49,0.52,0.13,0.37),
      facet(0.77,0.58,0.09,0.30),facet(0.49,0.52,0.066,0.18,"detail")],
    [facet(0.5,0.5,0.41,0.46),facet(0.5,0.5,0.25,0.30,"detail"),tile(0.44,0.44,0.12,"stripe")])
};
