import {catalogImpactOutcomes} from "./catalog-use-feedback.js";
// The Echo mark has its own visual on the target. Only consuming it moves the body.
const outcomesByDevice = new Map([
  ['compact-emitter', ['hit']],
  ...catalogImpactOutcomes,
  ['echo-prism', ['consume']],
  ['chime-loom', ['beat-1', 'beat-2', 'beat-3']],
  ['mosaic-halo', ['tile']],
  ['lunar-shuttle', ['first', 'second']],
  ['chorus-knot', ['primary', 'secondary']],
  ['lantern-fold', ['still', 'moving']]
]);

const durationMs = 240;

export class DeviceImpactReactions {
  #roundId = null;
  #sequence = 0;
  #targets = new Map();

  clear() {
    this.#roundId = null;
    this.#sequence = 0;
    this.#targets.clear();
  }

  observe(players, now, impacts, roundId) {
    if (roundId !== this.#roundId) {
      this.clear();
      this.#roundId = roundId;
      // The first snapshot on joining or returning may contain earlier impacts.
      for (const impact of impacts ?? []) {
        if (Number.isSafeInteger(impact.sequence) && impact.id === roundId+':'+impact.sequence) {
          this.#sequence = Math.max(this.#sequence, impact.sequence);
        }
      }
      return;
    }
    if ((!impacts?.length && !this.#targets.size) || !roundId) return;
    const present = new Map(players.map(player => [player.id, player]));
    for (const [id, hit] of this.#targets) {
      if (present.get(id)?.spawnSequence !== hit.spawn || now-hit.at >= durationMs) this.#targets.delete(id);
    }
    for (const impact of impacts ?? []) {
      const sequence = impact.sequence;
      if (!Number.isSafeInteger(sequence) || sequence <= this.#sequence || impact.id !== roundId+':'+sequence) continue;
      this.#sequence = sequence;
      if (!outcomesByDevice.get(impact.deviceKey)?.includes(impact.outcome)) continue;
      const source = present.get(impact.sourceId), target = present.get(impact.targetId);
      if (!source || !target || source === target || !Number.isSafeInteger(impact.targetSpawnSequence) ||
          !Number.isSafeInteger(impact.sourceSpawnSequence) || source.spawnSequence !== impact.sourceSpawnSequence ||
          target.spawnSequence !== impact.targetSpawnSequence) continue;
      this.#targets.set(target.id, {at:now, spawn:target.spawnSequence});
    }
  }

  strength(player, now) {
    const hit = this.#targets.get(player.id);
    if (!hit || player.spawnSequence !== hit.spawn) return 0;
    const t = (now-hit.at)/durationMs;
    return t >= 0 && t < 1 ? Math.sin(Math.PI*t)*(1-t) : 0;
  }
}
