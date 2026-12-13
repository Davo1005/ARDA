import {catalogImpactOutcomes} from "./catalog-use-feedback.js";
const deviceOutcomes = new Map([
  ["compact-emitter", ["hit"]],
  ...catalogImpactOutcomes,
  ["echo-prism", ["mark", "consume"]],
  ["chime-loom", ["beat-1", "beat-2", "beat-3"]],
  ["mosaic-halo", ["tile"]],
  ["lunar-shuttle", ["first", "second"]],
  ["chorus-knot", ["primary", "secondary"]],
  ["lantern-fold", ["still", "moving"]]
]);

export class DeviceImpacts {
  #roundId = null;
  #viewerId = null;
  #sequence = 0;
  #initialized = false;

  reset() {
    this.#roundId = null;
    this.#viewerId = null;
    this.#sequence = 0;
    this.#initialized = false;
  }

  update(state, viewerId) {
    if (!viewerId || !state?.roundId || (state.phase !== "playing" && state.phase !== "finished")) {
      this.reset();
      return [];
    }
    if (this.#roundId !== state.roundId || this.#viewerId !== viewerId) {
      this.reset();
      this.#roundId = state.roundId;
      this.#viewerId = viewerId;
    }
    if (!Array.isArray(state.deviceImpacts)) return [];

    // The server repeats its recent history. Establish a watermark on entry
    // and use one batch for both audio and animation on each later snapshot.
    const accepted = [];
    let players;
    for (const impact of state.deviceImpacts) {
      const sequence = impact?.sequence;
      if (!Number.isSafeInteger(sequence) || sequence <= this.#sequence ||
          impact.id !== state.roundId + ":" + sequence) continue;
      this.#sequence = sequence;
      if (!this.#initialized || !deviceOutcomes.get(impact.deviceKey)?.includes(impact.outcome) ||
          impact.sourceId === impact.targetId || !Number.isSafeInteger(impact.sourceSpawnSequence) ||
          !Number.isSafeInteger(impact.targetSpawnSequence)) continue;
      players ??= new Map(state.players.map(player => [player.id, player]));
      const source = players.get(impact.sourceId);
      const target = players.get(impact.targetId);
      if (source && target && source.spawnSequence === impact.sourceSpawnSequence &&
          target.spawnSequence === impact.targetSpawnSequence) accepted.push(impact);
    }
    this.#initialized = true;
    return accepted;
  }
}
