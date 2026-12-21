import {sectors} from "./sector-profiles.js";

// Bearings are in world radians. Each silhouette is sighted from an existing
// front-line stop. Paired paths separate the machine's hull from its payload.
const designs = new Map([
  // Rail collector · crossing
  [sectors["depot"], [-3.1096, 0.22, 1,
    "M-59 -10L-45 -10L-36 -3H-17L-10 -9H12L20 -3H36L45 -10H59L51 2L22 5L16 11H-16L-22 5L-51 2Z",
    "M-38 3V13H-35V6H-29V15H-26V4M26 4V15H29V6H35V13H38V3M-13 -8V-16H-11V-8"]],
  // Polar interferometer · outpost
  [sectors["observatory"], [-2.9861, 0.17, 0.92,
    "M-65 -3L-26 -6L-9 -2L-6 -6H6L9 -2L26 -6L65 -3L63 0L19 2L10 6H-10L-19 2L-63 0Z",
    "M-17 -15Q0 2 17 -15L2 -3V0H-2V-3ZM-1 -12H1V-6H-1ZM-23 0L-17 11H-6L-17 7L-18 0ZM23 0L17 11H6L17 7L18 0Z"]],
  // Tide sampler · outpost
  [sectors["harbor"], [-2.8144, 0.29, 1.16,
    "M-53 -11Q-37 -15 -23 -4L-10 -3L-6 -7H7L12 -3H26Q38 -15 53 -11L44 -1L20 6L9 6L0 10L-11 6L-30 4L-47 -3Z",
    "M-44 0L-36 8H-23L-34 4L-36 0ZM44 0L36 8H23L34 4L36 0ZM-1 8H1V14L5 17H-5L-1 14Z"]],
  // Crucible tender · crossing
  [sectors["kiln-arcade"], [-3.0635, 0.32, 1.21,
    "M-46 -6H-30L-25 -12H-13L-11 -5H11L13 -12H25L30 -6H46L41 3L19 6L12 13H-12L-19 6L-41 3Z",
    "M-37 0V12H-29L-26 0M37 0V12H29L26 0M-11 10H11L7 17H-7Z"]],
  // Orchard eye · crossing
  [sectors["rain-gardens"], [-3.0283, 0.33, 1.2,
    "M-57 -8Q-35 -18 -12 -3L-7 -6H7L12 -3Q35 -18 57 -8L33 0L45 6L14 4L7 10H-7L-14 4L-45 6L-33 0Z",
    "M-20 -2L-23 -11L-38 -16L-19 -14L-15 -2ZM20 -2L23 -11L38 -16L19 -14L15 -2ZM-7 6Q0 24 7 6"]],
  // Record spool · outpost
  [sectors["salt-archive"], [-0.9354, 0.28, 1.28,
    "M-52 -5L-45 -8H-27L-14 -3L-9 -8H9L14 -3L27 -8H45L52 -5L45 2L17 4L9 9H-9L-17 4L-45 2Z",
    "M-40 0L-35 10H-27L-22 0M40 0L35 10H27L22 0M-5 -7L-13 -16H-9L0 -9L9 -16H13L5 -7M-2 8H2V15H-2Z"]],
  // Gate lifter · far side
  [sectors["tideglass-works"], [-2.1672, 0.19, 0.92,
    "M-58 -9L-44 -5H-20L-13 -9H13L20 -5H44L58 -9L51 3H19L12 7H-12L-19 3H-51Z",
    "M-34 1V14L-25 17L-29 12V1M34 1V14L25 17L29 12V1M-23 0V12H23V0H20V9H-20V0Z"]],
  // Moth warden · crossing
  [sectors["reedline-conservatory"], [1.3777, 0.29, 1.25,
    "M-56 -16L-26 -12L-11 -2L-5 -5H5L11 -2L26 -12L56 -16L43 -1L21 3L33 11H17L8 7L0 15L-8 7L-17 11H-33L-21 3L-43 -1Z",
    "M-3 -2L-13 -15L-4 -10L0 -6L4 -10L13 -15L3 -2M-30 1L-51 7L-41 9L-22 1M30 1L51 7L41 9L22 1"]],
  // Span surveyor · outpost
  [sectors["opal-viaduct"], [-0.5323, 0.34, 1.21,
    "M-65 -9L-45 -2L-22 -3L-14 -8H14L22 -3L45 -2L65 -9L58 0L23 5L11 8H-11L-23 5L-58 0Z",
    "M-40 -1L-18 14H18L40 -1L32 1L15 11H-15L-32 1M-1 2H1V17H-1Z"]],
  // Index array · crossing
  [sectors["cinder-library"], [2.7443, 0.27, 1.16,
    "M-51 -4L-26 -3L-15 -7L-4 -4L0 0L4 -4L15 -7L26 -3L51 -4L46 4H17L7 9H-7L-17 4H-46Z",
    "M-41 -2L-45 -15L-28 -13L-19 -2M19 -2L28 -13L45 -15L41 -2M-21 1V13L-17 10V1M21 1V13L17 10V1"]],
  // Quarantine hoist · outpost
  [sectors["saffron-tideworks"], [2.1734, 0.35, 1.26,
    "M-51 -9H-28L-21 -4H-12L-5 -9H7L12 -4H21L28 -9H51L45 2L21 4L14 7H-14L-21 4L-45 2Z",
    "M-14 4V11H-18V18H18V11H14V4H11V11H-11V4M-39 -7V-15H-37V-7M37 -7V-15H39V-7"]],
  // Weather bell · outpost
  [sectors["cloudbell-conservatory"], [-2.5648, 0.31, 1.12,
    "M-49 -2L-26 -6Q0 -23 26 -6L49 -2L46 2L20 5L15 9H-15L-20 5L-46 2Z",
    "M-22 2L-17 13H-13L-16 2M22 2L17 13H13L16 2M-7 7V14L-10 16H10L7 14V7M-1 -12V-19H1V-12"]],
  // Snow patrol · outpost
  [sectors["kestrel-cableway"], [-1.7093, 0.26, 1.12,
    "M-65 1L-42 -10L-14 -5L-7 -8H7L14 -5L42 -10L65 1L38 -3L15 4L0 10L-15 4L-38 -3Z",
    "M-37 -4L-29 9L-22 12L-27 -3M37 -4L29 9L22 12L27 -3M-4 7L0 16L4 7"]],
  // Harbour repeater · crossing
  [sectors["cape-town"], [-1.9281, 0.34, 1.14,
    "M-47 -6Q-39 -19 3 -13Q38 -13 51 -2L40 5L13 8H-27L-44 3Z",
    "M-34 3L-50 11H-35L-20 4M-32 -5L-52 -17H-36L-14 -4M-15 5V13H13L19 5M-3 11V19H-1V11M6 12V17H8V12"]],
  // Heat ferry · crossing
  [sectors["gyumri"], [-1.5992, 0.2, 0.96,
    "M-49 1L-35 -7L-18 -4L-12 -10H12L18 -4L35 -7L49 1L29 5H18L11 11H-11L-18 5H-29Z",
    "M-31 2L-27 13H-16L-19 2M31 2L27 13H16L19 2M-7 -7V-16H-4V-7M4 -7V-16H7V-7"]],
  // Cable jammer · crossing
  [sectors["lisbon"], [-2.8579, 0.33, 1.25,
    "M-58 -8L-43 -6L-38 -11L-30 -3H-11L-6 -6H6L11 -3H30L38 -11L43 -6L58 -8L50 2L19 3L7 10H-7L-19 3L-50 2Z",
    "M-18 1L-25 13H-13L-8 1M18 1L25 13H13L8 1M-2 -5V-12H-13V-15H13V-12H2V-5"]],
  // Water finder · outpost
  [sectors["marrakesh"], [-2.8404, 0.18, 0.92,
    "M-54 -11L-33 -10L-13 -2L0 -9L13 -2L33 -10L54 -11L40 0L18 2L0 10L-18 2L-40 0Z",
    "M-32 0L-25 8L-6 2M32 0L25 8L6 2M-6 5L0 17L6 5"]],
  // Press monitor · crossing
  [sectors["melbourne"], [3.1203, 0.22, 0.84,
    "M-51 -7H-24L-18 -2L-10 -7H10L18 -2L24 -7H51L47 2L18 4L10 9H-10L-18 4L-47 2Z",
    "M-41 1V11H-30V1M41 1V11H30V1M-25 2V15H25V2H22V12H-22V2M-1 -3V-17H1V-3"]],
  // Chassis tug · outpost
  [sectors["montreal"], [2.0706, 0.21, 1.05,
    "M-50 -5L-43 -11H-32L-26 -4L-12 -6H12L26 -4L32 -11H43L50 -5L44 1L19 5L9 8H-9L-19 5L-44 1Z",
    "M-26 0A10 10 0 1 0 -10 0L-14 1A6 6 0 1 1 -22 1ZM26 0A10 10 0 1 1 10 0L14 1A6 6 0 1 0 22 1Z"]],
  // Carrier wave · outpost
  [sectors["rio-de-janeiro"], [2.2746, 0.21, 1.05,
    "M-55 -4L-43 -9L-27 -7L-19 -2L-7 -8H7L19 -2L27 -7L43 -9L55 -4L38 2L16 4L0 9L-16 4L-38 2Z",
    "M-38 1Q0 32 38 1Q0 23 -38 1M-20 1Q0 19 20 1Q0 12 -20 1M-1 5V18H1V5M-2 -5V-14H2V-5"]],
  // Shard sorter · crossing
  [sectors["seoul"], [-2.8158, 0.22, 1.04,
    "M-49 -8L-24 -5L-18 -9L-10 -4H10L18 -9L24 -5L49 -8L34 2L15 4L10 8H-10L-15 4L-34 2Z",
    "M-31 -2L-24 10L-18 1L-11 15L-6 3M31 -2L24 10L18 1L11 15L6 3M-10 -3L0 -16L10 -3"]],
  // Ice relay · outpost
  [sectors["stockholm"], [-0.9975, 0.29, 1.15,
    "M-56 -1L-37 -11H-20L-12 -4H12L20 -11H37L56 -1L41 3L18 2L9 10H-9L-18 2L-41 3Z",
    "M-41 -2V14L-36 8V-2M41 -2V14L36 8V-2M-14 2L0 18L14 2L0 12M-1 -3V-17H1V-3"]],
  // Parcel scanner · outpost
  [sectors["tokyo"], [0.0049, 0.083, 0.61,
    "M-50 -7L-41 -13H-30L-25 -3H-13L-7 -7H7L13 -3H25L30 -13H41L50 -7L42 3H21L11 7H-11L-21 3H-42Z",
    "M-25 1V14H-14V10H-21V1M25 1V14H14V10H21V1M-7 4L-9 16H9L7 4"]],
  // Salvage crane · outpost
  [sectors["yerevan"], [-1.3514, 0.235, 1.25,
    "M-52 -5L-32 -10L-22 -4H-13L-9 -8H9L13 -4H22L32 -10L52 -5L45 2L21 3L10 9H-10L-21 3L-45 2Z",
    "M-34 1L-26 12H-18L-23 8L-26 0M34 1L26 12H18L23 8L26 0M-1 7V14Q7 15 1 19Q-4 21 -5 15Q-8 25 2 22Q10 17 2 12V7"]],
]);

const shapes = new WeakMap();

export function surveyCraft(ctx, width, horizon, profile, yaw, focal) {
  const design = designs.get(profile);
  if (!design) return;
  const [bearing, altitude, span] = design;
  const angle = bearing - yaw;
  if (Math.cos(angle) <= 0) return;
  const x = width / 2 + Math.tan(angle) * focal;
  const size = Math.min(focal / 500, horizon / 175) * span;
  if (x < -68 * size || x > width + 68 * size) return;

  let paths = shapes.get(profile);
  if (!paths) {
    paths = {hull: new Path2D(design[3]), payload: new Path2D(design[4])};
    shapes.set(profile, paths);
  }
  // Paint behind the depth pass so roofs and towers occlude every part.
  ctx.save();
  ctx.translate(x, horizon * altitude);
  ctx.scale(size, size);
  ctx.globalAlpha = .86;
  ctx.fillStyle = "#192a39";
  ctx.fill(paths.payload);
  ctx.fillStyle = "#1b2b40";
  ctx.fill(paths.hull);
  ctx.clip(paths.hull);
  ctx.fillStyle = "#44566a";
  ctx.fillRect(-68, -18, 136, 17);
  ctx.fillStyle = profile.hazeColor;
  ctx.globalAlpha = .62;
  ctx.lineWidth = 1.8;
  ctx.stroke(paths.hull);
  ctx.fillStyle = "#142535";
  ctx.globalAlpha = .95;
  ctx.fillRect(-10, -4, 20, 9);
  ctx.fillStyle = profile.glow;
  ctx.fillRect(-5, -1, 10, 3);
  ctx.fillRect(-38, -3, 5, 2);
  ctx.fillRect(33, -3, 5, 2);
  ctx.restore();
}
