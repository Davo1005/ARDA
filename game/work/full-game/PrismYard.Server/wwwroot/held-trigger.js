import { isFirearm } from "./assets/loadout/ui/device-tiles.js";

function automatic(player) {
  const ammo = player?.longAmmo;
  return ammo?.automatic === true && isFirearm(player.activeSlot) &&
    Number.isInteger(ammo.cadenceMs) && ammo.cadenceMs > 0 && !ammo.reloading && ammo.loaded > 0;
}

// Only repeat from a newer server receipt. A press during cooldown may instead
// start on the first ready state. A late frame never accrues a backlog.
export class HeldTrigger {
  #held = null;

  release(source) {
    if (!source || this.#held?.source === source) this.#held = null;
  }

  press(source, player, now) {
    if (this.#held) return false;
    if (automatic(player)) {
      this.#held = {source, slot:player.activeSlot, id:player.id, spawn:player.spawnSequence,
        pulse:player.pulseSequence, waiting:player.weaponReady === false, at:now};
    }
    return true;
  }

  repeat(player, now, locked) {
    const held = this.#held;
    if (!held) return false;
    if ((held.source === "mouse" && !locked) || !automatic(player) ||
        held.id !== player.id || held.spawn !== player.spawnSequence || held.slot !== player.activeSlot) {
      this.release();
      return false;
    }
    if (!player.weaponReady || now-held.at < player.longAmmo.cadenceMs) return false;
    const use = player.lastLongUse;
    const recovered = held.waiting && player.pulseSequence === held.pulse;
    const accepted = player.pulseSequence > held.pulse && use?.pulseSequence === player.pulseSequence &&
      use.sourceId === player.id && use.slot === player.activeSlot && (use.outcome === 'hit' || use.outcome === 'miss');
    if (!recovered && !accepted) return false;
    held.pulse = player.pulseSequence;
    held.waiting = false;
    held.at = now;
    return true;
  }
}
