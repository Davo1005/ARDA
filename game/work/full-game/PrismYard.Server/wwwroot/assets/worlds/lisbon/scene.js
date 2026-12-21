import {clinicFaces,clinicLoad} from "./handline.js";
import {withWickglass,wickFaces} from "./wickglass.js";
import {withCableClinic} from "./cable-clinic.js";
import {withPaversYard} from "./pavers-yard.js";
import {withCityStreetDetail} from "../city-street-details.js";
import { worldScene as district } from "./hillside-quarter.js";
import { marketArchBacking } from "./market-arches.js";
import { withOppositeBank } from "./opposite-bank.js";
import { riverfront } from "./riverfront.js";
import { funicularLookout } from "./funicular-lookout.js";
import { padariaDoMercado } from "./padaria-do-mercado.js";
import { tilePaintersStudio } from "./tile-painters-studio.js";
import { marketStudioSigns } from "./market-studio-signs.js";
import { upperSquareDirections } from "./upper-square-directions.js";
import { casaDoAzulejo } from "./casa-do-azulejo.js";

// Use the approved mineral, glaze, metal and paving samples at architectural scale.
// The artist's base colours still distinguish the black calçada and the blue azulejos.
const materials = { ...district.materials };
function applyFinish(names, cell, metres, strength) {
  for (const name of names) {
    const material = materials[name];
    materials[name] = {
      ...material,
      surface: { ...material.surface, cell, metres, strength }
    };
  }
}

applyFinish(["limestone", "paleStone", "wornStone", "granite"], 0, 3.2, .68);
applyFinish(["ochre", "rose", "ivory", "sage", "coral", "amber"], 0, 3.2, .26);
applyFinish(["hallShadow", "basalt", "basaltLight", "shadow"], 3, 3.4, .54);
applyFinish(["tileWhite", "tileBlue", "cobalt"], 1, .86, .43);
applyFinish(["iron", "brass"], 2, 1.28, .32);

// Glass and fired roof tiles keep their original procedural surfaces.
for (const name of ["glass", "glint", "roof", "clay", "roofShade"]) {
  const material = materials[name];
  materials[name] = { ...material, surface: { ...material.surface, cell: null } };
}

const market = {
  ...district,
  materials,
  meshes: [...district.meshes, marketArchBacking.mesh],
  instances: [...district.instances, marketArchBacking.instance],
  surfaceAtlas: { url: new URL("../saffron-tideworks/surfaces.webp", import.meta.url).href }
};

const studios = marketStudioSigns(tilePaintersStudio(market));
const neighbourhood = withPaversYard(upperSquareDirections(funicularLookout(riverfront(padariaDoMercado(casaDoAzulejo(studios))))));
const waterfront = withCableClinic(neighbourhood);
const oppositeBank = withOppositeBank(waterfront);
// Align the bridge tower with the south arch as seen from the eastern street.
const bankYawOffset = -0.49;
// From the highest terrace the far edge of the river projects below eye level.
// Continue the painted shore down to the water plane only on river-facing rays.
const riverDropPerMetre = 0.06;

const cityWithoutStreetDetail = {
  ...waterfront,
  async prepareBackground() {
    const prepared = await oppositeBank.prepareBackground();
    if (!prepared.drawBackground) return waterfront;
    return {
      // The decoded bank takes the place of the old opaque ridge in front of its buildings.
      ...prepared,
      drawBackground(ctx, width, horizon, focal, yaw) {
        ctx.save();
        ctx.beginPath();
        ctx.rect(0, 0, width, horizon);
        const centre = horizon - riverDropPerMetre * focal * Math.cos(yaw);
        const rise = riverDropPerMetre * width / 2 * Math.sin(yaw);
        ctx.moveTo(0, 0);
        ctx.lineTo(width, 0);
        ctx.lineTo(width, centre + rise);
        ctx.lineTo(0, centre - rise);
        ctx.closePath();
        ctx.clip();
        prepared.drawBackground(ctx, width, horizon, focal, yaw + bankYawOffset);
        ctx.restore();
      }
    };
  }
};

// The decoded opposite bank replaces the scene at startup. Attach the
// same route board on both paths, including the flat skyline fallback.
const square = withCityStreetDetail(cityWithoutStreetDetail, "lisbon");
function nightRoute(base){
  const painted=withWickglass(base);
  return {...painted,clinicLoad,viewFaces(camera,eye,context){
    const faces=base.viewFaces?.(camera,eye,context) ?? [];
    if(context?.player?.clinicLoad && !context.active)return faces.concat(clinicFaces(context));
    return context?.player?.wick && !context.active ? faces.concat(wickFaces(context)) : faces;
  }};
}
export const worldScene = {...nightRoute(square),
  async prepareBackground(){return nightRoute(await square.prepareBackground())}
};
