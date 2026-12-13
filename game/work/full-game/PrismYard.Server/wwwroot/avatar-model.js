import { getCrewModel, sampleCrewPose } from "./assets/mechanics/crew.js";
import { carryingPose } from "./remote-emitter.js";

export function getAvatarModel(modelId = "fitter", team = null) {
  const model = getCrewModel(modelId, team);
  if (!model) throw new RangeError(`Unknown avatar model or team: ${modelId}, ${team}`);
  return model;
}

export function sampleAvatarPose(modelId, timeSeconds, walkPhase, walkAmount, activeSlot) {
  // The original two breathing rhythms belong to the outfits, independent of team.
  const rhythm = modelId === "signal" ? "amber" : "cyan";
  return carryingPose(sampleCrewPose(rhythm, timeSeconds, walkPhase, walkAmount), activeSlot);
}
