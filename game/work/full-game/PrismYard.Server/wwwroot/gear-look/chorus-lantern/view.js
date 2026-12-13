import { deviceForSlot } from '../../device-ui.js';

const chorusColor = deviceForSlot(13).color;

// Both strands follow one accepted use, including a miss. Target results
// remain in the server's health and armor state.
export class ChorusPulseView {
  #actors = new Map();

  reset() {
    this.#actors.clear();
  }

  observe(players, now) {
    const next = new Map();
    for (const player of players) {
      const previous = this.#actors.get(player.id);
      let start = -Infinity;
      if (previous && previous.spawn === player.spawnSequence && player.activeSlot === 13 &&
          player.pulseColor === chorusColor) {
        if (player.pulseSequence > previous.sequence) start = now;
        else if (player.pulseSequence === previous.sequence) start = previous.start;
      }
      next.set(player.id, {spawn: player.spawnSequence, sequence: player.pulseSequence, start});
    }
    this.#actors = next;
  }

  actor(player, now) {
    if (player.activeSlot !== 13) return player;
    const pulse = this.#actors.get(player.id);
    if (!pulse || pulse.spawn !== player.spawnSequence || pulse.sequence !== player.pulseSequence) return player;
    const elapsed = now - pulse.start;
    if (elapsed < 0 || elapsed >= 260) return player;
    return { ...player, chorusPose: elapsed < 110 ? 1 : 2 };
  }
}
