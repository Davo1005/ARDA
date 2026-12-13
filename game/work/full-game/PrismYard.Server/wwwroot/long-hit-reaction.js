// A repeated snapshot describes the same use. Keep its sequence even after
// the visual response has finished so only a new use can start another one.
export class LongHitReactions {
  #sequences = new Map();
  #hits = new Map();

  clear() {
    this.#sequences.clear();
    this.#hits.clear();
  }

  observe(players, now) {
    const current = new Map(players.map(player => [player.id, player]));
    for (const id of this.#sequences.keys()) {
      if (!current.has(id)) this.#sequences.delete(id);
    }
    for (const [id, hit] of this.#hits) {
      if (current.get(id)?.spawnSequence !== hit.spawn || !current.has(id) || now - hit.at >= 240) {
        this.#hits.delete(id);
      }
    }
    for (const source of players) {
      const use = source.lastLongUse;
      const prior = this.#sequences.get(source.id);
      const sequence = use?.pulseSequence;
      if (use == null) {
        this.#sequences.set(source.id, null);
        continue;
      }
      if (use.sourceId !== source.id) continue;
      if (!Number.isSafeInteger(sequence) || (prior != null && sequence <= prior)) continue;
      this.#sequences.set(source.id, sequence);
      // On join the first sample may already contain an earlier hit.
      if (prior === undefined || use.outcome !== 'hit' || use.targetId === source.id) continue;
      const target = current.get(use.targetId);
      if (target) this.#hits.set(target.id, { spawn: target.spawnSequence, at: now });
    }
  }

  strength(id, now) {
    const hit = this.#hits.get(id);
    if (!hit) return 0;
    const t = (now - hit.at) / 240;
    return t >= 0 && t < 1 ? Math.sin(Math.PI * t) * (1 - t) : 0;
  }
}
