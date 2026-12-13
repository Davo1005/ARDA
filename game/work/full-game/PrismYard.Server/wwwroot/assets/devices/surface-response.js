// Artist-authored lightness response. Values are relative strengths for the
// cached held-sprite shading pass. Base colors still come from the model.
const metal = Object.freeze({ kind: "metal", grain: 0.16, brush: 0.46, sheen: 0.78, wear: 0.18 });
const polymer = Object.freeze({ kind: "polymer", grain: 0.58, brush: 0, sheen: 0.06, wear: 0.08 });
const paint = Object.freeze({ kind: "paint", grain: 0.32, brush: 0.12, sheen: 0.20, wear: 0.40 });

const responses = new Map([
  ...["metal","bevel","skinTrim","seam","worn","patinaRub"].map(key => [key,metal]),
  ...["polymer","recess","inset","grainShade","grainLight","patinaGrain"].map(key => [key,polymer]),
  ...["skinPanel","skinFront","patinaDark","patinaHaze"].map(key => [key,paint])
]);

export function getSurfaceResponse(materialName) {
  if (materialName.startsWith("finish-patinaRub-")) return metal;
  if (materialName.startsWith("finish-patinaGrain-")) return polymer;
  if (materialName.startsWith("finish-")) return paint;
  return responses.get(materialName) ?? null;
}
