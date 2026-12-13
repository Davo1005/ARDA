// The height of Lunar's painted band changes along its length. Interpolate
// its two authored edges so the finish reaches both tips without wrapping.
export function bandUV(sections) {
  const first = sections[0], last = sections.at(-1);
  return (x, y) => {
    let next = 1;
    while (next < sections.length - 1 && x > sections[next][0]) next++;
    const [x0, top0, bottom0] = sections[next - 1];
    const [x1, top1, bottom1] = sections[next];
    const t = Math.min(1, Math.max(0, (x - x0) / (x1 - x0)));
    const top = top0 + t * (top1 - top0), bottom = bottom0 + t * (bottom1 - bottom0);
    return [(x - first[0]) / (last[0] - first[0]), (y - top) / Math.max(1, bottom - top)];
  };
}

function vitality(player, effects) {
  const shield = effects.find(e => e.weaponId === 'aegis-orb' && e.targetId === player.id && e.phase === 'active');
  return player.hp + player.armor + (shield?.shieldPoints ?? 0);
}

export class CatalogEffectView {
  #previous = [];
  #flashes = new Map();

  reset() {
    this.#previous = [];
    this.#flashes.clear();
  }

  observe(effects, players, now) {
    for (const [id, flash] of this.#flashes) {
      if (flash.until <= now) this.#flashes.delete(id);
    }
    const pending = [];
    for (const effect of effects) {
      if (effect.weaponId !== 'lunar-shuttle') continue;
      const source = players.find(p => p.id === effect.sourceId);
      const target = players.find(p => p.id === effect.targetId);
      if (!source || !target || source.activeSlot !== 12) continue;
      pending.push({ source: source.id, target: target.id, sourceSpawn: source.spawnSequence,
        targetSpawn: target.spawnSequence, due: now + effect.remainingMs, vitality: vitality(target, effects) });
    }
    for (const prior of this.#previous) {
      // The snapshot has no per-hit id. A deadline alone is insufficient:
      // require the pending hit to disappear and the same target to lose points.
      if (now + 65 < prior.due || pending.some(p => p.source === prior.source && p.target === prior.target &&
          Math.abs(p.due - prior.due) < 150)) continue;
      const source = players.find(p => p.id === prior.source);
      const target = players.find(p => p.id === prior.target);
      if (source?.activeSlot !== 12 || source.spawnSequence !== prior.sourceSpawn ||
          !target || target.spawnSequence !== prior.targetSpawn || vitality(target, effects) >= prior.vitality) continue;
      this.#flashes.set(source.id, {spawn: source.spawnSequence, until: now + 220});
    }
    this.#previous = pending;
  }

  actor(player, effects, ageMs, now) {
    if (player.activeSlot !== 11 && player.activeSlot !== 12) return player;
    const flash = this.#flashes.get(player.id);
    if (player.activeSlot === 12 && flash?.spawn === player.spawnSequence && flash?.until > now) {
      return { ...player, catalogEffectPose: 2 };
    }
    const active = effects.some(e => e.sourceId === player.id && e.weaponId === player.deviceKey && e.remainingMs > ageMs);
    return active ? { ...player, catalogEffectPose: 1 } : player;
  }
}
