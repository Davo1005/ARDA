import { bodyPrint, slant, line, facet } from "./body-print.js";

// Two bands cross at the cheek. Short inset diamonds break the overpass at each crossing.
export default {
  ember: bodyPrint("ember",
    [slant(0.10,0.38,0.115),slant(0.40,0.13,0.065,"detail"),slant(0.55,0.81,0.115),
      slant(0.83,0.57,0.065,"detail"),facet(0.29,0.52,0.065,0.12),facet(0.72,0.53,0.065,0.12)],
    [slant(0.07,0.71,0.19),slant(0.80,0.14,0.13,"detail"),facet(0.51,0.50,0.12,0.14)]),
  tide: bodyPrint("tide",
    [line(0.15,0.078,0.42),line(0.71,0.065,-0.41),slant(0.24,0.19,0.052,"detail"),
      slant(0.51,0.46,0.052),slant(0.78,0.73,0.052,"detail"),facet(0.54,0.46,0.055,0.12)],
    [line(0.13,0.13,0.40),line(0.74,0.12,-0.40),slant(0.45,0.45,0.09,"detail")]),
  aurora: bodyPrint("aurora",
    [slant(0.04,0.44,0.08),slant(0.48,0.07,0.07,"detail"),slant(0.48,0.88,0.08),
      slant(0.94,0.52,0.07,"detail"),line(0.46,0.045),facet(0.48,0.47,0.065,0.15,"detail")],
    [slant(-0.09,0.56,0.14),slant(0.79,0.18,0.16,"detail"),line(0.48,0.08),facet(0.50,0.54,0.09,0.12)])
};
