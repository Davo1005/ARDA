import { bodyPrint, slant, line, facet } from "./body-print.js";

// Long strokes pick up the rise of the nose. The cap carries a shorter phase mark.
export default {
  ember: bodyPrint("ember",
    [line(0.12,0.13,0.47),line(0.29,0.045,0.47,"detail"),slant(0.22,0.48,0.042),
      slant(0.63,0.83,0.065),facet(0.77,0.29,0.11,0.065,"detail")],
    [line(0.12,0.18,0.43),line(0.38,0.09,0.43,"detail")]),
  tide: bodyPrint("tide",
    [line(0.13,0.065,0.30),line(0.43,0.055,0.22),line(0.72,0.035,0.15,"detail"),
      slant(0.39,0.28,0.045),slant(0.65,0.55,0.035,"detail"),slant(0.86,0.77,0.048)],
    [line(0.12,0.12,0.22),line(0.58,0.10,0.16),slant(0.56,0.34,0.13)]),
  aurora: bodyPrint("aurora",
    [facet(0.27,0.40,0.22,0.13),facet(0.49,0.52,0.21,0.13,"detail"),
      facet(0.71,0.64,0.20,0.13),line(0.18,0.038,0.33,"detail")],
    [facet(0.46,0.46,0.42,0.22),facet(0.67,0.62,0.27,0.17,"detail"),line(0.12,0.08,0.16)])
};
